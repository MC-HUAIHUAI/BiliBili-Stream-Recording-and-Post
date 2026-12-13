"""FLV 分段工具（纯 Python，不依赖 ffmpeg）

用途：
1. 把已录好的超长 FLV 按时长切成多段（B 站单稿件时长上限 10 小时）；
2. 给录制模块复用同样的切分逻辑。

切分规则：
- 只在「视频关键帧」处断开，保证每段开头有 IDR；
- 每段时间戳从 0 重新计时；
- 每段开头补回 AVC / AAC 的**序列头**（SPS/PPS、AudioSpecificConfig）——
  原文件只在最开始写一次，不补的话第 2 段起解码器会报 "No start code"；
- onMetaData 的 duration 会按段改写（先占位，收尾时回填）。

用法：
    python flvsplit.py <输入.flv> [--hours 4] [--out-dir 目录]
"""

import os
import struct
import sys

FLV_HEADER = b"FLV\x01\x05\x00\x00\x00\x09"  # 带音视频的 FLV 头
TAG_HEADER = 11
PREV_SIZE = 4
DURATION_KEY = b"\x00\x08duration\x00"  # AMF0：字符串键 "duration" + number 类型

TAG_AUDIO = 8
TAG_VIDEO = 9
TAG_SCRIPT = 18


def _read_exact(f, n):
    buf = f.read(n)
    return buf if len(buf) == n else None


def _tag_ts(hdr: bytes) -> int:
    return (hdr[7] << 24) | (hdr[4] << 16) | (hdr[5] << 8) | hdr[6]


def _pack_tag_header(tag_type: int, size: int, ts: int) -> bytes:
    ts &= 0xFFFFFFFF
    return bytes([
        tag_type,
        (size >> 16) & 0xFF, (size >> 8) & 0xFF, size & 0xFF,
        (ts >> 16) & 0xFF, (ts >> 8) & 0xFF, ts & 0xFF,
        (ts >> 24) & 0xFF,
        0, 0, 0,
    ])


def _is_video_keyframe(tag_type: int, data: bytes) -> bool:
    return tag_type == TAG_VIDEO and bool(data) and (data[0] >> 4) == 1


def _is_video_seq_header(tag_type: int, data: bytes) -> bool:
    # AVC 且 AVCPacketType == 0（sequence header）
    return tag_type == TAG_VIDEO and len(data) >= 2 and (data[0] & 0x0F) == 7 and data[1] == 0


def _is_audio_seq_header(tag_type: int, data: bytes) -> bool:
    # AAC 且 AACPacketType == 0（AudioSpecificConfig）
    return tag_type == TAG_AUDIO and len(data) >= 2 and (data[0] >> 4) == 10 and data[1] == 0


class FlvSplitter:
    def __init__(self, src: str, segment_seconds: float = 4 * 3600, out_dir: str = None, log=None, progress=None):
        self.src = src
        self.segment_ms = int(segment_seconds * 1000)
        self.out_dir = out_dir or os.path.dirname(os.path.abspath(src))
        self.log = log or (lambda m: None)
        self.progress = progress or (lambda done, total: None)
        self.parts = []

        self._out = None
        self._part_start_ts = 0
        self._part_duration = 0.0
        self._meta_offset = None          # 本段 duration 字段在文件中的绝对偏移

        self._meta_tag = None             # 原始 onMetaData 数据
        self._video_seq = None            # AVC sequence header 数据
        self._audio_seq = None            # AAC sequence header 数据
        self._last_ts = {}                # 每一路流上一帧的时间戳，保证严格递增

    # ---------- 文件操作 ----------
    def _open_part(self, index: int) -> None:
        base = os.path.splitext(os.path.basename(self.src))[0]
        path = os.path.join(self.out_dir, f"{base}_p{index}.flv")
        self.parts.append(path)
        self._out = open(path, "w+b")
        self._out.write(FLV_HEADER)
        self._out.write(b"\x00\x00\x00\x00")  # PreviousTagSize0
        self._meta_offset = None
        self._last_ts = {}
        self.log(f"[分段] 开始写入 {os.path.basename(path)}")

        if index > 1:
            # 补回元数据与序列头，否则本段无法独立解码
            if self._meta_tag is not None:
                self._write_tag(TAG_SCRIPT, self._meta_tag, 0, patch_duration=True)
            if self._video_seq is not None:
                self._write_tag(TAG_VIDEO, self._video_seq, 0)
            if self._audio_seq is not None:
                self._write_tag(TAG_AUDIO, self._audio_seq, 0)

    def _close_part(self) -> None:
        if not self._out:
            return
        # 回填本段真实时长
        if self._meta_offset is not None:
            try:
                pos = self._out.tell()
                self._out.seek(self._meta_offset)
                self._out.write(struct.pack(">d", float(self._part_duration)))
                self._out.seek(pos)
            except Exception:
                pass
        try:
            self._out.close()
        except Exception:
            pass
        self._out = None

    def _write_tag(self, tag_type: int, data: bytes, ts: int, patch_duration: bool = False) -> None:
        pos = self._out.tell()
        self._out.write(_pack_tag_header(tag_type, len(data), ts))
        if patch_duration:
            idx = data.find(DURATION_KEY)
            if idx >= 0:
                self._meta_offset = pos + TAG_HEADER + idx + len(DURATION_KEY)
            else:
                self._meta_offset = None
        self._out.write(data)
        self._out.write(struct.pack(">I", TAG_HEADER + len(data)))

    # ---------- 主流程 ----------
    def run(self) -> list:
        size = os.path.getsize(self.src)
        self.log(
            f"[分段] 源文件 {size / 1024 / 1024 / 1024:.2f} GB，"
            f"每段 {self.segment_ms / 3600000:.2f} 小时"
        )

        part_index = 1
        self._open_part(part_index)
        part_first_ts = None
        pending_split = False
        tags = 0
        done = 0
        last_pct = -1

        with open(self.src, "rb") as f:
            header = _read_exact(f, 9)
            if not header or header[0:3] != b"FLV":
                raise ValueError("不是有效的 FLV 文件")
            header_size = int.from_bytes(header[5:9], "big") or 9
            if header_size > 9:
                _read_exact(f, header_size - 9)
            _read_exact(f, PREV_SIZE)

            while True:
                hdr = _read_exact(f, TAG_HEADER)
                if not hdr:
                    break
                data_size = int.from_bytes(hdr[1:4], "big")
                data = _read_exact(f, data_size)
                prev = _read_exact(f, PREV_SIZE)
                if data is None or prev is None:
                    break
                tag_type = hdr[0] & 0x1F
                ts = _tag_ts(hdr)
                done += TAG_HEADER + data_size + PREV_SIZE
                tags += 1

                # 真实进度：已处理字节 / 文件大小，整数百分比变化时回调
                if size > 0:
                    pct = int(done * 100 / size)
                    if pct != last_pct:
                        last_pct = pct
                        self.progress(done, size)

                # 缓存序列头 / 元数据，供后续分段使用
                if _is_video_seq_header(tag_type, data):
                    self._video_seq = data
                elif _is_audio_seq_header(tag_type, data):
                    self._audio_seq = data
                elif tag_type == TAG_SCRIPT and self._meta_tag is None and DURATION_KEY in data:
                    self._meta_tag = data

                if part_first_ts is None:
                    part_first_ts = ts
                    self._part_start_ts = ts
                rel = ts - self._part_start_ts

                # 新段开头：丢掉落在关键帧之前的音视频标签（它们属于上一段）
                # 否则会被压到 ts=0，导致同一路流出现重复时间戳
                if rel < 0:
                    continue

                # 到点且遇到关键帧 → 换段
                if pending_split and _is_video_keyframe(tag_type, data):
                    self._part_duration = rel / 1000.0
                    self._close_part()
                    part_index += 1
                    self._part_start_ts = ts
                    self._open_part(part_index)
                    rel = 0
                    pending_split = False

                # 同一路流保证严格递增，避免 dts 非单调
                # （只在出现重复时间戳时 +1，绝不能把倒序帧往前推，否则会打乱 B 帧的 DTS 关系）
                last = self._last_ts.get(tag_type)
                if last is not None and rel == last:
                    rel = last + 1
                self._last_ts[tag_type] = rel

                self._write_tag(tag_type, data, rel, patch_duration=(tag_type == TAG_SCRIPT))
                self._part_duration = rel / 1000.0

                if not pending_split and rel >= self.segment_ms:
                    pending_split = True
                    self.log(
                        f"[分段] 第 {part_index} 段已满 {rel / 3600000:.2f} 小时，等待下一个关键帧…"
                    )

                if tags % 20000 == 0:
                    pct = done * 100.0 / size if size else 0
                    self.log(f"[分段] 进度 {pct:.1f}%（当前第 {part_index} 段）")

        self._close_part()
        if size > 0:
            self.progress(size, size)  # 收尾补一个 100%
        self.log(f"[分段] 完成：共 {len(self.parts)} 段")
        return self.parts


def split_file(path: str, hours: float = 4.0, out_dir: str = None, log=None, progress=None) -> list:
    splitter = FlvSplitter(path, segment_seconds=hours * 3600, out_dir=out_dir, log=log, progress=progress)
    return splitter.run()


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print("用法: python flvsplit.py <输入.flv> [--hours 4] [--out-dir 目录]")
        sys.exit(1)
    src = args[0]
    hours = 4.0
    out = None
    if "--hours" in args:
        hours = float(args[args.index("--hours") + 1])
    if "--out-dir" in args:
        out = args[args.index("--out-dir") + 1]
    parts = split_file(src, hours, out, log=print)
    print("输出:")
    for p in parts:
        print(" ", p, f"{os.path.getsize(p) / 1024 / 1024 / 1024:.2f} GB")

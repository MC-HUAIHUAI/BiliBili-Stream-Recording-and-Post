"""直播录制模块（基于 streamlink，输出原画 1080p）"""

import os
import threading
import time

from streamlink import Streamlink
from streamlink.exceptions import NoStreamsError, StreamlinkError
from streamlink.stream.hls import HLSStream

import flvfix

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

RECONNECT_DELAY = 5
MAX_RETRY = 3
CHUNK_SIZE = 1024 * 1024

FLV_HEADER = b"FLV\x01\x05\x00\x00\x00\x09"  # 带音视频的 FLV 头


def _tag_bytes(tag_type: int, data: bytes, ts: int = 0) -> bytes:
    """拼一个完整的 FLV 标签（头 + 数据 + PreviousTagSize）。"""
    size = len(data)
    ts &= 0xFFFFFFFF
    hdr = bytes([
        tag_type,
        (size >> 16) & 0xFF, (size >> 8) & 0xFF, size & 0xFF,
        (ts >> 16) & 0xFF, (ts >> 8) & 0xFF, ts & 0xFF,
        (ts >> 24) & 0xFF,
        0, 0, 0,
    ])
    import struct

    return hdr + data + struct.pack(">I", 11 + size)


class Recorder:
    """在独立线程中录制的封装，支持断线自动重连与手动停止。"""

    def __init__(self, log=None):
        self._log = log or (lambda msg: None)
        self._stop = threading.Event()
        self._thread = None
        self._on_finish = None
        self.recording = False
        self.bytes_written = 0
        self.parts = []          # 分段录制时记录所有分段文件

    def _build_url(self, room_id: str) -> str:
        room_id = str(room_id).strip()
        if room_id.startswith("http"):
            return room_id
        return f"https://live.bilibili.com/{room_id}"

    def _make_session(self, sessdata: str, buvid3: str) -> Streamlink:
        session = Streamlink()
        session.set_option(
            "http-headers",
            {"User-Agent": USER_AGENT, "Referer": "https://live.bilibili.com/"},
        )
        cookies = {}
        if sessdata:
            cookies["SESSDATA"] = sessdata
        if buvid3:
            cookies["buvid3"] = buvid3
        if cookies:
            session.set_option("http-cookies", cookies)
        return session

    def start(
        self,
        room_id: str,
        output_path: str,
        sessdata: str = "",
        buvid3: str = "",
        on_finish=None,
        split_hours: float = 0,
    ) -> None:
        """启动录制线程。split_hours > 0 时按小时自动分段（B 站单稿件限 10 小时）。"""
        if self.recording:
            return
        self._stop.clear()
        self._on_finish = on_finish
        self.bytes_written = 0
        self.parts = [output_path]
        self.recording = True
        self._thread = threading.Thread(
            target=self._run,
            args=(room_id, output_path, sessdata, buvid3, split_hours),
            daemon=True,
        )
        self._thread.start()

    def stop(self, timeout: float = 30.0) -> None:
        """请求停止并等待线程结束。"""
        if not self.recording:
            return
        self._log("正在停止录制…")
        self._stop.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=timeout)
        self.recording = False

    def _run(self, room_id, output_path, sessdata, buvid3, split_hours=0) -> None:
        url = self._build_url(room_id)
        session = self._make_session(sessdata, buvid3)

        tmp_path = output_path

        try:
            streams = session.streams(url)
        except NoStreamsError:
            self._log("[错误] 直播间未开播或不存在，无法录制。")
            self._finish()
            return
        except StreamlinkError as e:
            self._log(f"[错误] 获取直播流失败: {e}")
            self._finish()
            return

        stream = streams.get("best")
        if stream is None:
            self._log("[错误] 未找到可用直播流。")
            self._finish()
            return

        if isinstance(stream, HLSStream):
            self._log("[提示] 使用 HLS 流（原画）。")
        else:
            self._log("[提示] 使用 FLV 流（原画 1080p）。")

        self._log(f"[开始] 录制 -> {tmp_path}")

        try:
            f = open(tmp_path, "wb")
        except OSError as e:
            self._log(f"[错误] 无法创建文件: {e}")
            self._finish()
            return

        # FLV 流：实时归一化时间戳，避免重连拼接后时间戳跳变
        normalizer = None
        if not isinstance(stream, HLSStream):
            normalizer = flvfix.FlvNormalizer(f.write)

        split_seconds = max(0.0, float(split_hours or 0)) * 3600
        part_index = 1
        seg_start = time.monotonic()
        if split_seconds > 0:
            self._log(f"[分段] 已开启自动分段：每 {float(split_hours):.1f} 小时切一个新文件")

        retries = 0
        try:
            while not self._stop.is_set():
                got_data = False
                try:
                    fd = stream.open()
                    if normalizer is not None:
                        normalizer.new_connection()
                    while not self._stop.is_set():
                        data = fd.read(CHUNK_SIZE)
                        if not data:
                            break
                        if normalizer is not None:
                            normalizer.feed(data)
                            # 分段：只在标签边界上切换，避免把某个标签截断
                            if (
                                split_seconds
                                and normalizer.pending == 0
                                and (time.monotonic() - seg_start) >= split_seconds
                            ):
                                f, normalizer, part_index = self._rotate(
                                    f, normalizer, output_path, part_index
                                )
                                seg_start = time.monotonic()
                        else:
                            f.write(data)
                        f.flush()
                        self.bytes_written += len(data)
                        got_data = True
                    fd.close()
                except Exception as e:
                    self._log(f"[警告] 读取直播流出错: {e}")

                if self._stop.is_set():
                    break

                # 本轮成功录到画面 → 重置重连计数
                if got_data:
                    retries = 0

                if retries >= MAX_RETRY:
                    self._log(f"[提示] 已重连 {MAX_RETRY} 次仍未成功，停止录制。")
                    break

                retries += 1
                self._log(
                    f"[提示] 直播流断开，{RECONNECT_DELAY} 秒后重连（第 {retries}/{MAX_RETRY} 次）…"
                )
                time.sleep(RECONNECT_DELAY)

                try:
                    streams = session.streams(url)
                    new_stream = streams.get("best")
                    if new_stream is None:
                        raise NoStreamsError
                    stream = new_stream
                except NoStreamsError:
                    self._log("[提示] 直播间已下播，停止录制。")
                    break
                except Exception as e:
                    self._log(f"[警告] 重连失败: {e}")
        finally:
            try:
                if normalizer is not None:
                    normalizer.flush()
            except Exception:
                pass
            try:
                f.close()
            except Exception:
                pass

        self._log(f"[结束] 录制结束，共写入 {self.bytes_written / 1024 / 1024:.2f} MB。")
        self._finish()

    def _rotate(self, f, normalizer, base_path: str, part_index: int):
        """切换到新分段文件：补 FLV 头 + 序列头，时间戳从 0 重新开始。"""
        try:
            normalizer.flush()
            f.close()
        except Exception:
            pass

        part_index += 1
        stem, ext = os.path.splitext(base_path)
        new_path = f"{stem}_p{part_index}{ext}"
        self.parts.append(new_path)
        new_f = open(new_path, "wb")
        new_f.write(FLV_HEADER)
        new_f.write(b"\x00\x00\x00\x00")
        # 补回序列头，否则新文件解不出来
        if normalizer.video_seq:
            new_f.write(_tag_bytes(9, normalizer.video_seq))
        if normalizer.audio_seq:
            new_f.write(_tag_bytes(8, normalizer.audio_seq))
        new_f.flush()

        self._log(f"[分段] 已切换到第 {part_index} 段: {os.path.basename(new_path)}")
        return new_f, flvfix.FlvNormalizer(new_f.write), part_index

    def _finish(self) -> None:
        self.recording = False
        cb = self._on_finish
        self._on_finish = None
        if cb:
            try:
                cb()
            except Exception:
                pass

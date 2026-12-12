# v2.3.0 —— 超长直播自动分段 + 分P 投稿

## ✨ 本次重点：不再被 10 小时卡住

B 站单个稿件**时长上限 10 小时**，通宵直播很容易超，超了会在转码阶段直接失败
（`该视频时长超过 10 小时`）。这一版从录制到投稿都做了分段支持。

### 录制时自动分段

- 录制超过设定时长（**默认 9 小时**）自动切到新文件，录制**不中断**
- 分段文件名形如 `主播_20261204_085246_p2.flv`
- 设置 → 自动化 → 其他 可调整「每段时长」或关掉自动分段
- 切点落在关键帧上，每段都能独立播放

### 分P 投稿

- 分段的多个文件会自动作为**同一个稿件的多个分P**上传
- 「上传本地文件」改为**可多选**，手动拆出来的老录像也能一次按分P 交
- 日志会显示「共 N 个分P」以及每个分P 的上传进度


### 扫码登录修复 + 自动续期

- 修复**扫码成功却保存了空 Cookie**的问题：B 站登录接口返回格式变化后，
  旧代码按固定前缀从 URL 里抠 Cookie，抠出来全是空串（状态却报成功），
  导致「登录成功」后立刻「校验失败」。现在改为直接读取服务器下发的 Set-Cookie
- 新增 **Cookie 自动续期**：扫码一次后，程序会用返回的 refresh_token 在 Cookie 失效时
  **静默换一套新的**，不用每次开播都重新扫码；只有改密码等账号环境变化才需要重扫
- 续期会在启动时、点「测试登录」时、以及每次投稿前自动尝试

### 新增工具 `flvsplit.py`

把已经录好的超长 FLV 切开（纯 Python，**不需要 ffmpeg**）：

```bash
python flvsplit.py "E:\record\蕾蕾_20261204_085246.flv" --hours 9
# 输出 蕾蕾_..._p1.flv / _p2.flv ...
```

它会按关键帧切分、给每段补回 AVC/AAC 序列头、时间戳归零、并改写 onMetaData 里的 duration，
否则第 2 段起解码器会报 `No start code`。

## 🔧 修复

- 修复超长录播（>10 小时）上传后 B 站提示「视频时长超过 10 小时」而转码失败的问题

## ⬇️ 下载

| 文件 | 适用场景 |
| --- | --- |
| `BiliStreamRecorder-Setup-2.3.0-x86.exe` | **推荐**。安装版（Inno），32 位，32/64 位 Windows 通用 |
| `BiliStreamRecorder-Setup-2.3.0-x64.exe` | 安装版（Inno），64 位 Windows |
| `BiliStreamRecorder-Setup-2.3.0-x86.msi` | MSI，按用户安装、无需管理员 |
| `BiliStreamRecorder-Setup-2.3.0-x64.msi` | 同上，64 位 |
| `BiliStreamRecorder-x86.exe` | 免安装单文件，32/64 位通用 |
| `BiliStreamRecorder-x64.exe` | 免安装单文件，64 位 |
| `BiliStreamRecorder` | Linux x86_64 单文件（glibc ≥ 2.35） |

### 校验值（SHA256）

```
56262EAC130C6F3F4BF3A63BBF197F2B7BBC1717253BA6DA10AF06D7DD97D8B8  BiliStreamRecorder-x64.exe
533611110CDEFBD688BD56CB33124FF85AF6A401106230FC48001689674ECD23  BiliStreamRecorder-x86.exe
796C458E3760D8F85F7F1003DF84ADDCFF92D12FB9B6227DE3877798B8A726DA  BiliStreamRecorder-Setup-2.3.0-x64.exe
B0039485336FFF4D4FEB7EA1272BDCA9190416E6E0893EE1A3D73A6DCBB9DE25  BiliStreamRecorder-Setup-2.3.0-x86.exe
A52C6E3CC4FEA15793F17A6CA2C3EF73189BEB36083CDF869F8744CB8041F800  BiliStreamRecorder-Setup-2.3.0-x64.msi
A7DDD3C861464C968660E3B03DBC3CC2876984958F1F9F634A8C5C50F92AB4E2  BiliStreamRecorder-Setup-2.3.0-x86.msi
B25DA695F6C1C83A4C0C3322DB576651E9432FFC22B1F0515FD00AB6F69E0DF4  BiliStreamRecorder
```

## ⬆️ 升级说明

- 旧配置自动沿用；升级后默认开启「长时间录制自动分段」，每段 9 小时
- 注意单个分P 的体积：码率高的直播间 9 小时可能超过 10 GB，
  若 B 站提示文件过大，把「每段时长」调小（如 6 小时）即可
- 已经录好的超长文件不会自动切分，请用 `flvsplit.py` 手动切

---

完整更新日志见 [CHANGELOG.md](../CHANGELOG.md)。

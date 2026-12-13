# v2.4.0 —— 界面内切分已有录像 + 真实进度条

## ✨ 本次重点

之前「切分超长录像」只有源码仓库里的 `flvsplit.py` 命令行工具，装安装包的用户用不到。
这一版把它做进了软件里：

- **设置 → 自动化 → 「✂ 切分已有录像…」**：选一个 FLV，按设定时长（默认 9 小时）切成多段，
  输出到同目录，名字形如 `xxx_p1.flv`、`xxx_p2.flv`…
- 主窗口底部新增**进度条**：按「已处理字节 / 文件大小」显示**真实百分比**，不掺水
- 切完在「上传本地文件」里多选这些分段，即可作为同一稿件的分P 提交

## 🔧 技术说明

- 切分按关键帧进行，每段开头有 IDR 可独立解码
- 自动给每段补回 AVC / AAC 序列头（SPS/PPS、AudioSpecificConfig），否则第 2 段起会报 `No start code`
- 每段时间戳从 0 重计，onMetaData 的 duration 按段改写
- 纯 Python 实现，**不需要安装 ffmpeg**

## ⬇️ 下载

| 文件 | 适用场景 |
| --- | --- |
| `BiliStreamRecorder-Setup-2.4.0-x86.exe` | **推荐**。安装版（Inno），32 位，32/64 位 Windows 通用 |
| `BiliStreamRecorder-Setup-2.4.0-x64.exe` | 安装版（Inno），64 位 Windows |
| `BiliStreamRecorder-Setup-2.4.0-x86.msi` | MSI，按用户安装、无需管理员 |
| `BiliStreamRecorder-Setup-2.4.0-x64.msi` | 同上，64 位 |
| `BiliStreamRecorder-x86.exe` | 免安装单文件，32/64 位通用 |
| `BiliStreamRecorder-x64.exe` | 免安装单文件，64 位 |
| `BiliStreamRecorder` | Linux x86_64 单文件（glibc ≥ 2.35） |

### 校验值（SHA256）

```
6D0B9F57DA2F278EE9C21FF40B9C9CE474524EB0CCE75BE8F7A3011252D7DDD8  BiliStreamRecorder-x64.exe
CD205DB1B6D2A9405A15A2E5AC567763280ABC17CAA46AD67FCE0EDF339E59D3  BiliStreamRecorder-x86.exe
ADDFBE17A393F0A962EB3148AF46AAB70B95262CF7411CBA764B2B2FFFCA2AE9  BiliStreamRecorder-Setup-2.4.0-x64.exe
FD7C9CEF35D33E1C49B47C2BAAF7DAE1C5AA9C13639668B68CA96731AC41C9E1  BiliStreamRecorder-Setup-2.4.0-x86.exe
DE69A7B353E67BC38777A33EC669F8A72FB187772514B1871B9FDDC330EB3400  BiliStreamRecorder-Setup-2.4.0-x64.msi
E9CBE5AEA81AFA80CF45AE1EE741712A315AC07D7167094FAE0BC8D8F162EB88  BiliStreamRecorder-Setup-2.4.0-x86.msi
EC9FA207273FAC5D19205FD512261B28368A74EC504F6D1796867D5BC155021D  BiliStreamRecorder
```

## ⬆️ 升级说明

- 从 v2.3.x 升级：覆盖安装即可，配置沿用
- 9 小时自动分段、分P 投稿、扫码登录、Cookie 自动续期等 v2.3.x 的全部能力都包含在本版本中

---

完整更新日志见 [CHANGELOG.md](../CHANGELOG.md)。

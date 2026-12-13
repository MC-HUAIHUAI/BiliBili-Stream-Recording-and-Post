# v2.5.0 —— 安装包热更新 + 检查更新

## 🔧 修复：安装包无法自动关闭旧程序

以前覆盖安装时，如果旧版程序还开着（缩在托盘也算），安装会失败，必须先手动退出。
这一版彻底解决：

- 程序启动时创建互斥锁 `BiliStreamRecorderAppMutex`
- **Inno 安装包**：安装前自动结束旧版进程（点关闭会缩托盘，普通关闭信号杀不掉，所以直接强杀），
  装完不留旧进程；文件加 `restartreplace` 兜底
- **MSI**：`util:CloseApplication` + 自定义动作 `taskkill`，安装 / 卸载时都会结束运行中的程序；
  卸载时还会清掉程序运行时写的 `log\` 目录，做到干净卸载

实测：运行中的程序被安装器自动结束后，覆盖安装 / 卸载均成功，无残留。

## ✨ 新增：检查更新

- 启动时自动查询 GitHub Releases（走 releases.atom 订阅源，不受 API 速率限制）
- 发现新版本：日志提示 + 托盘气泡提醒
- 设置 → 关于 新增「检查更新」按钮与「打开下载页」
- 设置 → 自动化 → 其他 可关掉启动时检查

## ⬇️ 下载

| 文件 | 适用场景 |
| --- | --- |
| `BiliStreamRecorder-Setup-2.5.0-x86.exe` | **推荐**。安装版（Inno），32 位，32/64 位 Windows 通用 |
| `BiliStreamRecorder-Setup-2.5.0-x64.exe` | 安装版（Inno），64 位 Windows |
| `BiliStreamRecorder-Setup-2.5.0-x86.msi` | MSI，按用户安装、无需管理员 |
| `BiliStreamRecorder-Setup-2.5.0-x64.msi` | 同上，64 位 |
| `BiliStreamRecorder-x86.exe` | 免安装单文件，32/64 位通用 |
| `BiliStreamRecorder-x64.exe` | 免安装单文件，64 位 |
| `BiliStreamRecorder` | Linux x86_64 单文件（glibc ≥ 2.35） |

### 校验值（SHA256）

```
933BA204F2F01342471079C883D1F6A76D249A8491CD52966FEC2B1816083CF8  BiliStreamRecorder-x64.exe
B877E6789BE00BF9CAD3A114DC1EBC53F45DB6F80FAE4C7AA1D36508AA8942C4  BiliStreamRecorder-x86.exe
68006B6F6E5AD7E04C48D17C692E8DCBBA87553B2BAF3F8EDBC2940B5B293B49  BiliStreamRecorder-Setup-2.5.0-x64.exe
5FDB1EC92B07CE6C07700DE04A4989DA89135765987B011BE47E5EB457C8C7F0  BiliStreamRecorder-Setup-2.5.0-x86.exe
FCC15AEA9A8200362D8EEB627B0527299D7E296190B45DB1FDFBA495AF2C2811  BiliStreamRecorder-Setup-2.5.0-x64.msi
797F794941BD013A54AC1956FDD56B1A3148C317F059A05C2CF8449FCEFB0AFD  BiliStreamRecorder-Setup-2.5.0-x86.msi
34E900C239438D3572D2FEB4ABDA6F1BED0F3FC74B71DD5A144FB3DA4A8315D9  BiliStreamRecorder
```

## ⬆️ 升级说明

- 从 v2.4.x 覆盖安装即可：**这次不用先关程序**，安装器会自动结束旧进程（正在录制时请先停录，强杀会丢录制缓冲）
- v2.3.x / v2.4.x 的全部能力（自动分段、分P、扫码登录、自动续期、切分工具）都包含

---

完整更新日志见 [CHANGELOG.md](../CHANGELOG.md)。

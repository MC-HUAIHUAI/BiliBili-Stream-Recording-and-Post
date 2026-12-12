# v2.3.1 —— 扫码登录修复

## 🔧 修复

**扫码后报 `There are multiple cookies with name, 'SESSDATA'`**

B 站登录时同时在 `.bilibili.com` 和 `passport.bilibili.com` 两个域下发了同名 Cookie，
`requests` 的 cookie jar 取重名项会抛 `CookieConflictError`，导致扫码成功但保存失败。

现在改为按域挑选：优先取主域 `.bilibili.com` 的值，取不到再退回 URL 解析。

## ✨ v2.3.0 的内容（本版本一并包含）

- 超长直播**自动分段**（默认 9 小时），规避 B 站单稿件 10 小时限制
- **分P 投稿**：分段文件自动作为同一稿件的多个分P 上传；上传本地文件支持多选
- **Cookie 自动续期**：扫码一次后自动用 refresh_token 续期，无需重复扫码
- `flvsplit.py`：把已有超长 FLV 按关键帧切段（纯 Python）

## ⬇️ 下载

| 文件 | 适用场景 |
| --- | --- |
| `BiliStreamRecorder-Setup-2.3.1-x86.exe` | **推荐**。安装版（Inno），32 位，32/64 位 Windows 通用 |
| `BiliStreamRecorder-Setup-2.3.1-x64.exe` | 安装版（Inno），64 位 Windows |
| `BiliStreamRecorder-Setup-2.3.1-x86.msi` | MSI，按用户安装、无需管理员 |
| `BiliStreamRecorder-Setup-2.3.1-x64.msi` | 同上，64 位 |
| `BiliStreamRecorder-x86.exe` | 免安装单文件，32/64 位通用 |
| `BiliStreamRecorder-x64.exe` | 免安装单文件，64 位 |
| `BiliStreamRecorder` | Linux x86_64 单文件（glibc ≥ 2.35） |

### 校验值（SHA256）

```
D14F7B9A013A8E9EE8C225BBDDFBDF094567CDE9559029100353637CDA02D761  BiliStreamRecorder-x64.exe
8B97BEEE07CFBA3FCFFD65E18BBD6443B1869D1EA607DA4A82721BF2918AF9A8  BiliStreamRecorder-x86.exe
EC216E506AF601858288736E822399F741568D9D1E2A152C0D2B681D364CA99C  BiliStreamRecorder-Setup-2.3.1-x64.exe
8376E1F30E11DFD3EA64192C16655127A823B35B4B0DCFA642FFB41DB4AA8859  BiliStreamRecorder-Setup-2.3.1-x86.exe
6C132732AD0AEBCC2B352E84813B2EEE4F90A287CA8A70CEFC601FB841E47FE3  BiliStreamRecorder-Setup-2.3.1-x64.msi
57FD0D32B6578352B47E694883640205B13146E4F55BE27B477459C762F702A8  BiliStreamRecorder-Setup-2.3.1-x86.msi
9ADF1D3B9005B9E74C3B705B5B6B23C99B109B5A31648553312686073C34C680  BiliStreamRecorder
```

## ⬆️ 升级说明

- 从 v2.3.0 升级：直接覆盖安装即可，配置沿用
- 升级后**重新扫码一次**（之前那次因为已知 bug 没保存成功），之后会自动续期
- 已经录好的超长文件不会自动切分，请用 `flvsplit.py` 手动切

---

完整更新日志见 [CHANGELOG.md](../CHANGELOG.md)。

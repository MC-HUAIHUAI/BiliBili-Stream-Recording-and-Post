# BiliStreamRecorder

B 站直播**录播 + 自动投稿**一体化工具（深色现代风格 GUI，基于 customtkinter）。

- 指定任意 B 站直播间，以 **原画 1080p** 录制直播
- 录制完成后**自动投稿**到 B 站（指定账号），无需手动干预
- 投稿参数已按需求固定：**分区 = 生活-日常**、**标题 = 【xxxx年x月x日录播】xx的直播回放**、**创作声明内容无需标注**
- 支持**手动 / 定时 / 开播自动检测**三种录制触发方式
- 支持 **Windows 与 Linux**
- 纯本地运行，Cookie 仅保存在本机，不经过任何第三方服务器

> 📖 [使用教程](USAGE.md) ｜ 🪟 [Windows 安装](INSTALL-Windows.md) ｜ 🐧 [Linux 安装](INSTALL-Linux.md)

---

## 界面预览

**主界面**：左边「录制状态 / 操作 / 投稿账号」，右边实时日志；点右上角 × 默认缩到系统托盘，录制不中断。

![主界面](docs/images/main.png)

**扫码登录**：点「扫码登录」，用 B站 手机客户端扫一下，Cookie 自动写入，不用再抓包。

<p align="center"><img src="docs/images/login.png" width="320" alt="扫码登录"></p>

**设置**：左侧分类导航 + 右侧分页，所有开关即时生效。

| 直播与标题 | 存储与空间 | 封面 |
| --- | --- | --- |
| ![直播与标题](docs/images/settings-live.png) | ![存储与空间](docs/images/settings-storage.png) | ![封面](docs/images/settings-cover.png) |

| 投稿账号 | 自动化 |
| --- | --- |
| ![投稿账号](docs/images/settings-account.png) | ![自动化](docs/images/settings-auto.png) |

---

## 功能特性

| 功能 | 说明 |
| --- | --- |
| 深色界面 | 深色现代风格（customtkinter），卡片式主界面 + 左侧分类导航的设置窗口，可选项用**开关**呈现 |
| 扫码登录 | 点「扫码登录」用 B站 手机客户端扫码，自动写入 Cookie，无需手动抓包 |
| 录播 | 基于 [streamlink](https://github.com/streamlink/streamlink)，输出原画 1080p |
| 断线重连 | 直播流断开后每 5 秒重连一次、最多 3 次；断线前已录内容继续保留并追加，下播自动停止 |
| 自动投稿 | 基于 [bilibili-api-python](https://github.com/Nemo2011/bilibili-api)，录制完成自动上传 |
| 手动投稿 | 可随时上传「上次录播」或任意本地视频文件 |
| 定时录制 | 设定开始/结束时间，自动启停（支持跨天） |
| 自动分段 | 超过设定时长（默认 9 小时）自动切新文件，投稿时作为分P上传，规避 B 站 10 小时上限 |
| 开播检测 | 定时轮询直播间状态，检测到开播自动录制、下播自动停止 |
| 封面选择 | 封面可选「自动文字封面」或「自定义图片」（自动裁剪为 16:9） |
| 保存位置 | 录播缓存位置可自由选择（本地任意目录） |
| 保留天数 | 可设置录播保留天数，超期自动清理磁盘空间 |
| 空间保护 | 主位置剩余低于阈值（默认 20G）时自动切换备用目录；两者都不足时自动删除最早三天的录播 |
| 配置持久化 | 所有设置自动保存，下次启动无需重填 |
| 日志开关 | 可选是否写日志到磁盘；开启时在 `log\` 下按天保存并实时写 `latest.log` |
| 开机自启动 | 可选随系统启动（Windows 注册表 / Linux autostart） |
| 托盘运行 | 关闭窗口不退出，缩到系统托盘继续录制 / 蹲播；右键托盘可显示或退出 |
| 检查更新 | 启动时自动检查 GitHub Releases，有新版日志与托盘气泡提醒；「设置 → 关于」可手动检查 |
| 支持作者 | 界面内置「❤ 支持作者」按钮，指向作者 B 站主页 |
| 多平台 | Windows：x86（32 位，通用）/ x64；Linux：x86_64 单文件 |

---

## 环境要求

- **Windows** 10 / 11：已打包版本（exe/msi）**无需安装 Python**
- **Linux**：需要 Python 3 + tkinter（详见 [Linux 安装](INSTALL-Linux.md)）
- x86 版可在 32 位 / 64 位 Windows 上运行；x64 版仅限 64 位系统

---

## 快速开始

**Windows**：下载 `BiliStreamRecorder-x86.exe`（通用）双击运行 → [详细安装](INSTALL-Windows.md)

**Linux**：下载 `BiliStreamRecorder`（x86_64 单文件）→ `chmod +x BiliStreamRecorder && ./BiliStreamRecorder`
（需 glibc ≥ 2.35，详见 [Linux 安装](INSTALL-Linux.md)）

**从源码**：
```bash
git clone https://github.com/MC-HUAIHUAI/BiliBili-Stream-Recording-and-Post.git
cd BiliBili-Stream-Recording-and-Post
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
./venv/bin/python app.py
```

使用步骤见 **[使用教程](USAGE.md)**。

---

## 从源码运行

```powershell
git clone <repo-url>
cd <repo>
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
.\venv\Scripts\python app.py
```

> 国内网络建议为 pip 配置镜像：
> `.\venv\Scripts\pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

---

## 登录投稿账号（扫码）

录制不需要登录；**投稿需要**登录投稿账号。推荐直接扫码，不用再手动抓 Cookie：

1. 打开程序，在「投稿账号」卡片点 **[扫码登录]**（设置窗口的「投稿账号」页也有同一个按钮）
2. 用 **B站 手机客户端** → 我的 → 扫一扫，扫描窗口中的二维码
3. 手机上点「确认登录」，程序自动保存 Cookie 并显示当前账号昵称

登录成功后 `SESSDATA` / `bili_jct` / `buvid3` / `DedeUserID` 会自动写入本机配置，可直接投稿。

> 二维码 3 分钟内有效，过期点「刷新二维码」重新获取即可。

<details>
<summary>手动填写 Cookie（高级，一般不需要）</summary>

1. 用浏览器登录 bilibili.com（使用你的投稿账号）
2. 按 `F12` 打开开发者工具 → 「应用/Application」→「Cookie」→ `https://www.bilibili.com`
3. 复制 `SESSDATA`（必填）、`bili_jct`（必填）、`buvid3`（推荐）、`DedeUserID`（推荐），
   填入「设置 → 投稿账号 → 手动 Cookie」
4. 点「测试登录」校验是否有效

</details>

> **安全提醒**：Cookie 相当于账号登录凭证，请勿泄露。本工具仅将 Cookie 保存在本机
> `%APPDATA%\BiliStreamRecorder\config.json`，绝不外传。

---

## 投稿参数说明

| 参数 | 值 |
| --- | --- |
| 分区 | 生活 - 日常（tid = 21） |
| 标题 | `【xxxx年x月x日录播】{主播名}的直播回放`（可自定义模板，见下） |
| 标签 | 默认 `录播,直播`（可自定义） |
| 创作声明 | 不标注（`neutral_mark` 未设置） |
| 原创声明 | 原创（`copyright = 1`） |

### 标题模板

默认模板：`【{date}录播】{name}的直播回放`

- `{date}` 会被替换为**直播日期**（即开始录制那天的日期，跨午夜直播按开播日期计算），如 `2026年9月24日`
- `{name}` 会被替换为主播名
- **其余文字（如「煮啵的直播回放」中的「的直播回放」部分）均可自由修改**

例如想改成 `【{date}录播】蕾蕾的直播回放`（后缀写死），或 `{date} 蕾蕾 直播录像` 都可以，
直接在 GUI 的「标题模板」输入框里编辑即可。

---

## 打包（生成 exe / msi 安装包）

> 支持双架构：`-Arch x86` 生成 32 位（x86/x64 通用），`-Arch x64` 生成 64 位。
> 需要两套虚拟环境：`venv`（64 位 Python）与 `venv32`（32 位 Python），依赖见 `requirements.txt`。

### 1. 单文件 exe

```powershell
.\packaging\build.ps1 -Arch x64    # 产物: dist\BiliStreamRecorder-x64.exe
.\packaging\build.ps1 -Arch x86    # 产物: dist\BiliStreamRecorder-x86.exe（通用）
```

### 2. exe 安装包（Inno Setup）

1. 安装 [Inno Setup 6](https://jrsoftware.org/isdl.php)
2. 先运行 `.\packaging\build.ps1 -Arch <x86|x64>` 生成对应 exe
3. 命令行编译：
   ```powershell
   & "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /Qp /DArch=x64 packaging\bili_recorder.iss
   & "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /Qp /DArch=x86 packaging\bili_recorder.iss
   ```
4. 产物: `dist\BiliStreamRecorder-Setup-2.1.0-x64.exe` / `-x86.exe`

### 3. MSI 安装包（WiX Toolset v3）

1. 下载 [WiX Toolset v3](https://wixtoolset.org/releases/)（解压出 `candle.exe` / `light.exe`）
2. 先运行 `.\packaging\build.ps1 -Arch <x86|x64>` 生成对应 exe
3. 执行（以 x64 为例，x86 同理把 `-dArch` 和输出名改为 x86）：
   ```powershell
   candle.exe -dArch=x64 packaging\bili_recorder.wxs -o dist\obj\
   light.exe dist\obj\bili_recorder.wixobj -o dist\BiliStreamRecorder-Setup-2.1.0-x64.msi
   ```
4. 产物: `dist\BiliStreamRecorder-Setup-2.1.0-x64.msi` / `-x86.msi`

> 一键构建全部（两个 exe + 4 个安装包）：`.\packaging\build-all.ps1`
>
> 版本号只在一处维护：`version.py` 里的 `VERSION`。`build-all.ps1` 会读它并传给
> Inno Setup（`/DMyAppVersion`）与 WiX（`-dMyVersion`），界面标题栏也从这里取版本号。

---

## 项目结构

```
├── app.py              # 程序入口（只负责启动主窗口）
├── version.py          # 版本号（唯一来源）
├── controller.py       # 录制 / 上传 / 调度的控制中心（与界面解耦）
├── logger.py           # 线程安全日志（GUI 队列 + 磁盘落盘）
├── login.py            # B 站扫码登录（bilibili_api login_v2 封装）
├── ui/
│   ├── theme.py            # 配色 / 字体 / 外观
│   ├── widgets.py          # 卡片、按钮、表单行等复用组件
│   ├── main_window.py      # 主窗口（状态 / 操作 / 账号 / 日志）
│   ├── settings_window.py  # 设置窗口（左侧分类导航）
│   ├── login_dialog.py     # 扫码登录对话框
│   └── tray.py             # 系统托盘图标
├── recorder.py         # 直播录制（streamlink，1080p，断线重连）
├── uploader.py         # B 站投稿上传（bilibili-api-python）
├── scheduler.py        # 定时 / 开播自动检测调度
├── live.py             # 直播间信息查询
├── config.py           # 配置读写（跨平台路径）
├── autostart.py        # 开机自启动（Windows 注册表 / Linux .desktop）
├── flvfix.py           # FLV 时间戳归一化 / 已录文件修复
├── flvsplit.py         # 超长 FLV 按关键帧切段（纯 Python；设置里有「切分已有录像」入口）
├── utils.py            # 标题 / 文件名 / 磁盘空间等工具
├── requirements.txt
├── USAGE.md            # 使用教程
├── INSTALL-Windows.md  # Windows 安装指南
├── INSTALL-Linux.md    # Linux 安装指南
├── packaging/
│   ├── build.ps1              # Windows PyInstaller 打包（-Arch x86|x64）
│   ├── build-all.ps1          # Windows 一键构建全部产物
│   ├── build-linux.sh         # Linux PyInstaller 打包
│   ├── run-linux.sh           # Linux 源码运行
│   ├── BiliStreamRecorder.desktop
│   ├── bili_recorder.iss      # Inno Setup 脚本（exe 安装包）
│   └── bili_recorder.wxs      # WiX 脚本（msi 安装包）
└── assets/icon.ico
```

---

## 常见问题

**Q：录制出来的不是 1080p？**
原画 1080p 部分直播间需要登录才能拉流，请在 GUI 中填写投稿账号的 `SESSDATA`（录制时会携带该 Cookie）。

**Q：录制的文件是什么格式？**
FLV（直播原画流），B 站投稿支持该格式。

**Q：Cookie 会不会失效？**
会，Cookie 有有效期，失效后「测试登录」会失败。在主界面点一次「扫码登录」重新扫码即可。

**Q：为什么提示「缺少 Cookie」？**
投稿至少需要 `SESSDATA` 与 `bili_jct` 两个字段。

---

## 免责声明

本项目仅供学习与技术交流，请遵守 B 站用户协议及相关法律法规，录制与上传前请确认已获得主播/版权方授权，禁止用于任何侵权用途。使用本工具产生的一切后果由使用者自行承担。

## License

[MIT](LICENSE)

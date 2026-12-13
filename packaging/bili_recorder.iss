; ============================================================
; Inno Setup 脚本 —— 生成 exe 安装包 (setup.exe)
; 依赖: 先运行 packaging\build.ps1 生成 dist\BiliStreamRecorder-<Arch>.exe
; 用法:
;   ISCC.exe /Qp /DArch=x64 packaging\bili_recorder.iss   (64 位安装包)
;   ISCC.exe /Qp /DArch=x86 packaging\bili_recorder.iss   (32 位安装包，x86/x64 通用)
; 注意: 本文件需以 UTF-8 (带 BOM) 保存，否则中文会乱码。
; ============================================================

#define MyAppName "B站直播录播+自动投稿"
#define MyAppNameEn "BiliStreamRecorder"
#ifndef MyAppVersion
  #define MyAppVersion "2.1.0"
#endif
#define MyAppPublisher "BiliStreamRecorder"

#ifndef Arch
  #define Arch "x64"
#endif

#if Arch == "x86"
  #define MyAppExeSrc "BiliStreamRecorder-x86.exe"
  #define ArchSuffix "-x86"
#else
  #define MyAppExeSrc "BiliStreamRecorder-x64.exe"
  #define ArchSuffix "-x64"
#endif

#define MyAppInstalledExe "BiliStreamRecorder.exe"

[Setup]
AppId={{7E4B3A2D-1F5C-4E8A-9B2D-6C1A4E5B7D90}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\{#MyAppNameEn}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=BiliStreamRecorder-Setup-{#MyAppVersion}{#ArchSuffix}
SetupIconFile=..\assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
; 热更新：靠互斥锁检测旧程序在不在运行（app.py 启动时创建同名互斥锁）
AppMutex=BiliStreamRecorderAppMutex
CloseApplications=no
#if Arch == "x64"
ArchitecturesAllowed=x64
#endif

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeSrc}"; DestDir: "{app}"; DestName: "{#MyAppInstalledExe}"; Flags: ignoreversion restartreplace

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppInstalledExe}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppInstalledExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppInstalledExe}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[Code]
// 热更新：安装前结束可能残留的旧版进程（覆盖 2.5.0 之前没有互斥锁的旧版本）。
// 注意：本程序点关闭默认缩到托盘，普通关闭信号杀不掉，必须 taskkill /f。
function InitializeSetup(): Boolean;
var
  Attempt: Integer;
  ResultCode: Integer;
begin
  Result := True;
  for Attempt := 1 to 5 do
  begin
    // 没有匹配进程时 taskkill 直接返回 128，无害
    Exec(ExpandConstant('{cmd}'),
         '/c taskkill /f /im BiliStreamRecorder.exe /im BiliStreamRecorder-x64.exe /im BiliStreamRecorder-x86.exe',
         '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
    Sleep(400);
    if not CheckForMutexes('BiliStreamRecorderAppMutex') then
      Exit;
  end;

  MsgBox('旧版程序仍在运行且无法自动结束，请手动退出后重试。', mbError, MB_OK);
  Result := False;
end;

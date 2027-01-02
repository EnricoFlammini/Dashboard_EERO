; Inno Setup script of the Windows installer (Issue #126). Installs for the current user, no administrator needed.
; iscc /DAppVersion=1.8.4 desktop\windows\installer.iss   (after PyInstaller has filled dist\eeroDashboard)
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{6E0B4F3B-6B0C-4C5C-9C1E-2F5D1A7C8E41}
AppName=eero Dashboard
AppVersion={#AppVersion}
AppPublisher=EnricoFlammini
AppPublisherURL=https://github.com/EnricoFlammini/Dashboard_EERO
AppMutex=eeroDashboardDesktop
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\eeroDashboard
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\..\dist
OutputBaseFilename=eeroDashboard-Setup-{#AppVersion}
SetupIconFile=..\assets\icons\app-icon.ico
UninstallDisplayIcon={app}\eeroDashboard.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "it"; MessagesFile: "compiler:Languages\Italian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked

[InstallDelete]
; Files of the previous version that the new one no longer has
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\..\dist\eeroDashboard\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{autoprograms}\eero Dashboard"; Filename: "{app}\eeroDashboard.exe"
Name: "{autodesktop}\eero Dashboard"; Filename: "{app}\eeroDashboard.exe"; Tasks: desktopicon

[Registry]
; Written by "Launch at Login" in the tray menu; removed with the app
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueName: "eeroDashboardDesktop"; Flags: dontcreatekey uninsdeletevalue

[Run]
Filename: "{app}\eeroDashboard.exe"; Description: "{cm:LaunchProgram,eero Dashboard}"; Flags: nowait postinstall skipifsilent

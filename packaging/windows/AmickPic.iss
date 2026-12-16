; SPDX-License-Identifier: GPL-3.0-only
; Amick Pic — per-user Windows installer (unsigned; optional).
; Build with: iscc /DAppVersion=0.1.0 /DSourceDir=<portable-dir> AmickPic.iss

#ifndef AppVersion
#define AppVersion "0.1.0"
#endif
#ifndef SourceDir
#define SourceDir "..\..\dist\AmickPic-0.1.0-win64"
#endif
#ifdef FullEdition
#define AppDisplayName "Amick Pic Full Developer Build"
#define AppIdValue "{{7E6F2F7D-5D4D-4C0A-9B4A-2A8E7D8C3A12}"
#define AppDirName "AmickPicFullDev"
#define AppEditionSuffix "-full-dev"
#else
#define AppDisplayName "Amick Pic"
#define AppIdValue "{{7E6F2F7D-5D4D-4C0A-9B4A-2A8E7D8C3A11}"
#define AppDirName "AmickPic"
#define AppEditionSuffix ""
#endif

[Setup]
AppId={#AppIdValue}
AppName={#AppDisplayName}
AppVersion={#AppVersion}
AppVerName={#AppDisplayName} {#AppVersion}
AppPublisher=Amick Pic contributors
DefaultDirName={localappdata}\Programs\{#AppDirName}
DefaultGroupName={#AppDisplayName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\..\dist
OutputBaseFilename=AmickPic-{#AppVersion}-win64{#AppEditionSuffix}-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\amickpic.exe
LicenseFile=..\..\LICENSE
SetupLogging=yes
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppDisplayName}"; Filename: "{app}\amickpic.exe"
Name: "{autodesktop}\{#AppDisplayName}"; Filename: "{app}\amickpic.exe"; Tasks: desktopicon
Name: "{group}\{#AppDisplayName} CLI"; Filename: "{app}\amickpic-cli.exe"

[Registry]
; ProgID and open command (per-user; no forced default; uninstall cleans up)
Root: HKCU; Subkey: "Software\Classes\AmickPic.Image"; ValueType: string; ValueData: "Amick Pic Image"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\AmickPic.Image\DefaultIcon"; ValueType: string; ValueData: "{app}\amickpic.exe,0"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\AmickPic.Image\shell\open\command"; ValueType: string; ValueData: """{app}\amickpic.exe"" ""%1"""; Flags: uninsdeletekey

; OpenWith entries for common formats. Default handlers are not changed.
Root: HKCU; Subkey: "Software\Classes\.jpg\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.jpeg\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.png\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.bmp\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.gif\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.webp\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.tif\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.tiff\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.ico\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.tga\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.svg\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.svgz\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.avif\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.icns\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.wbmp\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.pbm\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.pgm\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.ppm\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.xbm\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.xpm\OpenWithProgids"; ValueType: string; ValueName: "AmickPic.Image"; ValueData: ""; Flags: uninsdeletevalue

[Run]
Filename: "{app}\amickpic.exe"; Description: "Launch Amick Pic"; Flags: nowait postinstall skipifsilent

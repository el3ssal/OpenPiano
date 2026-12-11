; Inno Setup script for Ahmed Elassal's fork of OpenPiano.
; Built by .github/workflows/build-windows.yml after the PyInstaller step.
; AppId must match INNO_SETUP_APP_ID in OpenPiano/openpiano/core/config.py
; and intentionally differs from upstream so installs never clash.

#ifndef MyAppVersion
  #define MyAppVersion "2.1.1"
#endif

#define MyAppName "OpenPiano"
#define MyAppPublisher "Ahmed Elassal"
#define MyAppURL "https://github.com/el3ssal/OpenPiano"
#define MyAppExeName "OpenPiano.exe"

[Setup]
AppId=OpenPianoEl3ssalFork
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=..\LICENSE
OutputDir=..\dist-installer
OutputBaseFilename=OpenPianoSetup
SetupIconFile=..\OpenPiano\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
VersionInfoVersion={#MyAppVersion}.0
VersionInfoCompany=Ahmed Elassal
VersionInfoDescription=OpenPiano
VersionInfoProductName=OpenPiano
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\OpenPiano\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

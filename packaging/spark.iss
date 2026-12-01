#define MyAppName "SPARK"
#define MyAppVersion "0.1.0"
#define MyAppPublisher "SPARK"

[Setup]
AppId={{6B142CA6-99E4-4BA3-AC2C-23BC5CECC68A}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\SPARK
DefaultGroupName=SPARK
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
OutputDir=..\dist\installer
OutputBaseFilename=SPARK-Setup-{#MyAppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\SPARK.exe

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\dist\SPARK\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\README.md"; DestDir: "{app}\docs"; Flags: ignoreversion
Source: "..\THIRD_PARTY_NOTICES.md"; DestDir: "{app}\docs"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\SPARK"; Filename: "{app}\SPARK.exe"
Name: "{autodesktop}\SPARK"; Filename: "{app}\SPARK.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\SPARK.exe"; Description: "Launch SPARK"; Flags: postinstall nowait skipifsilent

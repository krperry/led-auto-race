; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.1.0"
#endif

[Setup]
AppId={{A3C1E9F8-F2D0-5F28-81CA-43CED043C338}
AppName=LED Auto Race
AppVersion={#AppVersion}
AppVerName=LED Auto Race {#AppVersion}
DefaultDirName={autopf}\LED Auto Race
DefaultGroupName=LED Auto Race
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDAutoRaceSetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDAutoRace.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDAutoRace\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Auto Race"; Filename: "{app}\LEDAutoRace.exe"
Name: "{autodesktop}\LED Auto Race"; Filename: "{app}\LEDAutoRace.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDAutoRace.exe"; Description: "&Play LED Auto Race now"; Flags: nowait postinstall skipifsilent

[Setup]
AppName=MIT807 Search Visualizer
AppVersion=1.0.0
AppPublisher=Group 10 MIT 807
AppPublisherURL=https://github.com/olaoluwaidowu/algo.git
AppSupportURL=https://github.com/olaoluwaidowu/algo.git
AppUpdatesURL=https://github.com/olaoluwaidowu/algo.git
DefaultDirName={autopf}\MIT807 Search Visualizer
DefaultGroupName=MIT807 Group10 Search Visualizer
AllowNoIcons=yes
OutputDir=installer_output
OutputBaseFilename=MIT807_Group10_SearchVisualizer_Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
SetupIconFile=
UninstallDisplayName=MIT807 Search Visualizer (Group 10)
PrivilegesRequired=lowest

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
Source: "dist\MIT807_SearchVisualizer.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\MIT807 Search Visualizer"; Filename: "{app}\MIT807_SearchVisualizer.exe"
Name: "{group}\{cm:UninstallProgram,MIT807 Search Visualizer}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\MIT807 Search Visualizer"; Filename: "{app}\MIT807_SearchVisualizer.exe"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\MIT807 Search Visualizer"; Filename: "{app}\MIT807_SearchVisualizer.exe"; Tasks: quicklaunchicon

[Run]
Filename: "{app}\MIT807_SearchVisualizer.exe"; Description: "{cm:LaunchProgram,MIT807 Search Visualizer}"; Flags: nowait postinstall skipifsilent

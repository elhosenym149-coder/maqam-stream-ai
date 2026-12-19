#define MyAppName "MAQAM Stream Sound Lab"
#ifndef AppVersion
  #define AppVersion "0.2.2"
#endif
#define MyPublisher "MAQAM Stream"
#define MyURL "https://github.com/elhosenym149-coder/maqam-stream-ai"

[Setup]
AppId={{DAB7B1B4-2C8A-4B7C-A3C4-6C4E7D4C0A21}
AppName={#MyAppName}
AppVersion={#AppVersion}
AppPublisher={#MyPublisher}
AppPublisherURL={#MyURL}
AppSupportURL={#MyURL}/issues
AppUpdatesURL={#MyURL}/releases
DefaultDirName={localappdata}\Programs\MAQAM Stream\Sound Lab
DefaultGroupName=MAQAM Stream
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
WizardStyle=modern
WizardResizable=no
WizardSizePercent=100
WizardImageFile=assets\wizard.bmp
WizardSmallImageFile=assets\wizard-small.bmp
SetupIconFile=assets\maqam.ico
LicenseFile=LICENSES.txt
OutputDir=Output
OutputBaseFilename=MAQAM-Stream-Sound-Lab-Setup
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
UninstallDisplayName={#MyAppName}
Uninstallable=yes
SetupLogging=yes
VersionInfoVersion={#AppVersion}.0
VersionInfoCompany={#MyPublisher}
VersionInfoDescription=MAQAM Stream Sound Lab and local AI bridge installer
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#AppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"

[Messages]
english.WelcomeLabel1={cm:WelcomeTitle}
english.WelcomeLabel2={cm:WelcomeText}
arabic.WelcomeLabel1={cm:WelcomeTitle}
arabic.WelcomeLabel2={cm:WelcomeText}

[CustomMessages]
english.WelcomeTitle=Welcome to MAQAM Stream Sound Lab
english.WelcomeText=Install the Sound Lab companion and its optional local neural instrument engine. Your MIDI and reference recordings stay on your computer when using the local AI bridge.
english.InstallAI=Set up the local AI engine now (internet required; model weights download on first use)
english.DesktopIcon=Create a desktop shortcut
english.StartLab=Open Sound Lab after setup
english.AISetupTitle=Local AI engine setup
english.ShortcutName=Start MAQAM Stream Sound Lab
english.LaunchName=Open Sound Lab
arabic.WelcomeTitle=مرحبًا بك في MAQAM Stream Sound Lab
arabic.WelcomeText=ثبّت مختبر الأصوات ومحرك الآلات العصبي المحلي الاختياري. عند استخدام محرك الذكاء الاصطناعي المحلي تظل ملفات MIDI والتسجيلات المرجعية على جهازك.
arabic.InstallAI=إعداد محرك الذكاء الاصطناعي المحلي الآن (يتطلب الإنترنت؛ تُحمّل أوزان النموذج عند أول تشغيل)
arabic.DesktopIcon=إنشاء اختصار على سطح المكتب
arabic.StartLab=فتح مختبر الأصوات بعد التثبيت
arabic.AISetupTitle=إعداد محرك الذكاء الاصطناعي المحلي
arabic.ShortcutName=تشغيل MAQAM Stream Sound Lab
arabic.LaunchName=فتح مختبر الأصوات

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopIcon}"; GroupDescription: "Additional shortcuts:"; Flags: unchecked
Name: "installai"; Description: "{cm:InstallAI}"; GroupDescription: "{cm:AISetupTitle}:"; Flags: checkedonce
Name: "launchlab"; Description: "{cm:StartLab}"; GroupDescription: "After installation:"; Flags: unchecked

[Files]
Source: "..\sound-lab\ai-bridge\server.py"; DestDir: "{app}\ai-bridge"; Flags: ignoreversion
Source: "..\sound-lab\ai-bridge\requirements.txt"; DestDir: "{app}\ai-bridge"; Flags: ignoreversion
Source: "..\sound-lab\dist\*"; DestDir: "{app}\web"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "Install-Runtime.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "Serve-Web.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "Install-AI.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "Launch-MAQAM.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "Stop-MAQAM.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "Uninstall-MAQAM.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\maqam.ico"; DestDir: "{app}\assets"; Flags: ignoreversion
Source: "LICENSES.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{cm:ShortcutName}"; Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Launch-MAQAM.ps1"""; WorkingDir: "{app}"; IconFilename: "{app}\assets\maqam.ico"
Name: "{group}\{cm:LaunchName}"; Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Launch-MAQAM.ps1"""; WorkingDir: "{app}"; IconFilename: "{app}\assets\maqam.ico"
Name: "{group}\Install or Repair AI Engine"; Filename: "powershell.exe"; Parameters: "-NoLogo -NoProfile -ExecutionPolicy Bypass -File ""{app}\Install-AI.ps1"""; WorkingDir: "{app}"; IconFilename: "{app}\assets\maqam.ico"
Name: "{group}\Stop Local AI Engine"; Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Stop-MAQAM.ps1"""; WorkingDir: "{app}"
Name: "{autodesktop}\MAQAM Stream Sound Lab"; Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Launch-MAQAM.ps1"""; WorkingDir: "{app}"; IconFilename: "{app}\assets\maqam.ico"; Tasks: desktopicon

[Run]
Filename: "powershell.exe"; Parameters: "-NoLogo -NoProfile -ExecutionPolicy Bypass -File ""{app}\Install-Runtime.ps1"""; Description: "Prepare local Sound Lab runtime"; Flags: waituntilterminated skipifsilent
Filename: "powershell.exe"; Parameters: "-NoLogo -NoProfile -ExecutionPolicy Bypass -File ""{app}\Install-AI.ps1"""; Description: "{cm:InstallAI}"; Flags: postinstall waituntilterminated skipifsilent; Tasks: installai
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Launch-MAQAM.ps1"""; Description: "{cm:StartLab}"; Flags: postinstall nowait skipifsilent; Tasks: launchlab
[UninstallRun]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Uninstall-MAQAM.ps1"""; Flags: runhidden

[Code]
function InitializeSetup(): Boolean;
begin
  Result := IsWin64;
  if not Result then
    MsgBox('MAQAM Stream Sound Lab requires 64-bit Windows.', mbCriticalError, MB_OK);
end;

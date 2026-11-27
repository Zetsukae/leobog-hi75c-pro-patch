; Hi75C Pro patch for LEOBOG ONE, made by Zetsukae.
;
; This setup ships NO Leobog files. At install time it:
;   1. downloads the official LEOBOG ONE installer from Leobog's own store CDN
;      (checked against a known SHA-256),
;   2. runs it silently,
;   3. adds a "Hi75C Pro" model profile by copying the official Hi75 RGB profile
;      and changing 3 lines (model code A3, names),
;   4. adds French / Portuguese / Spanish / German texts and lists them (and the
;      bundled Korean) in the language menu.
;
; Build: run build.ps1 at the repo root (compiles the launcher, then this script):
;   powershell -ExecutionPolicy Bypass -File build.ps1 -Version 1.0.0
; Output: installer\Output\LEOBOG-Hi75C-Pro-Patch-v<version>-setup.exe

#define PatchName    "LEOBOG ONE - Hi75C Pro patch"
#ifndef PatchVersion
  #define PatchVersion "0.0.0"
#endif
#ifndef LauncherExe
  #define LauncherExe "..\build\PatchLauncher.exe"
#endif
#ifndef ProductName
  #define ProductName "Leobog Hi75C Pro Patch"
#endif
#define PatchRepo    "Zetsukae/leobog-hi75c-pro-patch"
; Shown in Settings -> Device Info -> Device model. LEOBOG ONE cuts it after 28 characters,
; so fall back to a shorter form if a long version number would not fit.
#define DeviceName "Hi75C Pro (Zetsukae v" + PatchVersion + ")"
#if Len(DeviceName) > 28
  #undef DeviceName
  #define DeviceName "Hi75C Pro (v" + PatchVersion + ")"
#endif
#define PatchAuthor  "Zetsukae"
#define OfficialZipUrl  "https://cdn.shopify.com/s/files/1/0840/2295/2254/files/LEOBOG_ONE_Setup_v2.0.zip"
#define OfficialZipSha  "feff04f15b2a67419873072521cbac6f66e6f92c2b5c4bc46df974c183017c18"
#define OfficialExe     "LEOBOG ONE Setup v2.0 20241031(1).exe"
#define ProfileDir      "{app}\Dev\kb\Hi75C Pro"

[Setup]
AppId={{6E4C1B7A-2D7F-4C35-9B0E-5A1F3C8D2E47}
AppName={#PatchName}
AppVersion={#PatchVersion}
AppPublisher={#PatchAuthor}
AppCopyright=Copyright (c) 2026 {#PatchAuthor} - MIT License
AppComments=Unofficial patch. LEOBOG ONE itself is downloaded from Leobog's official site.
; Same folder the official installer uses, so there is only one copy of the app.
DefaultDirName={autopf32}\LEOBOG ONE
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=admin
OutputDir=Output
OutputBaseFilename=LEOBOG-Hi75C-Pro-Patch-v{#PatchVersion}-setup
; Same product name/version in every binary (required for SignPath signing).
VersionInfoVersion={#PatchVersion}
VersionInfoProductName={#ProductName}
VersionInfoProductVersion={#PatchVersion}
VersionInfoCompany={#PatchAuthor}
VersionInfoDescription={#ProductName} setup
#ifdef Sign
; Local signing only: build.ps1 defines "signtool" when SIGN_PFX_BASE64 is set.
; Releases on GitHub are signed afterwards by SignPath (see .github/workflows/release.yml).
SignTool=signtool
SignedUninstaller=yes
#endif
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName={#PatchName}
UninstallDisplayIcon={app}\appico.ico
SetupIconFile=branding\appico.ico

[Languages]
; InfoBeforeFile: tells the user up front everything this setup changes and downloads.
Name: "en"; MessagesFile: "compiler:Default.isl"; InfoBeforeFile: "info\before-en.txt"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"; InfoBeforeFile: "info\before-fr.txt"
Name: "pt"; MessagesFile: "compiler:Languages\Portuguese.isl"; InfoBeforeFile: "info\before-pt.txt"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"; InfoBeforeFile: "info\before-es.txt"
Name: "de"; MessagesFile: "compiler:Languages\German.isl"; InfoBeforeFile: "info\before-de.txt"

[Tasks]
; Off by default: the launcher only contacts GitHub if the user asks for it here.
Name: "updatecheck"; Description: "{cm:UpdateCheckTask}"; Flags: unchecked

[Files]
; Our translations (our own work).
Source: "Text\fr\text.xml"; DestDir: "{app}\Text\fr"; Flags: ignoreversion
Source: "Text\pt\text.xml"; DestDir: "{app}\Text\pt"; Flags: ignoreversion
Source: "Text\es\text.xml"; DestDir: "{app}\Text\es"; Flags: ignoreversion
Source: "Text\de\text.xml"; DestDir: "{app}\Text\de"; Flags: ignoreversion
; Purple branding (our own art): window/tray icon, and the logo painted into the user's skin.
Source: "branding\appico.ico"; DestDir: "{app}"; Flags: ignoreversion
; Launcher (our own code): starts LEOBOG ONE and checks GitHub for a newer patch.
Source: "{#LauncherExe}"; DestDir: "{app}"; DestName: "PatchLauncher.exe"; Flags: ignoreversion
; Ko-fi button the launcher pins to the bottom of the side panel.
Source: "branding\kofi.png"; DestDir: "{app}"; Flags: ignoreversion
Source: "branding\logo_purple.png"; DestDir: "{tmp}"; Flags: deleteafterinstall
Source: "branding\apply-logo.ps1"; DestDir: "{tmp}"; Flags: deleteafterinstall
; Hi75C Pro profile = copy of the official Hi75 RGB profile already on this PC.
Source: "{app}\Dev\kb\RGB\*"; DestDir: "{#ProfileDir}"; \
  Flags: external recursesubdirs createallsubdirs ignoreversion uninsneveruninstall

[INI]
; Read by PatchLauncher.exe. CheckUpdates follows the "updatecheck" task chosen in the wizard.
Filename: "{app}\patch.ini"; Section: "Patch"; Key: "Version"; String: "{#PatchVersion}"; Flags: uninsdeletesection
Filename: "{app}\patch.ini"; Section: "Patch"; Key: "Repo"; String: "{#PatchRepo}"
; Rounded window corners in pixels (0 = square). Kept if the user changed it.
Filename: "{app}\patch.ini"; Section: "Patch"; Key: "CornerRadius"; String: "24"; Flags: createkeyifdoesntexist
Filename: "{app}\patch.ini"; Section: "Patch"; Key: "CheckUpdates"; String: "1"; Tasks: updatecheck
Filename: "{app}\patch.ini"; Section: "Patch"; Key: "CheckUpdates"; String: "0"; Tasks: not updatecheck
; Windows INI functions handle Cfg.ini's UTF-16 encoding.
Filename: "{app}\Cfg.ini"; Section: "OPT"; Key: "Lang1"; String: "English,en"
Filename: "{app}\Cfg.ini"; Section: "OPT"; Key: "Lang2"; String: "简体中文,sc"
Filename: "{app}\Cfg.ini"; Section: "OPT"; Key: "Lang3"; String: "Français,fr"
Filename: "{app}\Cfg.ini"; Section: "OPT"; Key: "Lang4"; String: "Português,pt"
Filename: "{app}\Cfg.ini"; Section: "OPT"; Key: "Lang5"; String: "Español,es"
Filename: "{app}\Cfg.ini"; Section: "OPT"; Key: "Lang6"; String: "Deutsch,de"
Filename: "{app}\Cfg.ini"; Section: "OPT"; Key: "Lang7"; String: "한국어,Korean"
; LEOBOG ONE cuts device names after 28 characters, keep Name short.
; The 3 lines that turn the Hi75 RGB profile into the Hi75C Pro one.
Filename: "{#ProfileDir}\KB.ini"; Section: "OPT"; Key: "Psd"; String: "3,0,0,0,0,A3"
Filename: "{#ProfileDir}\KB.ini"; Section: "OPT"; Key: "Name"; String: "{#DeviceName}"
Filename: "{#ProfileDir}\KB.ini"; Section: "OPT"; Key: "ShortName"; String: "Hi75C Pro"

[Icons]
; Replace the official shortcuts: purple icon, and they go through the update-checking launcher.
Name: "{commonprograms}\LEOBOG ONE\LEOBOG ONE"; Filename: "{app}\PatchLauncher.exe"; WorkingDir: "{app}"; IconFilename: "{app}\appico.ico"
Name: "{userdesktop}\LEOBOG ONE"; Filename: "{app}\PatchLauncher.exe"; WorkingDir: "{app}"; IconFilename: "{app}\appico.ico"

[Run]
Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; \
  Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{tmp}\apply-logo.ps1"" -AppDir ""{app}"" -Logo ""{tmp}\logo_purple.png"""; \
  Flags: runhidden waituntilterminated; StatusMsg: "Applying the purple logo..."
Filename: "{app}\PatchLauncher.exe"; Description: "{cm:LaunchProgram,LEOBOG ONE}"; Flags: nowait postinstall skipifsilent runasoriginaluser

[UninstallDelete]
Type: filesandordirs; Name: "{#ProfileDir}"

[UninstallRun]
; Removing the patch removes LEOBOG ONE too (it was installed by this setup).
Filename: "{app}\unins000.exe"; Parameters: "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART"; \
  Flags: skipifdoesntexist waituntilterminated; RunOnceId: "OfficialUninstall"

[CustomMessages]
en.UpdateCheckTask=Check GitHub for new versions of this patch (once a day, when LEOBOG ONE starts)
fr.UpdateCheckTask=Vérifier sur GitHub les nouvelles versions de ce patch (une fois par jour, au lancement de LEOBOG ONE)
pt.UpdateCheckTask=Procurar novas versões deste patch no GitHub (uma vez por dia, ao abrir o LEOBOG ONE)
es.UpdateCheckTask=Buscar nuevas versiones de este parche en GitHub (una vez al día, al abrir LEOBOG ONE)
de.UpdateCheckTask=Auf GitHub nach neuen Versionen dieses Patches suchen (einmal täglich beim Start von LEOBOG ONE)
en.Downloading=Downloading the official LEOBOG ONE installer from Leobog...
fr.Downloading=Téléchargement de l'installateur officiel LEOBOG ONE depuis Leobog...
pt.Downloading=A transferir o instalador oficial do LEOBOG ONE da Leobog...
es.Downloading=Descargando el instalador oficial de LEOBOG ONE desde Leobog...
de.Downloading=Offizieller LEOBOG ONE-Installer wird von Leobog heruntergeladen...
en.InstallingOfficial=Installing the official LEOBOG ONE...
fr.InstallingOfficial=Installation de LEOBOG ONE officiel...
pt.InstallingOfficial=A instalar o LEOBOG ONE oficial...
es.InstallingOfficial=Instalando LEOBOG ONE oficial...
de.InstallingOfficial=Offizielles LEOBOG ONE wird installiert...
en.DownloadFailed=Could not download LEOBOG ONE from Leobog's site:%n%1%n%nCheck your internet connection. If Leobog changed the file, this patch needs an update.
fr.DownloadFailed=Impossible de télécharger LEOBOG ONE depuis le site de Leobog :%n%1%n%nVérifiez votre connexion. Si Leobog a changé le fichier, ce patch doit être mis à jour.
pt.DownloadFailed=Não foi possível transferir o LEOBOG ONE do site da Leobog:%n%1%n%nVerifique a ligação à internet. Se a Leobog alterou o ficheiro, este patch precisa de ser atualizado.
es.DownloadFailed=No se pudo descargar LEOBOG ONE del sitio de Leobog:%n%1%n%nComprueba tu conexión. Si Leobog cambió el archivo, este parche necesita una actualización.
de.DownloadFailed=LEOBOG ONE konnte nicht von Leobogs Website geladen werden:%n%1%n%nBitte Internetverbindung prüfen. Falls Leobog die Datei geändert hat, muss dieser Patch aktualisiert werden.
en.OfficialFailed=The official LEOBOG ONE installer failed (code %1).
fr.OfficialFailed=L'installateur officiel de LEOBOG ONE a échoué (code %1).
pt.OfficialFailed=O instalador oficial do LEOBOG ONE falhou (código %1).
es.OfficialFailed=El instalador oficial de LEOBOG ONE falló (código %1).
de.OfficialFailed=Der offizielle LEOBOG ONE-Installer ist fehlgeschlagen (Code %1).

[Code]
var
  DownloadPage: TDownloadWizardPage;

procedure InitializeWizard;
begin
  DownloadPage := CreateDownloadPage(SetupMessage(msgWizardPreparing), CustomMessage('Downloading'), nil);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if CurPageID <> wpReady then Exit;
  DownloadPage.Clear;
  DownloadPage.Add('{#OfficialZipUrl}', 'leobog_one.zip', '{#OfficialZipSha}');
  DownloadPage.Show;
  try
    try
      DownloadPage.Download;
    except
      SuppressibleMsgBox(FmtMessage(CustomMessage('DownloadFailed'), [GetExceptionMessage]), mbCriticalError, MB_OK, IDOK);
      Result := False;
    end;
  finally
    DownloadPage.Hide;
  end;
end;

procedure KillRunningApp;
var
  Code: Integer;
begin
  { A running OemDrv.exe would keep its files locked. }
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM OemDrv.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Zip, OutDir, Exe: String;
  Code: Integer;
begin
  Result := '';
  KillRunningApp;
  Zip := ExpandConstant('{tmp}\leobog_one.zip');
  OutDir := ExpandConstant('{tmp}\leobog_one');
  Exe := OutDir + '\{#OfficialExe}';

  WizardForm.PreparingLabel.Caption := CustomMessage('InstallingOfficial');
  if not Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
      '-NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -LiteralPath ''' + Zip +
      ''' -DestinationPath ''' + OutDir + ''' -Force"', '', SW_HIDE, ewWaitUntilTerminated, Code)
     or (Code <> 0) or not FileExists(Exe) then
  begin
    Result := FmtMessage(CustomMessage('OfficialFailed'), ['unzip ' + IntToStr(Code)]);
    Exit;
  end;

  { The official installer is Inno Setup too: install it silently into the same folder. }
  if not Exec(Exe, '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP- /DIR="' + ExpandConstant('{app}') + '"',
      '', SW_HIDE, ewWaitUntilTerminated, Code) or (Code <> 0) then
    Result := FmtMessage(CustomMessage('OfficialFailed'), [IntToStr(Code)])
  else
    KillRunningApp;  { in case the official installer auto-started it }
end;

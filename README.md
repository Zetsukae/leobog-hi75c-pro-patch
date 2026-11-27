# LEOBOG ONE – Hi75C Pro patch

An **unofficial** patch that makes Leobog's official **LEOBOG ONE** software work with the
**Leobog Hi75C Pro** keyboard, adds more languages and gives the app a purple look.

> Not affiliated with or endorsed by Leobog / Aula. "LEOBOG", "LEOBOG ONE" and the Leobog
> logo belong to their owners. This repository contains **no Leobog files**: the setup
> downloads the official app from Leobog's own website and patches it on your PC.

---

## For users

### What it does
- **Hi75C Pro support.** LEOBOG ONE v2.0 says "Please connect your device" with a Hi75C Pro,
  because it doesn't know the keyboard's model code (`A3`). The patch adds it.
  Works by **cable and 2.4 GHz**.
- **More languages:** Français, Português, Español, Deutsch (plus the Korean text that
  ships with the app but was hidden). Pick them in *Settings → Language*.
- **Purple logo and icons** (window, tray, shortcuts).
- Shows the patch and its version as the device model in *Settings → Device Info*, e.g. **"Hi75C Pro (Zetsukae v1.0.1)"**.
- **Rounded window corners** (24 px). Change `CornerRadius=` in
  `C:\Program Files (x86)\LEOBOG ONE\patch.ini` (0 = square corners).
- A **Ko-fi** button at the bottom of the side panel, if you'd like to support the project:
  [ko-fi.com/zetsukae](https://ko-fi.com/zetsukae). It's a small window shown by the launcher on top of
  LEOBOG ONE (so it only appears when the app is opened from the Start menu / desktop shortcut).

### Install
1. Download `LEOBOG-Hi75C-Pro-Patch-vX.Y.Z-setup.exe` from the [Releases](../../releases) page.
2. Run it and accept the administrator prompt.
3. It downloads the official LEOBOG ONE (~3 MB) from Leobog's site, checks the file,
   installs it into `C:\Program Files (x86)\LEOBOG ONE`, then applies the patch.
   If LEOBOG ONE is already installed it is updated in place: there is only ever one copy.

Requirements: Windows 10/11 and an internet connection during setup.

### Updates
The setup offers an **optional** update check (off unless you tick it). When on, the LEOBOG ONE
shortcuts start a small launcher that opens the app and, at most once a day, asks GitHub whether
a newer patch exists. If there is one, you get a message with a link to the download page
(*Cancel* = don't remind me about that version). Nothing is downloaded or installed automatically.
To change it later, set `CheckUpdates=1` or `0` in `C:\Program Files (x86)\LEOBOG ONE\patch.ini`.

### Is the setup safe?
Each release has a `.sha256` file and a GitHub **build attestation** proving the setup was built
by this repository's workflow from the release tag. With the [GitHub CLI](https://cli.github.com/):
```powershell
gh attestation verify LEOBOG-Hi75C-Pro-Patch-v1.0.0-setup.exe --repo Zetsukae/leobog-hi75c-pro-patch
```
If the release isn't code-signed, Windows SmartScreen may warn "unknown publisher": *More info → Run anyway*.

### Code signing policy
Releases are built only by this repository's [Release workflow](.github/workflows/release.yml) on
GitHub-hosted runners, from the tagged source. Code signing is being requested from
[SignPath Foundation](https://signpath.org); until it is approved, releases are **unsigned**.
Once approved: *Free code signing provided by [SignPath.io](https://about.signpath.io),
certificate by [SignPath Foundation](https://signpath.org).*

Team roles:
- Committers and reviewers: [Zetsukae](https://github.com/Zetsukae)
- Approvers (approve each signing request): [Zetsukae](https://github.com/Zetsukae)

Only binaries built from this repository's own source are signed: the launcher (`PatchLauncher.exe`)
and the setup. LEOBOG ONE itself is never signed or redistributed by this project.

### Privacy
This program does not send any information to other networked systems except:
- **during setup**, it downloads the official LEOBOG ONE installer from Leobog's site (`cdn.shopify.com`);
- **only if you enable the update check** in the setup, it asks `api.github.com` once a day for the
  latest release of this patch (a plain request, no personal data).

### Uninstall
*Settings → Apps → "LEOBOG ONE - Hi75C Pro patch" → Uninstall.* This removes the patch **and** LEOBOG ONE.

### Troubleshooting
| Problem | Fix |
|---|---|
| Lighting goes dark or the colour resets ~1 s after applying, **only by cable** | Another RGB program is controlling the keyboard. **OpenRGB** does this (it sends an all-black frame every 1.5 s). Close it, or stop its service in an admin PowerShell: `Stop-Service OpenRGB` and `Set-Service OpenRGB -StartupType Manual`. |
| "Could not download LEOBOG ONE from Leobog's site" | Check your connection. If Leobog changed or moved the file, the patch needs an update: please open an issue. |
| Keyboard not found | Plug it in by cable, or in 2.4 GHz press a key to wake it, then reopen the app. |
| Settings got messed up | Hold **Fn + Esc** for 3 s to factory-reset the keyboard. |

**Don't use the firmware "Upgrade" button with this patch.** It is untested, and a bad
firmware flash is the one thing that can really break a keyboard.

---

## For developers

### Repository layout
```
installer/
  LeobogHi75CProPatch.iss   Inno Setup script: download, silent install, patch
  Text/{fr,pt,es,de}/       Our translations (UTF-16 LE, same format as the app's own)
  branding/                 Purple icon + logo, apply-logo.ps1 (repaints the skin on the user's PC)
  info/before-*.txt         First setup page: everything the setup changes, in 5 languages
launcher/PatchLauncher.cs   Starts LEOBOG ONE, rounds its window corners, pins the Ko-fi button to its side panel,
                            checks GitHub for a newer patch (optional, once a day)
build.ps1                   Builds launcher + setup, optional code signing, SHA-256
.github/workflows/          Release workflow: tag v1.2.3 -> setup attached to the release
tools/add_languages.py      Translation table -> Text/*.xml and the Cfg.ini language list
capture.ps1, decode.py      USB capture + decoder used to reverse-engineer the protocol
PROTOCOL.md                 What we know about the keyboard's USB protocol
```

### How the patch works
The setup contains only our own files. At install time it:
1. downloads `LEOBOG_ONE_Setup_v2.0.zip` from Leobog's Shopify CDN and **checks its SHA-256**
   (`OfficialZipUrl` / `OfficialZipSha` in the `.iss`);
2. runs the official Inno Setup installer silently (`/VERYSILENT /DIR=...`);
3. copies the official `Dev\kb\RGB` (Hi75 RGB) profile to `Dev\kb\Hi75C Pro` and changes 3 INI keys:
   `Psd=3,0,0,0,0,A3` (the model code the keyboard reports), `Name` and `ShortName`.
   LEOBOG ONE only shows the first **28 characters** of `Name`;
4. copies the translations and adds `Lang3`–`Lang7` to `Cfg.ini`;
5. runs `branding/apply-logo.ps1`, which repaints the logo in the user's `skins\main_nr.png`
   (the original is kept as `main_nr.orig.png`), and replaces `appico.ico` and the shortcuts.

### Build locally
1. Install [Inno Setup 6](https://jrsoftware.org/isinfo.php) (6.1 or newer; built with 6.7.3).
   The launcher is compiled with the C# compiler built into Windows (.NET Framework 4), nothing else to install.
2. Build:
   ```powershell
   powershell -ExecutionPolicy Bypass -File build.ps1 -Version 1.0.0
   ```
   Output: `installer\Output\LEOBOG-Hi75C-Pro-Patch-v1.0.0-setup.exe` and its `.sha256`.

### Releasing
Push a version tag; the [Release workflow](.github/workflows/release.yml) builds the setup on GitHub,
attests it and attaches it (with its `.sha256`) to the release:
```powershell
git tag v1.0.0
git push origin v1.0.0
```
The tag becomes the patch version, which the launcher compares with the latest release.

**Code signing (SignPath).** Once SignPath Foundation accepts the project, add in
*Settings → Secrets and variables → Actions*: the secret `SIGNPATH_API_TOKEN` and the variables
`SIGNPATH_ORGANIZATION_ID`, `SIGNPATH_PROJECT_SLUG`, `SIGNPATH_SIGNING_POLICY_SLUG`.
The workflow then sends the launcher, and afterwards the setup containing it, to SignPath;
each request waits for an approver in SignPath. Without these settings releases build unsigned.

Local builds can be signed with your own certificate by setting `SIGN_PFX_BASE64` and
`SIGN_PFX_PASSWORD` before running `build.ps1` (a self-signed certificate won't remove SmartScreen warnings).

### When Leobog updates their installer
The setup refuses a file whose hash changed. Download the new zip, then update
`OfficialZipUrl`, `OfficialZipSha` (`Get-FileHash <zip>`) and `OfficialExe` (the `.exe` name inside the zip).
If the new version already supports the Hi75C Pro (model code `A3`), the profile step can be dropped.

### Translations
Edit the table in `tools/add_languages.py` (`tag | fr | pt | es | de`). The script uses the
English text from a local copy of the app in `app-patched\` (git-ignored: copy
`C:\Program Files (x86)\LEOBOG ONE` there), writes `app-patched\Text\*` so you can test,
then copy those `text.xml` files to `installer\Text\`.

### Protocol research
See [PROTOCOL.md](PROTOCOL.md). In short: wired `258A:010C`, 2.4 GHz dongle `3554:FA09`;
everything is HID Feature report `0x06` (520 bytes) on interface 1, with an 8-byte header and a `5A A5` trailer.

To record what the official app sends, install [USBPcap](https://desowin.org/usbpcap/)
(reboot afterwards), then in an **admin** PowerShell:
```powershell
powershell -ExecutionPolicy Bypass -File .\capture.ps1 red-static   # do ONE action in the app, Apply, then press Enter
python decode.py "captures\red-static-*.pcap" --vid 258a
python decode.py --vid 258a --diff "captures\red-static-*.pcap" "captures\blue-static-*.pcap"
```
Close OpenRGB first, or its frames fill the capture.
**Captures record everything on the USB bus, including your keystrokes: never share or commit them**
(`captures/` is git-ignored).

### Roadmap
- Decode the 128-byte config block (effect, brightness, speed), then a small standalone app with no Leobog code.
- Key remaps, macros, knob, Fn layers.

---

## License
The code, translations and scripts in this repository are under the [MIT License](LICENSE).
This does **not** cover LEOBOG ONE itself, which the setup downloads from Leobog and which stays
under Leobog's own terms, nor the Leobog name and logo design (trademarks of their owners).

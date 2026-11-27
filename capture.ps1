<#
  Records USB traffic while you do ONE thing in the official LEOBOG ONE app.

  Usage (from an *Administrator* PowerShell, keyboard plugged in by cable):
      .\capture.ps1 red-static
  then do the action in the app, come back, press Enter.
  Output: captures\<label>-USBPcapN.pcap (one file per USB root hub).
#>
param([Parameter(Mandatory)][string]$Label)

$ErrorActionPreference = 'Stop'
$cmd = 'C:\Program Files\USBPcap\USBPcapCMD.exe'
if (-not (Test-Path $cmd)) { throw "USBPcap is not installed ($cmd not found)." }
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) { throw 'Run this from an Administrator PowerShell (USBPcap needs it).' }

$out = Join-Path $PSScriptRoot 'captures'
New-Item -ItemType Directory -Force $out | Out-Null
# USBPcapCMD won't replace an existing file, so an old capture with this label would silently survive.
Get-ChildItem $out -Filter "$Label-*.pcap" -ErrorAction SilentlyContinue | Remove-Item -Force
$started = Get-Date

# Try every USBPcap root-hub interface; ones that don't exist just exit immediately.
$ifaces = 1..8 | ForEach-Object { "\\.\USBPcap$_" }

$procs = foreach ($i in $ifaces) {
    $file = Join-Path $out ("{0}-{1}.pcap" -f $Label, ($i -replace '.*\\', ''))
    # -A: all devices on the hub, --inject-descriptors: lets the decoder map addresses to VID:PID
    Start-Process -FilePath $cmd -ArgumentList @('-d', $i, '-o', "`"$file`"", '-A', '--inject-descriptors') `
                  -WindowStyle Hidden -PassThru
}
Start-Sleep -Milliseconds 800
$alive = @($procs | Where-Object { -not $_.HasExited })
if (-not $alive) { throw 'USBPcap did not start on any hub. Did you reboot after installing it?' }

Write-Host "Recording '$Label' on $($alive.Count) hub(s). Do the ONE action in LEOBOG ONE now." -ForegroundColor Green
Read-Host 'Press Enter when done'
$alive | Stop-Process -Force
Start-Sleep -Milliseconds 300

# Drop empty files from hubs where nothing happened
Get-ChildItem $out -Filter "$Label-*.pcap" | Where-Object Length -lt 200 | Remove-Item
$saved = @(Get-ChildItem $out -Filter "$Label-*.pcap" | Where-Object LastWriteTime -ge $started)
if (-not $saved) { throw "Nothing was recorded for '$Label'. Is OpenRGB/another capture running? Try again." }
Write-Host 'Saved:' -ForegroundColor Green
$saved | ForEach-Object { "  $($_.FullName)  ($($_.Length) bytes, $($_.LastWriteTime.ToString('HH:mm:ss')))" }

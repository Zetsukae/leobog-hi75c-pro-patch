<#
  Replaces the yellow Leobog logo in LEOBOG ONE's window background with the purple one.
  Works on the user's own installed copy of skins\main_nr.png (we never ship Leobog's image).

      apply-logo.ps1 -AppDir "C:\Program Files (x86)\LEOBOG ONE" -Logo logo_purple.png
#>
param(
    [Parameter(Mandatory)][string]$AppDir,
    [Parameter(Mandatory)][string]$Logo
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$skin = Join-Path $AppDir 'skins\main_nr.png'
$orig = Join-Path $AppDir 'skins\main_nr.orig.png'
if (-not (Test-Path $orig)) { Copy-Item $skin $orig }   # keep the untouched original once

# Always start from the original so running this twice gives the same result.
$src = [System.Drawing.Bitmap]::FromFile($orig)
$bmp = New-Object System.Drawing.Bitmap($src)
$src.Dispose()

# 1. Erase the yellow logo (top-left, x 4..59, y 2..69) with the background grey.
$grey = [System.Drawing.Color]::FromArgb(255, 27, 27, 27)
for ($x = 4; $x -lt 60; $x++) {
    for ($y = 2; $y -lt 70; $y++) {
        $c = $bmp.GetPixel($x, $y)
        if (($c.R - $c.B) -gt 8) { $bmp.SetPixel($x, $y, $grey) }
    }
}

# 2. Draw the purple logo where the yellow one was.
$img = [System.Drawing.Image]::FromFile($Logo)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.DrawImage($img, 10, 8, $img.Width, $img.Height)
$g.Dispose(); $img.Dispose()

$bmp.Save($skin, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
Write-Host "Logo applied to $skin"

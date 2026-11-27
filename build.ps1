<#
  Builds the patch setup.

      powershell -ExecutionPolicy Bypass -File build.ps1 -Version 1.0.0            # everything
      powershell -ExecutionPolicy Bypass -File build.ps1 -Version 1.0.0 -Step launcher
      powershell -ExecutionPolicy Bypass -File build.ps1 -Version 1.0.0 -Step setup

  -Step launcher : compiles build\PatchLauncher.exe
  -Step setup    : compiles the Inno Setup script around the existing build\PatchLauncher.exe
                   and writes the .sha256 file
  The two steps exist so CI can send the launcher to SignPath for signing in between.

  Local signing with your own certificate (optional): set SIGN_PFX_BASE64 (the .pfx, base64)
  and SIGN_PFX_PASSWORD. Releases on GitHub are signed by SignPath instead (see the workflow).
#>
param(
    [string]$Version = '0.0.0',
    [ValidateSet('all', 'launcher', 'setup')][string]$Step = 'all'
)

$ErrorActionPreference = 'Stop'
$Version = $Version.TrimStart('v')
if ($Version -notmatch '^\d+\.\d+\.\d+$') { throw "Version must look like 1.2.3 (got '$Version')." }

# Same product name in every binary (SignPath requires consistent metadata).
$Product = 'Leobog Hi75C Pro Patch'

$root     = $PSScriptRoot
$build    = Join-Path $root 'build'
$launcher = Join-Path $build 'PatchLauncher.exe'
New-Item -ItemType Directory -Force $build | Out-Null

# --- optional local signing ------------------------------------------------------------------
$sign = $false
if ($env:SIGN_PFX_BASE64) {
    $signtool = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\*\x64\signtool.exe" -ErrorAction SilentlyContinue |
                Sort-Object FullName | Select-Object -Last 1 -ExpandProperty FullName
    if (-not $signtool) { throw 'SIGN_PFX_BASE64 is set but signtool.exe (Windows SDK) was not found.' }
    $pfx = Join-Path $build 'codesign.pfx'
    [IO.File]::WriteAllBytes($pfx, [Convert]::FromBase64String($env:SIGN_PFX_BASE64))
    $sign = $true
    $signArgs = @('sign', '/fd', 'sha256', '/tr', 'http://timestamp.digicert.com', '/td', 'sha256',
                  '/f', $pfx, '/p', $env:SIGN_PFX_PASSWORD)
    Write-Host 'Local code signing: ON'
}

try {
    # --- launcher ----------------------------------------------------------------------------
    if ($Step -in 'all', 'launcher') {
        $csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
        if (-not (Test-Path $csc)) { throw "C# compiler not found at $csc" }
        $info = Join-Path $build 'AssemblyInfo.cs'
        @"
[assembly: System.Reflection.AssemblyTitle("$Product launcher")]
[assembly: System.Reflection.AssemblyProduct("$Product")]
[assembly: System.Reflection.AssemblyCompany("Zetsukae")]
[assembly: System.Reflection.AssemblyCopyright("Copyright (c) 2026 Zetsukae - MIT License")]
[assembly: System.Reflection.AssemblyVersion("$Version.0")]
[assembly: System.Reflection.AssemblyFileVersion("$Version.0")]
[assembly: System.Reflection.AssemblyInformationalVersion("$Version")]
"@ | Set-Content -Encoding utf8 $info
        & $csc /nologo /optimize+ /target:winexe "/win32icon:$root\installer\branding\appico.ico" `
               "/out:$launcher" /reference:System.Windows.Forms.dll "$root\launcher\PatchLauncher.cs" $info
        if ($LASTEXITCODE) { throw "Launcher compile failed ($LASTEXITCODE)." }
        if ($sign) { & $signtool @signArgs $launcher; if ($LASTEXITCODE) { throw 'Signing the launcher failed.' } }
        Write-Host "Built $launcher"
    }

    # --- setup -------------------------------------------------------------------------------
    if ($Step -in 'all', 'setup') {
        if (-not (Test-Path $launcher)) { throw "Missing $launcher. Run with -Step launcher first." }
        $iscc = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
                  "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
                  "$env:ProgramFiles\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
        if (-not $iscc) { throw 'Inno Setup 6 (ISCC.exe) not found. Install it from https://jrsoftware.org/isinfo.php' }

        $isccArgs = @('/Q', "/DPatchVersion=$Version", "/DLauncherExe=$launcher", "/DProductName=$Product")
        if ($sign) {
            $cmd = '$q' + $signtool + '$q ' + (($signArgs | ForEach-Object { if ($_ -match '\s') { '$q' + $_ + '$q' } else { $_ } }) -join ' ') + ' $f'
            $isccArgs += '/DSign', "/Ssigntool=$cmd"
        }
        & $iscc @isccArgs "$root\installer\LeobogHi75CProPatch.iss"
        if ($LASTEXITCODE) { throw "Inno Setup failed ($LASTEXITCODE)." }

        $setup = Join-Path $root "installer\Output\LEOBOG-Hi75C-Pro-Patch-v$Version-setup.exe"
        $hash = (Get-FileHash $setup -Algorithm SHA256).Hash.ToLower()
        "$hash  $(Split-Path $setup -Leaf)" | Set-Content -Encoding ascii "$setup.sha256"
        Write-Host "Built $setup"
        Write-Host "SHA-256 $hash"
    }
}
finally {
    if ($sign -and (Test-Path $pfx)) { Remove-Item $pfx -Force }
}

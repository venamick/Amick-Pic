# SPDX-License-Identifier: GPL-3.0-only
# Build a portable package and optionally an Inno Setup installer.
# standard = official build; full-dev = non-official developer build.
param(
    [ValidateSet('standard', 'full-dev')]
    [string]$Profile = 'standard',
    [string]$BuildDir = '',
    [string]$QtRoot = 'm0/qt6/extract',
    [string]$VcpkgBin = 'm0/vcpkg_installed/x64-windows/bin',
    [string]$Version = '0.1.0',
    [string]$OutDir = 'dist',
    [switch]$SkipBuild,
    [string]$Iscc = ''
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $repo
if (-not $BuildDir) {
    $BuildDir = if ($Profile -eq 'full-dev') { 'build-product-full' } else { 'build-product-standard' }
} else {
    # A full-dev package must not accidentally point at the standard build.
    if ($Profile -eq 'full-dev' -and $BuildDir -eq 'build-product-standard') {
        throw 'full-dev requires build-product-full'
    }
}

if (-not $SkipBuild) {
    $build = Join-Path $repo $BuildDir
    if (-not (Test-Path $build)) {
        throw "Build directory not found: $build (configure/build first)"
    }
    cmake --build $build --config Release --parallel 4
    if ($LASTEXITCODE -ne 0) { throw 'cmake build failed' }
}

$app = Join-Path $repo (Join-Path $BuildDir 'Release\amickpic.exe')
$cli = Join-Path $repo (Join-Path $BuildDir 'Release\amickpic-cli.exe')
if (-not (Test-Path $app) -or -not (Test-Path $cli)) {
    throw "Release binaries not found under $BuildDir\Release"
}

$out = Join-Path $repo $OutDir
$editionSuffix = if ($Profile -eq 'full-dev') { '-full-dev' } else { '' }
$distName = "AmickPic-$Version-win64$editionSuffix"
$dist = Join-Path $out $distName
if (Test-Path $dist) { Remove-Item -Recurse -Force $dist }
New-Item -ItemType Directory -Force -Path $dist | Out-Null

Copy-Item $app (Join-Path $dist 'amickpic.exe')
Copy-Item $cli (Join-Path $dist 'amickpic-cli.exe')
if ($Profile -eq 'full-dev') {
    $docs = @(
        'LICENSE', 'NOTICE', 'README.md', 'CHANGELOG.md', 'VERSION',
        'FULL-BUILD-NOTICE.md',
        'packaging\SBOM-0.1.0-full-dev.cdx.json',
        'packaging\THIRD-PARTY-NOTICES.md',
        'packaging\QT-LGPL-COMPLIANCE.md'
    )
} else {
    $docs = @(
        'LICENSE', 'NOTICE', 'README.md', 'RELEASE_NOTES-0.1.0.md', 'CHANGELOG.md', 'VERSION',
        'packaging\SBOM-0.1.0-standard.cdx.json',
        'packaging\THIRD-PARTY-NOTICES.md',
        'packaging\QT-LGPL-COMPLIANCE.md'
    )
}
foreach ($file in $docs) {
    $src = Join-Path $repo $file
    if (Test-Path $src) { Copy-Item $src (Join-Path $dist (Split-Path $file -Leaf)) }
}

if ($Profile -eq 'full-dev') {
    # Full developer package: include the complete vcpkg runtime set, including
    # x265/libde265/libheif, libjxl, LibRaw, OpenEXR and their dependencies.
    $vcpkgDlls = Get-ChildItem (Join-Path $repo $VcpkgBin) -Filter '*.dll'
    if (-not $vcpkgDlls) { throw "No vcpkg DLLs found: $VcpkgBin" }
    $vcpkgDlls | ForEach-Object { Copy-Item $_.FullName (Join-Path $dist $_.Name) -Force }
} else {
    # Standard links only the AV1/zlib dependency chain; do not package full/GPL codecs.
    $standardDlls = @('avif.dll', 'dav1d.dll', 'libyuv.dll', 'jpeg62.dll', 'zlib1.dll')
    foreach ($dll in $standardDlls) {
        $src = Join-Path $repo (Join-Path $VcpkgBin $dll)
        if (-not (Test-Path $src)) { throw "Missing standard runtime DLL: $src" }
        Copy-Item $src (Join-Path $dist $dll)
    }
}

$windeployqt = Join-Path $repo (Join-Path $QtRoot 'bin\windeployqt.exe')
if (-not (Test-Path $windeployqt)) { throw "windeployqt not found: $windeployqt" }

# windeployqt's --compiler-runtime needs a VS developer environment; locate the
# latest MSVC x64 CRT redistributable directly when available.
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
if (Test-Path $vswhere) {
    $vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath 2>$null
    if ($vs) {
        $redist = Join-Path $vs 'VC\Redist\MSVC'
        if (Test-Path $redist) {
            $crtDir = Get-ChildItem $redist -Directory |
                Where-Object { Test-Path (Join-Path $_.FullName 'x64\Microsoft.VC143.CRT\msvcp140.dll') } |
                Sort-Object Name -Descending | Select-Object -First 1
            if ($crtDir) {
                Copy-Item (Join-Path $crtDir.FullName 'x64\Microsoft.VC143.CRT\*.dll') $dist -Force
            }
        }
    }
}
$packageTemp = Join-Path $repo 'm0\.temp'
New-Item -ItemType Directory -Force -Path $packageTemp | Out-Null
$env:TEMP = $packageTemp
$env:TMP = $packageTemp
& $windeployqt --release --no-translations --compiler-runtime --dir $dist $app
if ($LASTEXITCODE -ne 0) { throw 'windeployqt failed' }

$zip = Join-Path $out "$distName-portable.zip"
if (Test-Path $zip) { Remove-Item -Force $zip }
Start-Sleep -Seconds 2
$tar = Get-Command tar.exe -ErrorAction SilentlyContinue
if ($tar) {
    $zipOk = $false
    for ($i = 0; $i -lt 10 -and -not $zipOk; $i++) {
        if (Test-Path $zip) { Remove-Item -Force $zip -ErrorAction SilentlyContinue }
        & tar.exe -a -c -f $zip -C $out $distName
        if ($LASTEXITCODE -eq 0 -and (Test-Path $zip)) { $zipOk = $true }
        else { Start-Sleep -Seconds 1 }
    }
    if (-not $zipOk) { throw 'tar zip creation failed' }
} else {
    Compress-Archive -Path $dist -DestinationPath $zip -Force
}
$hash = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLowerInvariant()
$sumsName = if ($Profile -eq 'full-dev') { 'SHA256SUMS-full-dev.txt' } else { 'SHA256SUMS.txt' }
$sums = Join-Path $out $sumsName
"$hash  $(Split-Path $zip -Leaf)" | Set-Content -Path $sums -Encoding ascii
Write-Host "Portable package: $zip"
Write-Host "SHA-256: $hash"

if (-not $Iscc) {
    $cmd = Get-Command iscc -ErrorAction SilentlyContinue
    if ($cmd) { $Iscc = $cmd.Source }
    elseif (Test-Path 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe') {
        $Iscc = 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
    } elseif (Test-Path (Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe')) {
        $Iscc = Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe'
    }
}
if ($Iscc -and (Test-Path $Iscc)) {
    $iss = Join-Path $repo 'packaging\windows\AmickPic.iss'
    $issArgs = @("/DAppVersion=$Version", "/DSourceDir=$dist")
    if ($Profile -eq 'full-dev') { $issArgs += '/DFullEdition=1' }
    & $Iscc @issArgs $iss
    if ($LASTEXITCODE -ne 0) { throw 'Inno Setup build failed' }
    $installer = Join-Path $out "$distName-setup.exe"
    if (Test-Path $installer) {
        $installerHash = (Get-FileHash $installer -Algorithm SHA256).Hash.ToLowerInvariant()
        Add-Content -Path $sums -Value "$installerHash  $(Split-Path $installer -Leaf)" -Encoding ascii
        Write-Host "Installer: $installer"
        Write-Host "SHA-256: $installerHash"
    }
} else {
    Write-Warning 'Inno Setup (iscc) not found; portable zip was built, installer skipped.'
}

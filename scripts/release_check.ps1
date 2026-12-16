<#
.SYNOPSIS
M5 release verification for the Windows standard package.

.EXAMPLE
powershell -ExecutionPolicy Bypass -File scripts/release_check.ps1
#>
param(
    [string]$StandardBuild = 'build-product-standard',
    [string]$FullBuild = 'build-product-full',
    [string]$DistDir = 'dist',
    [string]$QtRoot = 'm0/qt6/extract',
    [string]$VcpkgBin = 'm0/vcpkg_installed/x64-windows/bin',
    [string]$Version = '0.1.0',
    [switch]$SkipTests,
    [switch]$SkipPackageLaunch
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $repo
$failures = [System.Collections.Generic.List[string]]::new()

function Check([bool]$condition, [string]$message) {
    if ($condition) {
        Write-Host "PASS  $message"
    } else {
        Write-Host "FAIL  $message"
        $failures.Add($message)
    }
}

if (-not $SkipTests) {
    $env:PATH = "$(Join-Path $repo (Join-Path $QtRoot 'bin'));$(Join-Path $repo $VcpkgBin);$env:PATH"
    $env:QT_PLUGIN_PATH = Join-Path $repo (Join-Path $QtRoot 'plugins')
    $env:QT_QPA_PLATFORM = 'offscreen'
    foreach ($build in @($StandardBuild, $FullBuild)) {
        if (-not (Test-Path (Join-Path $repo $build))) {
            Write-Host "SKIP  tests for missing build: $build"
            continue
        }
        & ctest --test-dir (Join-Path $repo $build) -C Release --output-on-failure
        Check ($LASTEXITCODE -eq 0) "ctest $build"
    }
}

$dist = Join-Path $repo $DistDir
$pkg = Join-Path $dist "AmickPic-$Version-win64"
Check (Test-Path $pkg) "package directory exists: $pkg"

$sums = Join-Path $dist 'SHA256SUMS.txt'
Check (Test-Path $sums) 'SHA256SUMS.txt exists'
if (Test-Path $sums) {
    foreach ($line in Get-Content $sums) {
        if (-not $line.Trim()) { continue }
        $parts = $line.Trim() -split '\s+', 2
        if ($parts.Count -ne 2) { $failures.Add("bad checksum line: $line"); continue }
        $file = Join-Path $dist $parts[1]
        $actual = if (Test-Path $file) { (Get-FileHash $file -Algorithm SHA256).Hash.ToLowerInvariant() } else { '' }
        Check ($actual -eq $parts[0].ToLowerInvariant()) "SHA-256 $(Split-Path $parts[1] -Leaf)"
    }
}

$required = @(
    'amickpic.exe', 'amickpic-cli.exe', 'LICENSE', 'NOTICE', 'README.md',
    'THIRD-PARTY-NOTICES.md', 'QT-LGPL-COMPLIANCE.md',
    "SBOM-$Version-standard.cdx.json",
    'Qt6Core.dll', 'Qt6Gui.dll', 'Qt6Svg.dll', 'Qt6Widgets.dll',
    'avif.dll', 'dav1d.dll', 'libyuv.dll', 'jpeg62.dll', 'zlib1.dll'
)
foreach ($name in $required) {
    Check (Test-Path (Join-Path $pkg $name)) "required package file: $name"
}

$forbidden = @('heif', 'x265', 'jxl', 'libraw', 'openexr')
$files = Get-ChildItem $pkg -Recurse -File
foreach ($name in $forbidden) {
    $hit = $files | Where-Object { $_.Name -match $name }
    Check (-not $hit) "no forbidden file name: $name"
}
$exe = Join-Path $pkg 'amickpic.exe'
if (Test-Path $exe) {
    $text = [System.Text.Encoding]::ASCII.GetString([System.IO.File]::ReadAllBytes($exe)).ToLowerInvariant()
    foreach ($name in $forbidden) {
        Check (-not $text.Contains($name)) "standard binary excludes marker: $name"
    }
}

if (-not $SkipPackageLaunch -and (Test-Path (Join-Path $pkg 'amickpic-cli.exe'))) {
    $oldPath = $env:PATH
    $env:PATH = "$pkg;$env:SystemRoot\system32;$env:SystemRoot"
    & (Join-Path $pkg 'amickpic-cli.exe') --version
    Check ($LASTEXITCODE -eq 0) 'packaged CLI --version'
    & (Join-Path $pkg 'amickpic-cli.exe') probe 'm0/samples/codecs/photo.avif'
    Check ($LASTEXITCODE -eq 0) 'packaged CLI AVIF probe'
    $env:PATH = $oldPath
}

if ($failures.Count -gt 0) {
    Write-Host ""
    Write-Host "RELEASE CHECK FAILED ($($failures.Count) failure(s))"
    $failures | ForEach-Object { Write-Host " - $_" }
    exit 1
}
Write-Host ""
Write-Host 'RELEASE CHECK PASSED'

param(
    [string]$Version = "0.1.0"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$appDir = Join-Path $root "dist\BloombergVoicePaste"
$releaseDir = Join-Path $root "release"
$zipPath = Join-Path $releaseDir "BloombergVoicePaste-v$Version.zip"

if (-not (Test-Path -LiteralPath $appDir)) {
    throw "App folder not found. Run .\build.ps1 first."
}

if (-not (Test-Path -LiteralPath $releaseDir)) {
    New-Item -ItemType Directory -Path $releaseDir | Out-Null
}

if (Test-Path -LiteralPath $zipPath) {
    Remove-Item -LiteralPath $zipPath -Force
}

Compress-Archive -Path $appDir -DestinationPath $zipPath
Write-Host "Created release ZIP: $zipPath"

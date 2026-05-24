param(
    [string]$WhisperModel = "base",
    [string]$FfmpegBin = "",
    [switch]$SkipModelCopy
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$buildResources = Join-Path $root "build_resources"
$distDir = Join-Path $root "dist"
$appDir = Join-Path $distDir "BloombergVoicePaste"
$pythonExe = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $pythonExe)) {
    $pythonExe = "python"
}

$runningApp = Get-Process BloombergVoicePaste -ErrorAction SilentlyContinue
if ($runningApp) {
    throw "BloombergVoicePaste.exe is currently running. Quit it from the tray icon or Task Manager before rebuilding."
}

function Reset-Directory($path) {
    $resolvedRoot = (Resolve-Path -LiteralPath $root).Path
    if (Test-Path -LiteralPath $path) {
        $resolvedPath = (Resolve-Path -LiteralPath $path).Path
        if (-not $resolvedPath.StartsWith($resolvedRoot)) {
            throw "Refusing to remove path outside project: $resolvedPath"
        }
        Remove-Item -LiteralPath $resolvedPath -Recurse -Force
    }
    New-Item -ItemType Directory -Path $path | Out-Null
}

Reset-Directory $buildResources
New-Item -ItemType Directory -Path (Join-Path $buildResources "models") | Out-Null
New-Item -ItemType Directory -Path (Join-Path $buildResources "ffmpeg") | Out-Null

if (-not $SkipModelCopy) {
    $modelSource = Join-Path $env:USERPROFILE ".cache\whisper\$WhisperModel.pt"
    if (-not (Test-Path -LiteralPath $modelSource)) {
        throw "Whisper model not found at $modelSource. Run the app once with WHISPER_MODEL=$WhisperModel or pass -SkipModelCopy."
    }
    Copy-Item -LiteralPath $modelSource -Destination (Join-Path $buildResources "models\$WhisperModel.pt")
}

if ($FfmpegBin -eq "") {
    $ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
    if ($ffmpeg) {
        $FfmpegBin = Split-Path -Parent $ffmpeg.Source
    }
}

if ($FfmpegBin -ne "") {
    if (-not (Test-Path -LiteralPath $FfmpegBin)) {
        throw "FFmpeg bin directory not found: $FfmpegBin"
    }
    Copy-Item -LiteralPath $FfmpegBin -Destination (Join-Path $buildResources "ffmpeg\bin") -Recurse
} else {
    Write-Warning "FFmpeg was not found. The app will require FFmpeg on PATH unless you pass -FfmpegBin."
}

& $pythonExe -m PyInstaller BloombergVoicePaste.spec --noconfirm --clean
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE."
}

if (-not (Test-Path -LiteralPath $appDir)) {
    throw "Build failed: $appDir was not created."
}

Write-Host "Built app folder: $appDir"

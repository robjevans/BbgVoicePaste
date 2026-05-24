# Bloomberg Voice Paste

Bloomberg Voice Paste is a Windows background utility for dictating text and pasting it into the currently focused text field, especially Bloomberg chat.

It records while `F2` is held, transcribes locally with Whisper, applies only narrow desk-safe formatting, copies the result to the clipboard, and sends `Ctrl+V`.

It never presses Enter and never auto-sends a Bloomberg message.

## Production App

The production build is a ZIP app folder:

```text
BloombergVoicePaste/
  BloombergVoicePaste.exe
  config.example.json
  QUICKSTART.md
  THIRD_PARTY_NOTICES.md
  ffmpeg/
  models/
```

The user unzips the folder and double-clicks `BloombergVoicePaste.exe`. No Python setup is required for the packaged app.

The app runs from the system tray. The tray menu includes:

- Status
- Open Settings
- Open Logs
- Start with Windows
- Quit

## Use With Bloomberg

1. Launch `BloombergVoicePaste.exe`.
2. Confirm the tray icon is visible.
3. Click into the Bloomberg chat textbox.
4. Hold `F2`.
5. Speak.
6. Release `F2`.
7. Review the pasted text.
8. Manually press Enter in Bloomberg if you want to send it.

The app does not check whether Bloomberg is focused. It pastes into whichever text field is currently active.

## Settings

On first launch, the app creates:

```text
%APPDATA%\BloombergVoicePaste\config.json
```

Use the tray menu item `Open Settings` to edit it.

Important settings:

```json
{
  "hotkey": "F2",
  "whisper_model": "base",
  "restore_clipboard": true,
  "preload_transcriber": true
}
```

After changing settings, quit and restart the app.

## Logs

Status logs are written to:

```text
%LOCALAPPDATA%\BloombergVoicePaste\logs\app.log
```

Logs include app status, timing, and errors. They do not log dictated transcript text or pasted text.

## Developer Setup

Use Python 3.10+ on Windows 10/11.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run in console/debug mode:

```powershell
python main.py --console
```

Run tray mode from source:

```powershell
python main.py
```

## Build A Shareable App Folder

Install FFmpeg and run the app once with the chosen Whisper model so the model is cached locally.

Default build:

```powershell
.\build.ps1
```

Build with an explicit model:

```powershell
.\build.ps1 -WhisperModel base
```

Build with an explicit FFmpeg folder:

```powershell
.\build.ps1 -FfmpegBin "C:\Path\To\ffmpeg\bin"
```

The app folder is created at:

```text
dist\BloombergVoicePaste
```

Create a release ZIP:

```powershell
.\release.ps1 -Version 0.1.0
```

The ZIP is created at:

```text
release\BloombergVoicePaste-v0.1.0.zip
```

## Safety Notes

- The app only sends `Ctrl+V`.
- It does not press Enter.
- It does not auto-send messages.
- Clipboard contents are restored after paste when `restore_clipboard` is enabled.
- If Bloomberg runs as administrator, this app may also need to run as administrator for hotkey/paste behavior to work reliably.

## Test

```powershell
python test_text_cleaner.py
python test_settings.py
python -m py_compile *.py
```

# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

from PyInstaller.utils.hooks import collect_all


block_cipher = None
project_dir = Path.cwd()
build_resources = project_dir / "build_resources"

datas = [
    ("config.example.json", "."),
    ("README.md", "."),
    ("QUICKSTART.md", "."),
    ("THIRD_PARTY_NOTICES.md", "."),
]

for relative in ("ffmpeg", "models"):
    source = build_resources / relative
    if source.exists():
        datas.append((str(source), relative))

hiddenimports = []
binaries = []

for package_name in ("whisper", "torch", "sounddevice", "pystray", "PIL"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package_name)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports


a = Analysis(
    ["main.py"],
    pathex=[str(project_dir)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="BloombergVoicePaste",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="BloombergVoicePaste",
)

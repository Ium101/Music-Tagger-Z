# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['music_tagger_z.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=['mutagen', 'mutagen.mp3', 'mutagen.id3', 'mutagen.flac', 'mutagen.oggvorbis', 'mutagen.oggopus', 'mutagen.mp4', 'mutagen.asf', 'PIL', 'PIL.Image'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Music_Tagger_Z',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['C:/Users/Casa/AppData/Local/Temp/mtz_icon_7971/music_tagger_z.ico'],
)

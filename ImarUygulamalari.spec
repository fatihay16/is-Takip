# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['encumen_qt.py'],
    pathex=['.'],
    binaries=[],
    datas=[('encumen.ico', '.')],
    hiddenimports=['encumen_qt_pencereler', 'encumen_qt_sekmeler', 'encumen_tema', 'v11_gorsel', 'v11_ikonlar', 'v3_anasayfa', 'encumen_kayit', 'parsel_baslat', 'parsel_sorgu_modulu', 'tkgm_kopru', 'tkgm_kopru.kopru', 'ebys_ustyazi'],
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
    name='ImarUygulamalari',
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
    icon=['encumen.ico'],
)

# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Internet Quota Tracker.

Build command:
    pyinstaller build.spec

Or quick build:
    pyinstaller --onefile --windowed --name "InternetQuotaTracker" main.py
"""

import os

block_cipher = None
app_dir = os.path.dirname(os.path.abspath(SPEC))

a = Analysis(
    [os.path.join(app_dir, 'main.py')],
    pathex=[app_dir],
    binaries=[],
    datas=[
        (os.path.join(app_dir, 'database', 'schema.sql'), 'database'),
    ],
    hiddenimports=[
        'customtkinter',
        'matplotlib',
        'matplotlib.backends.backend_tkagg',
        'pandas',
        'openpyxl',
        'reportlab',
        'reportlab.lib',
        'reportlab.platypus',
        'plyer',
        'plyer.platforms.win.notification',
        'PIL',
    ],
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
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='InternetQuotaTracker',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Windowed mode
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(app_dir, 'icon.ico'),
)

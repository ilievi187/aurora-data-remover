# -*- mode: python ; coding: utf-8 -*-
# PyInstaller build for the GUI app. Bundles the tool package and its data files
# so the frozen executable can find the broker lists at runtime.
import os
import sys

from PyInstaller.utils.hooks import collect_submodules

# The spec sits next to src/, so the package is importable for the analysis.
sys.path.insert(0, os.path.join(SPECPATH, 'src'))

datas = [
    ('src/fuck_data_brokers/data', 'fuck_data_brokers/data'),
]
hiddenimports = ['fuck_data_brokers'] + collect_submodules('fuck_data_brokers')

a = Analysis(
    ['gui_app.py'],
    pathex=[os.path.join(SPECPATH, 'src')],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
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
    a.zipfiles,
    a.datas,
    [],
    name='AuroraDataRemover',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
    console=False,
    disable_windowed_tracing=True,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
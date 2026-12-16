# -*- mode: python ; coding: utf-8 -*-
# PyInstaller build for the GUI app. Bundles the tool package and its data files
# so the frozen executable can find the broker lists at runtime.
import os
import sys

# The spec sits next to src/, so the package is importable for the analysis.
sys.path.insert(0, os.path.join(SPECPATH, 'src'))

# The repository-root shim is a plain module: when the analysis resolves the bare
# name it wins over the package in src/ (first match wins), so the bundle would
# carry the shim only and a frozen app would die at startup with
# ModuleNotFoundError. The shim exists for `python fuck_data_brokers.py` from a
# source download; drop it for the build so src/fuck_data_brokers/ is the only
# definition of the name.
_shim = os.path.join(SPECPATH, 'fuck_data_brokers.py')
if os.path.isfile(_shim):
    os.remove(_shim)

datas = [
    ('src/fuck_data_brokers/data', 'fuck_data_brokers/data'),
]
# The name "fuck_data_brokers" can resolve to the repository-root shim instead of
# the real package in src/, and a frozen build then carries the shim only - its
# self-substitution fails and the app dies at startup. List every package module
# explicitly so the whole package lands in the bundle.
hiddenimports = [
    'fuck_data_brokers',
    'fuck_data_brokers.__main__',
    'fuck_data_brokers.addresses',
    'fuck_data_brokers.cli',
    'fuck_data_brokers.clock',
    'fuck_data_brokers.commands',
    'fuck_data_brokers.errors',
    'fuck_data_brokers.formcheck',
    'fuck_data_brokers.inbound',
    'fuck_data_brokers.intro',
    'fuck_data_brokers.laws',
    'fuck_data_brokers.mcp_server',
    'fuck_data_brokers.menu',
    'fuck_data_brokers.outbound',
    'fuck_data_brokers.pages',
    'fuck_data_brokers.person',
    'fuck_data_brokers.prompts',
    'fuck_data_brokers.records',
    'fuck_data_brokers.registry',
    'fuck_data_brokers.replies',
    'fuck_data_brokers.roster',
    'fuck_data_brokers.storage',
    'fuck_data_brokers.templates',
    'fuck_data_brokers.tracker',
]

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
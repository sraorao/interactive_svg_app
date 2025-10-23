# -*- mode: python ; coding: utf-8 -*-

import os
import sys
from pathlib import Path

# Get the app directory (two levels up from this spec file)
spec_dir = Path(SPECPATH)
app_dir = spec_dir.parent
project_root = app_dir.parent

# Collect data files
# PyInstaller datas format: (source_path, destination_folder_in_bundle)
# For directories, PyInstaller will recursively copy contents
datas = []

# Add templates - copy all .j2 files
template_dir = app_dir / 'generator' / 'templates'
if template_dir.exists():
    for template_file in template_dir.glob('*.j2'):
        # Each file needs to be added individually
        datas.append((str(template_file), 'app/generator/templates'))

# Add assets - copy all .js files
assets_dir = app_dir / 'generator' / 'assets'
if assets_dir.exists():
    for asset_file in assets_dir.glob('*.js'):
        datas.append((str(asset_file), 'app/generator/assets'))

block_cipher = None

a = Analysis(
    [str(app_dir / 'gui.py')],
    pathex=[str(app_dir.parent)],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtWidgets',
        'PySide6.QtGui',
        'lxml.etree',
        'lxml._elementpath',
        'jinja2',
        'jinja2.ext',
        'cssselect',
        'app.generator.svg_io',
        'app.generator.link_builder',
        'app.generator.validate',
        'app.generator.render',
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

# Determine platform-specific settings
is_macos = sys.platform == 'darwin'
is_linux = sys.platform.startswith('linux')

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='InteractiveSVG',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Hide console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# For macOS, create an app bundle
if is_macos:
    app = BUNDLE(
        exe,
        name='InteractiveSVG.app',
        icon=None,
        bundle_identifier='com.interactivesvg.app',
        info_plist={
            'NSPrincipalClass': 'NSApplication',
            'NSHighResolutionCapable': 'True',
            'CFBundleShortVersionString': '1.0.0',
            'CFBundleVersion': '1.0.0',
            'CFBundleName': 'Interactive SVG Generator',
            'CFBundleDisplayName': 'Interactive SVG Generator',
        },
    )

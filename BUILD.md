# Build Instructions

Quick reference for building Interactive SVG Generator installers.

## Prerequisites

- Conda environment activated: `conda activate interactive_svg`
- All dependencies installed: `pip install -r requirements.txt`
- Tests passing: `pytest tests/`

## Build Process Overview

```
Source Code → PyInstaller → Executable → Platform Installer
```

## Quick Start

### macOS

```bash
# 1. Build application
./build.sh

# 2. Create DMG installer (optional)
./create_dmg.sh

# Output: dist/InteractiveSVG.app and dist/InteractiveSVG-1.0.0-macOS.dmg
```

### Linux (Ubuntu/Debian)

```bash
# 1. Build application
./build.sh

# 2. Create .deb package (optional)
./create_deb.sh

# Output: dist/InteractiveSVG and dist/interactive-svg-generator_1.0.0_amd64.deb
```

## Detailed Steps

### 1. Preparation

```bash
# Activate conda environment
conda activate interactive_svg

# Ensure you're in the project root
cd /path/to/interactive_svg_app

# Clean previous builds (optional)
rm -rf dist build app/packaging/dist app/packaging/build
```

### 2. Run Tests

```bash
pytest tests/ -v
```

All tests should pass before building.

### 3. Build Application

```bash
./build.sh
```

**What this does:**
1. Checks conda environment is active
2. Verifies all dependencies are installed
3. Runs pytest (optional, continues on failure)
4. Cleans previous builds
5. Runs PyInstaller with the spec file
6. Creates platform-specific output in `dist/`

**Build time:** ~2-5 minutes depending on your system

### 4. Test the Build

#### macOS
```bash
# Launch GUI
open dist/InteractiveSVG.app

# Test CLI
dist/InteractiveSVG.app/Contents/MacOS/InteractiveSVG --help
```

#### Linux
```bash
# Launch GUI
./dist/InteractiveSVG

# Test CLI
./dist/InteractiveSVG --help
```

### 5. Create Installer Package

#### macOS - Create DMG

```bash
./create_dmg.sh
```

**Creates:** `dist/InteractiveSVG-1.0.0-macOS.dmg`

**What's included:**
- InteractiveSVG.app
- Applications folder symlink (for drag-and-drop install)
- README.txt with installation instructions

**Test the DMG:**
```bash
open dist/InteractiveSVG-1.0.0-macOS.dmg
```

#### Linux - Create .deb Package

```bash
./create_deb.sh
```

**Creates:** `dist/interactive-svg-generator_1.0.0_amd64.deb`

**What's included:**
- Executable in `/usr/bin/interactive-svg-generator`
- Desktop entry in `/usr/share/applications/`
- Documentation in `/usr/share/doc/`

**Test the .deb:**
```bash
# Check package contents
dpkg -c dist/interactive-svg-generator_1.0.0_amd64.deb

# Install locally for testing
sudo dpkg -i dist/interactive-svg-generator_1.0.0_amd64.deb
```

## Build Artifacts

### macOS

```
dist/
├── InteractiveSVG.app/                    # Standalone app bundle
│   ├── Contents/
│   │   ├── MacOS/
│   │   │   └── InteractiveSVG             # Main executable
│   │   ├── Resources/
│   │   │   ├── generator/
│   │   │   │   ├── templates/             # Jinja2 templates
│   │   │   │   └── assets/                # JavaScript files
│   │   └── Info.plist
└── InteractiveSVG-1.0.0-macOS.dmg        # Installer (after create_dmg.sh)
```

### Linux

```
dist/
├── InteractiveSVG                         # Standalone executable
└── interactive-svg-generator_1.0.0_amd64.deb  # Installer (after create_deb.sh)
```

## Configuration

### Version Numbers

To change the version number, edit:

1. **PyInstaller spec** (`app/packaging/pyinstaller.spec`):
   ```python
   'CFBundleShortVersionString': '1.0.0',  # macOS
   ```

2. **DMG script** (`create_dmg.sh`):
   ```bash
   VERSION="1.0.0"
   ```

3. **Deb script** (`create_deb.sh`):
   ```bash
   VERSION="1.0.0"
   ```

### Application Name

To change the application name, edit:
- `pyinstaller.spec`: `name='YourAppName'`
- Build scripts: Update `APP_PATH`, `EXE_PATH`, etc.

### Bundle Assets

The PyInstaller spec automatically includes:
- `app/generator/templates/*.j2` → Jinja2 templates
- `app/generator/assets/*.js` → JavaScript libraries

To add more assets, edit `app/packaging/pyinstaller.spec`:
```python
# Add additional data files
datas.append(('path/to/source', 'path/in/bundle'))
```

## Troubleshooting

### Build fails with "ModuleNotFoundError"

**Problem:** PyInstaller can't find a module

**Solution:** Add to `hiddenimports` in `pyinstaller.spec`:
```python
hiddenimports=[
    'your.missing.module',
    # ... existing imports
],
```

### Templates not found in built app

**Problem:** Jinja2 templates or JS assets not included

**Solution:** Verify in `pyinstaller.spec`:
```python
for template_file in template_dir.glob('*.j2'):
    datas.append((str(template_file), 'generator/templates'))
```

### macOS app won't open (damaged)

**Problem:** Gatekeeper blocks unsigned app

**Solution:**
```bash
# Remove quarantine attribute
xattr -cr dist/InteractiveSVG.app

# Or sign the app (requires Apple Developer account)
codesign --force --deep --sign - dist/InteractiveSVG.app
```

### Linux executable: "error while loading shared libraries"

**Problem:** Missing system libraries

**Solution:**
```bash
# Check what's missing
ldd dist/InteractiveSVG

# Install missing libraries (Ubuntu/Debian)
sudo apt-get install libglib2.0-0 libgl1-mesa-glx
```

### DMG creation fails

**Problem:** `hdiutil` errors

**Solution:**
- Ensure you're on macOS
- Clean up: `rm -rf dmg_staging`
- Check disk space: `df -h`

### .deb creation fails

**Problem:** `dpkg-deb` errors

**Solution:**
- Ensure you're on Linux with dpkg installed
- Clean up: `rm -rf deb_build`
- Install dpkg tools: `sudo apt-get install dpkg-dev`

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Build Installers

on:
  push:
    tags:
      - 'v*'

jobs:
  build-macos:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v2
      - uses: conda-incubator/setup-miniconda@v2
        with:
          environment-file: environment.yml
          activate-environment: interactive_svg
      - run: ./build.sh
      - run: ./create_dmg.sh
      - uses: actions/upload-artifact@v2
        with:
          name: macos-installer
          path: dist/*.dmg

  build-linux:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: conda-incubator/setup-miniconda@v2
        with:
          environment-file: environment.yml
          activate-environment: interactive_svg
      - run: ./build.sh
      - run: ./create_deb.sh
      - uses: actions/upload-artifact@v2
        with:
          name: linux-installer
          path: dist/*.deb
```

## Performance Tips

### Faster Builds

1. **Disable UPX compression** (faster but larger executable):
   ```python
   upx=False,  # in pyinstaller.spec
   ```

2. **Use PyInstaller cache**:
   ```bash
   # Builds will be faster after the first run
   pyinstaller --clean app/packaging/pyinstaller.spec  # First time
   pyinstaller app/packaging/pyinstaller.spec           # Subsequent builds
   ```

3. **Parallel test execution**:
   ```bash
   pytest tests/ -n auto  # Requires pytest-xdist
   ```

### Smaller Executables

1. **Enable UPX compression** (already default):
   ```python
   upx=True,
   ```

2. **Exclude unnecessary modules**:
   ```python
   excludes=['tkinter', 'matplotlib', 'numpy'],  # If not needed
   ```

3. **Strip debug symbols** (Linux):
   ```python
   strip=True,
   ```

## Release Checklist

Before creating a release:

- [ ] All tests pass (`pytest tests/`)
- [ ] Version numbers updated in all scripts
- [ ] CHANGELOG.md updated
- [ ] Documentation reviewed
- [ ] Build works on target platform
- [ ] Installer tested on clean system
- [ ] Application launches and works correctly
- [ ] CLI commands tested
- [ ] Sample files tested (examples/)

## Support

For build issues:
1. Check [INSTALL.md](INSTALL.md) troubleshooting section
2. Review [CLAUDE.md](CLAUDE.md) for technical details
3. Check PyInstaller logs in `build/` directory
4. Search GitHub issues or create a new one

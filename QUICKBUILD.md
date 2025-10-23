# Quick Build Guide

**Goal:** Build Interactive SVG Generator in 5 minutes or less.

## Prerequisites Check

```bash
# Check Python version (need 3.10+)
python --version

# Check if conda is installed
conda --version

# Check if you're in the project directory
ls -1 build.sh create_dmg.sh create_deb.sh
```

If any of these fail, see [INSTALL.md](INSTALL.md) for setup instructions.

## One-Time Setup (First Build Only)

```bash
# 1. Create conda environment
conda create -n interactive_svg python=3.10 -y

# 2. Activate environment
conda activate interactive_svg

# 3. Install dependencies
pip install -r requirements.txt
```

## Build (Every Time)

```bash
# 1. Activate environment
conda activate interactive_svg

# 2. Build application
./build.sh
```

**Done!** Your application is in `dist/`

## Test It

### macOS
```bash
open dist/InteractiveSVG.app
```

### Linux
```bash
./dist/InteractiveSVG
```

## Create Installer (Optional)

### macOS - Create .dmg
```bash
./create_dmg.sh
# Output: dist/InteractiveSVG-1.0.0-macOS.dmg
```

### Linux - Create .deb
```bash
./create_deb.sh
# Output: dist/interactive-svg-generator_1.0.0_amd64.deb
```

## Common Issues

### "Conda environment not activated"
```bash
conda activate interactive_svg
```

### "Permission denied"
```bash
chmod +x build.sh create_dmg.sh create_deb.sh
```

### "Tests failed"
The build continues anyway, but you should fix the tests:
```bash
pytest tests/ -v
```

### "PyInstaller not found"
```bash
pip install pyinstaller
```

## What Gets Built?

### macOS
- **Application Bundle**: `dist/InteractiveSVG.app`
  - Double-click to run GUI
  - CLI: `dist/InteractiveSVG.app/Contents/MacOS/InteractiveSVG --help`
- **DMG Installer**: `dist/InteractiveSVG-1.0.0-macOS.dmg` (after `./create_dmg.sh`)

### Linux
- **Executable**: `dist/InteractiveSVG`
  - GUI: `./dist/InteractiveSVG`
  - CLI: `./dist/InteractiveSVG --help`
- **.deb Package**: `dist/interactive-svg-generator_1.0.0_amd64.deb` (after `./create_deb.sh`)

## Full Documentation

- **For Users**: [INSTALL.md](INSTALL.md) - How to install the app
- **For Developers**: [BUILD.md](BUILD.md) - Detailed build instructions
- **For Coding**: [CLAUDE.md](CLAUDE.md) - Development guide

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│ QUICK BUILD COMMANDS                                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Setup (once):                                              │
│    conda create -n interactive_svg python=3.10 -y           │
│    conda activate interactive_svg                           │
│    pip install -r requirements.txt                          │
│                                                             │
│  Build (always):                                            │
│    conda activate interactive_svg                           │
│    ./build.sh                                               │
│                                                             │
│  Test:                                                      │
│    macOS:  open dist/InteractiveSVG.app                     │
│    Linux:  ./dist/InteractiveSVG                            │
│                                                             │
│  Create Installer:                                          │
│    macOS:  ./create_dmg.sh                                  │
│    Linux:  ./create_deb.sh                                  │
│                                                             │
│  Run Tests:                                                 │
│    pytest tests/ -v                                         │
│                                                             │
│  Clean Build:                                               │
│    rm -rf dist build app/packaging/dist app/packaging/build│
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Need Help?

1. Read the error message carefully
2. Check [BUILD.md](BUILD.md) troubleshooting section
3. Ensure conda environment is active: `conda activate interactive_svg`
4. Try cleaning and rebuilding:
   ```bash
   rm -rf dist build app/packaging/dist app/packaging/build
   ./build.sh
   ```
5. Check [INSTALL.md](INSTALL.md) for platform-specific issues

## Success Checklist

After building, verify:

- [ ] No error messages during build
- [ ] `dist/InteractiveSVG.app` (macOS) or `dist/InteractiveSVG` (Linux) exists
- [ ] Application launches without errors
- [ ] GUI window appears
- [ ] Can select SVG file
- [ ] Can generate output HTML
- [ ] CLI `--help` works

If all checked, you're ready to distribute! 🎉

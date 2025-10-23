# Installation Guide

This guide covers installation options for Interactive SVG Generator on macOS and Linux (Ubuntu/Debian).

## Table of Contents

- [Pre-built Installers](#pre-built-installers)
  - [macOS](#macos)
  - [Linux (Ubuntu/Debian)](#linux-ubuntudebian)
- [Building from Source](#building-from-source)
  - [Prerequisites](#prerequisites)
  - [Build Steps](#build-steps)
- [Running the Application](#running-the-application)
- [Troubleshooting](#troubleshooting)

---

## Pre-built Installers

### macOS

#### Download and Install

1. **Download** the latest `.dmg` file from the releases page
2. **Open** the `.dmg` file by double-clicking it
3. **Drag** the `InteractiveSVG.app` to the `Applications` folder
4. **Launch** from Applications or Spotlight (Cmd+Space, type "Interactive SVG")

#### First Launch (Security Settings)

macOS may block the app because it's not from the App Store:

1. Try to open the app normally
2. If blocked, open **System Preferences** > **Security & Privacy**
3. Click **"Open Anyway"** to allow the app
4. Confirm by clicking **"Open"**

Alternatively, you can right-click the app and select "Open" to bypass Gatekeeper.

#### Command Line Usage

To use the CLI from Terminal:

```bash
# Add to your PATH or create an alias
alias interactive-svg='/Applications/InteractiveSVG.app/Contents/MacOS/InteractiveSVG'

# Or run directly
/Applications/InteractiveSVG.app/Contents/MacOS/InteractiveSVG --help
```

#### Uninstallation

Simply drag `InteractiveSVG.app` from Applications to Trash.

---

### Linux (Ubuntu/Debian)

#### Download and Install

1. **Download** the latest `.deb` file from the releases page

2. **Install** using dpkg:
   ```bash
   sudo dpkg -i interactive-svg-generator_1.0.0_amd64.deb
   ```

3. **Fix dependencies** if needed:
   ```bash
   sudo apt-get install -f
   ```

#### Alternative: Install with apt

```bash
# Install the .deb file with apt to handle dependencies automatically
sudo apt install ./interactive-svg-generator_1.0.0_amd64.deb
```

#### Launching the Application

After installation:

- **GUI**: Launch from your application menu or run:
  ```bash
  interactive-svg-generator
  ```

- **CLI**: The same command works for CLI usage:
  ```bash
  interactive-svg-generator --help
  interactive-svg-generator --svg input.svg --json links.json --out output
  ```

#### Uninstallation

```bash
sudo apt-get remove interactive-svg-generator
```

---

## Building from Source

### Prerequisites

#### Required Software

- **Python 3.10+**
- **Conda** or **Miniconda**
- **Git**

#### macOS Additional Requirements

- **Xcode Command Line Tools**:
  ```bash
  xcode-select --install
  ```

#### Linux Additional Requirements

- **Build essentials**:
  ```bash
  sudo apt-get update
  sudo apt-get install build-essential python3-dev
  ```

### Build Steps

#### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/interactive_svg_app.git
cd interactive_svg_app
```

#### 2. Create Conda Environment

```bash
# Create environment
conda create -n interactive_svg python=3.10 -y

# Activate environment
conda activate interactive_svg
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 4. Run Tests (Optional but Recommended)

```bash
pytest tests/ -v
```

#### 5. Build the Application

```bash
# Make sure conda environment is active
conda activate interactive_svg

# Run the build script
./build.sh
```

The build script will:
- Run tests
- Build the application with PyInstaller
- Create the appropriate package for your platform

**Build output:**
- **macOS**: `dist/InteractiveSVG.app`
- **Linux**: `dist/InteractiveSVG`

#### 6. Create Installer (Optional)

##### macOS - Create DMG

```bash
./create_dmg.sh
```

Output: `dist/InteractiveSVG-1.0.0-macOS.dmg`

##### Linux - Create .deb Package

```bash
./create_deb.sh
```

Output: `dist/interactive-svg-generator_1.0.0_amd64.deb`

---

## Running the Application

### GUI Mode

#### macOS
```bash
# From Applications
open /Applications/InteractiveSVG.app

# From Terminal
open dist/InteractiveSVG.app
```

#### Linux
```bash
# If installed via .deb
interactive-svg-generator

# If built from source
./dist/InteractiveSVG
```

#### From Source (Development)
```bash
conda activate interactive_svg
python -m app.gui
```

### CLI Mode

#### Basic Usage

```bash
interactive-svg-generator --svg input.svg --json links.json --out output_dir --variants static,d3
```

#### With All Options

```bash
interactive-svg-generator \
  --svg input.svg \
  --json links.json \
  --out output_dir \
  --variants static,d3,vue \
  --interaction-mode two-way \
  --persist \
  --zoom-click \
  --zoom-wheel \
  --dim-others \
  --highlight-style outline_brightness \
  --a11y \
  --legend "**Figure 1**: Description here"
```

#### CLI Options

| Option | Description |
|--------|-------------|
| `--svg PATH` | Input SVG file (required) |
| `--json PATH` | JSON mapping file (optional) |
| `--out PATH` | Output directory (required) |
| `--variants LIST` | Comma-separated: static,d3,vue |
| `--interaction-mode MODE` | one-way, two-way, or multi-way |
| `--persist` | Toggle highlight on click |
| `--zoom-click` | Zoom to selection on click |
| `--zoom-wheel` | Enable wheel/drag zoom |
| `--dim-others` | Dim non-highlighted elements |
| `--highlight-style STYLE` | outline or outline_brightness |
| `--a11y` | Add accessibility attributes |
| `--legend TEXT` | Figure legend (text or file path) |
| `--match MODE` | Source match mode: auto, id, selector |
| `--no-report` | Skip validation report |
| `--verbose` | Verbose output |

---

## Troubleshooting

### macOS

#### "App is damaged and can't be opened"

This happens when Gatekeeper blocks unsigned apps:

```bash
# Remove quarantine attribute
xattr -cr /Applications/InteractiveSVG.app
```

#### "App can't be opened because Apple cannot check it for malicious software"

1. Right-click the app and select "Open"
2. Click "Open" in the dialog
3. Or use System Preferences > Security & Privacy > "Open Anyway"

#### Permission denied when running from Terminal

```bash
chmod +x /Applications/InteractiveSVG.app/Contents/MacOS/InteractiveSVG
```

### Linux

#### Missing dependencies

If you get errors about missing libraries:

```bash
# Check what's missing
ldd dist/InteractiveSVG

# Install common dependencies
sudo apt-get install libglib2.0-0 libgl1-mesa-glx libxkbcommon-x11-0 libdbus-1-3
```

#### Desktop entry not showing

```bash
# Update desktop database
update-desktop-database ~/.local/share/applications/
```

#### Permission denied

```bash
chmod +x dist/InteractiveSVG
# or for installed version
chmod +x /usr/bin/interactive-svg-generator
```

### Build Issues

#### PyInstaller fails with import errors

Make sure all hidden imports are in the spec file:

```bash
# Check if modules can be imported
python -c "import PySide6; import lxml; import jinja2; print('OK')"
```

#### Templates or assets not found

Verify the data files are included:

```bash
# For macOS app bundle
ls -R dist/InteractiveSVG.app/Contents/Resources/

# For Linux
./dist/InteractiveSVG --help
```

### Runtime Issues

#### "No module named 'app'"

This means you're trying to run the source files. Either:
- Activate conda environment: `conda activate interactive_svg`
- Or use the built executable from `dist/`

#### Template rendering fails

Check that all assets are included:
- Templates: `generator/templates/*.j2`
- Assets: `generator/assets/*.js`

#### SVG file won't load

- Ensure the file is valid XML/SVG
- Check file permissions (must be readable)
- Try opening in a browser first to verify validity

---

## Getting Help

If you encounter issues not covered here:

1. **Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Comprehensive troubleshooting guide
2. Run the diagnostic script: `./diagnose_app.sh`
3. Check the [README.md](README.md) for usage examples
4. Review [CLAUDE.md](CLAUDE.md) for technical details
5. Search or create an issue on GitHub
6. Run with `--verbose` flag for detailed error messages

---

## System Requirements

### macOS
- macOS 10.13 (High Sierra) or later
- 64-bit Intel or Apple Silicon (M1/M2)
- ~100 MB disk space

### Linux (Ubuntu/Debian)
- Ubuntu 18.04 LTS or later
- Debian 10 (Buster) or later
- 64-bit x86_64 architecture
- ~100 MB disk space

### Dependencies (Included in Installers)
- Python 3.10+ (embedded)
- PySide6 (Qt 6)
- lxml
- Jinja2
- All JavaScript libraries (D3, Vue3, svg-pan-zoom)

# Troubleshooting Guide

This guide helps diagnose and fix common issues with Interactive SVG Generator.

## Table of Contents

- [App Won't Open or Closes Immediately](#app-wont-open-or-closes-immediately)
- [Build Issues](#build-issues)
- [Runtime Errors](#runtime-errors)
- [Resource Not Found Errors](#resource-not-found-errors)
- [Platform-Specific Issues](#platform-specific-issues)

---

## App Won't Open or Closes Immediately

### Symptom
- DMG opens but app closes immediately when launched
- No error message visible
- App appears briefly in Dock then disappears

### Diagnosis

Run the diagnostic script:
```bash
./diagnose_app.sh
```

Or check manually:
```bash
# Run the executable directly to see errors
dist/InteractiveSVG.app/Contents/MacOS/InteractiveSVG

# Check Console.app for crash logs
# Open Console.app and filter for "InteractiveSVG"
```

### Common Causes and Fixes

#### 1. **Import Errors** (Module not found)

**Symptoms:**
```
ImportError: attempted relative import with no known parent package
ImportError: No module named 'app.generator'
```

**Cause:** Relative imports don't work with PyInstaller's frozen executables.

**Fix:** Use try/except for imports (already fixed in current version):
```python
try:
    from .generator import svg_io
except ImportError:
    from app.generator import svg_io
```

#### 2. **Missing Resources** (Templates/Assets not found)

**Symptoms:**
```
FileNotFoundError: [Errno 2] No such file or directory: '.../templates/static.html.j2'
jinja2.exceptions.TemplateNotFound: static.html.j2
```

**Cause:** Template and asset files not included in bundle.

**Fix:** Ensure `pyinstaller.spec` includes data files correctly:
```python
# In pyinstaller.spec
datas = []
template_dir = app_dir / 'generator' / 'templates'
if template_dir.exists():
    for template_file in template_dir.glob('*.j2'):
        datas.append((str(template_file), 'app/generator/templates'))
```

And use `_get_resource_path()` in code:
```python
def _get_resource_path(relative_path: str) -> Path:
    try:
        base_path = Path(sys._MEIPASS)  # PyInstaller temp folder
    except AttributeError:
        base_path = Path(__file__).parent.parent
    return base_path / relative_path
```

#### 3. **macOS Gatekeeper Blocking App**

**Symptoms:**
```
"InteractiveSVG.app" is damaged and can't be opened
"InteractiveSVG.app" can't be opened because Apple cannot check it for malicious software
```

**Fix:**
```bash
# Remove quarantine attribute
xattr -cr dist/InteractiveSVG.app

# Or right-click app, select "Open", then click "Open" in dialog
```

#### 4. **Code Signature Issues**

**Symptoms:**
```
Code signature invalid
Application bundle is invalid
```

**Fix:**
```bash
# Re-sign the app (adhoc signature for development)
codesign --force --deep --sign - dist/InteractiveSVG.app

# Verify signature
codesign -dv dist/InteractiveSVG.app
```

---

## Build Issues

### PyInstaller Fails with "Module not found"

**Symptoms:**
```
ModuleNotFoundError: No module named 'PySide6'
ImportError: No module named 'lxml'
```

**Fix:**
```bash
# Ensure conda environment is active
conda activate interactive_svg

# Reinstall dependencies
pip install -r requirements.txt

# Verify installation
python -c "import PySide6, lxml, jinja2; print('OK')"
```

### Build Succeeds but App is Huge (>100MB)

**Cause:** PyInstaller includes many unnecessary modules.

**Fix:** Add exclusions to `pyinstaller.spec`:
```python
excludes=['tkinter', 'matplotlib', 'numpy', 'scipy', 'pandas'],
```

### Templates/Assets Not in Bundle

**Diagnosis:**
```bash
# Check if resources are bundled
find dist/InteractiveSVG.app -name "*.j2"
find dist/InteractiveSVG.app -name "d3.min.js"
```

**Important:** With onefile mode, resources are INSIDE the executable, not in Resources folder. They're extracted at runtime to `sys._MEIPASS`.

To verify they're included:
```bash
# Run with debug to see extraction
dist/InteractiveSVG.app/Contents/MacOS/InteractiveSVG 2>&1 | head
```

---

## Runtime Errors

### "Template Not Found" Error

**Symptoms:**
```
jinja2.exceptions.TemplateNotFound: static.html.j2
```

**Fix:**
1. Check `render.py` uses `_get_resource_path()`:
```python
template_dir = _get_resource_path('app/generator/templates')
```

2. Rebuild the app:
```bash
./build.sh
```

### "No module named 'cssselect'"

**Symptoms:**
```
ModuleNotFoundError: No module named 'cssselect'
```

**Fix:** Add to `pyinstaller.spec` hidden imports:
```python
hiddenimports=[
    ...
    'cssselect',
],
```

### GUI Opens but Buttons Don't Work

**Symptoms:**
- App opens successfully
- Can't select files or create output
- No error messages

**Diagnosis:**
```bash
# Run from terminal to see errors
dist/InteractiveSVG.app/Contents/MacOS/InteractiveSVG
```

**Common causes:**
1. File permissions - ensure app has access to folders
2. Missing Qt plugins - check PySide6 installation
3. Signal/slot connections - check gui.py for connection errors

---

## Resource Not Found Errors

### Understanding PyInstaller Resource Paths

When your app is frozen by PyInstaller:

1. **Development** (`python -m app.gui`):
   - Resources at: `app/generator/templates/`
   - Accessed via: `Path(__file__).parent / 'templates'`

2. **Frozen (PyInstaller)**:
   - Resources extracted to: `sys._MEIPASS/app/generator/templates/`
   - Must use: `Path(sys._MEIPASS) / 'app/generator/templates'`

**Solution:** Always use the helper function:
```python
def _get_resource_path(relative_path: str) -> Path:
    try:
        return Path(sys._MEIPASS) / relative_path
    except AttributeError:
        return Path(__file__).parent.parent / relative_path
```

### Debugging Resource Paths

Add temporary debug output:
```python
import sys
print(f"_MEIPASS: {getattr(sys, '_MEIPASS', 'Not set')}")
print(f"Template dir: {template_dir}")
print(f"Exists: {template_dir.exists()}")
if template_dir.exists():
    print(f"Contents: {list(template_dir.iterdir())}")
```

---

## Platform-Specific Issues

### macOS

#### App Won't Open from DMG

**Cause:** Running directly from mounted DMG volume.

**Fix:** Copy app to Applications or Desktop first.

#### "Operation not permitted" when accessing files

**Cause:** macOS sandbox/permissions.

**Fix:** Grant Full Disk Access:
1. System Preferences > Security & Privacy > Privacy
2. Full Disk Access
3. Add InteractiveSVG.app

#### App opens then closes with no error

**Diagnosis:**
```bash
# Check crash logs
ls -lt ~/Library/Logs/DiagnosticReports/ | grep InteractiveSVG | head -5

# View latest crash log
cat ~/Library/Logs/DiagnosticReports/InteractiveSVG*.crash
```

### Linux

#### "error while loading shared libraries"

**Symptoms:**
```
error while loading shared libraries: libGL.so.1: cannot open shared object file
```

**Fix:**
```bash
# Install missing libraries
sudo apt-get install libgl1-mesa-glx libglib2.0-0 libxkbcommon-x11-0 libdbus-1-3

# Check what's missing
ldd dist/InteractiveSVG
```

#### App won't run on different Linux distribution

**Cause:** Built on Ubuntu but running on different distro.

**Solution:** Build on oldest supported distro (e.g., Ubuntu 18.04) or use static linking.

---

## Diagnostic Tools

### diagnose_app.sh Script

We provide a diagnostic script that checks:
- App bundle structure
- Executable permissions
- Resource inclusion (note: with onefile, resources are in executable)
- Code signature
- Common issues

Run it:
```bash
./diagnose_app.sh
```

### Manual Diagnostics

#### Check App Structure
```bash
ls -R dist/InteractiveSVG.app/Contents/
```

#### Test Executable Directly
```bash
dist/InteractiveSVG.app/Contents/MacOS/InteractiveSVG
```

#### Check for Python in Bundle
```bash
find dist/InteractiveSVG.app -name "Python" -o -name "python3*"
```

#### Verify Data Files Are Included
```bash
# They won't be in Resources with onefile mode!
# They're inside the executable, extracted to sys._MEIPASS at runtime
strings dist/InteractiveSVG.app/Contents/MacOS/InteractiveSVG | grep -i "static.html.j2"
```

---

## Getting More Help

If none of these solutions work:

1. **Collect diagnostic information:**
   ```bash
   ./diagnose_app.sh > diagnostic_output.txt
   dist/InteractiveSVG.app/Contents/MacOS/InteractiveSVG 2>&1 > runtime_output.txt
   ```

2. **Check build logs:**
   ```bash
   # PyInstaller warnings
   cat app/packaging/build/pyinstaller/warn-pyinstaller.txt
   ```

3. **Report the issue** with:
   - Output from diagnostic script
   - Runtime error messages
   - macOS version / Linux distribution
   - Steps to reproduce

4. **Consult documentation:**
   - [BUILD.md](BUILD.md) - Build process details
   - [INSTALL.md](INSTALL.md) - Installation instructions
   - [CLAUDE.md](CLAUDE.md) - Technical architecture

---

## Common Workflow for Fixing Issues

1. **Identify the error:**
   ```bash
   dist/InteractiveSVG.app/Contents/MacOS/InteractiveSVG 2>&1 | tee error.log
   ```

2. **Clean and rebuild:**
   ```bash
   rm -rf dist build app/packaging/dist app/packaging/build
   ./build.sh
   ```

3. **Test immediately:**
   ```bash
   open dist/InteractiveSVG.app
   ```

4. **If still failing, check logs:**
   ```bash
   # macOS
   cat ~/Library/Logs/DiagnosticReports/InteractiveSVG*.crash

   # Or use Console.app and filter for "InteractiveSVG"
   ```

5. **Verify environment:**
   ```bash
   conda activate interactive_svg
   python -c "import sys; print(sys.prefix)"
   python -c "import PySide6, lxml, jinja2; print('All imports OK')"
   ```

---

## Prevention

### Before Building

- [ ] Conda environment activated
- [ ] All dependencies installed: `pip install -r requirements.txt`
- [ ] Tests passing: `pytest tests/`
- [ ] Development mode works: `python -m app.gui`

### After Building

- [ ] App opens without crashing
- [ ] Can select SVG file
- [ ] Can generate HTML output
- [ ] Output HTML works in browser
- [ ] No errors in Console.app (macOS)

### Before Distributing

- [ ] Test on clean system (VM or different machine)
- [ ] Test DMG installation process
- [ ] Verify code signature: `codesign -dv dist/InteractiveSVG.app`
- [ ] Check file size is reasonable (<100MB)
- [ ] Test all features (file selection, generation, legend, etc.)

---

## Quick Reference: Error Messages

| Error Message | Most Likely Cause | Quick Fix |
|--------------|-------------------|-----------|
| `ImportError: attempted relative import` | Relative imports in frozen app | Use try/except for imports |
| `jinja2.exceptions.TemplateNotFound` | Templates not bundled | Check `pyinstaller.spec` datas |
| `App is damaged and can't be opened` | macOS Gatekeeper | `xattr -cr dist/InteractiveSVG.app` |
| `error while loading shared libraries` | Missing system libs (Linux) | Install with apt-get |
| `Module not found during build` | Missing dependency | `pip install <module>` |
| `No such file or directory: templates/` | Wrong resource path | Use `_get_resource_path()` helper |
| App closes immediately | Check Console.app or terminal output | Run executable directly |

---

For more information, see:
- [INSTALL.md](INSTALL.md) - Installation guide
- [BUILD.md](BUILD.md) - Build instructions
- [README.md](README.md) - General documentation

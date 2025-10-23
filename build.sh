#!/bin/bash
# Build script for Interactive SVG Generator
# Supports macOS and Linux (Ubuntu/Debian)

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Detect OS
OS=$(uname -s)
ARCH=$(uname -m)

echo -e "${GREEN}Interactive SVG Generator - Build Script${NC}"
echo "========================================="
echo "OS: $OS"
echo "Architecture: $ARCH"
echo ""

# Check if conda environment is active
if [[ -z "$CONDA_DEFAULT_ENV" ]]; then
    echo -e "${RED}Error: Conda environment not activated${NC}"
    echo "Please run: conda activate interactive_svg"
    exit 1
fi

echo -e "${GREEN}Conda environment: $CONDA_DEFAULT_ENV${NC}"
echo ""

# Check required Python packages
echo "Checking dependencies..."
python -c "import PySide6" 2>/dev/null || { echo -e "${RED}PySide6 not found${NC}"; exit 1; }
python -c "import lxml" 2>/dev/null || { echo -e "${RED}lxml not found${NC}"; exit 1; }
python -c "import jinja2" 2>/dev/null || { echo -e "${RED}jinja2 not found${NC}"; exit 1; }
python -c "import PyInstaller" 2>/dev/null || { echo -e "${RED}PyInstaller not found${NC}"; exit 1; }
echo -e "${GREEN}All dependencies found${NC}"
echo ""

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf dist build *.spec
rm -rf app/packaging/dist app/packaging/build
echo -e "${GREEN}Clean complete${NC}"
echo ""

# Run tests
echo "Running tests..."
if pytest tests/ -v; then
    echo -e "${GREEN}All tests passed${NC}"
else
    echo -e "${YELLOW}Warning: Some tests failed, but continuing build...${NC}"
fi
echo ""

# Build with PyInstaller
echo "Building application with PyInstaller..."
cd app/packaging
pyinstaller pyinstaller.spec

if [ $? -eq 0 ]; then
    echo -e "${GREEN}Build successful!${NC}"
else
    echo -e "${RED}Build failed!${NC}"
    exit 1
fi

cd ../..

# Platform-specific packaging
if [[ "$OS" == "Darwin" ]]; then
    echo ""
    echo "=== macOS Build ==="

    APP_PATH="app/packaging/dist/InteractiveSVG.app"

    if [ -d "$APP_PATH" ]; then
        echo -e "${GREEN}Application bundle created: $APP_PATH${NC}"

        # Copy to dist directory
        mkdir -p dist
        cp -R "$APP_PATH" dist/

        # Show app info
        echo ""
        echo "Application Information:"
        du -sh dist/InteractiveSVG.app

        echo ""
        echo -e "${GREEN}Build complete!${NC}"
        echo "Application location: $(pwd)/dist/InteractiveSVG.app"
        echo ""
        echo "To create a DMG installer, run:"
        echo "  ./create_dmg.sh"
    else
        echo -e "${RED}Error: Application bundle not found${NC}"
        exit 1
    fi

elif [[ "$OS" == "Linux" ]]; then
    echo ""
    echo "=== Linux Build ==="

    EXE_PATH="app/packaging/dist/InteractiveSVG"

    if [ -f "$EXE_PATH" ]; then
        echo -e "${GREEN}Executable created: $EXE_PATH${NC}"

        # Copy to dist directory
        mkdir -p dist
        cp "$EXE_PATH" dist/
        chmod +x dist/InteractiveSVG

        # Show file info
        echo ""
        echo "Executable Information:"
        ls -lh dist/InteractiveSVG
        du -sh dist/InteractiveSVG

        echo ""
        echo -e "${GREEN}Build complete!${NC}"
        echo "Executable location: $(pwd)/dist/InteractiveSVG"
        echo ""
        echo "To create a .deb package, run:"
        echo "  ./create_deb.sh"
    else
        echo -e "${RED}Error: Executable not found${NC}"
        exit 1
    fi
else
    echo -e "${RED}Unsupported OS: $OS${NC}"
    exit 1
fi

echo ""
echo "=== Testing the built application ==="
echo "You can test the application by running:"
if [[ "$OS" == "Darwin" ]]; then
    echo "  open dist/InteractiveSVG.app"
elif [[ "$OS" == "Linux" ]]; then
    echo "  ./dist/InteractiveSVG"
fi

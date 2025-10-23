#!/bin/bash
# Create macOS DMG installer for Interactive SVG Generator

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Creating macOS DMG Installer${NC}"
echo "================================"
echo ""

# Check if we're on macOS
if [[ "$(uname -s)" != "Darwin" ]]; then
    echo -e "${RED}Error: This script only runs on macOS${NC}"
    exit 1
fi

# Check if app exists
APP_PATH="dist/InteractiveSVG.app"
if [ ! -d "$APP_PATH" ]; then
    echo -e "${RED}Error: Application not found at $APP_PATH${NC}"
    echo "Please run ./build.sh first"
    exit 1
fi

# Version info
VERSION="1.0.0"
DMG_NAME="InteractiveSVG-${VERSION}-macOS"
VOLUME_NAME="Interactive SVG Generator"

# Create temporary DMG staging directory
STAGING_DIR="dmg_staging"
rm -rf "$STAGING_DIR"
mkdir -p "$STAGING_DIR"

echo "Copying application to staging directory..."
cp -R "$APP_PATH" "$STAGING_DIR/"

# Create Applications symlink
echo "Creating Applications symlink..."
ln -s /Applications "$STAGING_DIR/Applications"

# Create a README file for the DMG
cat > "$STAGING_DIR/README.txt" << 'EOF'
Interactive SVG Generator
=========================

Installation Instructions:
1. Drag "InteractiveSVG.app" to the "Applications" folder
2. Open from Applications or Spotlight
3. If macOS blocks the app (security warning):
   - Open System Preferences > Security & Privacy
   - Click "Open Anyway" to allow the app

Usage:
- GUI Mode: Open the application from Applications
- CLI Mode: Use from Terminal:
  /Applications/InteractiveSVG.app/Contents/MacOS/InteractiveSVG --help

For more information, visit:
https://github.com/yourusername/interactive_svg_app

Version: 1.0.0
EOF

# Remove any existing DMG
rm -f "dist/${DMG_NAME}.dmg"

echo "Creating DMG..."

# Create DMG using hdiutil
hdiutil create -volname "$VOLUME_NAME" \
    -srcfolder "$STAGING_DIR" \
    -ov -format UDZO \
    -fs HFS+ \
    "dist/${DMG_NAME}.dmg"

# Clean up staging directory
rm -rf "$STAGING_DIR"

if [ -f "dist/${DMG_NAME}.dmg" ]; then
    echo ""
    echo -e "${GREEN}DMG created successfully!${NC}"
    echo "Location: $(pwd)/dist/${DMG_NAME}.dmg"
    echo "Size: $(du -h "dist/${DMG_NAME}.dmg" | cut -f1)"
    echo ""
    echo "You can now distribute this DMG file to users."
    echo "To test, run: open dist/${DMG_NAME}.dmg"
else
    echo -e "${RED}Error: DMG creation failed${NC}"
    exit 1
fi

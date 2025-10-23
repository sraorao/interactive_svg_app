#!/bin/bash
# Create Debian/Ubuntu .deb package for Interactive SVG Generator

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Creating Linux .deb Package${NC}"
echo "============================"
echo ""

# Check if we're on Linux
if [[ "$(uname -s)" != "Linux" ]]; then
    echo -e "${RED}Error: This script only runs on Linux${NC}"
    exit 1
fi

# Check if executable exists
EXE_PATH="dist/InteractiveSVG"
if [ ! -f "$EXE_PATH" ]; then
    echo -e "${RED}Error: Executable not found at $EXE_PATH${NC}"
    echo "Please run ./build.sh first"
    exit 1
fi

# Version and package info
VERSION="1.0.0"
ARCH=$(dpkg --print-architecture 2>/dev/null || echo "amd64")
PACKAGE_NAME="interactive-svg-generator"
DEB_NAME="${PACKAGE_NAME}_${VERSION}_${ARCH}"

# Create package directory structure
DEB_DIR="deb_build/${DEB_NAME}"
rm -rf deb_build
mkdir -p "$DEB_DIR"

# Create directory structure
mkdir -p "$DEB_DIR/usr/bin"
mkdir -p "$DEB_DIR/usr/share/applications"
mkdir -p "$DEB_DIR/usr/share/pixmaps"
mkdir -p "$DEB_DIR/usr/share/doc/$PACKAGE_NAME"
mkdir -p "$DEB_DIR/DEBIAN"

echo "Copying executable..."
cp "$EXE_PATH" "$DEB_DIR/usr/bin/interactive-svg-generator"
chmod 755 "$DEB_DIR/usr/bin/interactive-svg-generator"

# Create desktop entry
echo "Creating desktop entry..."
cat > "$DEB_DIR/usr/share/applications/interactive-svg-generator.desktop" << 'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=Interactive SVG Generator
Comment=Convert SVG files into interactive HTML visualizations
Exec=interactive-svg-generator
Terminal=false
Categories=Graphics;VectorGraphics;Utility;
Keywords=svg;html;interactive;visualization;
EOF

# Create a simple icon (placeholder text file)
# In a real deployment, you'd add a PNG icon here
echo "Creating icon placeholder..."
cat > "$DEB_DIR/usr/share/pixmaps/interactive-svg-generator.png" << 'EOF'
# Placeholder - Replace with actual PNG icon
# Icon should be 48x48 or 64x64 pixels
EOF

# Create copyright file
echo "Creating copyright file..."
cat > "$DEB_DIR/usr/share/doc/$PACKAGE_NAME/copyright" << 'EOF'
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: Interactive SVG Generator
Source: https://github.com/yourusername/interactive_svg_app

Files: *
Copyright: 2025 Interactive SVG Generator Contributors
License: MIT
 Permission is hereby granted, free of charge, to any person obtaining a
 copy of this software and associated documentation files (the "Software"),
 to deal in the Software without restriction, including without limitation
 the rights to use, copy, modify, merge, publish, distribute, sublicense,
 and/or sell copies of the Software, and to permit persons to whom the
 Software is furnished to do so, subject to the following conditions:
 .
 The above copyright notice and this permission notice shall be included
 in all copies or substantial portions of the Software.
 .
 THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS
 OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
 MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
 IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
 CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,
 TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE
 SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
EOF

# Create changelog
echo "Creating changelog..."
cat > "$DEB_DIR/usr/share/doc/$PACKAGE_NAME/changelog.gz" << 'EOF'
interactive-svg-generator (1.0.0) unstable; urgency=low

  * Initial release
  * GUI and CLI support for interactive SVG generation
  * Support for Static, D3, and Vue3 templates
  * Multiple interaction modes (one-way, two-way, multi-way)
  * Rich text legend support
  * Accessibility features

 -- Interactive SVG Team <noreply@example.com>  $(date -R)
EOF
gzip -9 "$DEB_DIR/usr/share/doc/$PACKAGE_NAME/changelog.gz"

# Create control file
echo "Creating control file..."
INSTALLED_SIZE=$(du -sk "$DEB_DIR/usr" | cut -f1)

cat > "$DEB_DIR/DEBIAN/control" << EOF
Package: $PACKAGE_NAME
Version: $VERSION
Section: graphics
Priority: optional
Architecture: $ARCH
Installed-Size: $INSTALLED_SIZE
Maintainer: Interactive SVG Team <noreply@example.com>
Homepage: https://github.com/yourusername/interactive_svg_app
Depends: libc6 (>= 2.27), libgcc1 (>= 1:3.0), libstdc++6 (>= 5.2)
Description: Convert SVG files into interactive HTML visualizations
 Interactive SVG Generator is a desktop application that converts SVG
 files into interactive HTML visualizations with multiple framework
 options (Static/D3/Vue3).
 .
 Features:
  - Load SVG files and apply interactive link mappings
  - Support for JSON-based link definitions
  - Multiple output variants (Static, D3, Vue3)
  - Configurable interaction modes
  - Accessibility support
  - Validation and reporting of links
  - Offline-friendly output
EOF

# Create postinst script
echo "Creating postinst script..."
cat > "$DEB_DIR/DEBIAN/postinst" << 'EOF'
#!/bin/bash
set -e

# Update desktop database
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database /usr/share/applications || true
fi

exit 0
EOF
chmod 755 "$DEB_DIR/DEBIAN/postinst"

# Create postrm script
echo "Creating postrm script..."
cat > "$DEB_DIR/DEBIAN/postrm" << 'EOF'
#!/bin/bash
set -e

# Update desktop database
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database /usr/share/applications || true
fi

exit 0
EOF
chmod 755 "$DEB_DIR/DEBIAN/postrm"

# Build the package
echo "Building .deb package..."
cd deb_build
dpkg-deb --build "$DEB_NAME"
cd ..

# Move to dist directory
mkdir -p dist
mv "deb_build/${DEB_NAME}.deb" "dist/"

# Clean up
rm -rf deb_build

if [ -f "dist/${DEB_NAME}.deb" ]; then
    echo ""
    echo -e "${GREEN}.deb package created successfully!${NC}"
    echo "Location: $(pwd)/dist/${DEB_NAME}.deb"
    echo "Size: $(du -h "dist/${DEB_NAME}.deb" | cut -f1)"
    echo ""
    echo "Installation instructions:"
    echo "  sudo dpkg -i dist/${DEB_NAME}.deb"
    echo "  sudo apt-get install -f  # If there are dependency issues"
    echo ""
    echo "To remove:"
    echo "  sudo apt-get remove $PACKAGE_NAME"
    echo ""
    echo "To verify package contents:"
    echo "  dpkg -c dist/${DEB_NAME}.deb"
else
    echo -e "${RED}Error: .deb package creation failed${NC}"
    exit 1
fi

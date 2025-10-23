#!/bin/bash
# Diagnostic script for Interactive SVG Generator app bundle

set +e  # Don't exit on error

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=== Interactive SVG Generator - Diagnostics ===${NC}"
echo ""

APP_PATH="dist/InteractiveSVG.app"

# Check if app exists
if [ ! -d "$APP_PATH" ]; then
    echo -e "${RED}✗ App bundle not found at: $APP_PATH${NC}"
    echo "Please run ./build.sh first"
    exit 1
fi

echo -e "${GREEN}✓ App bundle found${NC}"
echo ""

# Check app structure
echo -e "${BLUE}=== App Bundle Structure ===${NC}"
echo "Checking essential directories..."

CONTENTS="$APP_PATH/Contents"
MACOS="$CONTENTS/MacOS"
RESOURCES="$CONTENTS/Resources"
EXE="$MACOS/InteractiveSVG"

[ -d "$CONTENTS" ] && echo -e "${GREEN}✓${NC} Contents/" || echo -e "${RED}✗${NC} Contents/"
[ -d "$MACOS" ] && echo -e "${GREEN}✓${NC} MacOS/" || echo -e "${RED}✗${NC} MacOS/"
[ -d "$RESOURCES" ] && echo -e "${GREEN}✓${NC} Resources/" || echo -e "${RED}✗${NC} Resources/"
[ -f "$CONTENTS/Info.plist" ] && echo -e "${GREEN}✓${NC} Info.plist" || echo -e "${RED}✗${NC} Info.plist"
[ -f "$EXE" ] && echo -e "${GREEN}✓${NC} Executable" || echo -e "${RED}✗${NC} Executable"
[ -x "$EXE" ] && echo -e "${GREEN}✓${NC} Executable is executable" || echo -e "${RED}✗${NC} Executable is not executable"

echo ""

# Check resources
echo -e "${BLUE}=== Resources Check ===${NC}"
if [ -d "$RESOURCES" ]; then
    echo "Resources directory contents:"
    find "$RESOURCES" -type f | head -20

    echo ""
    echo "Checking for templates and assets..."

    TEMPLATES="$RESOURCES/generator/templates"
    ASSETS="$RESOURCES/generator/assets"

    if [ -d "$TEMPLATES" ]; then
        TEMPLATE_COUNT=$(find "$TEMPLATES" -name "*.j2" | wc -l | tr -d ' ')
        echo -e "${GREEN}✓${NC} Templates directory: $TEMPLATE_COUNT .j2 files"
        find "$TEMPLATES" -name "*.j2" -exec echo "  - {}" \;
    else
        echo -e "${RED}✗${NC} Templates directory not found at: $TEMPLATES"
    fi

    if [ -d "$ASSETS" ]; then
        ASSET_COUNT=$(find "$ASSETS" -name "*.js" | wc -l | tr -d ' ')
        echo -e "${GREEN}✓${NC} Assets directory: $ASSET_COUNT .js files"
        find "$ASSETS" -name "*.js" -exec echo "  - {}" \;
    else
        echo -e "${RED}✗${NC} Assets directory not found at: $ASSETS"
    fi
else
    echo -e "${RED}✗ Resources directory not found${NC}"
fi

echo ""

# Check executable
echo -e "${BLUE}=== Executable Check ===${NC}"
if [ -f "$EXE" ]; then
    echo "File info:"
    ls -lh "$EXE"
    echo ""

    echo "File type:"
    file "$EXE"
    echo ""

    echo "Code signature:"
    codesign -dv "$APP_PATH" 2>&1 || echo "Not signed (this is OK for development)"
    echo ""

    echo "Quarantine attributes:"
    xattr "$APP_PATH" 2>/dev/null || echo "No extended attributes"
fi

echo ""

# Try to run the executable directly with verbose output
echo -e "${BLUE}=== Test Run (Console Mode) ===${NC}"
echo "Attempting to run the executable directly..."
echo "This will show any Python errors..."
echo ""
echo -e "${YELLOW}--- Output Start ---${NC}"

# Run with a timeout and capture output
if timeout 5s "$EXE" --help 2>&1; then
    echo -e "${YELLOW}--- Output End ---${NC}"
    echo ""
    echo -e "${GREEN}✓ Executable runs successfully!${NC}"
else
    EXIT_CODE=$?
    echo -e "${YELLOW}--- Output End ---${NC}"
    echo ""
    if [ $EXIT_CODE -eq 124 ]; then
        echo -e "${YELLOW}⚠ Command timed out (this might be OK if GUI opened)${NC}"
    else
        echo -e "${RED}✗ Executable failed with exit code: $EXIT_CODE${NC}"
    fi
fi

echo ""

# Check for common issues
echo -e "${BLUE}=== Common Issues Check ===${NC}"

# Check if running from DMG
if [[ "$PWD" == /Volumes/* ]]; then
    echo -e "${YELLOW}⚠ WARNING: You're running from a mounted DMG${NC}"
    echo "  Copy the app to Applications or Desktop first"
fi

# Check dependencies
echo "Checking for Python in bundle:"
if find "$APP_PATH" -name "Python" -o -name "python3*" | head -1; then
    echo -e "${GREEN}✓${NC} Python runtime found in bundle"
else
    echo -e "${YELLOW}⚠${NC} Python runtime not found (might be embedded differently)"
fi

echo ""

# Recommendations
echo -e "${BLUE}=== Recommendations ===${NC}"
echo ""
echo "To debug launch issues:"
echo "  1. Run from Terminal to see errors:"
echo "     $EXE"
echo ""
echo "  2. Check Console.app for crash logs:"
echo "     Open Console.app and filter for 'InteractiveSVG'"
echo ""
echo "  3. Remove quarantine (if downloaded):"
echo "     xattr -cr $APP_PATH"
echo ""
echo "  4. Try opening the executable directly:"
echo "     open $EXE"
echo ""
echo "  5. Check crash logs:"
echo "     ls -lt ~/Library/Logs/DiagnosticReports/ | head"
echo ""

echo -e "${BLUE}=== End Diagnostics ===${NC}"

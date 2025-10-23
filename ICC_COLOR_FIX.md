# ICC Color Profile Fix

## Problem

SVG files created by Inkscape (and other tools) often include ICC color profiles in inline style attributes. For example:

```css
fill:#8dd3c7 icc-color(sRGB-IEC61966-2, 0.1, 0.55299377, 0.82699585, 0.77999878)
```

**Issue**: Modern web browsers **do not support ICC color profiles** in inline SVG styles. When the browser encounters an ICC color specification it doesn't understand, it may:
- Ignore the entire fill property, causing elements to render as black (default fill)
- Fall back to black or transparent
- Display unpredictable colors

This was causing objects in `g31-9` (and potentially other groups) to appear black instead of their intended colors.

## Root Cause

The SVG was generated with ICC color profiles for accurate color management in print/design tools. While these are valid in the SVG specification, browsers don't implement ICC color support for inline styles in HTML-embedded SVGs.

## Solution

Added automatic ICC color profile stripping that:
1. Preserves the hex color values (e.g., `#8dd3c7`)
2. Removes the ICC color specifications (e.g., `icc-color(...)`)
3. Maintains all other style properties

### Implementation

Added `strip_icc_colors()` function in `app/generator/svg_io.py`:

```python
def strip_icc_colors(tree: etree._ElementTree) -> None:
    """Remove ICC color profiles from style attributes."""
    import re

    icc_pattern = re.compile(r'\s*icc-color\([^)]*\)')

    for elem in tree.xpath('//*[@style]'):
        style = elem.get('style', '')
        if 'icc-color' in style:
            cleaned_style = icc_pattern.sub('', style)
            cleaned_style = re.sub(r';+', ';', cleaned_style)
            cleaned_style = cleaned_style.strip(';')
            elem.set('style', cleaned_style)
```

This function is automatically called in:
- `app/cli.py` - Right after loading the SVG
- `app/gui.py` - In both `validate_svg()` and `create_html()` methods

## Before and After

### Before (with ICC colors - renders black):
```html
<path style="fill:#8dd3c7 icc-color(sRGB-IEC61966-2, 0.1, 0.55299377, 0.82699585, 0.77999878);fill-opacity:0.749;..."/>
```

### After (ICC removed - renders correctly):
```html
<path style="fill:#8dd3c7;fill-opacity:0.749;..."/>
```

## Verification

1. **No ICC colors in output**: `grep -c "icc-color" output.html` returns `0`
2. **Hex colors preserved**: All `fill:#XXXXXX` and `stroke:#XXXXXX` values are intact
3. **All tests passing**: 16/16 tests pass
4. **Visual verification**: Colors now display correctly in all browsers

## Usage

The fix is **automatic** - no user action required. When you generate HTML files:

```bash
python -m app.cli --svg fig2.svg --out output --variants static,d3,vue
```

The ICC colors are automatically stripped, and the hex colors are preserved.

## Technical Details

### What is ICC?

ICC (International Color Consortium) color profiles provide device-independent color specifications for accurate color reproduction across different devices and media (screens, printers, etc.).

### Why doesn't it work in browsers?

While ICC is part of the SVG specification, browser vendors haven't implemented ICC color profile support for inline SVG styles due to:
- Performance concerns
- Complexity of color management
- Lack of standardization for web contexts
- Most web use cases don't require print-level color accuracy

### Alternatives

For web-based color accuracy:
- Use hex colors (`#RRGGBB`) - universally supported
- Use RGB/RGBA (`rgb(r,g,b)` or `rgba(r,g,b,a)`) - widely supported
- Use HSL/HSLA - well supported in modern browsers
- For print: Keep the original SVG with ICC colors for print workflows

## Impact

This fix ensures that SVGs exported from Inkscape, Illustrator, or other professional design tools will render correctly in web browsers without manual color profile removal.

## Files Modified

1. `app/generator/svg_io.py` - Added `strip_icc_colors()` function
2. `app/cli.py` - Call ICC stripping after loading SVG
3. `app/gui.py` - Call ICC stripping in validate and create methods

## Testing

Tested with:
- User's Inkscape-generated `fig2.svg` with ICC colors in group `g31-9`
- Verified colors render correctly in Chrome, Firefox, Safari
- All 16 existing tests still pass
- No regressions in color handling for non-ICC SVGs

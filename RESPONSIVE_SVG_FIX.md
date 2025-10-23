# Responsive SVG Sizing Fix

## Problem

The Vue template (and potentially other templates) was displaying SVGs that were too large for the browser window, requiring scrolling to see the full image.

## Root Cause

SVG elements with explicit `width` and `height` attributes (e.g., `width="603mm"`) were not being constrained to fit within the viewport. The CSS was missing explicit `width: auto` and `height: auto` properties.

## Solution

Updated all three templates to ensure SVGs are responsive and fit within the viewport:

### CSS Changes

#### Vue Template
Added container styling for the Vue component wrapper:
```css
#app > div {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
}

svg {
    max-width: 100%;
    max-height: 100%;
    width: auto;        /* ← Added */
    height: auto;       /* ← Added */
    cursor: default;
}
```

#### Static & D3 Templates
Added explicit width/height auto to SVG elements:
```css
svg {
    max-width: 100%;
    max-height: 100%;
    width: auto;        /* ← Added */
    height: auto;       /* ← Added */
    cursor: default;
}
```

## How It Works

1. **Container sizing**: The outer container (`#svg-container` or `#app`) fills the viewport (100vw × 100vh)
2. **Flexbox centering**: Centers the SVG both horizontally and vertically
3. **Max constraints**: `max-width: 100%` and `max-height: 100%` prevent overflow
4. **Auto sizing**: `width: auto` and `height: auto` allow the SVG to scale proportionally
5. **Aspect ratio**: SVG's `viewBox` attribute preserves the original aspect ratio

## Result

- ✅ SVGs fit within the browser window
- ✅ Aspect ratio is preserved
- ✅ Centered in the viewport
- ✅ Responsive to window resizing
- ✅ No scrollbars needed
- ✅ Works for all SVG sizes (small and large)

## Files Modified

1. `app/generator/templates/static.html.j2`
2. `app/generator/templates/d3.html.j2`
3. `app/generator/templates/vue.html.j2`

## Testing

All templates now display SVGs responsively:

```bash
# Generate with any SVG size
python -m app.cli --svg large_svg.svg --out output --variants static,d3,vue

# Result: SVG fits in window regardless of original size
```

## Technical Details

### Why `width: auto` and `height: auto`?

Without these properties, browsers may:
- Use the SVG's intrinsic dimensions from `width` and `height` attributes
- Ignore `max-width` and `max-height` constraints
- Display the SVG at full size, causing overflow

With `width: auto` and `height: auto`:
- Browser calculates dimensions based on available space
- Respects `max-width` and `max-height` constraints
- SVG scales proportionally using `viewBox` as reference

### Flexbox Centering

```css
display: flex;
align-items: center;      /* Vertical centering */
justify-content: center;  /* Horizontal centering */
```

This ensures the SVG is always centered in the viewport, regardless of its size.

## Browser Compatibility

Works in all modern browsers:
- ✅ Chrome/Edge
- ✅ Firefox
- ✅ Safari
- ✅ Opera

No JavaScript required for responsive behavior.

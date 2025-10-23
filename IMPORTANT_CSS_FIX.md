# !important CSS Fix for Inline Styles

## Additional Fix Required

After adding child element highlighting, `g4` and `g34` still weren't visible because their child rectangles have **inline styles** with `stroke:none`:

```xml
<rect style="fill:none;stroke:none;stroke-width:2.69999" .../>
```

## CSS Specificity Problem

CSS specificity hierarchy:
1. **Inline styles** (highest priority) - `style="stroke:none"`
2. **CSS classes** (lower priority) - `.hl { stroke: currentColor; }`

Result: Inline `stroke:none` overrides the `.hl` class

## Solution

Added `!important` to the highlight CSS to override inline styles:

```css
/* Before */
.hl {
    stroke: currentColor;
    stroke-width: 3;
}

/* After */
.hl {
    stroke: currentColor !important;
    stroke-width: 3 !important;
}
```

## Complete Fix Summary

The complete solution requires **both** changes:

1. **Highlight child elements** (previous fix)
   ```javascript
   target.querySelectorAll('*').forEach(child => child.classList.add('hl'));
   ```

2. **Use !important in CSS** (this fix)
   ```css
   .hl {
       stroke: currentColor !important;
       stroke-width: 3 !important;
   }
   ```

## File Modified

- `app/generator/render.py` - Updated `_get_highlight_css()` method

## Why !important is Safe Here

Using `!important` is generally discouraged, but it's **appropriate** in this case because:

1. **Specific use case**: Overriding Inkscape-generated inline styles
2. **Intentional override**: We explicitly want to highlight, regardless of original styling
3. **Temporary state**: The `.hl` class is added/removed dynamically, not permanent
4. **No cascade issues**: This is for interactive highlighting, not document styling
5. **User expectation**: When user clicks to highlight, they expect to see the highlight

## Testing

All elements now highlight correctly:
- ✅ Simple paths and circles
- ✅ Elements with inline fill/stroke
- ✅ Group elements with styled children (`g4`, `g34`)
- ✅ Nested groups
- ✅ All 16 tests passing

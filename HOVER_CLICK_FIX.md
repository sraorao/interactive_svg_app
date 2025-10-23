# Hover + Click Combination Fix

## Problem

Previously, the application had mutually exclusive interaction modes:
- **Either** hover highlighting **OR** persistent click
- Users couldn't use both modes together

When `--persist` was enabled, hover was completely disabled.
When `--persist` was not enabled, clicking had no effect.

## Solution

Updated all three template variants (Static, D3, Vue) to support **both hover and click simultaneously**.

### New Behavior

#### Without `--persist` flag (Hover only mode)
- ✅ Hover over elements to highlight
- ✅ Hover away to clear highlight
- ❌ Click has no effect

#### With `--persist` flag (Hover + Click mode)
- ✅ **Hover** over elements to temporarily highlight (when nothing is clicked)
- ✅ **Click** to persistently lock the highlight
- ✅ **Hover** while something is clicked: hover has no effect (persistent highlight remains)
- ✅ **Click again** on the same element to unlock and return to hover mode
- ✅ **Click different** element to switch persistent highlight to that element

## Implementation Details

### Key Changes

Changed from **mutually exclusive** if/else logic:
```javascript
if (PERSIST_ON_CLICK) {
    // Only click handlers
} else {
    // Only hover handlers
}
```

To **combined** event handling:
```javascript
// Hover handlers (always attached)
source.addEventListener('mouseenter', () => {
    if (!activeSource) {  // Only if nothing is persistently selected
        highlightLinks(source);
    }
});

source.addEventListener('mouseleave', () => {
    if (!activeSource) {  // Only if nothing is persistently selected
        clearHighlights();
    }
});

// Click handlers (conditionally attached)
if (PERSIST_ON_CLICK) {
    source.addEventListener('click', (e) => {
        // Toggle persistent selection
    });
}
```

### State Management

The `activeSource` variable tracks the persistently selected element:
- `activeSource === null`: No persistent selection, hover works normally
- `activeSource === someElement`: Persistent selection active, hover is suppressed

## Usage

### Hover Only (Default)
```bash
python -m app.cli --svg input.svg --out output --variants static
```
**Behavior**: Hover to highlight, no clicking

### Hover + Click (Recommended)
```bash
python -m app.cli --svg input.svg --out output --variants static --persist
```
**Behavior**:
- Hover for quick preview
- Click to lock selection
- Click again to unlock
- Hover around while nothing is locked

## Files Modified

1. `app/generator/templates/static.html.j2`
2. `app/generator/templates/d3.html.j2`
3. `app/generator/templates/vue.html.j2`

All three variants now use identical event handling logic.

## Benefits

1. **More intuitive**: Users expect both hover and click to work
2. **Better UX**: Quick preview with hover, persistent inspection with click
3. **Backward compatible**: Hover-only mode still works when `--persist` is not specified
4. **Consistent**: All three variants (Static, D3, Vue) behave identically

## Testing

### Test Scenarios

✅ **Scenario 1**: Hover only (no persist flag)
- Hover highlights elements
- Click does nothing
- Hover away clears highlight

✅ **Scenario 2**: Hover + Click (with persist flag)
- Hover highlights elements (when nothing clicked)
- Click locks highlight
- Hover has no effect while locked
- Click same element unlocks
- Click different element switches lock

✅ **Scenario 3**: All tests pass
- 16/16 pytest tests passing
- No regressions in existing functionality

## Example

Try it with the sample:
```bash
# Generate with both modes enabled
python -m app.cli \
  --svg examples/sample.svg \
  --json examples/sample_links.json \
  --out output \
  --variants static,d3,vue \
  --persist

# Open in browser and test:
# 1. Hover over shapes - they highlight temporarily
# 2. Click a shape - it locks the highlight
# 3. Hover other shapes - they don't highlight (lock is active)
# 4. Click the same shape again - unlock and return to hover mode
```

## User Experience Flow

```
[Initial State: Nothing selected]
  ↓
Hover over Red button → Circles highlight
  ↓
Move mouse away → Circles unhighlight
  ↓
Hover over Blue button → Rectangles highlight
  ↓
Click Blue button → Rectangles stay highlighted (LOCKED)
  ↓
Hover over Red button → Nothing happens (Blue is locked)
  ↓
Click Blue button again → UNLOCK
  ↓
Hover over Red button → Circles highlight again
```

This provides the best of both worlds!

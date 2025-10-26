# Example SVG for Testing Link Mapper Extension

This example demonstrates how to use the Interactive SVG Link Mapper extension in both single and batch modes.

## File: test_diagram.svg

A sample SVG with pre-grouped elements ready for testing the extension.

### What's Included

**Batch Mode Test Elements:**
- **Group 1** (`link-group-1`): Button A → Panel A1, Panel A2
- **Group 2** (`link-group-2`): Button B → Panel B1, Panel B2, Panel B3
- **Group 3** (`link-group-3`): Button C → Panel C1

**Single Mode Test Elements:**
- Standalone button
- Two target circles

## Testing Instructions

### Test 1: Batch Mode (Recommended First Test)

1. **Open** `test_diagram.svg` in Inkscape
2. **Select the three groups:**
   - Click on "Button A" area (selects `link-group-1`)
   - Hold Shift + click on "Button B" area (adds `link-group-2`)
   - Hold Shift + click on "Button C" area (adds `link-group-3`)
3. **Run extension:** Extensions → Interactive SVG → Generate Link Mapping
4. **Click "Apply"**
5. **Check result:**
   - Look for `interactive/test_diagram_links.json` in this folder
   - Should contain 3 link entries

**Expected output:**
```json
{
  "links": [
    {
      "source": "button-A",
      "targets": ["panel-A1", "panel-A2"]
    },
    {
      "source": "button-B",
      "targets": ["panel-B1", "panel-B2", "panel-B3"]
    },
    {
      "source": "button-C",
      "targets": ["panel-C1"]
    }
  ],
  "match": "auto"
}
```

### Test 2: Single Mode

1. **Clear selection:** Click on empty canvas
2. **Select elements in order:**
   - Click on "Solo Button" (the purple button)
   - Hold Shift + click on first circle
   - Hold Shift + click on second circle
3. **Run extension:** Extensions → Interactive SVG → Generate Link Mapping
4. **Click "Apply"**
5. **Check result:**
   - Should create `interactive/test_diagram_links_1.json` (versioned)
   - Should contain 1 link entry

**Expected output:**
```json
{
  "links": [
    {
      "source": "standalone-button",
      "targets": ["target-circle-1", "target-circle-2"]
    }
  ],
  "match": "auto"
}
```

### Test 3: Testing with Interactive SVG Generator

After generating the JSON files, test them with the main application:

```bash
# Go to parent directory
cd ../..

# Test with the first JSON (batch mode)
python -m app.cli \
  --svg inkscape-extension/example/test_diagram.svg \
  --json inkscape-extension/example/interactive/test_diagram_links.json \
  --out test-output \
  --variants static \
  --persist \
  --zoom-click

# Open the generated HTML in your browser
open test-output/test_diagram_static.html
```

**Expected behavior:**
- Hovering over Button A highlights Panel A1 and Panel A2
- Hovering over Button B highlights Panel B1, B2, and B3
- Hovering over Button C highlights Panel C1
- Clicking any button locks the highlight

## Modifying the Example

### Change Element Order in a Group

If you want to change which element is the source:

1. Select the group
2. `Object → Ungroup` (Ctrl+U)
3. Re-select elements in desired order (first = source)
4. `Object → Group` (Ctrl+G)
5. Run extension again

### Add More Links

1. Draw new shapes
2. Select them in order (first = source)
3. `Object → Group` (Ctrl+G)
4. Run extension with all groups selected

### Test Error Conditions

**Test: Group with only 1 child**
1. Create a new group with only 1 element
2. Select it along with valid groups
3. Run extension
4. Should see warning: "Skipped group 'groupXXX' - needs at least 2 children"

**Test: Mixed selection (groups + loose elements)**
1. Select a group and a loose element
2. Run extension
3. Should process the group and warn about skipped loose element

**Test: Unsaved document**
1. Create new document (don't save)
2. Draw some shapes
3. Try to run extension
4. Should see error: "Please save your SVG file first"

## Cleanup

After testing, you can delete the generated files:

```bash
rm -rf interactive/
rm -rf ../../test-output/
```

Or keep them as reference examples!

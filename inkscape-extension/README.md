# Interactive SVG Link Mapper - Inkscape Extension

An Inkscape extension that generates JSON link mapping files for the [Interactive SVG Generator](../README.md) application.

## Overview

This extension allows you to visually select elements in Inkscape and automatically generate the JSON configuration file needed by the Interactive SVG Generator. No more manual JSON editing!

### Features

- **Single link mode**: Select elements, first becomes source, rest become targets
- **Batch mode**: Use groups to create multiple links at once
- **Three file handling modes**:
  - **Overwrite** (default): Replace links in most recent JSON, or create new if none exists
  - **Append**: Add new links to most recent JSON, preserving existing ones
  - **Create new**: Always create a versioned file (`_1`, `_2`, etc.)
- **Smart file detection**: Finds most recently modified JSON file
- **Automatic ID generation**: Elements without IDs get them automatically
- **Undo support**: All changes can be undone with Ctrl+Z
- **Smart validation**: Clear error messages and warnings

## Installation

### Quick Install

1. **Copy extension files** to Inkscape's extension directory:

   **Linux/macOS:**
   ```bash
   cp svg_link_mapper.inx svg_link_mapper.py ~/.config/inkscape/extensions/
   ```

   **Windows:**
   ```powershell
   copy svg_link_mapper.inx "%APPDATA%\inkscape\extensions\"
   copy svg_link_mapper.py "%APPDATA%\inkscape\extensions\"
   ```

2. **Restart Inkscape** (if it was running)

3. **Verify installation**: Look for `Extensions → Interactive SVG → Generate Link Mapping`

### Finding Inkscape's Extension Directory

If the above paths don't work:

1. Open Inkscape
2. Go to `Edit → Preferences → System`
3. Look for "User extensions" path
4. Copy the files there

### Manual Installation (Alternative)

1. Download or clone this repository
2. Locate the `inkscape-extension` folder
3. Copy `svg_link_mapper.inx` and `svg_link_mapper.py` to your Inkscape extensions folder
4. Restart Inkscape

## Usage

### Single Link Mode (Quick Start)

Perfect for creating one link at a time.

1. **Select elements** in order:
   - Click first element (this will be the **source**)
   - Hold Shift and click additional elements (these will be **targets**)

2. **Run extension**: `Extensions → Interactive SVG → Generate Link Mapping`

3. **Configure** (optional):
   - Match mode: Leave as "Auto" (recommended)
   - Filename: Leave empty for auto-generated name

4. **Click Apply**

5. **Result**: A JSON file is created in `{your-svg-directory}/interactive/`

**Example:**
```
Selection order: button1, panel-A, panel-B

Result: button1 → panel-A, panel-B
```

### Batch Mode (Advanced)

Perfect for creating many links at once.

1. **Create groups** for each link:
   - Select elements in order: **first element = source**, rest = targets
   - `Object → Group` (Ctrl+G)
   - Repeat for other links

2. **Selection order matters**:
   - The extension reverses Inkscape's stacking order to match your selection order
   - First-selected element becomes the source
   - If the wrong element becomes source, you can:
     - Ungroup (Ctrl+U), re-select in correct order, then regroup (Ctrl+G)
     - Or use `Object → Raise to Top` / `Lower to Bottom` on elements within the group

3. **Select all groups**:
   - Click first group
   - Hold Shift and click other groups

4. **Run extension**: `Extensions → Interactive SVG → Generate Link Mapping`

5. **Click Apply**

**Example:**
```
Group 1: [button1, panel-A, panel-B]
Group 2: [button2, panel-C, panel-D]

Result:
  • button1 → panel-A, panel-B
  • button2 → panel-C, panel-D
```

### Mode Detection (Automatic)

The extension automatically detects which mode to use:

- **All loose elements** → Single link mode
- **At least one group selected** → Batch mode (loose elements skipped with warning)

## File Handling Modes

The extension offers three ways to manage your JSON files:

### Overwrite Mode (Default)

**Best for**: Iterative development, replacing your link definitions

- Finds the **most recently modified** JSON file matching your SVG name
- Replaces all links in that file with new ones
- If no JSON exists, creates a new file automatically
- **No errors on first use** - just works!

**Example workflow:**
```
First run:  Creates drawing_links.json with 2 links
Second run: Overwrites drawing_links.json with 3 new links (old 2 are gone)
Third run:  Overwrites drawing_links.json again
```

### Append Mode

**Best for**: Building up link definitions incrementally

- Finds the most recently modified JSON file
- **Adds** new links to existing ones
- **Skips duplicate sources** with warning (preserves your earlier work)
- **Errors if no JSON exists** - use Overwrite or Create New first

**Example workflow:**
```
First run:  Error - no file exists, switch to Overwrite mode
            Creates drawing_links.json with link: button1 → panel-A

Second run: Switch to Append mode
            Adds to drawing_links.json: button2 → panel-B
            File now has 2 links

Third run:  Append mode, select button1 again
            Warning: "Skipped duplicate source 'button1'"
            File still has 2 links (unchanged)
```

### Create New Mode

**Best for**: Saving different versions/variants

- Always creates a new file with versioning
- Never modifies existing files
- Useful for experimenting with different configurations

**Example workflow:**
```
First run:  Creates drawing_links.json
Second run: Creates drawing_links_1.json
Third run:  Creates drawing_links_2.json
Edit drawing_links.json manually
Fourth run: Creates drawing_links_3.json (doesn't touch your edited file)
```

### How "Most Recent" is Determined

The extension uses **file modification time**, not version numbers:

```
Scenario: You have drawing_links.json and drawing_links_1.json
You manually edit drawing_links.json

Next run with Overwrite/Append:
✓ Uses drawing_links.json (most recently modified)
✗ NOT drawing_links_1.json (higher version but older)
```

This means you're always editing the file you actually worked on last!

## Workflow Tips

### Recommended Workflow

1. **Design your SVG** with interactive elements
2. **Group elements** for each link relationship
3. **Run extension** to generate JSON
4. **Test in Interactive SVG Generator**
5. **Iterate**: Add more links by running extension again (files are versioned)

### Controlling Element Order in Groups

The extension provides a **"Source element in group"** option to choose which element becomes the source:

#### Option 1: First element (top/front) - Default

- The **top-most** element in stacking order becomes the source
- Typically the first element you selected when creating the group
- Best for most workflows

**Example:**
```
Group contains (top to bottom): button, panel-A, panel-B
Result: button → panel-A, panel-B
```

#### Option 2: Last element (bottom/back)

- The **bottom-most** element in stacking order becomes the source
- Typically the last element in the group
- Useful if your SVG has a specific layer order

**Example:**
```
Group contains (top to bottom): panel-A, panel-B, button
Result: button → panel-A, panel-B
```

#### Checking/Changing Stacking Order

To see or adjust the stacking order within a group:

1. **View order**: Select the group, check Objects panel (Object → Objects)
2. **Change order**: Select element, use `Object → Raise/Lower`
3. **Quick fix**: If wrong element is source:
   - Ungroup (Ctrl+U)
   - Re-select in desired order
   - Group again (Ctrl+G)

**Tip:** Check the success message to verify - it shows `source-id → target1, target2`

### Element ID Management

- Elements **must have IDs** for the Interactive SVG Generator to work
- This extension **automatically assigns IDs** to elements that don't have them
- You can manually set IDs in `Object → Object Properties` (Ctrl+Shift+O)

### Choosing the Right Mode

**Quick guide:**

| What do you want? | Use this mode |
|-------------------|---------------|
| Just starting, first links | **Overwrite** (default) |
| Replace all my links | **Overwrite** |
| Add more links, keep existing | **Append** |
| Save a backup/variant | **Create new** |
| Experiment without losing work | **Create new** |

**Most common workflow:**
1. Start with **Overwrite mode** (default) to create your initial links
2. Switch to **Append mode** when adding more links
3. Use **Overwrite mode** when you want to start fresh
4. Use **Create new mode** only when saving variants

### Custom Filenames

Custom filenames **only work with "Create new" mode**. In Overwrite/Append modes, the extension always uses files matching your SVG name.

To use a custom filename:

1. Select **"Create new JSON"** mode
2. Enter filename in "Custom filename" field (e.g., `variant_A`)
3. Extension adds `.json` automatically
4. Creates: `variant_A.json`

**Note:** Overwrite/Append will ignore this field and search for files matching your SVG name (`drawing_links*.json`).

## Configuration Options

### Source Element in Group

Controls which element in a group becomes the source (batch mode only):

- **First element (top/front)** (default): Top-most element in stacking order becomes source
- **Last element (bottom/back)**: Bottom-most element in stacking order becomes source

This setting only affects groups in batch mode. In single mode, the first selected element is always the source.

**When to use "Last element":**
- Your SVG has a specific layer structure where buttons are always at the bottom
- You prefer to stack elements with targets on top, source at bottom
- You're working with existing SVGs where you can't easily change the order

**Recommendation:** Keep as "First element" for most use cases, as it matches typical selection order.

### Match Mode

Controls how the Interactive SVG Generator matches source elements:

- **Auto** (recommended): Try CSS selector first, fall back to ID
- **ID only**: Match by element ID only
- **CSS Selector**: Treat source as CSS selector

For most use cases, keep this as "Auto".

## Examples

### Example 1: Simple Navigation

**Goal**: Create navigation buttons that highlight corresponding panels

1. Select: `nav-button-home`, `panel-home`
2. Run extension
3. Select: `nav-button-about`, `panel-about`
4. Run extension again (creates `_1` version)

### Example 2: Complex Diagram

**Goal**: Multiple buttons, each highlighting different parts

1. Create groups:
   - Group "link1": `[button-mitochondria, mito-label, mito-arrow]`
   - Group "link2": `[button-nucleus, nucleus-label, nucleus-arrow]`
   - Group "link3": `[button-membrane, membrane-label, membrane-arrow]`

2. Select all 3 groups
3. Run extension once
4. Result: One JSON file with 3 link definitions

### Example 3: Reordering Elements

If the wrong element is first in a group:

1. Select the group
2. `Object → Ungroup` (Ctrl+U)
3. Re-select elements in correct order
4. `Object → Group` (Ctrl+G)
5. Run extension

## Output Format

The extension creates JSON files compatible with the Interactive SVG Generator:

```json
{
  "links": [
    {
      "source": "button1",
      "targets": ["panel-A", "panel-B"]
    },
    {
      "source": "button2",
      "targets": ["panel-C"]
    }
  ],
  "match": "auto"
}
```

## Troubleshooting

### "Please save your SVG file first"

**Cause**: Inkscape doesn't have a file path for the document yet.

**Solution**: `File → Save` or `File → Save As` before running the extension.

### "Need at least 2 elements for a single link"

**Cause**: Only one element selected.

**Solution**: Select at least one more element (Shift+Click).

### "Skipped group 'groupXXX' - needs at least 2 children"

**Cause**: A selected group has fewer than 2 elements.

**Solution**:
- Ungroup it (`Ctrl+U`) and remove from selection, or
- Add more elements to the group

### "No valid groups to process"

**Cause**: All selected groups have fewer than 2 children.

**Solution**: Ensure each group contains at least 2 elements.

### Extension doesn't appear in menu

**Cause**: Files not in correct location or Inkscape not restarted.

**Solution**:
1. Verify files are in extensions directory
2. Restart Inkscape completely
3. Check `Edit → Preferences → System → User extensions` for correct path

### "Cannot create directory" or "Cannot write to file"

**Cause**: Permission issues.

**Solution**:
- Check folder permissions
- Make sure SVG is not in a protected system folder
- Try saving SVG to your Documents or Home folder

## Advanced Usage

### Merging JSON Files

If you have multiple versioned JSON files and want to merge them:

```python
import json

# Load files
with open('links.json') as f1, open('links_1.json') as f2:
    data1 = json.load(f1)
    data2 = json.load(f2)

# Merge links
merged = {
    "links": data1["links"] + data2["links"],
    "match": "auto"
}

# Save merged
with open('links_merged.json', 'w') as f:
    json.dump(merged, f, indent=2)
```

### Checking Element Order in Groups

To see the order of elements in a group:

1. Select the group
2. `Object → Ungroup` (Ctrl+U) - *Don't save! This is just to check*
3. Note the selection order in the status bar
4. `Edit → Undo` (Ctrl+Z) to restore the group

### Using with Interactive SVG Generator CLI

After generating the JSON file:

```bash
python -m app.cli \
  --svg my_drawing.svg \
  --json interactive/my_drawing_links.json \
  --out output \
  --variants static,d3 \
  --persist \
  --zoom-click
```

## Version History

- **1.0.0** (2024): Initial release
  - Single and batch modes
  - Automatic ID generation
  - File versioning
  - Smart validation and warnings

## License

This extension is part of the Interactive SVG Generator project.

## Support

For issues or questions:
- Check the [main project README](../README.md)
- Review the [troubleshooting guide](../TROUBLESHOOTING.md)
- Open an issue on GitHub

## See Also

- [Interactive SVG Generator Documentation](../README.md)
- [Build Instructions](../BUILD.md)
- [Installation Guide](../INSTALL.md)

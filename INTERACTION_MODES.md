# Interaction Modes Feature

## Overview

The Interactive SVG Generator now supports three interaction modes that control how elements highlight each other:

1. **One-way** (default): Source → Targets
2. **Two-way**: Source ⇄ Targets
3. **Multi-way**: All connected elements

## Usage

### GUI Mode

In the graphical interface, select the interaction mode from the dropdown:
- **"One-way (source → targets)"** - Default behavior
- **"Two-way (source ⇄ targets)"** - Bidirectional highlighting
- **"Multi-way (all connected)"** - Group highlighting

### CLI Mode

Use the `--interaction-mode` flag:

```bash
# One-way (default)
python -m app.cli --svg input.svg --json links.json --out output --variants static

# Two-way
python -m app.cli --svg input.svg --json links.json --out output --variants static --interaction-mode two-way

# Multi-way
python -m app.cli --svg input.svg --json links.json --out output --variants static --interaction-mode multi-way
```

## Behavior Examples

### One-way Mode (Default)

**JSON mapping:**
```json
{
  "links": [
    {"source": "button1", "targets": ["circle1", "circle2"]},
    {"source": "button2", "targets": ["rect1", "rect2"]}
  ]
}
```

**Behavior:**
- Hover `button1` → highlights `circle1` and `circle2`
- Hover `button2` → highlights `rect1` and `rect2`
- Hover `circle1` → nothing happens (targets don't highlight sources)

### Two-way Mode

Same JSON mapping as above.

**Behavior:**
- Hover `button1` → highlights `circle1` and `circle2`
- Hover `circle1` → highlights `button1` and `circle2` (reverse highlighting!)
- Hover `circle2` → highlights `button1` and `circle1`
- Hover `button2` → highlights `rect1` and `rect2`
- Hover `rect1` → highlights `button2` and `rect2`

### Multi-way Mode

Same JSON mapping as above.

**Behavior:**
- Hover `button1` → highlights `circle1` and `circle2` (group 1)
- Hover `circle1` → highlights `button1` and `circle2` (group 1)
- Hover `circle2` → highlights `button1` and `circle1` (group 1)
- Hover `button2` → highlights `rect1` and `rect2` (group 2)
- Hover `rect1` → highlights `button2` and `rect2` (group 2)
- Hover `rect2` → highlights `button2` and `rect1` (group 2)

In multi-way mode, each connected group becomes a fully interconnected set where hovering any member highlights all others.

## Technical Implementation

### Data Attributes

The app uses different SVG data attributes for each mode:

**One-way:**
```xml
<rect id="button1" data-links="circle1,circle2"/>
```

**Two-way:**
```xml
<rect id="button1" data-links="circle1,circle2"/>
<circle id="circle1" data-links-reverse="button1"/>
<circle id="circle2" data-links-reverse="button1"/>
```

**Multi-way:**
```xml
<rect id="button1" data-links-group="circle1,circle2"/>
<circle id="circle1" data-links-group="button1,circle2"/>
<circle id="circle2" data-links-group="button1,circle1"/>
```

### JavaScript Logic

The templates (Static, D3, Vue) all use the same logic:

```javascript
function getLinksForElement(elem) {
    let linkIds = [];

    if (INTERACTION_MODE === 'multi-way') {
        const groupLinks = elem.getAttribute('data-links-group');
        if (groupLinks) linkIds = groupLinks.split(',').map(s => s.trim());
    } else if (INTERACTION_MODE === 'two-way') {
        const forward = elem.getAttribute('data-links');
        const reverse = elem.getAttribute('data-links-reverse');
        if (forward) linkIds.push(...forward.split(',').map(s => s.trim()));
        if (reverse) linkIds.push(...reverse.split(',').map(s => s.trim()));
    } else {
        const links = elem.getAttribute('data-links');
        if (links) linkIds = links.split(',').map(s => s.trim());
    }

    return linkIds.filter(id => id);
}
```

### Python Processing

In `link_builder.py`:

```python
# After applying forward links
builder = LinkBuilder(svg_tree, opts)

if interaction_mode == "two-way":
    builder.apply_bidirectional_links()
elif interaction_mode == "multi-way":
    builder.apply_multiway_links()
```

## Use Cases

### One-way Mode
- **Diagrams with controls:** Buttons/controls that highlight specific diagram elements
- **Interactive legends:** Legend items that highlight corresponding data
- **Asymmetric relationships:** Where reverse highlighting doesn't make sense

### Two-way Mode
- **Linked views:** Two visualizations showing the same data
- **Cross-references:** Elements that reference each other
- **Symmetric relationships:** Where A→B and B→A both make sense

### Multi-way Mode
- **Grouped elements:** All elements in a conceptual group
- **Connected components:** Highlighting an entire connected subgraph
- **Related items:** All items that share a common property

## Compatibility

- ✅ Works with all three variants: Static, D3, Vue
- ✅ Compatible with all other options (persist, zoom, dim-others, etc.)
- ✅ Supports accessibility mode
- ✅ All 16 existing tests pass
- ✅ Backward compatible (defaults to one-way mode)

## Examples

Test with the included sample:

```bash
# Try all three modes
python -m app.cli \
  --svg examples/sample.svg \
  --json examples/sample_links.json \
  --out output \
  --variants static \
  --interaction-mode one-way \
  --persist

python -m app.cli \
  --svg examples/sample.svg \
  --json examples/sample_links.json \
  --out output \
  --variants static \
  --interaction-mode two-way \
  --persist

python -m app.cli \
  --svg examples/sample.svg \
  --json examples/sample_links.json \
  --out output \
  --variants static \
  --interaction-mode multi-way \
  --persist
```

Open the generated HTML files in a browser and try hovering over different elements to see the different behaviors!

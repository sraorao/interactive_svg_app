# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A desktop application that converts SVG files into interactive HTML visualizations with multiple framework options (Static/D3/Vue3). Users can load SVGs with existing data-links or provide a JSON mapping file, configure interactivity options, and generate offline-friendly HTML files.

**Primary Stack:** Python + PySide6 (Qt) + Jinja2 + lxml
**Packaging:** PyInstaller (single binary per OS)
**Target Platforms:** macOS and Linux

## Development Commands

### Environment Setup
```bash
# Create conda environment (if not exists)
conda create -n interactive_svg python=3.10 -y

# Activate environment
conda activate interactive_svg

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```bash
# Activate environment first
conda activate interactive_svg

# GUI mode
python -m app.gui

# Or with absolute path (if conda not in PATH)
/Users/srao/miniconda3/envs/interactive_svg/bin/python -m app.gui
```

### CLI Mode
```bash
python -m app.cli --svg in.svg --json links.json --out outdir --variants static,d3 --persist --zoom-click

# With legend from file
python -m app.cli --svg in.svg --json links.json --out outdir --variants static --legend legend.md

# With inline legend text
python -m app.cli --svg in.svg --json links.json --out outdir --variants static --legend "**Figure**: Description here"
```

### Testing
```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_link_builder.py

# Run with verbose output
pytest -v
```

### Building and Packaging
```bash
# Build standalone application
./build.sh

# Create platform-specific installer
./create_dmg.sh     # macOS: Creates .dmg installer
./create_deb.sh     # Linux: Creates .deb package
```

**Build outputs:**
- macOS: `dist/InteractiveSVG.app` → `dist/InteractiveSVG-1.0.0-macOS.dmg`
- Linux: `dist/InteractiveSVG` → `dist/interactive-svg-generator_1.0.0_amd64.deb`

**Key files:**
- `app/packaging/pyinstaller.spec` - PyInstaller configuration with platform detection
- `build.sh` - Main build script (runs PyInstaller, creates dist/)
- `create_dmg.sh` - macOS DMG installer creation
- `create_deb.sh` - Linux .deb package creation

See [BUILD.md](BUILD.md) for detailed build instructions and [INSTALL.md](INSTALL.md) for installation guide.

## Architecture

### Core Pipeline Flow
1. **Load SVG** → Parse with lxml, preserve namespaces
2. **Apply Links** → If JSON provided, resolve sources via CSS selector or ID, write `data-links` attributes
3. **Validate** → Check all target IDs exist, report missing/duplicates
4. **Generate** → Render Jinja2 templates for each selected variant (Static/D3/Vue3)
5. **Write Files** → Output HTML files + generation report

### Module Structure
```
app/
  gui.py                    # PySide6 UI: file pickers, checkboxes, validation panel, Create button
  generator/
    svg_io.py               # lxml-based load/save; namespace handling; XML header stripping for Vue
    link_builder.py         # Applies JSON mappings → writes data-links; adds a11y attributes
    validate.py             # Collects missing targets, duplicate IDs, unreferenced data-links
    render.py               # Jinja2 rendering; injects CSS/JS based on interactivity toggles
    templates/
      static.html.j2        # Vanilla JS template
      d3.html.j2            # D3.js template
      vue.html.j2           # Vue 3 template
    assets/
      d3.min.js             # MIT licensed, bundled locally
      vue.global.prod.js    # MIT licensed, bundled locally
      svg-pan-zoom.min.js   # MIT licensed, bundled locally (or custom 50-line zoom util)
  packaging/
    pyinstaller.spec
```

### Key Functions (Expected Signatures)

```python
def load_svg(path: Path) -> lxml.etree._ElementTree:
    """Load SVG with namespace preservation"""

def apply_links(svg_tree, json_map: dict, match_mode: str, opts):
    """
    For each link in json_map['links']:
      - Resolve sources via CSS selector or ID (based on match_mode: "auto"|"id"|"selector")
      - Validate targets exist; collect warnings for missing IDs
      - Write/append data-links="id1,id2,..." attribute on source elements
      - If opts.a11y: add tabindex="0", role="button", aria-label
    """

def apply_bidirectional_links(link_builder):
    """
    Apply reverse links for two-way interaction mode.
    For each source -> target relationship, also add target -> source.
    Stores reverse mappings in data-links-reverse attribute.
    """

def apply_multiway_links(link_builder):
    """
    Apply multi-way interaction mode.
    For each connected group (source and all its targets),
    every element should highlight all others in the group.
    Stores in data-links-group attribute.
    """

def render_variant(name: str, svg_markup: str, options, out_path: Path):
    """
    Render Jinja2 template with context:
      - inline_svg: SVG markup as string
      - persist, zoom_click, zoom_wheel, dim_others: boolean flags
      - interaction_mode: "one-way", "two-way", or "multi-way"
      - css_highlight: CSS snippet based on highlight_style
      - zoom_utils_js: Optional zoom utility JS if needed
      - a11y: boolean for accessibility features
    """
```

## Data Formats

### JSON Links Map Schema
```json
{
  "links": [
    { "source": "ellipse102-6", "targets": ["ellipse102", "path515-4-4"] },
    { "source": "#panelB rect.bar", "targets": ["A_cell1"] }
  ],
  "match": "auto"  // "id" | "selector" | "auto"
}
```

- `source`: Element ID or CSS selector
- `targets`: Array of element IDs (comma-separated in output)
- `match`: "auto" tries CSS selector first, falls back to ID

### SVG Data Attributes
The app writes/reads these attributes on SVG elements:
- `data-links="id1,id2,id3"`: Forward links from source to targets (always present)
- `data-links-reverse="id1,id2"`: Reverse links for two-way mode (targets point back to sources)
- `data-links-group="id1,id2,id3"`: All connected elements in multi-way mode

## Figure Legend

The application supports adding a formatted legend that appears as a toggleable panel in the generated HTML.

### Features
- **Markdown support**: Bold, italic, headers, lists, links, inline code
- **Toggle button**: Shows/hides legend with "📖 Legend" / "✖ Close" button
- **Positioned overlay**: Fixed position bottom-left, scrollable for long legends
- **All variants**: Works with Static, D3, and Vue templates

### GUI Usage
The Legend tab features a **rich text editor** with toolbar:
- **Paste from Word/Google Docs**: Formatting is preserved automatically
- **Toolbar buttons**: Bold, Italic, Headings (H1-H3), Lists, Links
- **WYSIWYG editing**: See formatting as you type
- **Copy-paste support**: Paste formatted text from any source
- **HTML cleaning**: Qt's HTML is automatically cleaned for output

The editor also accepts Markdown if you prefer to type it directly.

For detailed instructions, see `RICH_TEXT_LEGEND.md`.

### CLI Usage
```bash
# From file
python -m app.cli --svg input.svg --out output --legend legend.md

# Inline text
python -m app.cli --svg input.svg --out output --legend "**Legend**: Description with *formatting*"
```

## Interactivity Options → Implementation

### Highlight Styles (CSS)
**Outline only:**
```css
.hl { stroke: currentColor; stroke-width: 3; fill-opacity: 1; vector-effect: non-scaling-stroke; }
```

**Outline + brightness:**
```css
.hl { stroke: currentColor; stroke-width: 3; filter: brightness(1.35); vector-effect: non-scaling-stroke; }
```

### JavaScript Flags (Injected into Templates)
```javascript
const PERSIST_ON_CLICK = /* bool */;  // Toggle highlight on click vs hover
const ZOOM_ON_CLICK = /* bool */;     // Zoom to selection on click
const DIM_OTHERS = /* bool */;        // Dim non-highlighted elements
const ZOOM_WHEEL_DRAG = /* bool */;   // Enable wheel/drag zoom
const INTERACTION_MODE = /* string */; // "one-way", "two-way", or "multi-way"
```

### Interaction Modes
- **One-way (default)**: Source elements highlight their targets (source → targets)
- **Two-way**: Both directions work - hovering source highlights targets AND hovering targets highlights sources (source ⇄ targets)
- **Multi-way**: All connected elements form a group - hovering any element highlights all others in the group

### Zoom Behavior
- **Static/Vue:** Use bundled svg-pan-zoom.min.js or custom 50-line viewBox manipulator
- **D3:** Use d3-zoom if bundling full d3, otherwise use same custom utility
- **Zoom to selection:** Compute `getBBox()` union of source + targets, pad ~10px, animate viewBox

## Validation & Reporting

The validation panel shows:
- Sources and targets detected/mapped (table view)
- Missing target IDs (warnings, not blockers)
- Duplicate IDs in SVG
- Unreferenced data-links

Output report: `{basename}-report.json`
```json
{
  "sources": 12,
  "links": 27,
  "missingTargets": ["foo", "bar"],
  "variants": ["static", "d3"],
  "options": { "persist": true, "zoom_click": true, ... }
}
```

## Important Technical Considerations

### SVG Processing
- **Preserve namespaces** when parsing/serializing with lxml
- **Remove XML declaration** for Vue template variant only (optional, Vue can handle it)
- **Inline SVG in HTML:** Never use `<img>` tags; embed full SVG markup so DOM is accessible for JS
- **Non-scaling strokes:** Always use `vector-effect: non-scaling-stroke` in highlight styles
- **External images:** Leave `<image href="file://...">` untouched; note in report if not found

### CSS Selector Resolution
- Use `match: "auto"` mode by default
- If string matches valid CSS selector AND finds nodes → use selector
- Otherwise treat as element ID
- Always validate that target IDs exist in the SVG

### Offline-Friendly Output
- **Static:** Pure vanilla JS, zero external dependencies
- **D3:** Bundle local d3.min.js (MIT) or use tiny shim (select, selectAll, classed, on, attr only)
- **Vue3:** Bundle local vue.global.prod.js (MIT) with fallback to vanilla if Vue fails to load

### Accessibility
When a11y option is enabled, add to source elements:
```html
tabindex="0"
role="button"
aria-label="Highlights linked elements: {id1}, {id2}, ..."
```

## Edge Cases
- **Large files:** Minimize DOM operations; avoid re-serializing SVG multiple times
- **Transforms:** `getBBox()` respects transforms in modern browsers; handle nested SVGs by computing union across all targets
- **Duplicate IDs:** Flag in validation; SVGs must have unique IDs for proper linking
- **Empty/invalid targets:** Don't block generation; report in validation panel and JSON report

## Critical Implementation Fixes

### Group Element Highlighting
**Problem:** Group elements (`<g>`) with children don't highlight properly because groups are containers with no visual representation.

**Solution:** When applying highlight class, apply it to both the target element AND all its descendants:
```javascript
const target = document.getElementById(id);
target.classList.add('hl');
target.querySelectorAll('*').forEach(child => child.classList.add('hl'));
```

This is critical for SVGs exported from Inkscape where interactive elements are often groups.

### CSS Specificity for Inline Styles
**Problem:** Inline styles (e.g., `style="stroke:none"`) override CSS classes with higher specificity.

**Solution:** Use `!important` in highlight CSS to override inline styles:
```css
.hl {
    stroke: currentColor !important;
    stroke-width: 3 !important;
    vector-effect: non-scaling-stroke;
}
```

This is necessary because Inkscape and other SVG editors generate inline styles that would otherwise prevent highlighting.

### Hover + Click Interaction
**Problem:** Users expect both hover preview AND persistent click selection.

**Solution:** Don't make modes mutually exclusive. Track persistent selection state:
```javascript
let activeSource = null;  // Tracks clicked/locked element

// Hover handlers (always active)
source.addEventListener('mouseenter', () => {
    if (!activeSource) highlightLinks(source);  // Only if nothing locked
});

// Click handlers (if persist enabled)
if (PERSIST_ON_CLICK) {
    source.addEventListener('click', () => {
        if (activeSource === source) {
            activeSource = null;  // Unlock
            clearHighlights();
        } else {
            activeSource = source;  // Lock
            highlightLinks(source);
        }
    });
}
```

This provides hover for quick preview and click to lock selection.

### Interaction Mode Implementation
**Problem:** Users want bidirectional interaction (targets can be hovered to highlight sources) and multi-way interaction (all connected elements highlight together).

**Solution:** Add three interaction modes with corresponding data attributes:

```python
# After applying links, apply the interaction mode
builder = LinkBuilder(svg_tree, opts)
if interaction_mode == "two-way":
    builder.apply_bidirectional_links()  # Adds data-links-reverse
elif interaction_mode == "multi-way":
    builder.apply_multiway_links()      # Adds data-links-group
```

**JavaScript implementation:**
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
        // One-way (default)
        const links = elem.getAttribute('data-links');
        if (links) linkIds = links.split(',').map(s => s.trim());
    }

    return linkIds.filter(id => id);
}

// Get interactive elements based on mode
function getInteractiveElements() {
    let selector = '[data-links]';
    if (INTERACTION_MODE === 'two-way') {
        selector = '[data-links], [data-links-reverse]';
    } else if (INTERACTION_MODE === 'multi-way') {
        selector = '[data-links-group]';
    }
    return document.querySelectorAll(selector);
}
```

**Usage:**
```bash
# One-way (default): buttons highlight targets only
python -m app.cli --svg input.svg --json links.json --out output --interaction-mode one-way

# Two-way: buttons highlight targets, targets highlight buttons
python -m app.cli --svg input.svg --json links.json --out output --interaction-mode two-way

# Multi-way: any connected element highlights all others in the group
python -m app.cli --svg input.svg --json links.json --out output --interaction-mode multi-way
```

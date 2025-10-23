# Figure Legend Feature

## Overview

The Interactive SVG Generator now supports adding formatted figure legends to the generated HTML visualizations. Legends appear as a toggleable panel in the bottom-left corner of the page.

## Features

- **Markdown Support**: Full support for common Markdown formatting
- **Toggle Button**: Click the "📖 Legend" button to show/hide
- **Fixed Position**: Bottom-left overlay, doesn't interfere with SVG
- **Scrollable**: Long legends scroll within a max-height container
- **Styled**: Professional appearance with padding, shadows, and typography
- **All Variants**: Works with Static, D3, and Vue3 templates

## Usage

### GUI Mode

1. Open the application: `python -m app.gui`
2. Click on the **"Legend"** tab (next to Validation and Links Map)
3. Enter your legend text in the text area
4. The legend supports Markdown formatting (see examples below)
5. Click "Create Interactive HTML" to generate with legend

### CLI Mode

#### Option 1: Legend from File

Create a Markdown file (e.g., `legend.md`):

```markdown
# Figure 1: Interactive Network

This visualization shows the relationship between elements.

## Key Features

- **Red nodes**: Primary elements
- **Blue nodes**: Secondary elements
- *Hover* to highlight connections
- *Click* to lock selection (if persist mode enabled)

### Methods

Data collected from experiment A. Analysis performed using method B.

For more details, see [documentation](https://example.com).
```

Then use it with the CLI:

```bash
python -m app.cli \
  --svg figure.svg \
  --json links.json \
  --out output \
  --variants static \
  --legend legend.md
```

#### Option 2: Inline Legend Text

Pass the legend text directly as a command-line argument:

```bash
python -m app.cli \
  --svg figure.svg \
  --json links.json \
  --out output \
  --variants static \
  --legend "**Figure 1**: This demonstrates *interactive highlighting* of linked elements."
```

## Markdown Formatting Support

The legend converter supports the following Markdown syntax:

### Headers

```markdown
# Heading 1
## Heading 2
### Heading 3
```

Rendered as `<h1>`, `<h2>`, `<h3>` with appropriate styling.

### Text Formatting

```markdown
**bold text** or __bold text__
*italic text* or _italic text_
***bold italic*** or ___bold italic___
`inline code`
```

### Links

```markdown
[Link Text](https://example.com)
```

Opens in a new tab (`target="_blank"`).

### Lists

```markdown
- Item 1
- Item 2
- Item 3

* Also works
* With asterisks
```

### Paragraphs

Separate paragraphs with blank lines:

```markdown
First paragraph.

Second paragraph.
```

## Visual Appearance

### Button
- Position: Fixed bottom-left (20px from edges)
- Style: White background, rounded corners, shadow
- States: "📖 Legend" (closed) / "✖ Close" (open)
- Hover: Light gray background

### Legend Panel
- Position: Fixed bottom-left (below button when shown)
- Size: Max-width 400px, max-height 60vh
- Style: White background, padding, rounded corners, shadow
- Scrolling: Vertical scroll for long content
- Typography: 14px base font, larger headers
- Colors: Dark headers (#333), medium body text (#555)

## Example

### Input (Markdown)

```markdown
# Figure 2: Data Visualization

This interactive SVG demonstrates linked element highlighting.

## Instructions

1. **Hover** over source elements to preview links
2. **Click** to lock selection (persist mode)
3. **Click again** to unlock

### Color Legend

- **Blue elements**: Data points from Group A
- **Red elements**: Data points from Group B
- **Green lines**: Connection strength > 0.5

For questions, contact [support](mailto:support@example.com).
```

### Output (HTML)

When rendered in the browser, this creates a styled panel with:
- H1 header for the figure title
- H2 for "Instructions"
- Numbered list with bold emphasis
- H3 for "Color Legend"
- Bullet list with bold labels
- Email link that opens mail client

## Implementation Details

### Python (render.py)

The `_markdown_to_html()` method converts Markdown to HTML:

```python
def _markdown_to_html(self, text: str) -> str:
    """Convert simple Markdown to HTML."""
    # Handles headers, bold, italic, links, code, lists, paragraphs
```

### Templates

All three templates (static, d3, vue) include:
- CSS for legend styling
- HTML structure for button and panel
- JavaScript for toggle functionality

### CSS Classes

- `#legend-toggle`: The toggle button
- `#legend`: The legend panel
- Internal elements use standard HTML tags styled within `#legend`

## Testing

### Test with Sample Data

```bash
# Create a test legend
cat > test_legend.md << 'EOF'
# Test Legend

This is a **test** with *formatting*.

## Features
- Bullet lists
- **Bold text**
- [Links](https://example.com)
EOF

# Generate with legend
python -m app.cli \
  --svg examples/sample.svg \
  --json examples/sample_links.json \
  --out output \
  --variants static,d3,vue \
  --legend test_legend.md \
  --persist

# Open in browser
open output/sample_static.html
```

### Verify

1. ✅ Legend button appears in bottom-left
2. ✅ Click button to toggle legend visibility
3. ✅ Markdown formatting rendered correctly
4. ✅ Legend doesn't interfere with SVG interaction
5. ✅ Scrollable for long content

## Browser Compatibility

- ✅ Chrome/Edge (Chromium)
- ✅ Firefox
- ✅ Safari
- ✅ Mobile browsers (responsive design)

## Notes

- Legend is **optional** - if not provided, no button/panel is rendered
- Legend HTML is **sanitized** through Markdown conversion (no direct HTML injection)
- Legend is **self-contained** - no external dependencies
- Legend **position** is fixed and won't interfere with zoom/pan
- Legend **survives** zoom and interaction operations

## Future Enhancements

Possible future additions:
- Position options (top-left, top-right, bottom-right)
- Custom styling options
- Collapsible sections
- Search/filter functionality
- Export legend separately

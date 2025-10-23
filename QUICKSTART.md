# Quick Start Guide

## Installation

The conda environment `interactive_svg` has been created with all dependencies installed.

## Running the Application

### Option 1: GUI Mode (Recommended for beginners)

```bash
# Activate the conda environment
conda activate interactive_svg

# Run the GUI
python -m app.gui
```

Or with the full path:
```bash
/Users/srao/miniconda3/envs/interactive_svg/bin/python -m app.gui
```

### Option 2: CLI Mode (For automation)

```bash
conda activate interactive_svg

# Basic usage
python -m app.cli \
  --svg examples/sample.svg \
  --json examples/sample_links.json \
  --out output \
  --variants static

# With all options
python -m app.cli \
  --svg examples/sample.svg \
  --json examples/sample_links.json \
  --out output \
  --variants static,d3,vue \
  --persist \
  --zoom-click \
  --zoom-wheel \
  --dim-others \
  --highlight-style outline_brightness \
  --a11y \
  --verbose
```

## Testing the Example

Try the included example:

```bash
conda activate interactive_svg

# Generate interactive HTML
python -m app.cli \
  --svg examples/sample.svg \
  --json examples/sample_links.json \
  --out output \
  --variants static \
  --persist \
  --zoom-click

# Open the generated file
open output/sample_static.html
```

The example demonstrates:
- 4 clickable buttons (red, blue, green, multi)
- Each button highlights different linked elements
- The "multi" button highlights elements from all groups

## Running Tests

```bash
conda activate interactive_svg
pytest tests/
```

All tests should pass (16 total).

## Project Structure

```
interactive_svg_app/
├── app/
│   ├── gui.py              # PySide6 GUI application
│   ├── cli.py              # Command-line interface
│   └── generator/
│       ├── svg_io.py       # SVG loading/saving
│       ├── link_builder.py # Apply link mappings
│       ├── validate.py     # Validation & reporting
│       ├── render.py       # Template rendering
│       ├── templates/      # Jinja2 HTML templates
│       └── assets/         # Bundled JavaScript libraries
├── examples/
│   ├── sample.svg          # Demo SVG file
│   └── sample_links.json   # Demo link mapping
├── tests/                  # Pytest test suite
└── requirements.txt        # Python dependencies
```

## Next Steps

1. Create your own SVG file with unique element IDs
2. Create a JSON mapping file defining the links
3. Run the GUI or CLI to generate interactive HTML
4. Open the HTML file in a browser to see the interactivity

For detailed documentation, see README.md

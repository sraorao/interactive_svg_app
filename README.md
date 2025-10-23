# Interactive SVG Generator

A desktop application that converts SVG files into interactive HTML visualizations with multiple framework options (Static/D3/Vue3). Users can load SVGs with existing data-links or provide a JSON mapping file, configure interactivity options, and generate offline-friendly HTML files.

## Features

- Load SVG files and apply interactive link mappings
- Support for JSON-based link definitions
- Multiple output variants:
  - **Static**: Pure vanilla JavaScript
  - **D3**: D3.js-based interactivity
  - **Vue3**: Vue 3-based reactive components
- Configurable interaction modes:
  - Hover or click-to-toggle highlighting
  - Zoom to selection on click
  - Zoom with mouse wheel and drag
  - Dim non-highlighted elements
- Accessibility support (ARIA attributes, keyboard navigation)
- Validation and reporting of links
- Offline-friendly output (all dependencies bundled)

## Installation

### Quick Install (Recommended)

#### macOS
1. Download the latest `.dmg` file from [Releases](https://github.com/yourusername/interactive_svg_app/releases)
2. Open the `.dmg` and drag `InteractiveSVG.app` to Applications
3. Launch from Applications or Spotlight

#### Linux (Ubuntu/Debian)
```bash
# Download the .deb file, then:
sudo apt install ./interactive-svg-generator_1.0.0_amd64.deb
```

See [INSTALL.md](INSTALL.md) for detailed installation instructions, troubleshooting, and building from source.

### Install from Source

#### Prerequisites
- Conda/Miniconda installed
- Python 3.10+

#### Setup
1. Clone the repository:
```bash
git clone https://github.com/yourusername/interactive_svg_app.git
cd interactive_svg_app
```

2. Create and activate the conda environment:
```bash
conda create -n interactive_svg python=3.10 -y
conda activate interactive_svg
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Build (optional):
```bash
./build.sh  # Creates standalone executable
```

## Usage

### GUI Mode

Run the graphical interface:
```bash
python -m app.gui
```

Or with conda:
```bash
/Users/srao/miniconda3/envs/interactive_svg/bin/python -m app.gui
```

### CLI Mode

Generate interactive HTML from command line:
```bash
python -m app.cli --svg input.svg --json links.json --out output_dir --variants static,d3 --persist --zoom-click
```

#### CLI Options

- `--svg PATH`: Input SVG file (required)
- `--json PATH`: JSON mapping file (optional)
- `--out PATH`: Output directory (required)
- `--variants LIST`: Comma-separated variants (static,d3,vue)
- `--persist`: Toggle highlight on click instead of hover
- `--zoom-click`: Zoom to selection on click
- `--zoom-wheel`: Enable zoom with wheel/drag
- `--dim-others`: Dim non-highlighted elements
- `--highlight-style STYLE`: "outline" or "outline_brightness"
- `--a11y`: Add accessibility attributes
- `--match MODE`: Source match mode ("auto", "id", "selector")
- `--no-report`: Skip validation report generation
- `--verbose`: Verbose output

## JSON Mapping Format

Create a JSON file to define link relationships:

```json
{
  "links": [
    {
      "source": "element-id",
      "targets": ["target1", "target2", "target3"]
    },
    {
      "source": "#container rect.clickable",
      "targets": ["detail-panel"]
    }
  ],
  "match": "auto"
}
```

- `source`: Element ID or CSS selector
- `targets`: Array of element IDs to highlight
- `match`: "auto" (tries CSS selector, falls back to ID), "id", or "selector"

## SVG Requirements

- Elements must have unique `id` attributes
- Source elements will get `data-links="id1,id2,id3"` attributes
- Target IDs must exist in the SVG

## Output Files

Generated HTML files are **fully self-contained** and include:
- Inline SVG markup
- **Inlined JavaScript libraries** (D3/Vue code embedded directly, no external dependencies)
- Interactive behavior scripts
- CSS for highlighting
- No internet connection required to view the files

Additionally, a validation report JSON file is created with:
- Source and target counts
- Missing target warnings
- Duplicate ID warnings
- Configuration used

## Development

### Running Tests

```bash
/Users/srao/miniconda3/envs/interactive_svg/bin/pytest tests/
```

### Building Installers

Build standalone executables and installers:

```bash
# Build the application
./build.sh

# Create installer (platform-specific)
./create_dmg.sh     # macOS: creates .dmg installer
./create_deb.sh     # Linux: creates .deb package
```

**Output:**
- macOS: `dist/InteractiveSVG.app` and `dist/InteractiveSVG-1.0.0-macOS.dmg`
- Linux: `dist/InteractiveSVG` and `dist/interactive-svg-generator_1.0.0_amd64.deb`

See [INSTALL.md](INSTALL.md) for detailed build instructions.

## Architecture

```
app/
  gui.py                    # PySide6 GUI
  cli.py                    # Command-line interface
  generator/
    svg_io.py               # SVG loading/saving
    link_builder.py         # Apply JSON mappings
    validate.py             # Validation and reporting
    render.py               # Jinja2 template rendering
    templates/              # HTML templates
      static.html.j2
      d3.html.j2
      vue.html.j2
    assets/                 # Bundled JavaScript
      d3.min.js
      vue.global.prod.js
      svg-pan-zoom.min.js
```

## License

JavaScript libraries included:
- D3.js - MIT License
- Vue 3 - MIT License
- svg-pan-zoom - MIT License

## Example

See `examples/` directory for sample SVG and JSON files to test the application.

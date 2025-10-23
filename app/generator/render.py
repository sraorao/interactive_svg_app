"""Template rendering module for generating interactive HTML from SVG."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import sys
import jinja2
import re


def _get_resource_path(relative_path: str) -> Path:
    """
    Get absolute path to resource, works for dev and for PyInstaller.

    Args:
        relative_path: Relative path from project root

    Returns:
        Absolute path to resource
    """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = Path(sys._MEIPASS)
    except AttributeError:
        # Running in normal Python environment
        base_path = Path(__file__).parent.parent

    return base_path / relative_path


@dataclass
class RenderOptions:
    """Options for HTML rendering."""
    persist: bool = False  # Toggle highlight on click vs hover
    zoom_click: bool = False  # Zoom to selection on click
    zoom_wheel: bool = False  # Enable wheel/drag zoom
    dim_others: bool = False  # Dim non-highlighted elements
    highlight_style: str = "outline"  # "outline" or "outline_brightness"
    a11y: bool = False  # Accessibility features
    interaction_mode: str = "one-way"  # "one-way", "two-way", or "multi-way"
    legend: Optional[str] = None  # Figure legend text (supports Markdown)


class TemplateRenderer:
    """Renders SVG with interactive templates."""

    VARIANTS = ['static', 'd3', 'vue']

    def __init__(self, template_dir: Optional[Path] = None, assets_dir: Optional[Path] = None):
        """
        Initialize renderer.

        Args:
            template_dir: Directory containing Jinja2 templates
            assets_dir: Directory containing JavaScript assets
        """
        if template_dir is None:
            # Default to templates directory - works with PyInstaller
            template_dir = _get_resource_path('app/generator/templates')

        if assets_dir is None:
            # Default to assets directory - works with PyInstaller
            assets_dir = _get_resource_path('app/generator/assets')

        self.template_dir = template_dir
        self.assets_dir = assets_dir
        self.env = jinja2.Environment(
            loader=jinja2.FileSystemLoader(str(template_dir)),
            autoescape=jinja2.select_autoescape(['html', 'xml'])
        )

    def render_variant(self, name: str, svg_markup: str, options: RenderOptions,
                      out_path: Path) -> None:
        """
        Render a specific variant template.

        Args:
            name: Variant name ('static', 'd3', 'vue')
            svg_markup: SVG markup as string
            options: Render options
            out_path: Output file path

        Raises:
            ValueError: If variant name is invalid
            jinja2.TemplateNotFound: If template file doesn't exist
        """
        if name not in self.VARIANTS:
            raise ValueError(f"Invalid variant: {name}. Must be one of {self.VARIANTS}")

        template_name = f"{name}.html.j2"
        template = self.env.get_template(template_name)

        # Prepare template context
        context = self._build_context(svg_markup, options)

        # Render template
        html = template.render(**context)

        # Write output
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding='utf-8')

    def render_all_variants(self, svg_markup: str, options: RenderOptions,
                           output_dir: Path, base_name: str,
                           variants: Optional[list[str]] = None) -> list[Path]:
        """
        Render all requested variants.

        Args:
            svg_markup: SVG markup as string
            options: Render options
            output_dir: Output directory
            base_name: Base name for output files
            variants: List of variants to render (defaults to all)

        Returns:
            List of generated file paths
        """
        if variants is None:
            variants = self.VARIANTS

        generated_files = []

        for variant in variants:
            out_path = output_dir / f"{base_name}_{variant}.html"
            self.render_variant(variant, svg_markup, options, out_path)
            generated_files.append(out_path)

        return generated_files

    def _build_context(self, svg_markup: str, options: RenderOptions) -> dict:
        """
        Build template context from options.

        Args:
            svg_markup: SVG markup string
            options: Render options

        Returns:
            Dict of template variables
        """
        legend_html = None
        if options.legend:
            # Check if it's already HTML (from GUI rich text editor) or Markdown
            if options.legend.strip().startswith('<'):
                # Already HTML
                legend_html = options.legend
            else:
                # Markdown, convert it
                legend_html = self._markdown_to_html(options.legend)

        return {
            'inline_svg': svg_markup,
            'persist': options.persist,
            'zoom_click': options.zoom_click,
            'zoom_wheel': options.zoom_wheel,
            'dim_others': options.dim_others,
            'a11y': options.a11y,
            'interaction_mode': options.interaction_mode,
            'legend': legend_html,
            'css_highlight': self._get_highlight_css(options.highlight_style),
            'zoom_utils_js': self._get_zoom_utils_js() if options.zoom_click or options.zoom_wheel else '',
            'd3_js': self._read_asset('d3.min.js'),
            'vue_js': self._read_asset('vue.global.prod.js'),
            'svg_pan_zoom_js': self._read_asset('svg-pan-zoom.min.js')
        }

    def _get_highlight_css(self, style: str) -> str:
        """
        Get CSS for highlight style.

        Args:
            style: "outline" or "outline_brightness"

        Returns:
            CSS string
        """
        if style == "outline_brightness":
            return """
.hl {
    stroke: currentColor !important;
    stroke-width: 3 !important;
    filter: brightness(1.35);
    vector-effect: non-scaling-stroke;
}
            """.strip()
        else:  # "outline"
            return """
.hl {
    stroke: currentColor !important;
    stroke-width: 3 !important;
    fill-opacity: 1;
    vector-effect: non-scaling-stroke;
}
            """.strip()

    def _get_zoom_utils_js(self) -> str:
        """
        Get zoom utility JavaScript.

        Returns:
            JavaScript code for zoom utilities
        """
        # Simple viewBox manipulation utility (~50 lines)
        return """
// Simple SVG zoom utility
const SVGZoomUtil = {
    zoomToElements: function(svg, elements, padding = 10, duration = 500) {
        if (!elements || elements.length === 0) return;

        const viewBox = svg.viewBox.baseVal;
        const bbox = this.getUnionBBox(svg, elements);

        if (!bbox) return;

        const newViewBox = {
            x: bbox.x - padding,
            y: bbox.y - padding,
            width: bbox.width + padding * 2,
            height: bbox.height + padding * 2
        };

        this.animateViewBox(svg, viewBox, newViewBox, duration);
    },

    getUnionBBox: function(svg, elements) {
        let minX = Infinity, minY = Infinity;
        let maxX = -Infinity, maxY = -Infinity;

        for (const elem of elements) {
            try {
                const bbox = elem.getBBox();
                minX = Math.min(minX, bbox.x);
                minY = Math.min(minY, bbox.y);
                maxX = Math.max(maxX, bbox.x + bbox.width);
                maxY = Math.max(maxY, bbox.y + bbox.height);
            } catch (e) {
                // Element might not support getBBox
                continue;
            }
        }

        if (!isFinite(minX)) return null;

        return {
            x: minX,
            y: minY,
            width: maxX - minX,
            height: maxY - minY
        };
    },

    animateViewBox: function(svg, from, to, duration) {
        const startTime = performance.now();

        function easeInOutQuad(t) {
            return t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t;
        }

        function animate(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const ease = easeInOutQuad(progress);

            const x = from.x + (to.x - from.x) * ease;
            const y = from.y + (to.y - from.y) * ease;
            const width = from.width + (to.width - from.width) * ease;
            const height = from.height + (to.height - from.height) * ease;

            svg.setAttribute('viewBox', `${x} ${y} ${width} ${height}`);

            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        }

        requestAnimationFrame(animate);
    }
};
        """.strip()

    def _read_asset(self, filename: str) -> str:
        """
        Read JavaScript asset file content.

        Args:
            filename: Name of the asset file

        Returns:
            File content as string
        """
        asset_path = self.assets_dir / filename
        if asset_path.exists():
            return asset_path.read_text(encoding='utf-8')
        return ''

    def _markdown_to_html(self, text: str) -> str:
        """
        Convert simple Markdown to HTML.

        Args:
            text: Markdown text

        Returns:
            HTML string
        """
        if not text:
            return ''

        html = text

        # Headers
        html = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)

        # Bold and italic
        html = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', html)
        html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
        html = re.sub(r'___(.+?)___', r'<strong><em>\1</em></strong>', html)
        html = re.sub(r'__(.+?)__', r'<strong>\1</strong>', html)
        html = re.sub(r'_(.+?)_', r'<em>\1</em>', html)

        # Links
        html = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2" target="_blank">\1</a>', html)

        # Code (inline)
        html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)

        # Lists (simple bullet lists)
        lines = html.split('\n')
        in_list = False
        result_lines = []
        for line in lines:
            if line.strip().startswith('- ') or line.strip().startswith('* '):
                if not in_list:
                    result_lines.append('<ul>')
                    in_list = True
                item = line.strip()[2:]
                result_lines.append(f'<li>{item}</li>')
            else:
                if in_list:
                    result_lines.append('</ul>')
                    in_list = False
                result_lines.append(line)

        if in_list:
            result_lines.append('</ul>')

        html = '\n'.join(result_lines)

        # Paragraphs (lines separated by blank lines)
        paragraphs = html.split('\n\n')
        formatted_paragraphs = []
        for para in paragraphs:
            para = para.strip()
            if para and not para.startswith('<'):
                para = f'<p>{para}</p>'
            formatted_paragraphs.append(para)

        html = '\n'.join(formatted_paragraphs)

        return html


def render_variant(name: str, svg_markup: str, options: RenderOptions, out_path: Path) -> None:
    """
    Convenience function to render a variant.

    Args:
        name: Variant name
        svg_markup: SVG markup string
        options: Render options
        out_path: Output path
    """
    renderer = TemplateRenderer()
    renderer.render_variant(name, svg_markup, options, out_path)

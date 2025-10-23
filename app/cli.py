"""Command-line interface for Interactive SVG Generator."""

import argparse
import json
import sys
from pathlib import Path

from .generator import svg_io, link_builder, validate, render


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Generate interactive HTML from SVG files with linked elements"
    )

    parser.add_argument(
        '--svg',
        type=Path,
        required=True,
        help='Input SVG file path'
    )

    parser.add_argument(
        '--json',
        type=Path,
        help='JSON mapping file path (optional)'
    )

    parser.add_argument(
        '--out',
        type=Path,
        required=True,
        help='Output directory for generated HTML files'
    )

    parser.add_argument(
        '--variants',
        type=str,
        default='static',
        help='Comma-separated list of variants (static,d3,vue). Default: static'
    )

    parser.add_argument(
        '--persist',
        action='store_true',
        help='Toggle highlight on click instead of hover'
    )

    parser.add_argument(
        '--zoom-click',
        action='store_true',
        help='Zoom to highlighted elements on click'
    )

    parser.add_argument(
        '--zoom-wheel',
        action='store_true',
        help='Enable zoom with mouse wheel and drag'
    )

    parser.add_argument(
        '--dim-others',
        action='store_true',
        help='Dim non-highlighted elements'
    )

    parser.add_argument(
        '--highlight-style',
        choices=['outline', 'outline_brightness'],
        default='outline',
        help='Highlight visual style. Default: outline'
    )

    parser.add_argument(
        '--a11y',
        action='store_true',
        help='Add accessibility attributes (tabindex, role, aria-label)'
    )

    parser.add_argument(
        '--match',
        choices=['auto', 'id', 'selector'],
        default='auto',
        help='Source matching mode. Default: auto'
    )

    parser.add_argument(
        '--interaction-mode',
        choices=['one-way', 'two-way', 'multi-way'],
        default='one-way',
        help='Interaction mode: one-way (source→targets), two-way (source⇄targets), multi-way (all connected). Default: one-way'
    )

    parser.add_argument(
        '--legend',
        type=str,
        help='Legend text (supports Markdown) or path to text/markdown file'
    )

    parser.add_argument(
        '--no-report',
        action='store_true',
        help='Skip generating validation report JSON'
    )

    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Verbose output'
    )

    args = parser.parse_args()

    try:
        # Validate inputs
        if not args.svg.exists():
            print(f"Error: SVG file not found: {args.svg}", file=sys.stderr)
            return 1

        if args.json and not args.json.exists():
            print(f"Error: JSON file not found: {args.json}", file=sys.stderr)
            return 1

        # Create output directory
        args.out.mkdir(parents=True, exist_ok=True)

        # Load SVG
        if args.verbose:
            print(f"Loading SVG: {args.svg}")
        svg_tree = svg_io.load_svg(args.svg)

        # Strip ICC color profiles (not supported in browsers)
        svg_io.strip_icc_colors(svg_tree)

        # Apply JSON links if provided
        warnings = []
        if args.json:
            if args.verbose:
                print(f"Applying links from: {args.json}")
            json_data = json.loads(args.json.read_text())
            opts = link_builder.LinkOptions(
                a11y=args.a11y,
                match_mode=args.match
            )
            warnings = link_builder.apply_links(svg_tree, json_data, args.match, opts)

            if warnings:
                print("\nWarnings during link application:")
                for w in warnings:
                    print(f"  - {w.message}")

            # Apply interaction mode
            if args.verbose:
                print(f"Applying interaction mode: {args.interaction_mode}")
            builder = link_builder.LinkBuilder(svg_tree, opts)
            if args.interaction_mode == "two-way":
                builder.apply_bidirectional_links()
            elif args.interaction_mode == "multi-way":
                builder.apply_multiway_links()

        # Validate
        if args.verbose:
            print("Validating SVG...")
        validation_result = validate.validate_svg(svg_tree)

        # Print validation summary
        print(f"\nValidation Results:")
        print(f"  Sources: {validation_result.sources_count}")
        print(f"  Links: {validation_result.links_count}")

        if validation_result.missing_targets:
            print(f"  Missing targets: {len(validation_result.missing_targets)}")
            if args.verbose:
                for target in validation_result.missing_targets:
                    print(f"    - {target}")

        if validation_result.duplicate_ids:
            print(f"  Duplicate IDs: {len(validation_result.duplicate_ids)}")
            if args.verbose:
                for elem_id, count in validation_result.duplicate_ids.items():
                    print(f"    - {elem_id} (appears {count} times)")

        # Parse variants
        variants = [v.strip() for v in args.variants.split(',')]
        valid_variants = ['static', 'd3', 'vue']
        for variant in variants:
            if variant not in valid_variants:
                print(f"Error: Invalid variant '{variant}'. Must be one of: {', '.join(valid_variants)}",
                      file=sys.stderr)
                return 1

        # Get SVG markup
        svg_markup = svg_io.get_svg_markup(svg_tree)

        # Process legend (can be text or file path)
        legend_text = None
        if args.legend:
            legend_path = Path(args.legend)
            if legend_path.exists() and legend_path.is_file():
                # It's a file, read it
                if args.verbose:
                    print(f"Reading legend from file: {legend_path}")
                legend_text = legend_path.read_text(encoding='utf-8')
            else:
                # It's direct text
                legend_text = args.legend

        # Prepare render options
        options = render.RenderOptions(
            persist=args.persist,
            zoom_click=args.zoom_click,
            zoom_wheel=args.zoom_wheel,
            dim_others=args.dim_others,
            highlight_style=args.highlight_style,
            a11y=args.a11y,
            interaction_mode=args.interaction_mode,
            legend=legend_text
        )

        # Render variants
        if args.verbose:
            print(f"\nGenerating variants: {', '.join(variants)}")

        renderer = render.TemplateRenderer()
        base_name = args.svg.stem
        generated_files = renderer.render_all_variants(
            svg_markup, options, args.out, base_name, variants
        )

        print(f"\nGenerated files:")
        for file_path in generated_files:
            print(f"  - {file_path}")

        # Generate validation report
        if not args.no_report:
            report_path = args.out / f"{base_name}-report.json"
            report_data = validate.generate_validation_report(validation_result)
            report_data['variants'] = variants
            report_data['options'] = {
                'persist': options.persist,
                'zoom_click': options.zoom_click,
                'zoom_wheel': options.zoom_wheel,
                'dim_others': options.dim_others,
                'highlight_style': options.highlight_style,
                'a11y': options.a11y
            }
            report_path.write_text(json.dumps(report_data, indent=2))
            print(f"  - {report_path}")

        print(f"\nOutput directory: {args.out}")
        return 0

    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

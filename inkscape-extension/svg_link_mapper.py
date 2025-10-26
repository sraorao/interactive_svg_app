#!/usr/bin/env python3
"""
Inkscape extension for generating JSON link mapping files
for the Interactive SVG Generator application.

Supports two modes:
- Single mode: First selected element = source, rest = targets
- Batch mode: Each group's first child = source, rest = targets
"""

import json
import os
import inkex
from pathlib import Path
from inkex import Group


class LinkMapperExtension(inkex.EffectExtension):
    """Generate JSON link mapping for Interactive SVG Generator"""

    def add_arguments(self, pars):
        """Define command-line arguments from .inx parameters"""
        pars.add_argument("--file_mode", type=str, default="overwrite",
                         help="File handling mode: overwrite, append, or new")
        pars.add_argument("--filename", type=str, default="",
                         help="Custom output filename (optional)")
        pars.add_argument("--source_position", type=str, default="first",
                         help="Source element position in group: first or last")
        pars.add_argument("--match_mode", type=str, default="auto",
                         help="Match mode: auto, id, or selector")

    def effect(self):
        """Main entry point for the extension"""
        try:
            # Check if document is saved
            svg_path = self.get_document_path()

            # Analyze selection and determine mode
            mode, groups, loose_elements = self.analyze_selection()

            # Process based on mode
            if mode == 'single':
                links, warnings = self.process_single_mode(loose_elements)
            else:  # batch
                links, warnings = self.process_batch_mode(groups, loose_elements)

            # Determine base filename
            if self.options.filename:
                base_name = self.options.filename.replace('.json', '')
            else:
                svg_basename = svg_path.stem
                base_name = f"{svg_basename}_links"

            # Get/create interactive directory
            interactive_dir = svg_path.parent / 'interactive'
            interactive_dir.mkdir(exist_ok=True)

            # Handle file mode
            if self.options.file_mode == 'overwrite':
                output_path = self.find_latest_json(interactive_dir, base_name)

                if not output_path:
                    # No existing file - create new one
                    output_path = interactive_dir / f"{base_name}.json"
                    existing_links = []
                    json_data = {"links": links, "match": self.options.match_mode}
                    mode_action = "created_new"
                else:
                    # File exists - overwrite it
                    existing_data = self.load_json(output_path)
                    existing_links = existing_data.get('links', [])
                    json_data = {"links": links, "match": self.options.match_mode}
                    mode_action = "overwrote"

            elif self.options.file_mode == 'append':
                output_path = self.find_latest_json(interactive_dir, base_name)

                if not output_path:
                    # No file to append to - this IS an error
                    raise inkex.AbortExtension(
                        f"No existing JSON file found to append to.\n\n"
                        f"Expected pattern: interactive/{base_name}*.json\n\n"
                        "Please use 'Overwrite' or 'Create new JSON' mode first."
                    )

                existing_data = self.load_json(output_path)
                existing_links = existing_data.get('links', [])
                merged_links, skipped = self.merge_links(existing_links, links)
                warnings.extend(skipped)
                json_data = {"links": merged_links, "match": self.options.match_mode}
                mode_action = "appended"

            else:  # 'new'
                output_path, filename = self.get_new_versioned_path(interactive_dir, base_name)
                existing_links = []
                json_data = {"links": links, "match": self.options.match_mode}
                mode_action = "created"

            # Write JSON file
            self.save_json(output_path, json_data)

            # Show success message
            filename = output_path.name
            self.show_success_message(filename, links, existing_links, mode_action, warnings)

        except inkex.AbortExtension as e:
            # Re-raise AbortExtension (already has user message)
            raise
        except Exception as e:
            # Catch any other errors and show user-friendly message
            inkex.errormsg(f"Error: {str(e)}")
            raise inkex.AbortExtension()

    def get_document_path(self):
        """Get the path of the current SVG document"""
        svg_path = None

        # Try to get the document path from various sources
        # Method 1: Check environment variable (Inkscape sometimes sets this)
        if 'DOCUMENT_PATH' in os.environ:
            svg_path = os.environ['DOCUMENT_PATH']

        # Method 2: Use document_path() if available (newer inkex)
        if not svg_path and hasattr(self, 'document_path') and callable(self.document_path):
            try:
                svg_path = self.document_path()
            except:
                pass

        # Method 3: Check svg.base or svg.docname (older inkex)
        if not svg_path:
            if hasattr(self.svg, 'docname') and self.svg.docname:
                svg_path = self.svg.docname
            elif hasattr(self.svg, 'base') and self.svg.base:
                svg_path = self.svg.base

        # Method 4: Try input_file, but verify it's not a temp file
        if not svg_path and hasattr(self.options, 'input_file'):
            input_file = self.options.input_file
            if input_file and not ('ink_ext_' in str(input_file) or '/tmp/' in str(input_file)):
                svg_path = input_file

        # Validate we got a file path
        if not svg_path or svg_path == '-':
            raise inkex.AbortExtension(
                "Please save your SVG file before generating link mapping.\n\n"
                "File → Save or File → Save As...\n\n"
                "The extension needs to know where to create the 'interactive' folder."
            )

        svg_path_str = str(svg_path)

        # Check if it's a temp file - if so, we can't proceed
        if '/tmp/' in svg_path_str or 'ink_ext_' in svg_path_str:
            # Try to extract filename from SVG metadata
            docname = self.svg.get('{http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd}docname')
            if not docname:
                docname = self.svg.get('sodipodi:docname')

            error_msg = "Cannot determine the save location of your SVG file.\n\n"
            if docname:
                error_msg += f"Document name: {docname}\n\n"
            error_msg += (
                "This happens when:\n"
                "• The file hasn't been saved yet\n"
                "• The file is in a temporary location\n\n"
                "Please:\n"
                "1. Save your SVG file (File → Save or Ctrl+S)\n"
                "2. Note the location where you saved it\n"
                "3. Run this extension again\n\n"
                "The extension will create an 'interactive' folder\n"
                "in the same directory as your SVG file."
            )
            raise inkex.AbortExtension(error_msg)

        # Handle file:// URLs
        if svg_path_str.startswith('file://'):
            svg_path_str = svg_path_str[7:]

        return Path(svg_path_str)

    def analyze_selection(self):
        """
        Analyze selection and determine processing mode.

        Returns:
            tuple: (mode, groups, loose_elements)
                mode: 'single' or 'batch'
                groups: list of Group elements
                loose_elements: list of non-Group elements
        """
        if not self.svg.selection:
            raise inkex.AbortExtension(
                "No elements selected.\n\n"
                "Please select:\n"
                "• At least 2 elements for a single link, or\n"
                "• One or more groups (each with 2+ children) for batch mode"
            )

        # Separate groups from loose elements
        groups = []
        loose_elements = []

        for elem in self.svg.selection:
            if isinstance(elem, Group):
                groups.append(elem)
            else:
                loose_elements.append(elem)

        # Determine mode based on selection
        if len(groups) > 0:
            # Batch mode: at least one group selected
            return ('batch', groups, loose_elements)
        elif len(loose_elements) >= 2:
            # Single mode: only loose elements, at least 2
            return ('single', [], loose_elements)
        elif len(loose_elements) == 1:
            raise inkex.AbortExtension(
                "Need at least 2 elements for a single link.\n\n"
                "Please select:\n"
                "• One more element, or\n"
                "• Use groups for batch mode"
            )
        else:
            raise inkex.AbortExtension(
                "No valid elements or groups selected.\n\n"
                "Please select:\n"
                "• At least 2 elements for a single link, or\n"
                "• One or more groups (each with 2+ children) for batch mode"
            )

    def process_single_mode(self, loose_elements):
        """
        Process selection as a single link.
        First element = source, remaining = targets.

        Args:
            loose_elements: List of selected elements

        Returns:
            tuple: (links, warnings)
                links: List of link dictionaries
                warnings: List of warning messages
        """
        source = loose_elements[0]
        targets = loose_elements[1:]

        source_id = self.ensure_element_id(source)
        target_ids = [self.ensure_element_id(t) for t in targets]

        links = [{
            "source": source_id,
            "targets": target_ids
        }]

        return links, []

    def process_batch_mode(self, groups, loose_elements):
        """
        Process selection as batch mode.
        Each group: first child = source, rest = targets.
        Only direct children are considered.

        Args:
            groups: List of Group elements
            loose_elements: List of non-Group elements (will be skipped)

        Returns:
            tuple: (links, warnings)
                links: List of link dictionaries
                warnings: List of warning messages
        """
        links = []
        warnings = []

        # Warn about skipped loose elements
        if loose_elements:
            elem_ids = [e.get('id', 'unnamed') for e in loose_elements]
            warnings.append(
                f"Skipped {len(loose_elements)} loose element(s) in batch mode: {', '.join(elem_ids)}"
            )

        # Process each group
        for group in groups:
            # Get only direct children (not nested descendants)
            # Filter out non-element nodes (comments, text nodes, etc.)
            children = [child for child in group if isinstance(child, inkex.BaseElement)]

            if len(children) < 2:
                group_id = group.get('id', 'unnamed')
                warnings.append(
                    f"Skipped group '{group_id}' - needs at least 2 children (has {len(children)})"
                )
                continue

            # Determine source based on user preference
            # In Inkscape, XML order is stacking order (bottom to top)
            # 'first' = top-most element (reverse to get first-selected)
            # 'last' = bottom-most element (use XML order as-is)
            if self.options.source_position == 'first':
                children = list(reversed(children))

            # First child in list = source, rest = targets
            source = children[0]
            targets = children[1:]

            source_id = self.ensure_element_id(source)
            target_ids = [self.ensure_element_id(t) for t in targets]

            links.append({
                "source": source_id,
                "targets": target_ids
            })

        # Check if we got any valid links
        if not links:
            raise inkex.AbortExtension(
                "No valid groups to process.\n\n"
                "All selected groups had fewer than 2 children.\n"
                "Each group must contain at least 2 elements:\n"
                "• First child = source\n"
                "• Remaining children = targets"
            )

        return links, warnings

    def ensure_element_id(self, element):
        """
        Ensure element has an ID, generate if missing.

        Args:
            element: SVG element

        Returns:
            str: Element ID
        """
        elem_id = element.get('id')

        if not elem_id:
            # Generate unique ID using Inkscape's mechanism
            # Use tag name without namespace for ID prefix
            tag_name = element.tag.split('}')[-1] if '}' in element.tag else element.tag
            elem_id = self.svg.get_unique_id(tag_name)
            element.set('id', elem_id)

        return elem_id

    def find_latest_json(self, interactive_dir, base_name):
        """
        Find the most recently modified JSON file matching the pattern.
        Uses file modification time, not version numbers.

        Args:
            interactive_dir: Path to interactive folder
            base_name: Base filename (e.g., "my_drawing_links")

        Returns:
            Path object or None if no matching files found
        """
        # Pattern matches: base_name.json, base_name_1.json, base_name_anything.json
        pattern = f"{base_name}*.json"
        matching_files = list(interactive_dir.glob(pattern))

        if not matching_files:
            return None

        # Sort by modification time, most recent first
        matching_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)

        return matching_files[0]  # Most recently modified

    def get_new_versioned_path(self, interactive_dir, base_name):
        """
        Get a new versioned filename that doesn't exist yet.

        Args:
            interactive_dir: Path to interactive folder
            base_name: Base filename

        Returns:
            tuple: (output_path, filename)
        """
        # Find next available version
        json_path = interactive_dir / f"{base_name}.json"

        if not json_path.exists():
            return json_path, f"{base_name}.json"

        # File exists, find versioned name
        counter = 1
        while True:
            versioned_name = f"{base_name}_{counter}.json"
            json_path = interactive_dir / versioned_name
            if not json_path.exists():
                return json_path, versioned_name
            counter += 1

    def load_json(self, json_path):
        """
        Load and parse existing JSON file.

        Args:
            json_path: Path to JSON file

        Returns:
            dict: Parsed JSON data
        """
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise inkex.AbortExtension(
                f"Error reading {json_path.name}:\n"
                f"Invalid JSON format: {str(e)}\n\n"
                "Please check the file or create a new one."
            )
        except Exception as e:
            raise inkex.AbortExtension(
                f"Error reading {json_path.name}: {str(e)}"
            )

    def merge_links(self, existing_links, new_links):
        """
        Merge new links with existing, skipping duplicates.

        Args:
            existing_links: List of existing link dicts
            new_links: List of new link dicts to add

        Returns:
            tuple: (merged_links, warnings)
                merged_links: Combined list
                warnings: List of skip messages
        """
        # Build set of existing source IDs
        existing_sources = {link['source'] for link in existing_links}

        # Start with all existing links
        merged = list(existing_links)
        skipped_warnings = []

        # Add new links, skipping duplicates
        for new_link in new_links:
            source = new_link['source']
            if source in existing_sources:
                skipped_warnings.append(
                    f"Skipped duplicate source '{source}' - already exists in JSON"
                )
            else:
                merged.append(new_link)
                existing_sources.add(source)

        return merged, skipped_warnings

    def save_json(self, output_path, json_data):
        """
        Write JSON data to file with pretty formatting.

        Args:
            output_path: Path to output file
            json_data: Dictionary to write as JSON
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False)
        except PermissionError:
            raise inkex.AbortExtension(
                f"Cannot write to file: {output_path}\n\n"
                "Please check file permissions."
            )
        except Exception as e:
            raise inkex.AbortExtension(
                f"Error writing JSON file: {str(e)}"
            )

    def show_success_message(self, filename, new_links, existing_links, mode_action, warnings):
        """
        Display success message with complete details.

        Args:
            filename: Name of JSON file
            new_links: List of newly added/created links
            existing_links: List of links that existed before (empty for 'new' mode)
            mode_action: 'created', 'created_new', 'appended', or 'overwrote'
            warnings: List of warning messages
        """
        msg_parts = []

        # Header based on mode
        if mode_action == 'created':
            msg_parts.append(f"✓ Created interactive/{filename}")
            msg_parts.append("")
            msg_parts.append(f"Links created: {len(new_links)}")

        elif mode_action == 'created_new':
            # Overwrite mode but no file existed
            msg_parts.append(f"✓ Created interactive/{filename}")
            msg_parts.append("")
            msg_parts.append("(No existing file found - created new)")
            msg_parts.append(f"Links created: {len(new_links)}")

        elif mode_action == 'appended':
            msg_parts.append(f"✓ Appended to interactive/{filename}")
            msg_parts.append("")
            msg_parts.append(f"Total links now: {len(existing_links) + len(new_links)} "
                            f"({len(existing_links)} existing + {len(new_links)} new)")

        else:  # overwrote
            msg_parts.append(f"✓ Overwrote interactive/{filename}")
            msg_parts.append("")
            if existing_links:
                msg_parts.append(f"Links replaced: {len(new_links)} (was {len(existing_links)})")
            else:
                msg_parts.append(f"Links created: {len(new_links)}")

        # Show new links
        if new_links:
            msg_parts.append("")
            msg_parts.append("New links:" if mode_action == 'appended' else "Links:")
            for link in new_links:
                source = link['source']
                targets = ', '.join(link['targets'])
                msg_parts.append(f"  • {source} → {targets}")

        # Show existing links (for append mode)
        if mode_action == 'appended' and existing_links:
            msg_parts.append("")
            msg_parts.append("Existing links preserved:")
            for link in existing_links:
                source = link['source']
                targets = ', '.join(link['targets'])
                msg_parts.append(f"  • {source} → {targets}")

        # Show warnings
        if warnings:
            msg_parts.append("")
            msg_parts.append("Warnings:")
            for warning in warnings:
                msg_parts.append(f"  ⚠ {warning}")

        # Show message
        inkex.errormsg('\n'.join(msg_parts))


# Entry point for Inkscape
if __name__ == '__main__':
    LinkMapperExtension().run()

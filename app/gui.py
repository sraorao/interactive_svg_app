"""PySide6 GUI for Interactive SVG Application."""

import sys
import json
from pathlib import Path
from typing import Optional

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QFileDialog, QCheckBox,
    QGroupBox, QComboBox, QTextEdit, QTableWidget, QTableWidgetItem,
    QMessageBox, QTabWidget, QToolBar, QFontComboBox, QSpinBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QTextCharFormat, QColor, QAction

# Import generator modules - use try/except for PyInstaller compatibility
try:
    # When run as a package (python -m app.gui)
    from .generator import svg_io, link_builder, validate, render
except ImportError:
    # When run directly or from PyInstaller
    from app.generator import svg_io, link_builder, validate, render


class InteractiveSVGApp(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Interactive SVG Generator")
        self.setMinimumSize(900, 700)

        # State
        self.svg_path: Optional[Path] = None
        self.json_path: Optional[Path] = None
        self.output_dir: Optional[Path] = None
        self.svg_tree = None
        self.validation_result = None

        self.setup_ui()

    def setup_ui(self):
        """Setup the user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        # File selection section
        file_group = self.create_file_selection_group()
        main_layout.addWidget(file_group)

        # Options section
        options_group = self.create_options_group()
        main_layout.addWidget(options_group)

        # Validation/Preview section
        validation_tabs = self.create_validation_tabs()
        main_layout.addWidget(validation_tabs)

        # Action buttons
        button_layout = self.create_action_buttons()
        main_layout.addLayout(button_layout)

    def create_file_selection_group(self) -> QGroupBox:
        """Create file selection group."""
        group = QGroupBox("Files")
        layout = QVBoxLayout()

        # SVG file
        svg_layout = QHBoxLayout()
        svg_layout.addWidget(QLabel("SVG File:"))
        self.svg_input = QLineEdit()
        self.svg_input.setReadOnly(True)
        svg_layout.addWidget(self.svg_input)
        svg_btn = QPushButton("Browse...")
        svg_btn.clicked.connect(self.select_svg_file)
        svg_layout.addWidget(svg_btn)
        layout.addLayout(svg_layout)

        # JSON file (optional)
        json_layout = QHBoxLayout()
        json_layout.addWidget(QLabel("JSON Mapping (optional):"))
        self.json_input = QLineEdit()
        self.json_input.setReadOnly(True)
        json_layout.addWidget(self.json_input)
        json_btn = QPushButton("Browse...")
        json_btn.clicked.connect(self.select_json_file)
        json_layout.addWidget(json_btn)
        layout.addLayout(json_layout)

        # Output directory
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("Output Directory:"))
        self.output_input = QLineEdit()
        self.output_input.setReadOnly(True)
        output_layout.addWidget(self.output_input)
        output_btn = QPushButton("Browse...")
        output_btn.clicked.connect(self.select_output_dir)
        output_layout.addWidget(output_btn)
        layout.addLayout(output_layout)

        group.setLayout(layout)
        return group

    def create_options_group(self) -> QGroupBox:
        """Create options group."""
        group = QGroupBox("Interactivity Options")
        layout = QVBoxLayout()

        # Variants selection
        variants_layout = QHBoxLayout()
        variants_layout.addWidget(QLabel("Variants:"))
        self.variant_static = QCheckBox("Static")
        self.variant_static.setChecked(True)
        self.variant_d3 = QCheckBox("D3")
        self.variant_vue = QCheckBox("Vue3")
        variants_layout.addWidget(self.variant_static)
        variants_layout.addWidget(self.variant_d3)
        variants_layout.addWidget(self.variant_vue)
        variants_layout.addStretch()
        layout.addLayout(variants_layout)

        # Interaction options
        options_layout = QHBoxLayout()
        self.persist_check = QCheckBox("Persist on Click")
        self.zoom_click_check = QCheckBox("Zoom on Click")
        self.zoom_wheel_check = QCheckBox("Zoom with Wheel/Drag")
        self.dim_others_check = QCheckBox("Dim Others")
        options_layout.addWidget(self.persist_check)
        options_layout.addWidget(self.zoom_click_check)
        options_layout.addWidget(self.zoom_wheel_check)
        options_layout.addWidget(self.dim_others_check)
        options_layout.addStretch()
        layout.addLayout(options_layout)

        # Highlight style
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel("Highlight Style:"))
        self.highlight_combo = QComboBox()
        self.highlight_combo.addItems(["Outline only", "Outline + brightness"])
        style_layout.addWidget(self.highlight_combo)
        style_layout.addStretch()
        layout.addLayout(style_layout)

        # Accessibility
        a11y_layout = QHBoxLayout()
        self.a11y_check = QCheckBox("Enable Accessibility (tabindex, role, aria-label)")
        a11y_layout.addWidget(self.a11y_check)
        a11y_layout.addStretch()
        layout.addLayout(a11y_layout)

        # Match mode
        match_layout = QHBoxLayout()
        match_layout.addWidget(QLabel("Source Match Mode:"))
        self.match_combo = QComboBox()
        self.match_combo.addItems(["Auto", "ID only", "CSS Selector only"])
        match_layout.addWidget(self.match_combo)
        match_layout.addStretch()
        layout.addLayout(match_layout)

        # Interaction mode
        interaction_layout = QHBoxLayout()
        interaction_layout.addWidget(QLabel("Interaction Mode:"))
        self.interaction_combo = QComboBox()
        self.interaction_combo.addItems(["One-way (source → targets)", "Two-way (source ⇄ targets)", "Multi-way (all connected)"])
        interaction_layout.addWidget(self.interaction_combo)
        interaction_layout.addStretch()
        layout.addLayout(interaction_layout)

        group.setLayout(layout)
        return group

    def create_validation_tabs(self) -> QTabWidget:
        """Create validation/preview tabs."""
        tabs = QTabWidget()

        # Validation results tab
        self.validation_text = QTextEdit()
        self.validation_text.setReadOnly(True)
        tabs.addTab(self.validation_text, "Validation")

        # Links table tab
        self.links_table = QTableWidget()
        self.links_table.setColumnCount(2)
        self.links_table.setHorizontalHeaderLabels(["Source", "Targets"])
        tabs.addTab(self.links_table, "Links Map")

        # Legend tab
        legend_widget = QWidget()
        legend_layout = QVBoxLayout()

        # Info label
        info_label = QLabel(
            "Figure Legend - Rich Text Editor\n"
            "Paste from Word/Google Docs or use formatting toolbar. Converts to Markdown on save."
        )
        legend_layout.addWidget(info_label)

        # Toolbar for formatting
        legend_toolbar = self.create_legend_toolbar()
        legend_layout.addWidget(legend_toolbar)

        # Rich text editor
        self.legend_text = QTextEdit()
        self.legend_text.setAcceptRichText(True)
        self.legend_text.setPlaceholderText(
            "Enter or paste figure legend here...\n\n"
            "You can:\n"
            "• Paste formatted text from Word, Google Docs, etc.\n"
            "• Use the toolbar above for formatting\n"
            "• Type Markdown directly if you prefer"
        )
        legend_layout.addWidget(self.legend_text)

        # Format toggle buttons
        format_layout = QHBoxLayout()
        self.show_html_btn = QPushButton("Show HTML")
        self.show_html_btn.setCheckable(True)
        self.show_html_btn.clicked.connect(self.toggle_legend_view)
        format_layout.addWidget(self.show_html_btn)
        format_layout.addStretch()
        legend_layout.addLayout(format_layout)

        legend_widget.setLayout(legend_layout)
        tabs.addTab(legend_widget, "Legend")

        return tabs

    def create_legend_toolbar(self) -> QToolBar:
        """Create formatting toolbar for legend editor."""
        toolbar = QToolBar()
        toolbar.setMovable(False)

        # Bold
        bold_action = QAction("B", self)
        bold_action.setCheckable(True)
        bold_action.setToolTip("Bold")
        bold_action.triggered.connect(self.format_bold)
        bold_font = QFont()
        bold_font.setBold(True)
        bold_action.setFont(bold_font)
        toolbar.addAction(bold_action)

        # Italic
        italic_action = QAction("I", self)
        italic_action.setCheckable(True)
        italic_action.setToolTip("Italic")
        italic_action.triggered.connect(self.format_italic)
        italic_font = QFont()
        italic_font.setItalic(True)
        italic_action.setFont(italic_font)
        toolbar.addAction(italic_action)

        toolbar.addSeparator()

        # Heading 1
        h1_action = QAction("H1", self)
        h1_action.setToolTip("Heading 1")
        h1_action.triggered.connect(lambda: self.format_heading(1))
        toolbar.addAction(h1_action)

        # Heading 2
        h2_action = QAction("H2", self)
        h2_action.setToolTip("Heading 2")
        h2_action.triggered.connect(lambda: self.format_heading(2))
        toolbar.addAction(h2_action)

        # Heading 3
        h3_action = QAction("H3", self)
        h3_action.setToolTip("Heading 3")
        h3_action.triggered.connect(lambda: self.format_heading(3))
        toolbar.addAction(h3_action)

        toolbar.addSeparator()

        # Bullet list
        list_action = QAction("• List", self)
        list_action.setToolTip("Bullet List")
        list_action.triggered.connect(self.format_list)
        toolbar.addAction(list_action)

        # Link
        link_action = QAction("🔗 Link", self)
        link_action.setToolTip("Insert Link")
        link_action.triggered.connect(self.insert_link)
        toolbar.addAction(link_action)

        toolbar.addSeparator()

        # Clear formatting
        clear_action = QAction("Clear Format", self)
        clear_action.setToolTip("Remove Formatting")
        clear_action.triggered.connect(self.clear_formatting)
        toolbar.addAction(clear_action)

        return toolbar

    def format_bold(self):
        """Toggle bold formatting."""
        fmt = self.legend_text.currentCharFormat()
        fmt.setFontWeight(QFont.Bold if fmt.fontWeight() != QFont.Bold else QFont.Normal)
        self.legend_text.setCurrentCharFormat(fmt)

    def format_italic(self):
        """Toggle italic formatting."""
        fmt = self.legend_text.currentCharFormat()
        fmt.setFontItalic(not fmt.fontItalic())
        self.legend_text.setCurrentCharFormat(fmt)

    def format_heading(self, level: int):
        """Apply heading format."""
        cursor = self.legend_text.textCursor()
        fmt = QTextCharFormat()
        font = QFont()
        sizes = {1: 18, 2: 16, 3: 14}
        font.setPointSize(sizes.get(level, 14))
        font.setBold(True)
        fmt.setFont(font)
        cursor.mergeCharFormat(fmt)
        self.legend_text.setTextCursor(cursor)

    def format_list(self):
        """Toggle bullet list."""
        cursor = self.legend_text.textCursor()
        cursor.insertList(1)  # Bullet list

    def insert_link(self):
        """Insert a hyperlink."""
        from PySide6.QtWidgets import QInputDialog
        cursor = self.legend_text.textCursor()
        selected_text = cursor.selectedText()

        url, ok = QInputDialog.getText(self, "Insert Link", "Enter URL:")
        if ok and url:
            link_text = selected_text if selected_text else url
            html = f'<a href="{url}">{link_text}</a>'
            cursor.insertHtml(html)

    def clear_formatting(self):
        """Clear all formatting from selection."""
        cursor = self.legend_text.textCursor()
        if cursor.hasSelection():
            plain_text = cursor.selectedText()
            cursor.removeSelectedText()
            cursor.insertText(plain_text)

    def toggle_legend_view(self):
        """Toggle between rich text and HTML view."""
        if self.show_html_btn.isChecked():
            # Show HTML
            html = self.legend_text.toHtml()
            self.legend_text.setPlainText(html)
        else:
            # Back to rich text
            html = self.legend_text.toPlainText()
            self.legend_text.setHtml(html)

    def create_action_buttons(self) -> QHBoxLayout:
        """Create action buttons."""
        layout = QHBoxLayout()
        layout.addStretch()

        validate_btn = QPushButton("Validate")
        validate_btn.clicked.connect(self.validate_svg)
        layout.addWidget(validate_btn)

        create_btn = QPushButton("Create Interactive HTML")
        create_btn.clicked.connect(self.create_html)
        layout.addWidget(create_btn)

        return layout

    def select_svg_file(self):
        """Select SVG file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select SVG File", "", "SVG Files (*.svg)"
        )
        if file_path:
            self.svg_path = Path(file_path)
            self.svg_input.setText(str(self.svg_path))
            # Auto-set output directory to SVG directory
            if not self.output_dir:
                self.output_dir = self.svg_path.parent
                self.output_input.setText(str(self.output_dir))

    def select_json_file(self):
        """Select JSON mapping file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select JSON Mapping File", "", "JSON Files (*.json)"
        )
        if file_path:
            self.json_path = Path(file_path)
            self.json_input.setText(str(self.json_path))

    def select_output_dir(self):
        """Select output directory."""
        dir_path = QFileDialog.getExistingDirectory(
            self, "Select Output Directory"
        )
        if dir_path:
            self.output_dir = Path(dir_path)
            self.output_input.setText(str(self.output_dir))

    def validate_svg(self):
        """Validate SVG and display results."""
        if not self.svg_path:
            QMessageBox.warning(self, "Error", "Please select an SVG file first.")
            return

        try:
            # Load SVG
            self.svg_tree = svg_io.load_svg(self.svg_path)

            # Strip ICC color profiles (not supported in browsers)
            svg_io.strip_icc_colors(self.svg_tree)

            # Apply JSON links if provided
            if self.json_path:
                json_data = json.loads(self.json_path.read_text())
                match_mode = self.get_match_mode()
                opts = link_builder.LinkOptions(
                    a11y=self.a11y_check.isChecked(),
                    match_mode=match_mode
                )
                warnings = link_builder.apply_links(self.svg_tree, json_data, match_mode, opts)

                if warnings:
                    warning_text = "Warnings during link application:\n"
                    for w in warnings:
                        warning_text += f"  - {w.message}\n"
                    self.validation_text.append(warning_text)

                # Apply interaction mode
                interaction_mode = self.get_interaction_mode()
                builder = link_builder.LinkBuilder(self.svg_tree, opts)
                if interaction_mode == "two-way":
                    builder.apply_bidirectional_links()
                elif interaction_mode == "multi-way":
                    builder.apply_multiway_links()

            # Validate
            self.validation_result = validate.validate_svg(self.svg_tree)

            # Display results
            self.display_validation_results()
            self.display_links_table()

            QMessageBox.information(self, "Success", "Validation completed successfully!")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Validation failed: {str(e)}")

    def display_validation_results(self):
        """Display validation results in text area."""
        result = self.validation_result
        text = f"""Validation Results:

Sources: {result.sources_count}
Total Links: {result.links_count}

"""
        if result.missing_targets:
            text += f"Missing Targets ({len(result.missing_targets)}):\n"
            for target in result.missing_targets:
                text += f"  - {target}\n"
            text += "\n"

        if result.duplicate_ids:
            text += f"Duplicate IDs ({len(result.duplicate_ids)}):\n"
            for elem_id, count in result.duplicate_ids.items():
                text += f"  - {elem_id} (appears {count} times)\n"
            text += "\n"

        if result.unreferenced_links:
            text += f"Unreferenced Links ({len(result.unreferenced_links)}):\n"
            for source in result.unreferenced_links:
                text += f"  - {source}\n"

        self.validation_text.setText(text)

    def display_links_table(self):
        """Display links in table."""
        result = self.validation_result
        self.links_table.setRowCount(len(result.source_target_map))

        for row, (source, targets) in enumerate(result.source_target_map.items()):
            self.links_table.setItem(row, 0, QTableWidgetItem(source))
            self.links_table.setItem(row, 1, QTableWidgetItem(", ".join(targets)))

        self.links_table.resizeColumnsToContents()

    def create_html(self):
        """Create interactive HTML files."""
        if not self.svg_path:
            QMessageBox.warning(self, "Error", "Please select an SVG file first.")
            return

        if not self.output_dir:
            QMessageBox.warning(self, "Error", "Please select an output directory.")
            return

        try:
            # Load SVG if not already loaded
            if self.svg_tree is None:
                self.svg_tree = svg_io.load_svg(self.svg_path)

                # Strip ICC color profiles (not supported in browsers)
                svg_io.strip_icc_colors(self.svg_tree)

                # Apply JSON links if provided
                if self.json_path:
                    json_data = json.loads(self.json_path.read_text())
                    match_mode = self.get_match_mode()
                    opts = link_builder.LinkOptions(
                        a11y=self.a11y_check.isChecked(),
                        match_mode=match_mode
                    )
                    link_builder.apply_links(self.svg_tree, json_data, match_mode, opts)

                    # Apply interaction mode
                    interaction_mode = self.get_interaction_mode()
                    builder = link_builder.LinkBuilder(self.svg_tree, opts)
                    if interaction_mode == "two-way":
                        builder.apply_bidirectional_links()
                    elif interaction_mode == "multi-way":
                        builder.apply_multiway_links()

            # Get selected variants
            variants = []
            if self.variant_static.isChecked():
                variants.append('static')
            if self.variant_d3.isChecked():
                variants.append('d3')
            if self.variant_vue.isChecked():
                variants.append('vue')

            if not variants:
                QMessageBox.warning(self, "Error", "Please select at least one variant.")
                return

            # Get SVG markup
            svg_markup = svg_io.get_svg_markup(self.svg_tree)

            # Prepare render options
            highlight_style = "outline" if self.highlight_combo.currentIndex() == 0 else "outline_brightness"
            interaction_mode = self.get_interaction_mode()

            # Get legend as HTML (preserves rich text formatting)
            legend_html = self.legend_text.toHtml().strip()
            # Check if there's actual content (not just empty HTML tags)
            legend_text = None
            if legend_html and self.legend_text.toPlainText().strip():
                # Clean up Qt's HTML to simpler format
                legend_text = self._clean_qt_html(legend_html)

            options = render.RenderOptions(
                persist=self.persist_check.isChecked(),
                zoom_click=self.zoom_click_check.isChecked(),
                zoom_wheel=self.zoom_wheel_check.isChecked(),
                dim_others=self.dim_others_check.isChecked(),
                highlight_style=highlight_style,
                a11y=self.a11y_check.isChecked(),
                interaction_mode=interaction_mode,
                legend=legend_text
            )

            # Render all variants
            renderer = render.TemplateRenderer()
            base_name = self.svg_path.stem
            generated_files = renderer.render_all_variants(
                svg_markup, options, self.output_dir, base_name, variants
            )

            # Generate validation report
            if self.validation_result:
                report_path = self.output_dir / f"{base_name}-report.json"
                report_data = validate.generate_validation_report(self.validation_result)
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

            # Show success message
            files_list = "\n".join([f.name for f in generated_files])
            QMessageBox.information(
                self, "Success",
                f"Generated files:\n{files_list}\n\nOutput directory:\n{self.output_dir}"
            )

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate HTML: {str(e)}")

    def get_match_mode(self) -> str:
        """Get match mode from combo box."""
        index = self.match_combo.currentIndex()
        return ["auto", "id", "selector"][index]

    def get_interaction_mode(self) -> str:
        """Get interaction mode from combo box."""
        index = self.interaction_combo.currentIndex()
        return ["one-way", "two-way", "multi-way"][index]

    def _clean_qt_html(self, html: str) -> str:
        """
        Clean Qt's HTML output to simpler, cleaner HTML while preserving formatting.
        Converts inline styles to semantic HTML tags.
        """
        import re
        from html.parser import HTMLParser

        class QtHTMLCleaner(HTMLParser):
            def __init__(self):
                super().__init__()
                self.in_body = False
                self.result = []
                self.tag_stack = []
                self.style_stack = []  # Track active styles

            def handle_starttag(self, tag, attrs):
                if tag == 'body':
                    self.in_body = True
                    return
                if tag in ['html', 'head', 'meta', 'style']:
                    return

                if self.in_body:
                    attr_dict = dict(attrs)

                    # Handle span tags with inline styles
                    if tag == 'span' and 'style' in attr_dict:
                        style = attr_dict['style']
                        tags_to_open = []

                        # Check for bold
                        if 'font-weight:700' in style or 'font-weight: 700' in style or 'font-weight:bold' in style:
                            tags_to_open.append('strong')

                        # Check for italic
                        if 'font-style:italic' in style or 'font-style: italic' in style:
                            tags_to_open.append('em')

                        # Open semantic tags
                        for semantic_tag in tags_to_open:
                            self.result.append(f'<{semantic_tag}>')
                            self.style_stack.append(semantic_tag)

                        return  # Don't add the span tag itself

                    # Handle other tags
                    if tag in ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'strong', 'em', 'b', 'i', 'br']:
                        # Keep structural and semantic tags
                        self.result.append(f'<{tag}>')
                        self.tag_stack.append(tag)
                    elif tag == 'a':
                        # Keep links with href
                        href = attr_dict.get('href', '')
                        if href:
                            self.result.append(f'<a href="{href}">')
                            self.tag_stack.append(tag)

            def handle_endtag(self, tag):
                if tag == 'body':
                    self.in_body = False
                    return
                if tag in ['html', 'head', 'meta', 'style']:
                    return

                if self.in_body:
                    # Handle span closing - close any semantic tags we opened
                    if tag == 'span':
                        while self.style_stack:
                            semantic_tag = self.style_stack.pop()
                            self.result.append(f'</{semantic_tag}>')
                        return

                    # Handle normal tag closing
                    if self.tag_stack and self.tag_stack[-1] == tag:
                        self.tag_stack.pop()
                        self.result.append(f'</{tag}>')

            def handle_data(self, data):
                if self.in_body:
                    self.result.append(data)

        cleaner = QtHTMLCleaner()
        try:
            cleaner.feed(html)
            cleaned = ''.join(cleaner.result)

            # Additional cleanup
            # Remove empty paragraphs
            cleaned = re.sub(r'<p>\s*</p>', '', cleaned)
            # Clean up excessive whitespace but preserve single spaces
            cleaned = re.sub(r'\n\s*\n', '\n', cleaned)
            # Remove trailing/leading whitespace in paragraphs but keep structure
            cleaned = re.sub(r'<p>\s+', '<p>', cleaned)
            cleaned = re.sub(r'\s+</p>', '</p>', cleaned)

            return cleaned.strip()
        except Exception as e:
            # If parsing fails, return original
            print(f"HTML cleaning error: {e}")
            return html


def main():
    """Main entry point."""
    app = QApplication(sys.argv)
    window = InteractiveSVGApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

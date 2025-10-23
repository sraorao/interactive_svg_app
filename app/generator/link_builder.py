"""Link builder module for applying JSON mappings to SVG elements."""

from dataclasses import dataclass
from typing import Optional
from lxml import etree, cssselect


@dataclass
class LinkOptions:
    """Options for link building."""
    a11y: bool = False
    match_mode: str = "auto"  # "auto", "id", "selector"


@dataclass
class LinkWarning:
    """Warning information for link validation."""
    source: str
    target: str
    message: str


class LinkBuilder:
    """Builds links between SVG elements based on JSON mapping."""

    def __init__(self, svg_tree: etree._ElementTree, options: Optional[LinkOptions] = None):
        """
        Initialize LinkBuilder.

        Args:
            svg_tree: SVG ElementTree to modify
            options: Link building options
        """
        self.tree = svg_tree
        self.root = svg_tree.getroot()
        self.options = options or LinkOptions()
        self.warnings: list[LinkWarning] = []

    def apply_links(self, json_map: dict) -> list[LinkWarning]:
        """
        Apply link mappings from JSON to SVG.

        Args:
            json_map: Dict with 'links' list and optional 'match' mode

        Returns:
            List of warnings for missing targets or other issues
        """
        self.warnings = []

        # Override match mode if specified in JSON
        if 'match' in json_map:
            self.options.match_mode = json_map['match']

        links = json_map.get('links', [])

        for link in links:
            source = link.get('source', '')
            targets = link.get('targets', [])

            if not source or not targets:
                continue

            # Resolve source elements
            source_elements = self._resolve_source(source)

            if not source_elements:
                self.warnings.append(LinkWarning(
                    source=source,
                    target='',
                    message=f"Source not found: {source}"
                ))
                continue

            # Validate all targets exist
            valid_targets = []
            for target in targets:
                if self._element_exists(target):
                    valid_targets.append(target)
                else:
                    self.warnings.append(LinkWarning(
                        source=source,
                        target=target,
                        message=f"Target ID not found: {target}"
                    ))

            # Apply links to source elements
            if valid_targets:
                targets_str = ','.join(valid_targets)
                for elem in source_elements:
                    self._apply_data_links(elem, targets_str)

        return self.warnings

    def _resolve_source(self, source: str) -> list[etree._Element]:
        """
        Resolve source string to elements.

        Args:
            source: ID or CSS selector

        Returns:
            List of matching elements
        """
        if self.options.match_mode == "id":
            return self._find_by_id(source)
        elif self.options.match_mode == "selector":
            return self._find_by_selector(source)
        else:  # "auto"
            # Try CSS selector first
            elements = self._find_by_selector(source)
            if not elements:
                # Fall back to ID
                elements = self._find_by_id(source)
            return elements

    def _find_by_id(self, element_id: str) -> list[etree._Element]:
        """Find element by ID."""
        xpath = f"//*[@id='{element_id}']"
        return self.tree.xpath(xpath)

    def _find_by_selector(self, selector: str) -> list[etree._Element]:
        """Find elements by CSS selector."""
        try:
            # cssselect translates CSS to XPath
            translator = cssselect.CSSSelector(selector)
            return translator(self.root)
        except (cssselect.SelectorError, cssselect.SelectorSyntaxError):
            # Invalid CSS selector
            return []

    def _element_exists(self, element_id: str) -> bool:
        """Check if element with ID exists."""
        xpath = f"//*[@id='{element_id}']"
        results = self.tree.xpath(xpath)
        return len(results) > 0

    def _apply_data_links(self, element: etree._Element, targets: str) -> None:
        """
        Apply data-links attribute to element.

        Args:
            element: Element to modify
            targets: Comma-separated target IDs
        """
        # Get existing data-links
        existing = element.get('data-links', '')

        if existing:
            # Append new targets
            existing_set = set(existing.split(','))
            new_set = set(targets.split(','))
            combined = existing_set | new_set
            element.set('data-links', ','.join(sorted(combined)))
        else:
            # Set new data-links
            element.set('data-links', targets)

        # Add accessibility attributes if enabled
        if self.options.a11y:
            self._add_a11y_attributes(element, targets)

    def _add_a11y_attributes(self, element: etree._Element, targets: str) -> None:
        """
        Add accessibility attributes to element.

        Args:
            element: Element to modify
            targets: Comma-separated target IDs
        """
        element.set('tabindex', '0')
        element.set('role', 'button')

        target_list = targets.split(',')
        aria_label = f"Highlights linked elements: {', '.join(target_list)}"
        element.set('aria-label', aria_label)

    def get_all_data_links(self) -> dict[str, list[str]]:
        """
        Get all elements with data-links attributes.

        Returns:
            Dict mapping element IDs to their target lists
        """
        xpath = "//*[@data-links]"
        elements = self.tree.xpath(xpath)

        result = {}
        for elem in elements:
            elem_id = elem.get('id', 'unknown')
            targets = elem.get('data-links', '').split(',')
            result[elem_id] = [t.strip() for t in targets if t.strip()]

        return result

    def apply_bidirectional_links(self) -> None:
        """
        Apply reverse links for two-way interaction mode.
        For each source -> target relationship, also add target -> source.
        Stores reverse mappings in data-links-reverse attribute.
        """
        # Get all existing data-links
        xpath = "//*[@data-links]"
        elements = self.tree.xpath(xpath)

        # Build reverse mapping
        reverse_map: dict[str, set[str]] = {}

        for elem in elements:
            source_id = elem.get('id', '')
            if not source_id:
                continue

            targets = elem.get('data-links', '').split(',')
            for target_id in targets:
                target_id = target_id.strip()
                if not target_id:
                    continue

                # Add source to target's reverse links
                if target_id not in reverse_map:
                    reverse_map[target_id] = set()
                reverse_map[target_id].add(source_id)

        # Apply reverse links to target elements
        for target_id, sources in reverse_map.items():
            xpath = f"//*[@id='{target_id}']"
            target_elements = self.tree.xpath(xpath)

            for target_elem in target_elements:
                reverse_links = ','.join(sorted(sources))
                target_elem.set('data-links-reverse', reverse_links)

    def apply_multiway_links(self) -> None:
        """
        Apply multi-way interaction mode.
        For each connected group (source and all its targets),
        every element should highlight all others in the group.
        Stores in data-links-group attribute.
        """
        # Get all existing data-links
        xpath = "//*[@data-links]"
        elements = self.tree.xpath(xpath)

        # Build groups: each group contains source + all targets
        groups: dict[str, set[str]] = {}  # element_id -> set of all connected IDs

        for elem in elements:
            source_id = elem.get('id', '')
            if not source_id:
                continue

            targets = elem.get('data-links', '').split(',')
            target_ids = {t.strip() for t in targets if t.strip()}

            # The group includes the source and all targets
            group = {source_id} | target_ids

            # Assign this group to all members
            for member_id in group:
                if member_id not in groups:
                    groups[member_id] = set()
                groups[member_id] |= group

        # Apply group links to all elements in groups
        for elem_id, group_members in groups.items():
            xpath = f"//*[@id='{elem_id}']"
            elem_list = self.tree.xpath(xpath)

            for elem in elem_list:
                # Exclude self from the group list
                others = group_members - {elem_id}
                if others:
                    group_links = ','.join(sorted(others))
                    elem.set('data-links-group', group_links)


def apply_links(svg_tree: etree._ElementTree, json_map: dict,
                match_mode: str = "auto", opts: Optional[LinkOptions] = None) -> list[LinkWarning]:
    """
    Convenience function to apply links to SVG.

    Args:
        svg_tree: SVG ElementTree to modify
        json_map: JSON mapping dict
        match_mode: Match mode ("auto", "id", "selector")
        opts: Link options (overrides match_mode if provided)

    Returns:
        List of warnings
    """
    if opts is None:
        opts = LinkOptions(match_mode=match_mode)
    else:
        opts.match_mode = match_mode

    builder = LinkBuilder(svg_tree, opts)
    return builder.apply_links(json_map)

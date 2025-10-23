"""Validation module for SVG links and structure."""

from dataclasses import dataclass
from typing import Optional
from lxml import etree
from . import svg_io


@dataclass
class ValidationResult:
    """Results of SVG validation."""
    sources_count: int
    links_count: int
    missing_targets: list[str]
    duplicate_ids: dict[str, int]
    unreferenced_links: list[str]
    source_target_map: dict[str, list[str]]


class SVGValidator:
    """Validates SVG structure and links."""

    def __init__(self, svg_tree: etree._ElementTree):
        """
        Initialize validator.

        Args:
            svg_tree: SVG ElementTree to validate
        """
        self.tree = svg_tree

    def validate(self) -> ValidationResult:
        """
        Perform full validation of SVG.

        Returns:
            ValidationResult with all validation data
        """
        # Get all elements with data-links
        source_target_map = self._get_source_target_map()
        sources_count = len(source_target_map)

        # Count total links
        links_count = sum(len(targets) for targets in source_target_map.values())

        # Find missing targets
        missing_targets = self._find_missing_targets(source_target_map)

        # Find duplicate IDs
        duplicate_ids = svg_io.find_duplicate_ids(self.tree)

        # Find unreferenced data-links
        unreferenced_links = self._find_unreferenced_links(source_target_map)

        return ValidationResult(
            sources_count=sources_count,
            links_count=links_count,
            missing_targets=missing_targets,
            duplicate_ids=duplicate_ids,
            unreferenced_links=unreferenced_links,
            source_target_map=source_target_map
        )

    def _get_source_target_map(self) -> dict[str, list[str]]:
        """
        Get mapping of source IDs to target IDs.

        Returns:
            Dict of {source_id: [target_ids]}
        """
        xpath = "//*[@data-links]"
        elements = self.tree.xpath(xpath)

        result = {}
        for elem in elements:
            elem_id = elem.get('id', f'unknown_{id(elem)}')
            targets = elem.get('data-links', '').split(',')
            result[elem_id] = [t.strip() for t in targets if t.strip()]

        return result

    def _find_missing_targets(self, source_target_map: dict[str, list[str]]) -> list[str]:
        """
        Find target IDs that don't exist in SVG.

        Args:
            source_target_map: Map of sources to targets

        Returns:
            List of missing target IDs (unique)
        """
        all_ids = set(svg_io.get_all_ids(self.tree))
        missing = set()

        for source, targets in source_target_map.items():
            for target in targets:
                if target not in all_ids:
                    missing.add(target)

        return sorted(missing)

    def _find_unreferenced_links(self, source_target_map: dict[str, list[str]]) -> list[str]:
        """
        Find elements with data-links but no valid targets.

        Args:
            source_target_map: Map of sources to targets

        Returns:
            List of source IDs with no valid targets
        """
        all_ids = set(svg_io.get_all_ids(self.tree))
        unreferenced = []

        for source, targets in source_target_map.items():
            valid_targets = [t for t in targets if t in all_ids]
            if not valid_targets:
                unreferenced.append(source)

        return unreferenced


def validate_svg(svg_tree: etree._ElementTree) -> ValidationResult:
    """
    Convenience function to validate SVG.

    Args:
        svg_tree: SVG ElementTree to validate

    Returns:
        ValidationResult
    """
    validator = SVGValidator(svg_tree)
    return validator.validate()


def generate_validation_report(result: ValidationResult) -> dict:
    """
    Generate JSON-serializable validation report.

    Args:
        result: ValidationResult

    Returns:
        Dict suitable for JSON serialization
    """
    return {
        'sources': result.sources_count,
        'links': result.links_count,
        'missingTargets': result.missing_targets,
        'duplicateIds': result.duplicate_ids,
        'unreferencedLinks': result.unreferenced_links,
        'sourceTargetMap': result.source_target_map
    }

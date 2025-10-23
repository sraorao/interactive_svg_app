"""SVG I/O module for loading and saving SVG files with namespace preservation."""

from pathlib import Path
from typing import Optional
from lxml import etree


def load_svg(path: Path) -> etree._ElementTree:
    """
    Load SVG file with namespace preservation.

    Args:
        path: Path to SVG file

    Returns:
        lxml ElementTree with preserved namespaces

    Raises:
        FileNotFoundError: If SVG file doesn't exist
        etree.XMLSyntaxError: If SVG is malformed
    """
    if not path.exists():
        raise FileNotFoundError(f"SVG file not found: {path}")

    parser = etree.XMLParser(remove_blank_text=False, resolve_entities=False)
    tree = etree.parse(str(path), parser)

    return tree


def save_svg(tree: etree._ElementTree, path: Path, strip_xml_declaration: bool = False) -> None:
    """
    Save SVG file with namespace preservation.

    Args:
        tree: lxml ElementTree to save
        path: Output path for SVG file
        strip_xml_declaration: If True, remove XML declaration (for Vue templates)
    """
    path.parent.mkdir(parents=True, exist_ok=True)

    tree.write(
        str(path),
        encoding='utf-8',
        xml_declaration=not strip_xml_declaration,
        pretty_print=True
    )


def get_svg_markup(tree: etree._ElementTree, strip_xml_declaration: bool = False) -> str:
    """
    Convert SVG tree to string markup.

    Args:
        tree: lxml ElementTree
        strip_xml_declaration: If True, remove XML declaration

    Returns:
        SVG markup as string
    """
    # When encoding to unicode, xml_declaration must be False
    markup = etree.tostring(
        tree,
        encoding='unicode',
        pretty_print=True
    )

    # Strip XML declaration if requested
    if strip_xml_declaration and markup.startswith('<?xml'):
        markup = markup.split('?>', 1)[1].lstrip()

    return markup


def get_element_by_id(tree: etree._ElementTree, element_id: str) -> Optional[etree._Element]:
    """
    Find element by ID attribute.

    Args:
        tree: SVG ElementTree
        element_id: ID to search for

    Returns:
        Element with matching ID or None
    """
    # Handle both with and without namespace
    xpath = f"//*[@id='{element_id}']"
    results = tree.xpath(xpath)

    return results[0] if results else None


def get_all_ids(tree: etree._ElementTree) -> list[str]:
    """
    Get all element IDs from SVG.

    Args:
        tree: SVG ElementTree

    Returns:
        List of all ID values
    """
    xpath = "//*[@id]"
    elements = tree.xpath(xpath)

    return [elem.get('id') for elem in elements if elem.get('id')]


def find_duplicate_ids(tree: etree._ElementTree) -> dict[str, int]:
    """
    Find duplicate IDs in SVG.

    Args:
        tree: SVG ElementTree

    Returns:
        Dict of {id: count} for IDs that appear more than once
    """
    all_ids = get_all_ids(tree)
    id_counts = {}

    for elem_id in all_ids:
        id_counts[elem_id] = id_counts.get(elem_id, 0) + 1

    # Return only duplicates
    return {k: v for k, v in id_counts.items() if v > 1}


def get_svg_root(tree: etree._ElementTree) -> etree._Element:
    """
    Get the root SVG element.

    Args:
        tree: SVG ElementTree

    Returns:
        Root element
    """
    return tree.getroot()


def strip_icc_colors(tree: etree._ElementTree) -> None:
    """
    Remove ICC color profiles from style attributes.

    Browsers don't support ICC color profiles in inline SVG, which can cause
    colors to render as black. This function strips the ICC color information
    while preserving the hex color values.

    Example:
        "fill:#8dd3c7 icc-color(sRGB-IEC61966-2, ...)" -> "fill:#8dd3c7"

    Args:
        tree: SVG ElementTree to modify in-place
    """
    import re

    # Pattern to match ICC color: icc-color(...) including nested parentheses
    icc_pattern = re.compile(r'\s*icc-color\([^)]*\)')

    # Find all elements with style attributes
    for elem in tree.xpath('//*[@style]'):
        style = elem.get('style', '')
        if 'icc-color' in style:
            # Remove all ICC color specifications
            cleaned_style = icc_pattern.sub('', style)
            # Clean up any double semicolons or trailing semicolons
            cleaned_style = re.sub(r';+', ';', cleaned_style)
            cleaned_style = cleaned_style.strip(';')
            elem.set('style', cleaned_style)

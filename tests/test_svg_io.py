"""Tests for SVG I/O module."""

import pytest
from pathlib import Path
from lxml import etree
from app.generator import svg_io


# Sample SVG content
SAMPLE_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">
    <circle id="circle1" cx="50" cy="50" r="40" fill="red"/>
    <rect id="rect1" x="10" y="10" width="30" height="30" fill="blue"/>
    <ellipse id="ellipse1" cx="70" cy="70" rx="20" ry="10" fill="green"/>
</svg>
"""


@pytest.fixture
def sample_svg_file(tmp_path):
    """Create a temporary SVG file."""
    svg_file = tmp_path / "test.svg"
    svg_file.write_text(SAMPLE_SVG)
    return svg_file


def test_load_svg(sample_svg_file):
    """Test loading SVG file."""
    tree = svg_io.load_svg(sample_svg_file)
    assert tree is not None
    assert isinstance(tree, etree._ElementTree)


def test_load_svg_missing_file():
    """Test loading non-existent SVG file."""
    with pytest.raises(FileNotFoundError):
        svg_io.load_svg(Path("/nonexistent/file.svg"))


def test_get_all_ids(sample_svg_file):
    """Test getting all IDs from SVG."""
    tree = svg_io.load_svg(sample_svg_file)
    ids = svg_io.get_all_ids(tree)
    assert set(ids) == {"circle1", "rect1", "ellipse1"}


def test_get_element_by_id(sample_svg_file):
    """Test finding element by ID."""
    tree = svg_io.load_svg(sample_svg_file)
    elem = svg_io.get_element_by_id(tree, "circle1")
    assert elem is not None
    assert elem.get("id") == "circle1"


def test_get_element_by_id_not_found(sample_svg_file):
    """Test finding non-existent element."""
    tree = svg_io.load_svg(sample_svg_file)
    elem = svg_io.get_element_by_id(tree, "nonexistent")
    assert elem is None


def test_find_duplicate_ids(tmp_path):
    """Test finding duplicate IDs."""
    svg_with_dupes = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">
    <circle id="dup1" cx="10" cy="10" r="5"/>
    <circle id="dup1" cx="20" cy="20" r="5"/>
    <circle id="unique" cx="30" cy="30" r="5"/>
</svg>
"""
    svg_file = tmp_path / "dupes.svg"
    svg_file.write_text(svg_with_dupes)

    tree = svg_io.load_svg(svg_file)
    dupes = svg_io.find_duplicate_ids(tree)
    assert "dup1" in dupes
    assert dupes["dup1"] == 2
    assert "unique" not in dupes


def test_save_svg(sample_svg_file, tmp_path):
    """Test saving SVG file."""
    tree = svg_io.load_svg(sample_svg_file)
    output_file = tmp_path / "output.svg"
    svg_io.save_svg(tree, output_file)

    assert output_file.exists()
    # Verify it can be loaded again
    loaded = svg_io.load_svg(output_file)
    assert loaded is not None


def test_get_svg_markup(sample_svg_file):
    """Test getting SVG markup as string."""
    tree = svg_io.load_svg(sample_svg_file)
    markup = svg_io.get_svg_markup(tree)
    assert isinstance(markup, str)
    assert "<svg" in markup
    assert 'id="circle1"' in markup

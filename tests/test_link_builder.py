"""Tests for link builder module."""

import pytest
from pathlib import Path
from lxml import etree
from app.generator import svg_io, link_builder


SAMPLE_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">
    <circle id="source1" cx="10" cy="10" r="5"/>
    <rect id="target1" x="20" y="20" width="10" height="10"/>
    <rect id="target2" x="40" y="40" width="10" height="10"/>
    <ellipse id="source2" cx="60" cy="60" rx="5" ry="3"/>
</svg>
"""


@pytest.fixture
def sample_svg_tree(tmp_path):
    """Create a sample SVG tree."""
    svg_file = tmp_path / "test.svg"
    svg_file.write_text(SAMPLE_SVG)
    return svg_io.load_svg(svg_file)


def test_apply_links_by_id(sample_svg_tree):
    """Test applying links by ID."""
    json_map = {
        "links": [
            {"source": "source1", "targets": ["target1", "target2"]}
        ]
    }

    opts = link_builder.LinkOptions(match_mode="id")
    builder = link_builder.LinkBuilder(sample_svg_tree, opts)
    warnings = builder.apply_links(json_map)

    assert len(warnings) == 0

    # Verify data-links attribute was added
    source = svg_io.get_element_by_id(sample_svg_tree, "source1")
    assert source.get("data-links") == "target1,target2"


def test_apply_links_missing_target(sample_svg_tree):
    """Test applying links with missing target."""
    json_map = {
        "links": [
            {"source": "source1", "targets": ["target1", "nonexistent"]}
        ]
    }

    opts = link_builder.LinkOptions(match_mode="id")
    builder = link_builder.LinkBuilder(sample_svg_tree, opts)
    warnings = builder.apply_links(json_map)

    assert len(warnings) == 1
    assert "nonexistent" in warnings[0].message


def test_apply_links_with_a11y(sample_svg_tree):
    """Test applying links with accessibility features."""
    json_map = {
        "links": [
            {"source": "source1", "targets": ["target1"]}
        ]
    }

    opts = link_builder.LinkOptions(match_mode="id", a11y=True)
    builder = link_builder.LinkBuilder(sample_svg_tree, opts)
    warnings = builder.apply_links(json_map)

    source = svg_io.get_element_by_id(sample_svg_tree, "source1")
    assert source.get("tabindex") == "0"
    assert source.get("role") == "button"
    assert "aria-label" in source.attrib


def test_get_all_data_links(sample_svg_tree):
    """Test getting all data-links."""
    json_map = {
        "links": [
            {"source": "source1", "targets": ["target1", "target2"]},
            {"source": "source2", "targets": ["target1"]}
        ]
    }

    opts = link_builder.LinkOptions(match_mode="id")
    builder = link_builder.LinkBuilder(sample_svg_tree, opts)
    builder.apply_links(json_map)

    data_links = builder.get_all_data_links()
    assert "source1" in data_links
    assert set(data_links["source1"]) == {"target1", "target2"}
    assert "source2" in data_links
    assert data_links["source2"] == ["target1"]

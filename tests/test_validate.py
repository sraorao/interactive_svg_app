"""Tests for validation module."""

import pytest
from pathlib import Path
from lxml import etree
from app.generator import svg_io, link_builder, validate


SAMPLE_SVG_WITH_LINKS = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">
    <circle id="source1" data-links="target1,target2" cx="10" cy="10" r="5"/>
    <rect id="target1" x="20" y="20" width="10" height="10"/>
    <rect id="target2" x="40" y="40" width="10" height="10"/>
    <ellipse id="source2" data-links="missing" cx="60" cy="60" rx="5" ry="3"/>
</svg>
"""


@pytest.fixture
def sample_svg_tree(tmp_path):
    """Create a sample SVG tree with links."""
    svg_file = tmp_path / "test.svg"
    svg_file.write_text(SAMPLE_SVG_WITH_LINKS)
    return svg_io.load_svg(svg_file)


def test_validate_svg(sample_svg_tree):
    """Test validation of SVG with links."""
    result = validate.validate_svg(sample_svg_tree)

    assert result.sources_count == 2
    assert result.links_count == 3  # source1 has 2 targets, source2 has 1
    assert "missing" in result.missing_targets
    assert len(result.missing_targets) == 1


def test_validation_result_source_target_map(sample_svg_tree):
    """Test source-target mapping in validation result."""
    result = validate.validate_svg(sample_svg_tree)

    assert "source1" in result.source_target_map
    assert set(result.source_target_map["source1"]) == {"target1", "target2"}
    assert "source2" in result.source_target_map
    assert result.source_target_map["source2"] == ["missing"]


def test_unreferenced_links(sample_svg_tree):
    """Test detection of unreferenced links."""
    result = validate.validate_svg(sample_svg_tree)

    # source2 has data-links but targets "missing" which doesn't exist
    assert "source2" in result.unreferenced_links


def test_generate_validation_report(sample_svg_tree):
    """Test generation of validation report."""
    result = validate.validate_svg(sample_svg_tree)
    report = validate.generate_validation_report(result)

    assert isinstance(report, dict)
    assert report['sources'] == 2
    assert report['links'] == 3
    assert 'missingTargets' in report
    assert 'sourceTargetMap' in report

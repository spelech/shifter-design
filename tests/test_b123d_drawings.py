"""Tests for native build123d HLR vector drawing exports (SVG & DXF)."""
from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

pytestmark = pytest.mark.slow

pytest.importorskip("build123d")

from cad.b123d.drawings import (  # noqa: E402
    VIEW_PRESETS,
    export_orthographic_sheet_svg,
    export_part_or_assembly,
    export_view_dxf,
    export_view_svg,
    project_hlr,
)
from cad.b123d.part_detent_insert import build_detent_insert  # noqa: E402
from cad.b123d.part_lever import build_lever_core  # noqa: E402


def test_project_hlr_produces_visible_and_hidden_edges() -> None:
    part = build_detent_insert()
    visible, hidden = project_hlr(part, view="side_right")
    assert len(visible.edges()) >= 6
    assert len(visible.edges()) + len(hidden.edges()) > 10
    assert len(hidden.edges()) > 5


def test_export_view_svg_valid_xml_with_layers(tmp_path: Path) -> None:
    part = build_detent_insert()
    out = export_view_svg(part, tmp_path / "detent_side.svg", view="side_right")
    assert out.exists() and out.stat().st_size > 1_000
    root = ET.fromstring(out.read_text(encoding="utf-8"))
    assert root.tag.endswith("svg")
    group_ids = {elem.attrib.get("id") for elem in root.iter() if elem.tag.endswith("g")}
    assert "visible" in group_ids
    assert "hidden" in group_ids


def test_export_view_dxf_valid_structure(tmp_path: Path) -> None:
    part = build_detent_insert()
    out = export_view_dxf(part, tmp_path / "detent_top.dxf", view="top")
    assert out.exists() and out.stat().st_size > 1_000
    text = out.read_text(encoding="utf-8", errors="ignore")
    assert "SECTION" in text
    assert "ENTITIES" in text
    assert "EOF" in text


def test_export_orthographic_sheet_svg_4_views(tmp_path: Path) -> None:
    lever = build_lever_core()
    single = export_view_svg(lever, tmp_path / "lever_single.svg", view="side_right")
    sheet = export_orthographic_sheet_svg(lever, tmp_path / "lever_sheet.svg")
    assert sheet.exists()
    assert sheet.stat().st_size > single.stat().st_size * 2
    root = ET.fromstring(sheet.read_text(encoding="utf-8"))
    assert root.tag.endswith("svg")


def test_export_part_or_assembly_cli_helper(tmp_path: Path) -> None:
    out = export_part_or_assembly("detent_insert", out_dir=tmp_path, view="iso", fmt="svg")
    assert out == tmp_path / "detent_insert_iso.svg"
    assert out.exists() and out.stat().st_size > 1_000
    assert set(VIEW_PRESETS) >= {"side_right", "front", "top", "iso"}

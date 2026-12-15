"""Tests for native build123d GLB and 3MF exporters."""
from __future__ import annotations

import json
import struct
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pytest

pytestmark = pytest.mark.slow

bd = pytest.importorskip("build123d")

from cad.b123d.exporters import (  # noqa: E402
    PART_STYLES,
    export_3mf_plate,
    export_assembly_glb,
    layout_parts_on_plate,
)
from cad.b123d.part_base_modular import build_base_electronics  # noqa: E402
from cad.b123d.part_detent_insert import build_detent_insert  # noqa: E402
from cad.b123d.part_knobs import build_knob  # noqa: E402

GLB_MAGIC = 0x46546C67
JSON_CHUNK_TYPE = 0x4E4F534A
THREE_MF_NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}


@pytest.fixture(scope="module")
def sample_parts() -> list[bd.Solid]:
    """Build 3 real B-Rep parts (including knob at Z=177 mm) for fast exporter tests."""
    return [
        build_base_electronics(),
        build_detent_insert(),
        build_knob(),
    ]


def _parse_glb_json(glb_path: Path) -> tuple[int, int, int, dict]:
    data = glb_path.read_bytes()
    assert len(data) > 20
    magic, version, total_len = struct.unpack("<III", data[:12])
    json_len, chunk_type = struct.unpack("<II", data[12:20])
    assert chunk_type == JSON_CHUNK_TYPE
    gltf = json.loads(data[20 : 20 + json_len].decode("utf-8"))
    return magic, version, total_len, gltf


def test_export_assembly_glb_assembled_and_exploded(sample_parts: list[bd.Solid], tmp_path: Path) -> None:
    asm = bd.Compound(label="Test_Shifter_Assembly", children=sample_parts)
    asm_glb = export_assembly_glb(
        tmp_path / "shifter.glb",
        exploded=False,
        assembly=asm,
        linear_deflection=0.2,
        angular_deflection=0.3,
    )
    exp_glb = export_assembly_glb(
        tmp_path / "shifter_exploded.glb",
        exploded=True,
        assembly=asm,
        linear_deflection=0.2,
        angular_deflection=0.3,
    )

    for glb_path in (asm_glb, exp_glb):
        magic, version, total_len, gltf = _parse_glb_json(glb_path)
        assert magic == GLB_MAGIC
        assert version == 2
        assert total_len == glb_path.stat().st_size

        node_names = {n.get("name") for n in gltf.get("nodes", []) if n.get("name")}
        assert {"base_electronics", "detent_insert", "knob"}.issubset(node_names)
        assert len(gltf.get("meshes", [])) >= 3
        assert len(gltf.get("materials", [])) >= 3

    # Exploded GLB must differ in binary content from assembled GLB (parts translated)
    assert asm_glb.read_bytes() != exp_glb.read_bytes()


def test_layout_parts_on_plate_sits_flat_on_z0_without_overlap(sample_parts: list[bd.Solid]) -> None:
    spacing = 10.0
    placed = layout_parts_on_plate(sample_parts, spacing_mm=spacing, max_row_width_mm=220.0)
    assert len(placed) == len(sample_parts)

    bboxes = []
    for part in placed:
        bb = part.bounding_box()
        assert abs(bb.min.Z) <= 1e-4, f"{part.label} not flat on Z=0 (min.Z={bb.min.Z})"
        assert part.color is not None
        bboxes.append((part.label, bb))

    for i in range(len(bboxes)):
        name_a, a = bboxes[i]
        for j in range(i + 1, len(bboxes)):
            name_b, b = bboxes[j]
            x_overlap = a.min.X < b.max.X - 1e-3 and b.min.X < a.max.X - 1e-3
            y_overlap = a.min.Y < b.max.Y - 1e-3 and b.min.Y < a.max.Y - 1e-3
            assert not (x_overlap and y_overlap), f"Plate overlap between {name_a} and {name_b}"


def test_export_3mf_plate_valid_zip_with_named_objects_and_colors(
    sample_parts: list[bd.Solid], tmp_path: Path
) -> None:
    plate_path = export_3mf_plate(
        sample_parts,
        tmp_path / "plate.3mf",
        spacing_mm=10.0,
        linear_deflection=0.2,
        angular_deflection=0.3,
    )
    assert plate_path.exists()
    assert zipfile.is_zipfile(plate_path)

    with zipfile.ZipFile(plate_path, "r") as zf:
        assert "3D/3dmodel.model" in zf.namelist()
        model_xml = zf.read("3D/3dmodel.model").decode("utf-8")

    root = ET.fromstring(model_xml)
    named_mesh_objects: dict[str, tuple[int, int]] = {}
    for obj in root.findall(".//m:object", THREE_MF_NS):
        name = obj.attrib.get("name")
        verts = obj.findall(".//m:vertex", THREE_MF_NS)
        tris = obj.findall(".//m:triangle", THREE_MF_NS)
        if name and verts and tris:
            named_mesh_objects[name] = (len(verts), len(tris))

    expected_names = {"base_electronics", "detent_insert", "knob"}
    assert expected_names.issubset(named_mesh_objects.keys())
    for name in expected_names:
        v_cnt, t_cnt = named_mesh_objects[name]
        assert v_cnt >= 20 and t_cnt >= 20, f"{name}: degenerate mesh ({v_cnt} verts, {t_cnt} tris)"

    colors = {
        base.attrib.get("displaycolor", "").upper()
        for base in root.findall(".//m:basematerials/m:base", THREE_MF_NS)
    }
    for name in expected_names:
        assert PART_STYLES[name][0].upper() in colors

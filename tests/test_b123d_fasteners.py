"""Deterministic B-Rep verification for bd_warehouse parametric fasteners & ISO threads."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.slow

pytest.importorskip("build123d")
pytest.importorskip("bd_warehouse")

import build123d as bd  # noqa: E402

from cad.b123d.fasteners import (  # noqa: E402
    build_all_metric_fasteners,
    build_detent_insert_fasteners,
    build_euro_strip_fasteners,
    build_hinge_fasteners,
    build_switch_fasteners,
    iso_internal_thread,
    m3_hex_nut,
    m3_shcs,
    m8_shcs,
)
from cad.b123d.part_detent_insert import build_detent_insert  # noqa: E402


def test_primitive_fasteners_are_valid_positive_volume() -> None:
    for shape, min_vol in (
        (m3_shcs(8.0, simple=True), 80.0),
        (m3_shcs(16.0, simple=True), 130.0),
        (m3_hex_nut(simple=True), 35.0),
        (m8_shcs(16.0, simple=True), 1200.0),
    ):
        assert shape.is_valid
        solids = shape.solids()
        assert len(solids) >= 1
        assert all(s.is_valid and s.volume > 0.0 for s in solids)
        assert shape.volume > min_vol


@pytest.mark.parametrize(
    ("builder", "expected_solids", "expected_label"),
    [
        (build_detent_insert_fasteners, 4, "Fasteners_Detent_Insert"),
        (build_euro_strip_fasteners, 4, "Fasteners_Euro_Strip"),
        (build_switch_fasteners, 8, "Fasteners_Switches"),
        (build_hinge_fasteners, 4, "Fasteners_Clamshell_Hinges"),
    ],
)
def test_fastener_groups_build_valid_solids(builder, expected_solids: int, expected_label: str) -> None:
    group = builder(simple=True)
    assert isinstance(group, bd.Compound)
    assert group.label == expected_label
    assert group.is_valid
    solids = group.solids()
    assert len(solids) == expected_solids
    for solid in solids:
        assert solid.is_valid
        assert solid.volume > 0.0


def test_build_all_metric_fasteners_compound() -> None:
    all_fasteners = build_all_metric_fasteners(simple=True)
    assert isinstance(all_fasteners, bd.Compound)
    assert all_fasteners.label == "OTS_Metric_Fasteners"
    assert all_fasteners.is_valid
    assert len(all_fasteners.children) == 4
    solids = all_fasteners.solids()
    assert len(solids) == 20
    assert all(s.is_valid and s.volume > 0.0 for s in solids)


@pytest.mark.parametrize(
    ("major_d", "pitch", "length"),
    [
        (19.25, 1.0, 7.3),
        (24.35, 2.0, 11.0),
    ],
)
def test_iso_internal_threads_match_expected_dimensions(major_d: float, pitch: float, length: float) -> None:
    thread = iso_internal_thread(major_d, pitch, length)
    assert thread.is_valid
    assert thread.volume > 0.0
    bb = thread.bounding_box()
    dx = bb.max.X - bb.min.X
    dy = bb.max.Y - bb.min.Y
    dz = bb.max.Z - bb.min.Z
    assert abs(dx - major_d) <= 0.15, f"Expected X diameter ~{major_d}, got {dx:.3f}"
    assert abs(dy - major_d) <= 0.15, f"Expected Y diameter ~{major_d}, got {dy:.3f}"
    assert abs(dz - length) <= 0.15, f"Expected Z height ~{length}, got {dz:.3f}"


def test_detent_insert_fasteners_brep_clearance() -> None:
    detent_insert = build_detent_insert()
    fasteners = build_detent_insert_fasteners(simple=True)
    total_interference = 0.0
    for solid in fasteners.solids():
        overlap = detent_insert & solid
        if overlap is not None:
            total_interference += overlap.volume
    assert total_interference <= 0.1, (
        f"Detent insert fastener B-Rep interference {total_interference:.4f} mm^3 exceeds 0.1 mm^3"
    )

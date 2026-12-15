"""Deterministic B-Rep verification for bd_warehouse parametric fasteners & ISO threads."""
from __future__ import annotations

import inspect

import pytest

pytestmark = pytest.mark.slow

pytest.importorskip("build123d")
pytest.importorskip("bd_warehouse")

import build123d as bd  # noqa: E402

import cad.b123d.fasteners as fasteners_mod  # noqa: E402
from cad.b123d.fasteners import (  # noqa: E402
    build_all_metric_fasteners,
    build_detent_insert_fasteners,
    iso_internal_thread,
    m3_hex_nut,
    m3_shcs,
    m8_shcs,
)
from cad.b123d.part_detent_insert import build_detent_insert  # noqa: E402
from cad.b123d.registry import _ots_builders  # noqa: E402


def _discover_fastener_group_builders():
    return [
        (name, fn)
        for name, fn in inspect.getmembers(fasteners_mod, inspect.isfunction)
        if name.startswith("build_") and name.endswith("_fasteners") and name != "build_all_metric_fasteners"
    ]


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


@pytest.mark.parametrize(("name", "builder"), _discover_fastener_group_builders(), ids=lambda x: x if isinstance(x, str) else "")
def test_fastener_groups_build_valid_solids(name: str, builder) -> None:
    group = builder(simple=True)
    assert isinstance(group, bd.Compound), f"{name} must return a Compound"
    assert group.label.startswith("Fasteners_"), f"{name} unexpected label {group.label!r}"
    assert group.is_valid
    solids = group.solids()
    assert len(solids) >= 2
    for solid in solids:
        assert solid.is_valid
        assert solid.volume > 0.0


def test_build_all_metric_fasteners_includes_every_group_and_registry_exposes_them() -> None:
    discovered = _discover_fastener_group_builders()
    assert len(discovered) >= 4
    expected_labels = {fn(simple=True).label for _, fn in discovered}
    all_fasteners = build_all_metric_fasteners(simple=True)
    assert isinstance(all_fasteners, bd.Compound)
    assert all_fasteners.label == "OTS_Metric_Fasteners"
    assert all_fasteners.is_valid
    actual_labels = {c.label for c in all_fasteners.children}
    assert actual_labels == expected_labels, (
        f"build_all_metric_fasteners() out of sync with fasteners.py: missing={expected_labels - actual_labels}"
    )

    registered_builders = set(_ots_builders().values())
    missing_from_registry = [name for name, fn in discovered if fn not in registered_builders]
    assert not missing_from_registry, (
        f"Fastener builders missing from cad.b123d.registry._ots_builders(): {missing_from_registry}"
    )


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


def test_all_metric_fasteners_zero_brep_interference_against_printed_parts() -> None:
    """Dynamically verify every build_*_fasteners group has <= 0.5 mm^3 B-Rep overlap with all printed parts."""
    from cad.b123d.manifest import PART_TARGETS_BY_NAME
    from cad.b123d.registry import build_named_shape

    printed_names = (
        "base_core",
        "base_electronics",
        "switch_cartridge_front",
        "switch_cartridge_rear",
        "detent_insert",
        "case_rear",
        "case_front",
        "lever_core",
        "knob",
    )
    printed = []
    for name in printed_names:
        shape = build_named_shape(name)
        z_off = PART_TARGETS_BY_NAME[name].asm_z_offset
        if z_off != 0.0:
            shape = shape.moved(bd.Pos(0.0, 0.0, z_off))
        printed.append((name, shape))
    printed_bbs = [(name, shape, shape.bounding_box()) for name, shape in printed]

    interferences: list[str] = []
    for group_name, builder in _discover_fastener_group_builders():
        group = builder(simple=True)
        for idx, solid in enumerate(group.solids()):
            fbb = solid.bounding_box()
            for pname, pshape, pbb in printed_bbs:
                if (
                    fbb.max.X < pbb.min.X
                    or fbb.min.X > pbb.max.X
                    or fbb.max.Y < pbb.min.Y
                    or fbb.min.Y > pbb.max.Y
                    or fbb.max.Z < pbb.min.Z
                    or fbb.min.Z > pbb.max.Z
                ):
                    continue
                overlap = pshape & solid
                vol = overlap.volume if overlap is not None else 0.0
                if vol > 0.5:
                    lbl = solid.label or f"solid_{idx}"
                    interferences.append(f"{group_name}[{lbl}] vs {pname}: {vol:.2f} mm^3")

    assert not interferences, "Fastener B-Rep interferences detected:\n  " + "\n  ".join(interferences)


def test_wiring_counts_match_6_pole_euro_strip_pinout() -> None:
    """Verify 6 Pico pigtails (Poles 0..5) and 4 switch trunk leads (2x COM + 2x NO)."""
    from cad.b123d.vendor_aux import vendor_base_wires, vendor_pico_pigtails

    assert len(vendor_pico_pigtails().children) == 6
    assert len(vendor_base_wires().children) == 4

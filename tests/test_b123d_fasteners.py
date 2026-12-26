"""Deterministic B-Rep verification for bd_warehouse parametric fasteners & ISO threads."""
from __future__ import annotations

import inspect

import pytest

pytest.importorskip("build123d")
pytest.importorskip("bd_warehouse")

import build123d as bd  # noqa: E402

import cad.b123d.fasteners as fasteners_mod  # noqa: E402
from cad.b123d.fasteners import (  # noqa: E402
    build_all_metric_fasteners,
    iso_internal_thread,
    m3_hex_nut,
    m3_shcs,
    m8_shcs,
)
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


def test_all_metric_fasteners_zero_brep_interference_against_printed_and_vendor_parts() -> None:
    """Dynamically verify every build_*_fasteners group has <= 0.5 mm^3 B-Rep overlap with ALL printed + vendor hosts."""
    from cad.b123d.manifest import PART_TARGETS, PART_TARGETS_BY_NAME
    from cad.b123d.registry import build_named_shape

    host_names = tuple(
        t.name for t in PART_TARGETS if t.is_printed and t.name != "knob_24mm_arcade"
    ) + ("ots_switches", "ots_wagos", "ots_pico")
    hosts = []
    for name in host_names:
        shape = build_named_shape(name)
        z_off = PART_TARGETS_BY_NAME[name].asm_z_offset
        if z_off != 0.0:
            shape = shape.moved(bd.Pos(0.0, 0.0, z_off))
        hosts.append((name, shape))
    host_bbs = [(name, shape, shape.bounding_box()) for name, shape in hosts]

    interferences: list[str] = []
    for group_name, builder in _discover_fastener_group_builders():
        group = builder(simple=True)
        for idx, solid in enumerate(group.solids()):
            fbb = solid.bounding_box()
            for pname, pshape, pbb in host_bbs:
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


def test_all_metric_bolts_achieve_at_least_80_pct_captive_nut_engagement() -> None:
    """Every metric M3 bolt across all 6 fastener groups must engage >= 80% (>= 1.92 mm) of its paired captive nut."""
    short_bolts: list[str] = []
    checked = 0
    for group_name, builder in _discover_fastener_group_builders():
        children = list(builder(simple=True).children)
        assert len(children) % 2 == 0, f"{group_name} must pair every bolt with a captive nut"
        for i in range(0, len(children), 2):
            bolt, nut = children[i], children[i + 1]
            bbb, nbb = bolt.bounding_box(), nut.bounding_box()
            # Nut thickness axis is its smallest dimension (~2.40 mm)
            axes = (("X", nbb.min.X, nbb.max.X, bbb.min.X, bbb.max.X),
                    ("Y", nbb.min.Y, nbb.max.Y, bbb.min.Y, bbb.max.Y),
                    ("Z", nbb.min.Z, nbb.max.Z, bbb.min.Z, bbb.max.Z))
            ax_name, n0, n1, b0, b1 = min(axes, key=lambda a: a[2] - a[1])
            nut_h = n1 - n0
            overlap_mm = max(0.0, min(n1, b1) - max(n0, b0))
            frac = overlap_mm / max(nut_h, 1e-6)
            checked += 1
            if frac < 0.80:
                short_bolts.append(
                    f"{group_name}[{bolt.label}] ({ax_name}): {overlap_mm:.2f}/{nut_h:.2f} mm ({frac * 100:.1f}% < 80%)"
                )
    assert checked == 19, f"Expected all 19 metric M3 bolt-nut pairs checked, found {checked}"
    assert not short_bolts, "Short metric bolts (<80% captive nut engagement):\n  " + "\n  ".join(short_bolts)


def test_wiring_counts_match_6_pole_euro_strip_pinout() -> None:
    """Verify 6 Pico pigtails (Poles 0..5) and 4 switch trunk leads (2x COM + 2x NO)."""
    from cad.b123d.vendor_aux import vendor_base_wires, vendor_pico_pigtails

    assert len(vendor_pico_pigtails().children) == 6
    assert len(vendor_base_wires().children) == 4

"""Automated Fastener Head Bearing Audit, zero-overlap vendor checks, and REQ-* traceability tests."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

bd = pytest.importorskip("build123d")

from cad.b123d import params as P  # noqa: E402
from cad.b123d.helpers import cylinder_z  # noqa: E402
from cad.b123d.part_base_modular import (  # noqa: E402
    build_base_core,
    build_base_core_center,
    build_base_electronics,
)
from cad.b123d.vendor import vendor_detent_washers, vendor_pico  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent


def _annulus_y(x: float, y0: float, z: float, id_mm: float, od_mm: float, length: float) -> bd.Solid:
    """Annular bearing-washer probe along +Y representing a bolt head underside."""
    outer = bd.Pos(x, y0, z) * bd.Rotation(-90, 0, 0) * cylinder_z(od_mm, length, 0.0)
    inner = bd.Pos(x, y0 - 0.1, z) * bd.Rotation(-90, 0, 0) * cylinder_z(id_mm, length + 0.2, 0.0)
    return (outer - inner).solid()


def _annulus_z(x: float, y: float, z0: float, id_mm: float, od_mm: float, length: float) -> bd.Solid:
    """Annular bearing-washer probe along +Z representing a bolt head underside."""
    outer = cylinder_z(od_mm, length, z0, x=x, y=y)
    inner = cylinder_z(id_mm, length + 0.2, z0 - 0.1, x=x, y=y)
    return (outer - inner).solid()


def test_switch_cartridge_m3_shcs_heads_bear_on_solid_wall() -> None:
    """REQ-SW-01: M3 SHCS Ø5.5 mm heads must clamp solidly against integrated switch bay outer wall."""
    core = build_base_core()
    for sy in (1.0, -1.0):
        y_outer = sy * (66.80 + P.D_BASE_SHIFT)  # ±71.60 mm outer switch bay wall
        for mhx, mhz in ((P.SW_X_OFF - 11.10, P.SW_Z_BOT + 2.80), (P.SW_X_OFF + 11.10, P.SW_Z_BOT + 13.10)):
            # 1. Verify Ø3.0 mm M3 shank passes freely through the bore
            shank = bd.Pos(mhx, sy * (P.SW_Y - 1.0) - (0.0 if sy > 0 else 10.0), mhz) * bd.Rotation(-90, 0, 0) * cylinder_z(3.0, 10.0, 0.0)
            assert (core & shank).volume < 0.05, f"M3 shank obstructed in base_core switch bay (sy={sy}) at ({mhx}, {mhz})"
            # 2. Verify Ø5.5 mm SHCS head underside (ID=3.6, OD=5.4, 1.5 mm depth into wall) has solid bearing material
            y0 = (y_outer - 1.5) if sy > 0 else y_outer
            ring = _annulus_y(mhx, y0, mhz, id_mm=3.6, od_mm=5.4, length=1.5)
            bearing_vol = (core & ring).volume
            assert bearing_vol >= 12.0, (
                f"Switch bay (sy={sy}) M3 SHCS head at ({mhx:.1f}, {mhz:.1f}) lacks solid bearing shoulder "
                f"(vol={bearing_vol:.2f} mm^3 < 12.0 mm^3 — head would pass through hole!)"
            )


def test_detent_insert_and_rig_bolts_have_solid_head_bearing() -> None:
    """REQ-RIG-01: M8 rig bolts must seat on solid 6 mm terrace bearing shoulders."""
    core = build_base_core()
    for ym in (P.REAR_BOLT_Y, P.FRONT_BOLT_Y):
        ring = _annulus_z(0.0, ym, z0=4.0, id_mm=9.0, od_mm=14.0, length=2.0)
        vol = (core & ring).volume
        assert vol >= 120.0, f"base_core M8 rig bolt at Y={ym} lacks solid 6 mm terrace bearing ({vol:.1f} mm^3)"


def test_zero_brep_overlap_on_pico_and_detent_washers() -> None:
    """REQ-DET-01 & REQ-ELEC-01: Zero B-Rep interference against genuine Pico-R3 and #10 Grade-8 washers."""
    bcc = build_base_core_center()
    inter_w = bcc & vendor_detent_washers()
    assert inter_w.volume <= 0.001, f"base_core_center overlaps #10 washers by {inter_w.volume:.4f} mm^3"

    be = build_base_electronics()
    inter_p = be & vendor_pico()
    assert inter_p.volume <= 0.001, f"base_electronics overlaps Pico-R3 by {inter_p.volume:.4f} mm^3"


def test_base_electronics_hinge_boss_envelope_matches_front_hinge_datum() -> None:
    """REQ-ELEC-01 & REQ-CASE-01: base_electronics front hinge boss must not double-shift past HINGE_FRONT_Y + 5.5 mm."""
    be = build_base_electronics()
    bb = be.bounding_box()
    expected_max_y = P.HINGE_FRONT_Y + 5.50
    assert bb.max.Y <= expected_max_y + 0.05, (
        f"base_electronics max Y = {bb.max.Y:.2f} mm exceeds front hinge knuckle datum "
        f"HINGE_FRONT_Y + 5.50 = {expected_max_y:.2f} mm (double-shifted boss?)"
    )


def test_all_captive_hex_nuts_have_real_void_cavities_and_surrounding_walls() -> None:
    """Every captive hex nut across all printed parts must sit in a real B-Rep void cavity inside solid plastic."""
    from cad.b123d.part_knobs import build_knob, build_knob_24mm_arcade
    from cad.b123d.part_lever import build_lever_core

    core = build_base_core()
    bcc = build_base_core_center(core)
    be = build_base_electronics()
    lc = build_lever_core()
    knob19 = build_knob()
    knob24 = build_knob_24mm_arcade()

    # (label, host_solid, nut_center_xyz, nut_axis, nut_af_mm, nut_thick_mm)
    nut_specs: list[tuple[str, bd.Solid, tuple[float, float, float], str, float, float]] = [
        # lever_core: collar M3 set-screw nut, 2x 1/4"-20 spine nylocs, 5/8"-11 plunger jam nut
        ("lever_core:collar_m3_nut", lc, (0.0, -11.95, 77.40), "Y", 5.4, 2.2),
        ("lever_core:spine_nyloc_rear", lc, (0.0, -12.70, 57.75), "Z", 10.8, 6.0),
        ("lever_core:spine_nyloc_front", lc, (0.0, 12.70, 57.75), "Z", 10.8, 6.0),
        ("lever_core:plunger_jam_nut", lc, (0.0, 0.0, 22.00), "Z", 23.0, 9.0),
        # knob & knob_24mm_arcade: rear axial lock M3 nut
        ("knob:lock_m3_nut", knob19, (0.0, -11.90, 241.40), "Y", 5.4, 2.2),
        ("knob_24mm_arcade:lock_m3_nut", knob24, (0.0, -11.90, 241.40), "Y", 5.4, 2.2),
        # base_core: 2x captive 1/4"-20 hard-stop locknuts (Z=17.2..25.4 under gabled roof), 4x switch M3 nuts, +X elec dovetail M3 nut
        ("base_core:stop_nyloc_rear", core, (P.STOP_X, -P.STOP_Y, 25.60), "Z", 10.8, 5.5),
        ("base_core:stop_nyloc_front", core, (P.STOP_X, P.STOP_Y, 25.60), "Z", 10.8, 5.5),
        ("base_core:elec_dt_m3_pos_x", core, (21.50, 87.80 + P.D_BASE_SHIFT, 5.90), "X", 5.4, 2.2),
        # base_core_center: 4x bolted center-dovetail M3 nuts
        ("base_core_center:dt_m3_rear_neg_x", bcc, (-20.10, -27.50, 5.90), "X", 5.4, 2.2),
        ("base_core_center:dt_m3_front_neg_x", bcc, (-20.10, 27.50, 5.90), "X", 5.4, 2.2),
        ("base_core_center:dt_m3_rear_pos_x", bcc, (22.00, -27.50, 4.60), "X", 5.4, 2.2),
        ("base_core_center:dt_m3_front_pos_x", bcc, (22.00, 27.50, 4.60), "X", 5.4, 2.2),
        # base_electronics: -X elec dovetail M3 nut & 2x bottom Euro-strip M3 nuts
        ("base_electronics:dt_m3_neg_x", be, (-16.10, 74.60 + P.D_BASE_SHIFT, 5.90), "X", 5.4, 2.2),
        ("base_electronics:euro_m3_left", be, (P.TB_XC - 16.00, P.TB_YC, 2.50), "Z", 5.4, 2.2),
        ("base_electronics:euro_m3_right", be, (P.TB_XC + 16.00, P.TB_YC, 2.50), "Z", 5.4, 2.2),
    ]
    for sy_tag, sy in (("rear", -1.0), ("front", 1.0)):
        for h_tag, mx, mz in (("lower", P.SW_X_OFF - 11.10, P.SW_Z_BOT + 2.80), ("upper", P.SW_X_OFF + 11.10, P.SW_Z_BOT + 13.10)):
            nut_specs.append((f"base_core:sw_m3_{sy_tag}_{h_tag}", core, (mx, sy * (P.SW_Y - 8.68), mz), "Y", 5.4, 2.2))

    for label, host, (nx, ny, nz), axis, af, thk in nut_specs:
        # 1. Nut-core cylinder must sit inside a genuine void cavity (< 0.15 mm^3 overlap)
        r = af / 2.0 - 0.15
        if axis == "X":
            probe = bd.Pos(nx, ny, nz) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=r, height=thk)
            shell = bd.Pos(nx, ny, nz) * bd.Box(thk + 4.0, af + 4.0, af + 4.0)
        elif axis == "Y":
            probe = bd.Pos(nx, ny, nz) * bd.Rotation(90, 0, 0) * bd.Cylinder(radius=r, height=thk)
            shell = bd.Pos(nx, ny, nz) * bd.Box(af + 4.0, thk + 4.0, af + 4.0)
        else:
            probe = bd.Pos(nx, ny, nz) * bd.Cylinder(radius=r, height=thk)
            shell = bd.Pos(nx, ny, nz) * bd.Box(af + 4.0, af + 4.0, thk + 4.0)

        overlap = (host & probe).volume
        assert overlap < 0.15, (
            f"Captive nut {label} at ({nx:.2f}, {ny:.2f}, {nz:.2f}) has NO void slot "
            f"(solid overlap={overlap:.2f} mm^3 >= 0.15 mm^3 — missing/misplaced nut cutout!)"
        )
        # 2. Surrounding shell must contain real plastic walls (>= 15 mm^3) so the nut is actually trapped inside the part
        wall_vol = (host & shell).volume
        assert wall_vol >= 15.0, (
            f"Captive nut {label} at ({nx:.2f}, {ny:.2f}, {nz:.2f}) is in empty air "
            f"(surrounding wall vol={wall_vol:.1f} mm^3 < 15.0 mm^3)"
        )


def test_requirements_traceability_matrix_is_complete() -> None:
    """Every REQ-* entry in REQUIREMENTS.md must point to existing cad/b123d/ files and test files."""
    req_path = REPO_ROOT / "REQUIREMENTS.md"
    assert req_path.exists(), "Missing REQUIREMENTS.md"
    text = req_path.read_text(encoding="utf-8")
    req_ids = re.findall(r"`(REQ-[A-Z]+-\d{2})`", text)
    assert len(req_ids) >= 10, f"Expected >= 10 REQ-* rows, found {len(req_ids)}"
    for rel in re.findall(r"`((?:cad|tests)/[A-Za-z0-9_./-]+\.py)`", text):
        assert (REPO_ROOT / rel).exists(), f"REQUIREMENTS.md references missing file: {rel}"

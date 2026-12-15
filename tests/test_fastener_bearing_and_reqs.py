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
    build_switch_cartridge,
)
from cad.b123d.part_detent_insert import build_detent_insert  # noqa: E402
from cad.b123d.part_tpu import build_single_spring_shim_85a  # noqa: E402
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


@pytest.mark.slow
def test_switch_cartridge_m3_shcs_heads_bear_on_solid_wall() -> None:
    """REQ-SW-01: M3 SHCS Ø5.5 mm heads must clamp solidly against switch cartridge outer wall (never pass through)."""
    for sy in (1.0, -1.0):
        cart = build_switch_cartridge(sy, for_print=False)
        bb = cart.bounding_box()
        y_outer = bb.max.Y if sy > 0 else bb.min.Y
        for mhx, mhz in ((P.SW_X_OFF - 11.10, P.SW_Z_BOT + 2.80), (P.SW_X_OFF + 11.10, P.SW_Z_BOT + 13.10)):
            # 1. Verify Ø3.0 mm M3 shank passes freely through the bore
            shank = bd.Pos(mhx, sy * (P.SW_Y - 1.0) - (0.0 if sy > 0 else 10.0), mhz) * bd.Rotation(-90, 0, 0) * cylinder_z(3.0, 10.0, 0.0)
            assert (cart & shank).volume < 0.05, f"M3 shank obstructed in switch_cartridge (sy={sy}) at ({mhx}, {mhz})"
            # 2. Verify Ø5.5 mm SHCS head underside (ID=3.6, OD=5.4, 1.5 mm depth into wall) has solid bearing material
            y0 = (y_outer - 1.5) if sy > 0 else y_outer
            ring = _annulus_y(mhx, y0, mhz, id_mm=3.6, od_mm=5.4, length=1.5)
            bearing_vol = (cart & ring).volume
            assert bearing_vol >= 12.0, (
                f"Switch cartridge (sy={sy}) M3 SHCS head at ({mhx:.1f}, {mhz:.1f}) lacks solid bearing shoulder "
                f"(vol={bearing_vol:.2f} mm^3 < 12.0 mm^3 — head would pass through hole!)"
            )


@pytest.mark.slow
def test_detent_insert_and_rig_bolts_have_solid_head_bearing() -> None:
    """REQ-DET-01 & REQ-RIG-01: M3 detent bolts and M8 rig bolts must seat on solid bearing shoulders."""
    detent = build_detent_insert()
    for s in (-1.0, 1.0):
        bx, by = s * P.DET_BOLT_X, s * P.DET_BOLT_Y
        ring = _annulus_z(bx, by, z0=5.25, id_mm=3.6, od_mm=5.4, length=1.0)
        vol = (detent & ring).volume
        assert vol >= 8.0, f"detent_insert M3 head at ({bx}, {by}) lacks bearing shoulder ({vol:.2f} mm^3)"

    core = build_base_core()
    for ym in (P.REAR_BOLT_Y, P.FRONT_BOLT_Y):
        ring = _annulus_z(0.0, ym, z0=4.0, id_mm=9.0, od_mm=14.0, length=2.0)
        vol = (core & ring).volume
        assert vol >= 120.0, f"base_core M8 rig bolt at Y={ym} lacks solid 6 mm terrace bearing ({vol:.1f} mm^3)"


@pytest.mark.slow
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


def test_tpu_spring_shim_fits_inside_die_spring_cup_with_clearance() -> None:
    """Optional 85A TPU die-spring shim must fit inside base_core's Ø19.80 mm spring cup with radial clearance."""
    shim = build_single_spring_shim_85a()
    bb = shim.bounding_box()
    shim_od = max(bb.size.X, bb.size.Y)
    cup_id = 19.80
    assert shim_od <= cup_id - 0.20, (
        f"tpu_spring_shims_85a OD = {shim_od:.2f} mm does not fit inside Ø{cup_id:.2f} mm spring cup "
        f"(needs <= {cup_id - 0.20:.2f} mm for drop-in clearance)"
    )
    core = build_base_core()
    seated_shim = shim.moved(bd.Pos(0.0, P.SPR_Y, P.SPR_SEAT_Z + 0.05))
    overlap = (core & seated_shim).volume
    assert overlap <= 0.01, f"Seated tpu_spring_shims_85a interferes with base_core spring cup ({overlap:.2f} mm^3)"


def test_requirements_traceability_matrix_is_complete() -> None:
    """Every REQ-* entry in REQUIREMENTS.md must point to existing cad/b123d/ files and test files."""
    req_path = REPO_ROOT / "REQUIREMENTS.md"
    assert req_path.exists(), "Missing REQUIREMENTS.md"
    text = req_path.read_text(encoding="utf-8")
    req_ids = re.findall(r"`(REQ-[A-Z]+-\d{2})`", text)
    assert len(req_ids) >= 10, f"Expected >= 10 REQ-* rows, found {len(req_ids)}"
    for rel in re.findall(r"`((?:cad|tests)/[A-Za-z0-9_./-]+\.py)`", text):
        assert (REPO_ROOT / rel).exists(), f"REQUIREMENTS.md references missing file: {rel}"

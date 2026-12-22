"""Native build123d B-Rep models for 2-Piece Modular Base (`base_core` unified 187.5 mm + `base_electronics`)."""
from __future__ import annotations

from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.features import (
    m3_bottom_nut_trap,
    m3_side_nut_pocket_x,
    subtract_feature,
)
from cad.b123d.helpers import (
    box_at,
    clone_solid,
    dovetail_prism,
    hex_prism,
    rbox,
    teardrop_x,
)
from cad.b123d.part_base_common import build_base_mechanical_blank, monolithic_pico_cradle, slide_rail_groove_cut

MOD_DT_CLR = P.MOD_DT_CLR
MOD_ELEC_Y = P.MOD_ELEC_Y
MOD_PICO_Y = P.MOD_PICO_Y


def _mod_elec_partition(clr: float = 0.0) -> bd.Solid:
    """Vertical (+Z drop-in) opposing-flare dovetail partition through the Z=11.80 front stub deck (0 ceilings)."""
    body = (
        box_at(-30.0, MOD_PICO_Y - clr, -1.0, 16.00 + clr, 70.0, 45.0)
        + box_at(-14.00 - clr, MOD_ELEC_Y - clr, -1.0, 54.00 + clr, 65.0, 45.0)
        + bd.Pos(-15.50, MOD_PICO_Y + 0.05, -1.0)
        * bd.Rotation(0, 0, 180)
        * dovetail_prism(5.40, 6.20, 16.00, ang=82.0, clr=clr)
    )
    dt_cut = MOD_DT_CLR if clr == 0.0 else 0.0
    dt_y0 = MOD_ELEC_Y - clr - 0.50
    body -= bd.Pos(-1.00, dt_y0, -2.0) * dovetail_prism(8.20, 5.50 + clr + 0.50, 18.00, ang=68.0, clr=dt_cut)
    body -= bd.Pos(14.80, dt_y0, -2.0) * dovetail_prism(6.20, 5.50 + clr + 0.50, 18.00, ang=76.0, clr=dt_cut)
    return body.solid()


def _build_base_core_raw(mech_blank: bd.Solid) -> bd.Solid:
    body = mech_blank - _mod_elec_partition(clr=MOD_DT_CLR)

    # Horizontal -X & +X M3x8 side-lock bores & captive M3 nuts for base_electronics (recessed inside |X|<=23.40 -> >=0.60 mm clear of slide tongue!)
    y_l = 72.90 + P.D_BASE_SHIFT
    y_r = 85.00 + P.D_BASE_SHIFT
    body = subtract_feature(
        body,
        m3_side_nut_pocket_x(
            x_bore=-17.00, x_nut=-15.50, y=y_l, z=5.30, bore_len=10.60,
            nut_w=2.76, nut_slot_y=5.90, cbore_x=-23.65, cbore_len=5.60,
        ),
    )
    body = subtract_feature(
        body,
        m3_side_nut_pocket_x(
            x_bore=16.50, x_nut=14.80, y=y_r, z=5.30, bore_len=12.00,
            nut_w=2.76, nut_slot_y=5.60, cbore_x=23.40, cbore_len=5.60,
        ),
    )

    # 2x horizontal M3 captive nuts at rear clamshell slide-rail lock (Y = CASE_LOCK_REAR_Y, X = ±20.50 -> 1.92 mm wall to groove)
    for sx in (-1.0, 1.0):
        body = subtract_feature(
            body,
            m3_side_nut_pocket_x(
                x_bore=sx * 21.80, x_nut=sx * 20.50, y=P.CASE_LOCK_REAR_Y, z=P.CASE_LOCK_Z,
                bore_len=10.00, nut_w=2.76, nut_slot_y=5.80, drop_h=6.50, cbore_x=None,
            ),
        )
    return body.solid()


@lru_cache(maxsize=1)
def _cached_base_core() -> bd.Solid:
    return _build_base_core_raw(build_base_mechanical_blank())


def build_base_core(mech_blank: bd.Solid | None = None) -> bd.Solid:
    """Build the unified 187.5 mm × 51.6 mm × 31.8 mm structural mechanical core (fits 250 mm MK3.5S bed with 62.5 mm spare)."""
    raw = _cached_base_core() if mech_blank is None else _build_base_core_raw(mech_blank)
    solid = clone_solid(raw, label="base_core")
    bd.RevoluteJoint(
        "main_pivot",
        to_part=solid,
        axis=bd.Axis((0.0, 0.0, P.PIVOT_Z), (1.0, 0.0, 0.0)),
        angular_range=(-P.MAX_THROW_DEG, P.MAX_THROW_DEG),
    )
    bd.LinearJoint(
        "rear_slide",
        to_part=solid,
        axis=bd.Axis((0.0, 0.0, P.CASE_LOCK_Z), (0.0, -1.0, 0.0)),
        linear_range=(0.0, 120.0),
    )
    bd.RigidJoint("detent_pocket", to_part=solid, joint_location=bd.Location((0.0, 0.0, 0.0)))
    return solid


@lru_cache(maxsize=1)
def _cached_base_electronics() -> bd.Solid:
    """Build the v8.6 symmetric 51.6 mm-wide front electronics tray (90-deg Euro strip + front-pocket Pico keeper)."""
    half_x = 25.80
    deck_raw = bd.Pos(-half_x, 72.00, 0.00) * rbox(half_x * 2.0, 61.60, 11.80, r=4.0)
    part_mask = _mod_elec_partition(clr=0.0).moved(bd.Pos(0.0, -P.D_BASE_SHIFT, 0.0))
    body = (deck_raw & part_mask) + monolithic_pico_cradle()

    # A. 90-deg rotated 7618K614 Euro terminal strip 2x M3x22 bores + captive nuts along Y (TB_YC ± 16.00)
    tb_y_local = P.TB_YC - P.D_BASE_SHIFT
    for yt in (tb_y_local - 16.00, tb_y_local + 16.00):
        body = subtract_feature(body, m3_bottom_nut_trap(P.TB_XC, yt, nut_depth=5.56, bore_depth=6.30))

    # B. On-edge Pico card slot + SMD relief + front-pocket pico_keeper.stl floor pocket + captive M3 nut (0 self-tapping!)
    with bd.BuildPart() as pico_relief:
        with bd.BuildSketch(bd.Plane.XZ.offset(-(80.48 + 51.34))):
            bd.Polygon(
                [(-23.25, 10.35), (-20.65, 10.35), (-20.65, 16.90), (-20.85, 16.90), (-23.25, 14.50)],
                align=None,
            )
        bd.extrude(amount=51.34)
    body -= box_at(-20.76, 80.47, 10.35, 1.46, 51.36, 22.00)
    body -= box_at(-19.40, 125.20, 13.60, 1.20, 2.20, 2.00)
    body -= pico_relief.part.solid()
    body -= box_at(-23.25, 80.47, 27.00, 2.60, 51.36, 4.55)

    # Tight blind rectangular floor slot (+0.15 mm/side) + raised 45-deg self-supporting side_plate top tab w/ open-top M3 nut chute
    pk_y_local = 109.80 - P.D_BASE_SHIFT  # 105.00 mm
    with bd.BuildPart() as pk_tab:
        with bd.BuildSketch(bd.Plane.XZ.offset(-(pk_y_local + 4.80))):
            bd.Polygon(
                [(-25.80, 31.00), (-23.25, 31.00), (-23.25, 31.60), (-20.75, 34.10), (-20.75, 40.50), (-25.80, 40.50)],
                align=None,
            )
        bd.extrude(amount=9.60)
    body += pk_tab.part.solid()
    body -= bd.Pos(-23.00, pk_y_local, 36.50) * teardrop_x(d=3.40, h=7.00)
    # Open-top (-X/+Z) captive M3 hex recess behind hole (0 horizontal ceiling -> 0 PrusaSlicer bridge warnings!)
    body -= bd.Pos(-26.00, pk_y_local, 36.50) * bd.Rotation(0, 90, 0) * hex_prism(6.55, 2.90, rot_z_deg=0.0)
    body -= box_at(-26.00, pk_y_local - 2.85, 36.50, 2.90, 5.70, 5.00)
    body -= box_at(-17.35, pk_y_local - 3.95, 7.00, 2.90, 7.90, 5.00)

    # C. Dovetail side-lock M3x8 bores & captive nut slot (recessed inside |X|<=23.60 to clear slide rail, exits +X cleanly!)
    body -= bd.Pos(17.50, 85.00, 5.30) * teardrop_x(d=3.40, h=12.00)
    body -= bd.Pos(23.40, 85.00, 5.30) * teardrop_x(d=6.20, h=5.60)
    body = subtract_feature(
        body,
        m3_side_nut_pocket_x(x_bore=-17.00, x_nut=-15.50, y=72.90, z=5.30, bore_len=10.60),
    )

    # D. Horizontal +-X slide-rail grooves + 2x front clamshell M3x10 lock captive nuts (Y_local = CASE_LOCK_FRONT_Y - D_BASE_SHIFT)
    body -= slide_rail_groove_cut(78.00, 135.00)
    y_lock_local = P.CASE_LOCK_FRONT_Y - P.D_BASE_SHIFT
    for sx in (-1.0, 1.0):
        body = subtract_feature(
            body,
            m3_side_nut_pocket_x(
                x_bore=sx * 21.80, x_nut=sx * 20.50, y=y_lock_local, z=P.CASE_LOCK_Z,
                bore_len=10.00, nut_w=2.76, nut_slot_y=5.80, drop_h=6.50, cbore_x=None,
            ),
        )

    return body.moved(bd.Pos(0.0, P.D_BASE_SHIFT, 0.0)).solid()


def build_base_electronics() -> bd.Solid:
    """Return an isolated B-Rep solid of the front electronics tray with its `front_slide` LinearJoint."""
    solid = clone_solid(_cached_base_electronics(), label="base_electronics")
    bd.LinearJoint(
        "front_slide",
        to_part=solid,
        axis=bd.Axis((0.0, 0.0, P.CASE_LOCK_Z), (0.0, 1.0, 0.0)),
        linear_range=(0.0, 120.0),
    )
    return solid

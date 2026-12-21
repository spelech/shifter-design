"""Native build123d B-Rep models for Modular 4-Piece Base (base_core, bolted 3-piece splits, base_electronics)."""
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
    rbox,
    teardrop_x,
)
from cad.b123d.part_base_common import base_hinge_lug, build_base_mechanical_blank, monolithic_pico_cradle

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
    body -= bd.Pos(21.50, dt_y0, -2.0) * dovetail_prism(7.20, 7.92 + clr + 0.50, 18.00, ang=80.0, clr=dt_cut)
    return body.solid()


def _core_end_partition(sy: float = 1.0, clr: float = 0.0) -> bd.Solid:
    """Split base_core into rear/center/front at Y=±CORE_SPLIT_Y with 45-deg gabled blind dovetails + full-height +X."""
    vol = box_at(-30.0, P.CORE_SPLIT_Y - clr, -1.0, 70.0, 95.0, 68.0)
    dt_cut = MOD_DT_CLR if clr == 0.0 else 0.0
    dt_y0 = P.CORE_SPLIT_Y - clr - 0.50
    vol -= bd.Pos(-18.00, dt_y0, -2.0) * dovetail_prism(5.80, 10.40 + clr + 0.50, 8.80, ang=87.0, clr=dt_cut, gable_top=True)
    vol -= bd.Pos(11.00, dt_y0, -2.0) * dovetail_prism(7.00, 4.80 + clr + 0.50, 6.20, ang=68.0, clr=dt_cut, gable_top=True)
    vol -= bd.Pos(22.00, dt_y0, -2.0) * dovetail_prism(5.40, 10.40 + clr + 0.50, 17.65, ang=80.0, clr=dt_cut, gable_top=True)
    solid = vol.solid()
    return solid.mirror(bd.Plane.XZ) if sy < 0 else solid


def _center_dovetail_bolt_cutouts() -> list[bd.Compound]:
    """4x horizontal M3 side-lock bores + captive M3 hex nut traps across Y=±(CORE_SPLIT_Y + 5.30) tenons."""
    cuts: list[bd.Compound] = []
    for sy in (-1.0, 1.0):
        yc = sy * (P.CORE_SPLIT_Y + 5.30)
        # -X side-lock: M3x8 SHCS seated at X=-23.25 (clears -26.30 clamshell & leaves >=1.75 mm walls) into nut at X=-18.00
        cuts.append(
            m3_side_nut_pocket_x(
                x_bore=-18.80, x_nut=-18.00, y=yc, z=5.90, bore_len=10.60,
                nut_w=2.76, nut_slot_y=5.80, drop_h=5.50, cbore_x=-24.75, cbore_len=2.95,
            )
        )
        # +X side-lock: M3x10 SHCS from X=+34.40 into bottom-entry M3 nut at X=+22.00 (bore stops at X=20.40 -> >=2.4 mm cheek wall)
        cuts.append(
            m3_side_nut_pocket_x(
                x_bore=27.50, x_nut=22.00, y=yc, z=4.60, bore_len=14.20,
                nut_w=2.76, nut_slot_y=5.90, drop_h=5.20, cbore_x=33.40, cbore_len=4.00,
                slot_z0=-0.50,
            )
        )
    return cuts


def _build_base_core_raw(mech_blank: bd.Solid) -> bd.Solid:
    body = mech_blank
    body += base_hinge_lug(-25.80, -18.30, P.HINGE_REAR_Y, P.HINGE_REAR_Z, -65.50 - P.D_BASE_SHIFT, z_top=11.0)
    body += bd.Pos(18.50, -66.80 - P.D_BASE_SHIFT, 0.00) * rbox(17.30, 22.00, 6.00, r=1.4)
    body += base_hinge_lug(28.30, 35.80, P.HINGE_REAR_Y, P.HINGE_REAR_Z, -65.50 - P.D_BASE_SHIFT, z_top=11.0)

    body -= _mod_elec_partition(clr=MOD_DT_CLR)

    # Horizontal -X & +X M3 side-lock bores & captive M3 nuts for base_electronics (via feature wizard)
    y_l = 73.90 + P.D_BASE_SHIFT
    y_r = 87.52 + P.D_BASE_SHIFT
    body = subtract_feature(
        body,
        m3_side_nut_pocket_x(
            x_bore=-19.35, x_nut=-15.50, y=y_l, z=5.90, bore_len=10.60,
            nut_w=2.76, nut_slot_y=5.90, cbore_x=-24.40, cbore_len=4.40,
        ),
    )
    body = subtract_feature(
        body,
        m3_side_nut_pocket_x(x_bore=25.00, x_nut=21.50, y=y_r, z=5.90, bore_len=11.60, nut_slot_y=5.60),
    )

    # Re-drill rear hinge bores & relieve +X rear flange top corner for 100 deg clamshell clearance
    body -= bd.Pos(-22.05, P.HINGE_REAR_Y, P.HINGE_REAR_Z) * teardrop_x(d=2.85, h=11.00)
    body -= bd.Pos(32.05, P.HINGE_REAR_Y, P.HINGE_REAR_Z) * teardrop_x(d=2.85, h=11.00)
    body -= box_at(13.50, -71.80, 3.60, 14.80, 0.85, 5.40)
    return body.solid()


@lru_cache(maxsize=1)
def _cached_base_core() -> bd.Solid:
    return _build_base_core_raw(build_base_mechanical_blank())


def build_base_core(mech_blank: bd.Solid | None = None) -> bd.Solid:
    """Build the unified structural mechanical core (1-piece printable + parent for 3-piece split)."""
    raw = _cached_base_core() if mech_blank is None else _build_base_core_raw(mech_blank)
    solid = clone_solid(raw, label="base_core")
    bd.RevoluteJoint(
        "main_pivot",
        to_part=solid,
        axis=bd.Axis((0.0, 0.0, P.PIVOT_Z), (1.0, 0.0, 0.0)),
        angular_range=(-P.MAX_THROW_DEG, P.MAX_THROW_DEG),
    )
    bd.RevoluteJoint(
        "rear_hinge",
        to_part=solid,
        axis=bd.Axis((0.0, P.HINGE_REAR_Y, P.HINGE_REAR_Z), (1.0, 0.0, 0.0)),
        angular_range=(0.0, 95.0),
    )
    bd.RigidJoint("detent_pocket", to_part=solid, joint_location=bd.Location((0.0, 0.0, 0.0)))
    return solid


@lru_cache(maxsize=3)
def _cached_base_core_split(section: str) -> bd.Solid:
    core = _cached_base_core()
    for cut in _center_dovetail_bolt_cutouts():
        core = subtract_feature(core, cut)
    if section == "center":
        return (core - _core_end_partition(1.0, MOD_DT_CLR) - _core_end_partition(-1.0, MOD_DT_CLR)).solid()
    if section == "front":
        return (core & _core_end_partition(1.0, 0.0)).solid()
    return (core & _core_end_partition(-1.0, 0.0)).solid()


def build_base_core_center(base_core: bd.Solid | None = None) -> bd.Solid:
    if base_core is None:
        return clone_solid(_cached_base_core_split("center"), label="base_core_center")
    for cut in _center_dovetail_bolt_cutouts():
        base_core = subtract_feature(base_core, cut)
    solid = (base_core - _core_end_partition(1.0, MOD_DT_CLR) - _core_end_partition(-1.0, MOD_DT_CLR)).solid()
    solid.label = "base_core_center"
    return solid


def build_base_core_front(base_core: bd.Solid | None = None) -> bd.Solid:
    if base_core is None:
        return clone_solid(_cached_base_core_split("front"), label="base_core_front")
    for cut in _center_dovetail_bolt_cutouts():
        base_core = subtract_feature(base_core, cut)
    solid = (base_core & _core_end_partition(1.0, 0.0)).solid()
    solid.label = "base_core_front"
    return solid


def build_base_core_rear(base_core: bd.Solid | None = None) -> bd.Solid:
    if base_core is None:
        return clone_solid(_cached_base_core_split("rear"), label="base_core_rear")
    for cut in _center_dovetail_bolt_cutouts():
        base_core = subtract_feature(base_core, cut)
    solid = (base_core & _core_end_partition(-1.0, 0.0)).solid()
    solid.label = "base_core_rear"
    return solid


@lru_cache(maxsize=1)
def _cached_base_electronics() -> bd.Solid:
    """Build the front electronics tray matching `part_base_electronics()`."""
    # 1. Monolithic deck + gentle +X flank blend
    with bd.BuildPart() as flank_bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Polygon(
                [(28.30, 95.00), (34.40, 95.00), (35.80, 128.50), (35.80, 133.50), (28.30, 133.50)],
                align=None,
            )
        bd.extrude(amount=11.80)
    with bd.BuildPart() as corner_cut:
        with bd.BuildSketch(bd.Plane.XY.offset(-0.50)):
            bd.Polygon([(-15.42, 78.75), (-13.95, 78.75), (-13.95, 80.20), (-15.42, 78.85)], align=None)
        bd.extrude(amount=13.00)

    deck_raw = (bd.Pos(-24.40, 72.00, 0.00) * rbox(58.80, 61.50, 11.80, r=1.4) + flank_bp.part.solid()) - corner_cut.part.solid()
    part_mask = _mod_elec_partition(clr=0.0).moved(bd.Pos(0.0, -P.D_BASE_SHIFT, 0.0))
    body = (deck_raw & part_mask) + monolithic_pico_cradle(inc_hinge=True)
    body += base_hinge_lug(-25.80, -18.30, 135.50, P.HINGE_FRONT_Z, 133.50, z_top=11.80)
    body += base_hinge_lug(28.30, 35.80, 135.50, P.HINGE_FRONT_Z, 133.50, z_top=11.80)

    # A. Euro terminal strip 2x M3x20 bores + captive nuts (via feature wizard)
    for xt in (P.TB_XC - 16.00, P.TB_XC + 16.00):
        body = subtract_feature(body, m3_bottom_nut_trap(xt, 96.65, nut_depth=5.56, bore_depth=6.30))

    # B. On-edge Pico card slot + relief + keeper bores
    with bd.BuildPart() as pico_relief:
        with bd.BuildSketch(bd.Plane.XZ.offset(-(80.48 + 51.34))):
            bd.Polygon(
                [(-23.25, 10.35), (-20.65, 10.35), (-20.65, 16.90), (-20.85, 16.90), (-23.25, 14.50)],
                align=None,
            )
        bd.extrude(amount=51.34)
    body -= box_at(-20.76, 80.47, 10.35, 1.46, 51.36, 22.00)
    # Local SMD clearance pocket for Pico-R3 front component [9] (REQ-ELEC-01: 0.000 mm^3 overlap)
    body -= box_at(-19.40, 125.20, 13.60, 1.20, 2.20, 2.00)
    body -= pico_relief.part.solid()
    body -= box_at(-23.25, 80.47, 27.00, 2.60, 51.36, 4.55)
    body -= bd.Pos(-23.00, 105.00, 34.40) * teardrop_x(d=2.85, h=6.50)
    body -= bd.Pos(-15.40, 83.80, 21.00) * teardrop_x(d=2.85, h=4.50)

    # C. Dovetail side-lock M3x16 bores & DT0 top-drop nut slot (via feature wizard)
    body -= bd.Pos(28.50, 87.52, 5.90) * teardrop_x(d=3.40, h=13.00)
    body -= bd.Pos(34.45, 87.52, 5.90) * teardrop_x(d=6.20, h=6.20)
    body = subtract_feature(
        body,
        m3_side_nut_pocket_x(x_bore=-19.35, x_nut=-15.50, y=73.90, z=5.90, bore_len=10.60),
    )

    # D. Front fixed-axle M3 hinge pilot bores
    body -= bd.Pos(-22.05, 135.50, P.HINGE_FRONT_Z) * teardrop_x(d=2.85, h=10.50)
    body -= bd.Pos(32.05, 135.50, P.HINGE_FRONT_Z) * teardrop_x(d=2.85, h=10.50)

    return body.moved(bd.Pos(0.0, P.D_BASE_SHIFT, 0.0)).solid()


def build_base_electronics() -> bd.Solid:
    """Return an isolated B-Rep solid of the front electronics tray with its `front_hinge` RevoluteJoint."""
    solid = clone_solid(_cached_base_electronics(), label="base_electronics")
    bd.RevoluteJoint(
        "front_hinge",
        to_part=solid,
        axis=bd.Axis((0.0, P.HINGE_FRONT_Y, P.HINGE_FRONT_Z), (1.0, 0.0, 0.0)),
        angular_range=(-95.0, 0.0),
    )
    return solid

"""Native build123d B-Rep models for 2-Piece Modular Base (`base_core` unified 181.8 mm + `base_electronics`)."""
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
    hex_prism,
    rbox,
    teardrop_x,
)
from cad.b123d.part_base_common import build_base_mechanical_blank, monolithic_pico_cradle, slide_rail_groove_cut

MOD_DT_CLR = P.MOD_DT_CLR
MOD_ELEC_Y = P.MOD_ELEC_Y
MOD_PICO_Y = P.MOD_PICO_Y


def _mod_elec_partition(clr: float = 0.0) -> bd.Solid:
    """Symmetric straight stepped rectangular lap partition (0 angled dovetails, 0 seam straddling, clears Ø18.6 mm M8 well)."""
    return (
        box_at(-30.0, 90.65 - clr, -1.0, 60.00, 65.0, 45.0)
        # Symmetric -X & +X inner lap ears (belong to base_electronics; bolted from base_core outer cheeks at Y=78.50)
        + box_at(-18.85 - clr, 73.50 - clr, -1.0, 6.55 + 2.0 * clr, 18.0 + clr, 45.0)
        + box_at(12.30 - clr, 73.50 - clr, -1.0, 6.55 + 2.0 * clr, 18.0 + clr, 45.0)
    ).solid()


def _build_base_core_raw(mech_blank: bd.Solid) -> bd.Solid:
    body = mech_blank - _mod_elec_partition(clr=MOD_DT_CLR)

    # Symmetric -X & +X M3x8 lap-joint bores + recessed counterbores in base_core outer cheeks (Y=78.50; head outer |X|=23.75 -> 0.25 mm clear of case_front!)
    for sx in (-1.0, 1.0):
        body -= bd.Pos(sx * 18.00, 78.50, 5.30) * teardrop_x(d=3.40, h=12.00)
        body -= bd.Pos(sx * 23.55, 78.50, 5.30) * teardrop_x(d=6.20, h=5.60)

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
    """Build the unified 181.8 mm × 51.6 mm × 31.8 mm structural mechanical core (fits 250 mm MK3.5S bed with 68.2 mm spare)."""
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
    """Build the v8.9 symmetric 51.6 mm-wide transverse electronics tray (Euro strip + +X-USB Pi Pico + keeper)."""
    half_x = 25.80
    y0_deck, y1_deck = 73.50, 133.00
    deck_raw = bd.Pos(-half_x, y0_deck, 0.00) * rbox(half_x * 2.0, y1_deck - y0_deck, 11.80, r=4.0)
    xy_clip = bd.Pos(-half_x, y0_deck, -1.00) * rbox(half_x * 2.0, y1_deck - y0_deck, 48.00, r=4.0)
    body = (deck_raw & _mod_elec_partition(clr=0.0)) + (monolithic_pico_cradle() & xy_clip)

    # A. Transverse 7618K614 Euro terminal strip 2x M3x22 bores + bottom captive nuts at (X=±16.00, Y=TB_YC)
    for xt in (P.TB_XC - 16.00, P.TB_XC + 16.00):
        body = subtract_feature(body, m3_bottom_nut_trap(xt, P.TB_YC, nut_depth=5.56, bore_depth=6.30))

    # B. Transverse on-edge Pico PCB slot (Y=125.75..127.25, Z=10.35..31.50, full-width X=[-26.5..+26.5] -> 0 thin slivers!)
    body -= box_at(-26.50, P.PICO_Y_MID - 0.75, 10.35, 53.00, 1.50, 22.00)
    # 45-deg self-supporting back-wall relief behind Pico bottom solder pads (Z=10.35..16.90) & top pads (Z=27.00..31.55)
    with bd.BuildPart() as pico_relief:
        with bd.BuildSketch(bd.Plane.YZ.offset(-26.50)):
            bd.Polygon(
                [
                    (P.PICO_Y_MID + 0.65, 10.35),
                    (P.PICO_Y_MID + 3.25, 10.35),
                    (P.PICO_Y_MID + 3.25, 14.50),
                    (P.PICO_Y_MID + 0.85, 16.90),
                    (P.PICO_Y_MID + 0.65, 16.90),
                ],
                align=None,
            )
        bd.extrude(amount=53.00)
    body -= pico_relief.part.solid()
    body -= box_at(-26.50, P.PICO_Y_MID + 0.65, 27.00, 53.00, 2.60, 4.55)

    # Raised 45-deg self-supporting back-wall keeper tab centered at X=0.00 (Y=127.25..132.40, Z=31.0..41.50) + open-top M3 nut chute
    with bd.BuildPart() as pk_tab:
        with bd.BuildSketch(bd.Plane.YZ.offset(-4.80)):
            bd.Polygon(
                [
                    (132.40, 31.00),
                    (129.85, 31.00),
                    (129.85, 31.60),
                    (127.25, 34.20),
                    (127.25, 41.50),
                    (132.40, 41.50),
                ],
                align=None,
            )
        bd.extrude(amount=9.60)
    body += pk_tab.part.solid()
    # Horizontal Y-axis M3x10 clearance bore + open-top (+Y/+Z) captive M3 hex recess at (X=0.0, Z=36.50)
    body -= bd.Pos(0.0, 129.80, 36.50) * bd.Rotation(0, 0, 90) * teardrop_x(d=3.40, h=7.00)
    body -= bd.Pos(0.0, 132.60, 36.50) * bd.Rotation(90, 0, 0) * hex_prism(6.55, 2.90, rot_z_deg=30.0)
    body -= box_at(-2.85, 129.70, 36.50, 5.70, 2.90, 5.50)
    # Blind rectangular floor slot for pico_keeper foot on -Y side of Pico (X=[-4.85..+4.85], Y=[120.50..123.40])
    body -= box_at(-4.85, 120.50, 7.00, 9.70, 2.90, 5.00)

    # C. Symmetric straight lap-joint captive M3 nut pockets in base_electronics inner ears (Y=78.50; 100% across seam!)
    for sx in (-1.0, 1.0):
        body = subtract_feature(
            body,
            m3_side_nut_pocket_x(
                x_bore=sx * 17.00, x_nut=sx * 15.50, y=78.50, z=5.30, bore_len=11.00,
                nut_w=2.76, nut_slot_y=5.80, cbore_x=None,
            ),
        )

    # D. Horizontal +-X slide-rail grooves + 2x front clamshell M3x10 lock captive nuts (Y = CASE_LOCK_FRONT_Y = 120.00)
    body -= slide_rail_groove_cut(82.80, 134.00)
    for sx in (-1.0, 1.0):
        body = subtract_feature(
            body,
            m3_side_nut_pocket_x(
                x_bore=sx * 21.80, x_nut=sx * 20.50, y=P.CASE_LOCK_FRONT_Y, z=P.CASE_LOCK_Z,
                bore_len=10.00, nut_w=2.76, nut_slot_y=5.80, drop_h=6.50, cbore_x=None,
            ),
        )

    return body.solid()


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

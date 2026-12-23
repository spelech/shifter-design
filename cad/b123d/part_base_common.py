"""Shared native build123d B-Rep primitives for the modular base, Pico U-cradle, and hinge lugs."""
from __future__ import annotations

from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.features import m3_side_nut_pocket_x
from cad.b123d.helpers import (
    box_at,
    clone_solid,
    cylinder_z,
    rbox,
)
from cad.b123d.part_switch_mount import switch_mount_dovetail_profile


def slide_rail_groove_cut(y0: float, y1: float) -> bd.Compound:
    """Self-supporting horizontal +-X slide-rail groove (`Z = 3.20..8.60`, 45-deg roof, 0 supports) for v8.6 clamshell."""
    z0, z1 = P.CASE_RAIL_Z0, P.CASE_RAIL_Z1
    parts: list[bd.Solid] = []
    for sx in (-1.0, 1.0):
        # 2.00 mm deep groove from X=±26.20 inward to ±23.80, with 45-deg self-supporting top & bottom bevels (0 supports!)
        pts = [
            (sx * 26.20, z0 - 2.40),
            (sx * 23.80, z0),
            (sx * 23.80, z1),
            (sx * 26.20, z1 + 2.40),
        ]
        if sx < 0:
            pts = list(reversed(pts))
        with bd.BuildPart() as bp:
            with bd.BuildSketch(bd.Plane.XZ.offset(-y1)):
                bd.Polygon(pts, align=None)
            bd.extrude(amount=y1 - y0)
        parts.append(bp.part.solid())
    return bd.Compound(children=parts)


def _hull_xy(height: float, z0: float, shapes_fn) -> bd.Solid:
    """Build a clean single-face 2D convex hull in XY at z0 and extrude along +Z."""
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z0)):
            shapes_fn()
            bd.make_hull()
        bd.extrude(amount=height)
    return bp.part.solid()


def monolithic_pico_cradle() -> bd.Solid:
    """Monolithic billet-style on-edge Pi Pico U-cradle (in unshifted local coordinates)."""
    def _u1() -> None:
        with bd.Locations((-25.80 + 1.40, 78.80 + 1.40)):
            bd.Circle(1.40)
        with bd.Locations((-22.00 + 1.25 / 2.0, 78.80 + 1.68 / 2.0)):
            bd.Rectangle(1.25, 1.68)
        with bd.Locations((-25.80 + 5.05 / 2.0, 84.00 + 1.00)):
            bd.Rectangle(5.05, 2.00)

    def _u2() -> None:
        with bd.Locations((-24.40 + 1.00, 78.80 + 1.68 / 2.0)):
            bd.Rectangle(2.00, 1.68)
        with bd.Locations((-14.02 - 1.40, 78.80 + 1.40)):
            bd.Circle(1.40)
        with bd.Locations((-16.80 + 0.70, 78.80 + 1.68 / 2.0)):
            bd.Rectangle(1.40, 1.68)

    def _u3() -> None:
        with bd.Locations((-16.80 + 2.78 / 2.0, 79.40 + 0.75)):
            bd.Rectangle(2.78, 1.50)
        with bd.Locations((-16.80 + 0.90, 86.85 - 0.90)):
            bd.Circle(0.90)
        with bd.Locations((-14.02 - 0.90, 86.85 - 0.90)):
            bd.Circle(0.90)

    rear_u = (_hull_xy(31.50, 0.0, _u1) + _hull_xy(31.50, 0.0, _u2) + _hull_xy(31.50, 0.0, _u3)) - box_at(
        -20.75, 80.48, -0.5, 3.95, 10.00, 32.5
    )

    def _f1() -> None:
        with bd.Locations((-21.50 + 1.20, 131.78 + 0.86)):
            bd.Rectangle(2.40, 1.72)
        with bd.Locations((-16.85 - 0.85, 133.50 - 0.85)):
            bd.Circle(0.85)
        with bd.Locations((-19.30 + 0.80, 131.78 + 0.86)):
            bd.Rectangle(1.60, 1.72)

    def _f2() -> None:
        with bd.Locations((-19.30 + 0.85, 126.00 + 0.85)):
            bd.Circle(0.85)
        with bd.Locations((-16.85 - 0.85, 126.00 + 0.85)):
            bd.Circle(0.85)
        with bd.Locations((-19.30 + 0.80, 131.78 + 0.86)):
            bd.Rectangle(1.60, 1.72)
        with bd.Locations((-16.85 - 0.85, 133.50 - 0.85)):
            bd.Circle(0.85)

    front_u = _hull_xy(5.60, 9.50, _f1) + _hull_xy(5.60, 9.50, _f2)

    with bd.BuildPart() as side_main:
        with bd.BuildSketch(bd.Plane.YZ.offset(-25.80)):
            bd.Polygon(
                [(82.00, 0.00), (82.00, 31.50), (127.00, 31.50), (130.70, 26.20), (130.70, 11.40), (133.50, 11.40), (133.50, 0.00)],
                align=None,
            )
        bd.extrude(amount=5.05)
    side_plate = side_main.part.solid()
    side_plate -= box_at(-26.5, 70.0, -20.0, 10.0, 85.0, 20.0)
    side_plate -= box_at(-26.5, 70.0, -2.0, 10.0, 14.0, 45.0)

    return (rear_u + front_u + side_plate).solid()


@lru_cache(maxsize=1)
def _cached_base_mechanical_blank() -> bd.Solid:
    """Build and cache the v8.6 symmetric 51.6 mm-wide, 31.8 mm-tall mechanical base blank (0 tall switch towers)."""
    half_x = 25.80  # Symmetric +-25.80 mm outer perimeter (flush with base_electronics & +-28.70 mm clamshell!)
    y_rear = -66.8 - P.D_BASE_SHIFT  # -71.60 mm
    y_front = 84.2 + P.D_BASE_SHIFT  # +89.00 mm

    # 1. Unified flush symmetric floor plate (Z=0..11.80) + rear M8 ear (Y=-91.30) + front dovetail stub
    body = bd.Pos(-half_x, y_rear, 0.00) * rbox(half_x * 2.0, y_front - y_rear, 11.80, r=1.6)
    body += bd.Pos(-13.00, y_rear - 19.70, 0.00) * rbox(26.00, 21.70, 6.00, r=2.0)
    front_stub = bd.Pos(-half_x, 80.00, 0.00) * rbox(half_x * 2.0, 16.00, 11.80, r=1.6)
    body += front_stub.moved(bd.Pos(0.0, P.D_BASE_SHIFT, 0.0))

    # 2. Clean unified spring-cup & switch-mount blocks (Z=11.60..31.80, 0 tall unnecessary +X pillars!)
    #    Spring-cup blocks stop cleanly at X=+15.20 mm (5.3 mm solid cup wall), leaving an open +X shelf (Z=11.80)
    #    with a shallow 4.3 x 4.8 mm open-top floor wire groove (Z=7.0..11.8) routing rear switch leads >5.2 mm below lever_core!
    for sy in (-1.0, 1.0):
        # Main spring-cup block: Y = ±[24.70..55.50], X = [-25.80..+14.80], Z = 11.60..31.80 (4.9 mm cup wall, flush w/ detent relief!)
        y_cup0 = 24.70 if sy > 0 else -55.50
        body += bd.Pos(-half_x, y_cup0, 11.60) * rbox(half_x + 14.80, 30.80, 20.20, r=1.4)
        # -X switch-mount dovetail receiver block: Y = ±[49.50..71.60], X = [-25.80..-14.00], Z = 11.60..31.80 (>=2.65 mm nut backing!)
        y_sw0 = 49.50 if sy > 0 else -71.60
        body += bd.Pos(-half_x, y_sw0, 11.60) * rbox(11.80, 22.10, 20.20, r=1.2)

    # A. Boltless top-drop YZ-wedge pocket + Z=5.80 positive seating ledges (REQ-DET-01)
    with bd.BuildPart() as det_pkt:
        with bd.BuildSketch(bd.Plane.YZ):
            bd.Polygon(
                [
                    (-19.35, -P.EPS),
                    (19.35, -P.EPS),
                    (19.35, 1.80),
                    (19.55, 1.80),
                    (19.95, 5.80),
                    (20.95, 5.80),
                    (20.95, 16.00),
                    (-20.95, 16.00),
                    (-20.95, 5.80),
                    (-19.95, 5.80),
                    (-19.55, 1.80),
                    (-19.35, 1.80),
                ],
                align=None,
            )
        bd.extrude(amount=7.15, both=True)
    body -= det_pkt.part.solid()
    body -= box_at(-9.00, -20.95, 6.20, 18.00, 41.90, 10.0)
    body -= box_at(-14.80, -21.10, 7.60, 29.60, 42.20, 8.60)

    # C. Side clearance reliefs for 5537T951 pillars + Slot-8 bosses
    for sx in (-1.0, 1.0):
        xc = 19.95 if sx > 0 else -26.20
        body -= box_at(xc, -18.08, -1.0, 6.25, 36.16, 40.0)
        xb = 17.60 if sx > 0 else -26.20
        body -= box_at(xb, -4.60, 14.80, 8.60, 9.20, 10.40)

    # D. Swing bay (X=±18.90 clears LEVER_CHEEK_X=18.30, Y=±24.70 clears 13.4-deg plunger sweep) + 360-deg spring & pin pockets
    body -= box_at(-18.90, -24.70, 15.65, 37.80, 49.40, 19.00)
    for sy in (-1.0, 1.0):
        body -= cylinder_z(d=19.80, h=21.00, z0=P.SPR_SEAT_Z, y=sy * P.SPR_Y)
        body -= cylinder_z(d=14.45, h=P.SPR_SEAT_Z - P.PIN_Z_BOT + 0.20, z0=P.PIN_Z_BOT, y=sy * P.SPR_Y)

    # E. 20 mm-deep vertical dovetail receiver pockets + 1x horizontal M3x10 lock nut traps for flat-printed switch_mount_*.stl
    for sy in (-1.0, 1.0):
        body -= switch_mount_dovetail_profile(sy, clr=0.15)
        for s in m3_side_nut_pocket_x(
            x_bore=-17.00,
            x_nut=-18.00,
            y=sy * P.SW_MOUNT_LOCK_Y,
            z=P.SW_MOUNT_LOCK_Z,
            bore_len=10.0,
            nut_w=2.70,
            nut_slot_y=5.75,
            bore_d=3.50,
            drop_h=33.00 - P.SW_MOUNT_LOCK_Z,
            cbore_x=None,
        ).solids():
            body -= s

    # G. Front & rear M8 top-slot rig mounting wells (REQ-RIG-01; Ø18.60 mm well & 4.50 mm floor fits M8/5/16" washers + ~5.4 mm T-nut catch)
    body -= cylinder_z(d=18.60, h=30.5, z0=4.50, y=P.FRONT_BOLT_Y)
    body -= box_at(-9.5, P.FRONT_BOLT_Y - 4.5, 4.50, 19.0, 11.0, 30.5)
    body -= cylinder_z(d=8.5, h=6.2, z0=-P.EPS, y=P.REAR_BOLT_Y)
    body -= cylinder_z(d=8.5, h=4.7, z0=-P.EPS, y=P.FRONT_BOLT_Y)

    # H. Horizontal +-X slide-rail grooves + open-top +X floor wire groove (X=14.80..19.95, Z=7.0..11.8 -> flush w/ detent relief & +X pillar, 0 slivers!)
    body -= box_at(14.80, -58.00, 7.00, 5.15, 116.00, 5.40)
    body -= slide_rail_groove_cut(y_rear - 1.0, -20.00)
    body -= slide_rail_groove_cut(20.00, y_front + 8.0)

    return body.solid()


def build_base_mechanical_blank() -> bd.Solid:
    """Return an isolated B-Rep solid of the mechanical base blank."""
    return clone_solid(_cached_base_mechanical_blank(), label="base_mechanical_blank")

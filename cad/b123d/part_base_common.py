"""Shared native build123d B-Rep primitives for the modular base, Pico U-cradle, and hinge lugs."""
from __future__ import annotations

from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.features import m3_side_nut_pocket_y
from cad.b123d.helpers import (
    box_at,
    clone_solid,
    cylinder_z,
    hex_prism,
    rbox,
    sequential_bridge_bore_z,
    teardrop_x,
)


def _hull_xy(height: float, z0: float, shapes_fn) -> bd.Solid:
    """Build a clean single-face 2D convex hull in XY at z0 and extrude along +Z."""
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z0)):
            shapes_fn()
            bd.make_hull()
        bd.extrude(amount=height)
    return bp.part.solid()


def monolithic_pico_cradle(inc_hinge: bool = True) -> bd.Solid:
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
                [(82.00, 0.00), (82.00, 31.50), (128.60, 31.50), (133.50, 26.20), (133.50, 0.00)],
                align=None,
            )
        bd.extrude(amount=5.05)
    with bd.BuildPart() as side_ear:
        with bd.BuildSketch(bd.Plane.YZ.offset(-25.80)):
            bd.Polygon(
                [(97.50, 22.00), (100.80, 37.20), (109.20, 37.20), (112.50, 22.00)],
                align=None,
            )
        bd.extrude(amount=5.05)
    side_plate = side_main.part.solid() + side_ear.part.solid()
    if inc_hinge:
        with bd.BuildPart() as side_hinge:
            with bd.BuildSketch(bd.Plane.YZ.offset(-25.80)):
                # Built in unshifted local frame; part_base_modular shifts by +D_BASE_SHIFT
                with bd.Locations((P.HINGE_FRONT_Y - P.D_BASE_SHIFT, P.HINGE_FRONT_Z)):
                    bd.Circle(5.50)
                with bd.Locations((128.00 + 7.25 / 2.0, 15.10 / 2.0)):
                    bd.Rectangle(7.25, 15.10)
                bd.make_hull()
            bd.extrude(amount=5.05)
        side_plate = side_plate + side_hinge.part.solid()
    side_plate -= box_at(-26.5, 70.0, -20.0, 10.0, 85.0, 20.0)
    side_plate -= box_at(-26.5, 70.0, -2.0, 10.0, 14.0, 45.0)

    return (rear_u + front_u + side_plate).solid()


def base_hinge_lug(
    x0: float,
    x1: float,
    y_pin: float,
    z_pin: float,
    y_root: float,
    z_top: float = 11.80,
) -> bd.Solid:
    """Flat-sided machined-profile clevis hinge knuckle extruded along X with M3 teardrop bore."""
    w = x1 - x0
    xc = 0.5 * (x0 + x1)
    sy = 1.0 if y_pin > 0.0 else -1.0
    y_in = y_root - sy * 5.00
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(x0)):
            with bd.Locations((y_pin, z_pin)):
                bd.Circle(z_pin)
            bd.Polygon([(y_in, 0.0), (y_in, z_top), (y_root, z_top), (y_pin, 0.0)], align=None)
            bd.make_hull()
            with bd.Locations((y_pin, -10.0)):
                bd.Rectangle(50.0, 20.0, mode=bd.Mode.SUBTRACT)
        bd.extrude(amount=w)
    lug = bp.part.solid()
    lug -= bd.Pos(xc, y_pin, z_pin) * teardrop_x(d=2.85, h=w + 2.0)
    return lug.solid()


@lru_cache(maxsize=1)
def _cached_base_mechanical_blank() -> bd.Solid:
    """Build and cache the standalone mechanical base blank."""
    tray_x = 20.90
    y_rear = -66.8 - P.D_BASE_SHIFT
    y_front = 84.2 + P.D_BASE_SHIFT

    # 1. Base floor plate + rear M8 ear (Y=-91.30, 4.25 mm wall behind REAR_BOLT_Y=-82.80) + front transition shoulder
    body = bd.Pos(-tray_x, y_rear, 0.00) * rbox(tray_x * 2.0, y_front - y_rear, 11.80, r=1.8)
    body += bd.Pos(-13.00, y_rear - 19.70, 0.00) * rbox(26.00, 21.70, 6.00, r=2.0)
    front_stub = (
        bd.Pos(-24.40, 80.00, 0.00) * rbox(58.80, 16.00, 11.80, r=1.8)
        + bd.Pos(-24.40, 66.80, 0.00) * rbox(14.00, 17.20, 11.80, r=1.6)
    ) - box_at(-15.42, 78.80, -0.50, 1.45, 1.45, 13.00)
    body += front_stub.moved(bd.Pos(0.0, P.D_BASE_SHIFT, 0.0))

    # 2. Front & rear spring cups + switch flanks + side locator blocks
    for sy in (-1.0, 1.0):
        yb = (18.4 + P.D_BASE_SHIFT) if sy > 0 else -(66.8 + P.D_BASE_SHIFT)
        body += bd.Pos(-tray_x, yb, 11.60) * rbox(tray_x * 2.0, 48.4, 20.20, r=1.8)
        ysw_flank = (43.5 + P.D_BASE_SHIFT) if sy > 0 else -(66.8 + P.D_BASE_SHIFT)
        body += bd.Pos(-22.25, ysw_flank, 0.00) * rbox(6.50, 23.30, 31.80, r=1.4)
        yl = (23.2 + P.D_BASE_SHIFT) if sy > 0 else -(36.0 + P.D_BASE_SHIFT)
        body += bd.Pos(-(tray_x + P.CASE_X_EXTRA_NEG), yl, 0.00) * rbox(
            (tray_x + P.CASE_X_EXTRA_NEG) + (tray_x + P.CASE_X_EXTRA), 12.8, 31.8, r=1.4
        )
        # -X cheek bridge (Y=±19.90..±34.55, Z=0..11.80, 1.82 mm clear of Y=±18.08 pillar, solid 3 mm root on base_core_center)
        yc_b = 19.90 if sy > 0 else -(P.CORE_SPLIT_Y + 11.60)
        body += bd.Pos(-(tray_x + P.CASE_X_EXTRA_NEG + 1.45), yc_b, 0.00) * rbox(11.45, (P.CORE_SPLIT_Y + 11.60) - 19.90, 11.80, r=0.9)
        # Raised Z=32.80 hard-stop pedestal cap (>=2.0 mm roof above 2-stage sequential bridge; clears Z=33.75 bolt head)
        y_pad0 = 45.00 if sy > 0 else -57.90
        body += bd.Pos(P.STOP_X - 7.70, y_pad0, 30.80) * rbox(15.40, 12.90, 2.00, r=1.4)

    # 3. +X low-profile switch-wire raceway
    body += bd.Pos(20.10, -(40.50 + P.D_BASE_SHIFT), 0.00) * rbox(14.30, 81.00 + 2.0 * P.D_BASE_SHIFT, 15.60, r=1.4)
    body += bd.Pos(18.50, -(47.00 + P.D_BASE_SHIFT), 0.00) * rbox(15.90, 134.00 + 2.0 * P.D_BASE_SHIFT, 6.00, r=1.4)

    # A. Boltless top-drop YZ-wedge pocket + Z=5.80 positive seating ledges (REQ-DET-01)
    #    Open to Z=0 across Y=±19.35 (extrusion-backed under all 3 washers); positive shoulder ledges at
    #    Y=±19.95..±20.95, Z=5.80 give tactile bottom-out & flush Z=7.80 visual datum (1.65 mm wall to split).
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
    body -= box_at(-14.80, -26.00, 7.60, 29.60, 52.00, 8.60)

    # C. Side clearance reliefs for 5537T951 pillars + Slot-8 bosses
    for sx in (-1.0, 1.0):
        xc = 19.95 if sx > 0 else -26.20
        body -= box_at(xc, -18.08, -1.0, 6.25, 36.16, 40.0)
        xb = 17.60 if sx > 0 else -26.20
        body -= box_at(xb, -4.60, 14.80, 8.60, 9.20, 10.40)

    # D. Spring cups, swing bay & 1/4"-20 hard-stop pedestals
    body -= box_at(-16.60, -26.20, 15.65, 33.20, 52.40, 19.00)
    body -= box_at(-9.90, -P.SPR_Y, P.SPR_SEAT_Z, 19.80, 2.0 * P.SPR_Y, 19.50)
    body -= box_at(-5.50, -(P.SPR_Y - 3.0), P.PIN_Z_BOT, 11.00, 2.0 * (P.SPR_Y - 3.0), P.SPR_SEAT_Z - P.PIN_Z_BOT + 0.20)
    for sy in (-1.0, 1.0):
        body -= cylinder_z(d=19.80, h=19.50, z0=P.SPR_SEAT_Z, y=sy * P.SPR_Y)
        body -= cylinder_z(d=14.45, h=P.SPR_SEAT_Z - P.PIN_Z_BOT + 0.20, z0=P.PIN_Z_BOT, y=sy * P.SPR_Y)
        # Captive 2-stage sequential-bridged spring-cup-entry 1/4"-20 locknut chute (Z=21.45..30.00, +0.40 mm sag clearance):
        # Open-top entry hallway (Y=±33.80..±45.10) clears the curved Ø19.80 spring cup so the 2-stage bridge is 100% ±X-anchored.
        yc_s = sy * P.STOP_Y
        body -= bd.Pos(P.STOP_X, yc_s, 21.45) * bd.Rotation(0, 0, 30) * hex_prism(13.05, 8.55)
        y_cup, y_mouth = sy * P.SPR_Y, sy * 45.10
        body -= box_at(P.STOP_X - 5.68, min(yc_s, y_mouth), 21.45, 11.36, abs(yc_s - y_mouth), 8.55)
        body -= box_at(P.STOP_X - 5.68, min(y_mouth, y_cup), 21.45, 11.36, abs(y_mouth - y_cup), 12.50)
        body -= cylinder_z(d=6.80, h=4.00, z0=18.20, x=P.STOP_X, y=yc_s)
        body -= sequential_bridge_bore_z(6.80, z_roof=29.99, z_top=33.50, span_x=11.50, x=P.STOP_X, y=yc_s, layer_h=0.40)

    # E. Omron 7779K62 switch pockets + flag bays + captive M3 nut slots (REQ-SW-01)
    #    Outer switch cartridge wall (Y=68.62..71.45, 2.83 mm thick) uses a clean Ø3.4 mm M3 clearance bore
    #    with NO through-counterbore so the Ø5.5 mm M3 SHCS head clamps solidly against the cartridge wall.
    sw_cut = (
        box_at(P.SW_X_OFF - 14.15, P.SW_Y - 5.22, P.SW_Z_BOT - 0.05, 28.30, 10.45, 21.00)
        + box_at(-12.00, P.SW_Y - 5.22, 5.50, 9.00, 10.45, P.SW_Z_BOT - 5.40)
        + box_at(-3.20, P.SW_Y - 5.60, 5.50, 12.80, 11.40, P.SW_Z_BOT - 5.40)
        + box_at(7.50, P.SW_Y - 5.60, 5.50, 14.50, 11.40, 27.50)
        + box_at(9.00, P.SW_Y - 17.00, 5.50, 13.00, 11.80, 9.00)
        + box_at(11.00, P.SW_Y - 17.00, 5.50, 11.00, 11.80, 27.50)
    )
    for mhx, mhz in ((P.SW_X_OFF - 11.10, P.SW_Z_BOT + 2.80), (P.SW_X_OFF + 11.10, P.SW_Z_BOT + 13.10)):
        for s in m3_side_nut_pocket_y(
            x=mhx,
            y_bore=P.SW_Y,
            y_nut=P.SW_Y - 8.68,
            z=mhz,
            bore_len=24.0,
            bore_d=3.50,
            cbore_y=None,
        ).solids():
            sw_cut += s
    body -= sw_cut
    body -= sw_cut.mirror(bd.Plane.XZ)

    # G. Front & rear M8 top-slot rig mounting wells (REQ-RIG-01)
    body -= cylinder_z(d=16.00, h=29.0, z0=6.00, y=P.FRONT_BOLT_Y)
    body -= box_at(-9.5, P.FRONT_BOLT_Y - 4.5, 6.00, 19.0, 11.0, 29.0)
    body -= cylinder_z(d=8.5, h=6.2, z0=-P.EPS, y=P.REAR_BOLT_Y)
    body -= cylinder_z(d=8.5, h=6.2, z0=-P.EPS, y=P.FRONT_BOLT_Y)

    # I. +X switch-wire raceway trough & 45-deg gabled tunnel (Z>=9.0 leaves solid deck for M3 center-lock bolts)
    for yr0, ylen in (
        (-(42.0 + P.D_BASE_SHIFT), 6.2),
        (-(22.2 + P.D_BASE_SHIFT), 44.4 + 2.0 * P.D_BASE_SHIFT),
        (35.8 + P.D_BASE_SHIFT, 6.2),
    ):
        body -= box_at(28.15, yr0, 9.00, 4.20, ylen, 7.20)
    with bd.BuildPart() as rw_bp:
        with bd.BuildSketch(bd.Plane.XZ.offset(-(42.00 + P.D_BASE_SHIFT))):
            bd.Polygon(
                [(28.15, 9.00), (32.35, 9.00), (32.35, 13.80), (30.45, 15.75), (30.05, 15.75), (28.15, 13.80)],
                align=None,
            )
        bd.extrude(amount=84.00 + 2.0 * P.D_BASE_SHIFT)
    body -= rw_bp.part.solid()

    return body.solid()


def build_base_mechanical_blank() -> bd.Solid:
    """Return an isolated B-Rep solid of the mechanical base blank."""
    return clone_solid(_cached_base_mechanical_blank(), label="base_mechanical_blank")

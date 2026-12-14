"""Native build123d B-Rep model for Part 1: Unified Flat-Bed Base Tray, Pico U-Cradle & Hinge Lugs."""
from __future__ import annotations

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import (
    box_at,
    cylinder_z,
    hex_prism,
    rbox,
    teardrop_x,
    teardrop_y,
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
    # 1. Rear full-height 2D U-extrusion (Z = 0..31.50)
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

    # 2. Front lower monolithic U-retainer (Z = 9.50..15.10)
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

    # 3. Sculpted -X side plate (X = -25.80..-20.75) in YZ plane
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
                with bd.Locations((P.HINGE_FRONT_Y, P.HINGE_FRONT_Z)):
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


def build_base_tray() -> bd.Solid:
    """Build the unified flat-bed base tray matching `part_base_tray()` in OpenSCAD."""
    tray_x = 20.90
    y_rear = -66.8 - P.D_BASE_SHIFT
    y_front = 84.2 + P.D_BASE_SHIFT

    # 1. Base floor plate + rear M8 ear
    body = bd.Pos(-tray_x, y_rear, 0.00) * rbox(tray_x * 2.0, y_front - y_rear, 11.80, r=1.8)
    body += bd.Pos(-13.00, y_rear - 19.70, 0.00) * rbox(26.00, 21.70, 6.00, r=2.0)

    # 2. Front & rear spring cups + switch flanks + side locator blocks
    for sy in (-1.0, 1.0):
        yb = (18.4 + P.D_BASE_SHIFT) if sy > 0 else -(66.8 + P.D_BASE_SHIFT)
        body += bd.Pos(-tray_x, yb, 11.60) * rbox(tray_x * 2.0, 48.4, 20.20, r=1.8)
        ysw_flank = (43.5 + P.D_BASE_SHIFT) if sy > 0 else -(66.8 + P.D_BASE_SHIFT)
        body += bd.Pos(-22.25, ysw_flank, 0.00) * rbox(6.50, 23.30, 31.80, r=1.4)
        yl = (22.0 + P.D_BASE_SHIFT) if sy > 0 else -(36.0 + P.D_BASE_SHIFT)
        body += bd.Pos(-(tray_x + P.CASE_X_EXTRA_NEG), yl, 0.00) * rbox(
            (tray_x + P.CASE_X_EXTRA_NEG) + (tray_x + P.CASE_X_EXTRA), 14.0, 31.8, r=1.4
        )

    # 3. +X low-profile switch-wire raceway
    body += bd.Pos(20.10, -(40.50 + P.D_BASE_SHIFT), 0.00) * rbox(14.30, 81.00 + 2.0 * P.D_BASE_SHIFT, 15.60, r=1.4)
    body += bd.Pos(18.50, -(47.00 + P.D_BASE_SHIFT), 0.00) * rbox(15.90, 134.00 + 2.0 * P.D_BASE_SHIFT, 6.00, r=1.4)

    # 4. Front electronics deck + monolithic Pico U-cradle (shifted +d_base_shift)
    deck = (
        bd.Pos(-24.40, 80.00, 0.00) * rbox(58.80, 53.50, 11.80, r=1.8)
        + bd.Pos(-24.40, 66.80, 0.00) * rbox(14.00, 17.20, 11.80, r=1.6)
    ) - box_at(-15.42, 78.80, -0.50, 1.45, 1.45, 13.00)
    body += (deck + monolithic_pico_cradle(inc_hinge=False)).moved(bd.Pos(0.0, P.D_BASE_SHIFT, 0.0))

    # A. Keyed top-drop center pocket for detent_insert + bottom M3 nut bosses
    center_cut = box_at(-7.15, -20.40, -P.EPS, 14.30, 40.80, 15.5)
    for s in (-1.0, 1.0):
        center_cut -= cylinder_z(d=11.60, h=6.30, z0=-1.0, x=s * P.DET_BOLT_X, y=s * P.DET_BOLT_Y)
    body -= center_cut
    body -= box_at(-13.80, -20.40, 5.20, 27.60, 40.80, 10.5)
    body -= box_at(-14.80, -26.00, 7.40, 29.60, 52.00, 8.60)
    for s in (-1.0, 1.0):
        bx, by = s * P.DET_BOLT_X, s * P.DET_BOLT_Y
        body -= cylinder_z(d=8.10, h=4.0, z0=5.20, x=bx, y=by)
        body -= bd.Pos(bx, by, -P.EPS) * hex_prism(6.55, 2.56, rot_z_deg=30.0)
        body -= box_at(bx - 1.70, by - 2.85, 2.55, 3.40, 5.70, 0.24)
        body -= cylinder_z(d=3.40, h=3.10, z0=2.75, x=bx, y=by)

    # C. Side clearance reliefs for 5537T951 pillars + Slot-8 bosses
    for sx in (-1.0, 1.0):
        xc = 19.95 if sx > 0 else -26.20
        body -= box_at(xc, -18.08, -1.0, 6.25, 36.16, 40.0)
        xb = 17.60 if sx > 0 else -26.20
        body -= box_at(xb, -4.60, 14.80, 8.60, 9.20, 10.40)

    # D. Spring cups, swing bay & 1/4"-20 hard-stop pedestals
    body -= box_at(-16.60, -26.20, 15.65, 33.20, 52.40, 19.00)
    body -= box_at(-9.90, -P.SPR_Y, 15.40, 19.80, 2.0 * P.SPR_Y, 19.50)
    body -= box_at(-5.50, -(P.SPR_Y - 3.0), P.PIN_Z_BOT, 11.00, 2.0 * (P.SPR_Y - 3.0), P.SPR_SEAT_Z - P.PIN_Z_BOT + 0.20)
    for sy in (-1.0, 1.0):
        body -= cylinder_z(d=19.80, h=19.50, z0=P.SPR_SEAT_Z, y=sy * P.SPR_Y)
        body -= cylinder_z(d=14.85, h=P.SPR_SEAT_Z - P.PIN_Z_BOT + 0.20, z0=P.PIN_Z_BOT, y=sy * P.SPR_Y)
        body -= bd.Pos(P.STOP_X, sy * P.STOP_Y, 23.80) * hex_prism(12.94, 9.00)
        body -= cylinder_z(d=6.80, h=8.00, z0=16.50, x=P.STOP_X, y=sy * P.STOP_Y)

    # E. Omron 7779K62 switch pockets + flag bays + captive M3 nut slots
    sw_cut = (
        box_at(P.SW_X_OFF - 14.15, P.SW_Y - 5.22, P.SW_Z_BOT - 0.05, 28.30, 10.45, 21.00)
        + box_at(-3.20, P.SW_Y - 5.60, 5.50, 12.80, 11.40, P.SW_Z_BOT - 5.40)
        + box_at(8.80, P.SW_Y - 5.60, 5.50, 13.20, 11.40, 27.50)
        + box_at(9.00, P.SW_Y - 17.00, 5.50, 13.00, 11.80, 9.00)
        + box_at(11.00, P.SW_Y - 17.00, 5.50, 11.00, 11.80, 27.50)
    )
    for mhx, mhz in ((P.SW_X_OFF - 11.10, P.SW_Z_BOT + 2.80), (P.SW_X_OFF + 11.10, P.SW_Z_BOT + 13.10)):
        sw_cut += bd.Pos(mhx, P.SW_Y, mhz) * teardrop_y(d=3.35, h=24.0)
        sw_cut += bd.Pos(mhx, P.SW_Y + 7.20, mhz) * teardrop_y(d=6.20, h=4.20)
        sw_cut += bd.Pos(mhx, P.SW_Y - 8.68, mhz) * bd.Rotation(90, 0, 0) * hex_prism(6.60, 2.65, rot_z_deg=30.0, center_z=True)
        sw_cut += box_at(mhx - 2.90, P.SW_Y - 10.00, mhz, 5.80, 2.65, 18.0)
    body -= sw_cut
    body -= sw_cut.mirror(bd.Plane.XZ)

    # G. Front & rear M8 top-slot rig mounting wells
    body -= cylinder_z(d=16.00, h=29.0, z0=6.00, y=P.FRONT_BOLT_Y)
    body -= box_at(-9.5, P.FRONT_BOLT_Y - 4.5, 6.00, 19.0, 11.0, 29.0)
    body -= cylinder_z(d=8.5, h=6.2, z0=-P.EPS, y=P.REAR_BOLT_Y)
    body -= cylinder_z(d=8.5, h=6.2, z0=-P.EPS, y=P.FRONT_BOLT_Y)

    # H. 4x side M3 case-sleeve retaining bores & nut slots
    for sx in (-1.0, 1.0):
        x_ex = P.CASE_X_EXTRA if sx > 0 else P.CASE_X_EXTRA_NEG
        xn = (15.55 + x_ex) if sx > 0 else -(18.25 + x_ex)
        for yc in (-P.SPR_Y, P.SPR_Y):
            body -= bd.Pos(sx * (17.2 + x_ex), yc, 22.0) * teardrop_x(d=3.4, h=9.4)
            body -= bd.Pos(sx * (16.90 + x_ex), yc, 22.0) * bd.Rotation(0, 90, 0) * hex_prism(6.60, 2.70, center_z=True)
            body -= box_at(xn, yc - 2.92, 22.0, 2.70, 5.84, 12.0)

    # I. +X switch-wire raceway trough & 45-deg gabled tunnel
    for yr0, ylen in (
        (-(42.0 + P.D_BASE_SHIFT), 6.2),
        (-(22.2 + P.D_BASE_SHIFT), 44.4 + 2.0 * P.D_BASE_SHIFT),
        (35.8 + P.D_BASE_SHIFT, 6.2),
    ):
        body -= box_at(28.15, yr0, 6.00, 4.20, ylen, 10.20)
    with bd.BuildPart() as rw_bp:
        with bd.BuildSketch(bd.Plane.XZ.offset(-(42.00 + P.D_BASE_SHIFT))):
            bd.Polygon(
                [(28.15, 6.00), (32.35, 6.00), (32.35, 13.80), (30.45, 15.75), (30.05, 15.75), (28.15, 13.80)],
                align=None,
            )
        bd.extrude(amount=84.00 + 2.0 * P.D_BASE_SHIFT)
    body -= rw_bp.part.solid()

    # J. Euro terminal strip 2x M3x20 bores + bottom captive M3 hex nuts
    for xt in (P.TB_XC - 16.00, P.TB_XC + 16.00):
        body -= bd.Pos(xt, P.TB_YC, -P.EPS) * hex_prism(6.55, 5.56, rot_z_deg=30.0)
        body -= box_at(xt - 1.70, P.TB_YC - 2.85, 5.55, 3.40, 5.70, 0.24)
        body -= cylinder_z(d=3.40, h=6.30, z0=5.75, x=xt, y=P.TB_YC)

    # K. On-edge Pi Pico card slot + relief + keeper screw pilot bores (shifted +d_base_shift)
    with bd.BuildPart() as pico_relief:
        with bd.BuildSketch(bd.Plane.XZ.offset(-(80.47 + 51.36))):
            bd.Polygon(
                [(-23.25, 10.35), (-20.65, 10.35), (-20.65, 16.90), (-20.85, 16.90), (-23.25, 14.50)],
                align=None,
            )
        bd.extrude(amount=51.36)
    shift = bd.Pos(0.0, P.D_BASE_SHIFT, 0.0)
    body -= box_at(-20.76, 80.47, 10.35, 1.46, 51.36, 22.00).moved(shift)
    body -= pico_relief.part.solid().moved(shift)
    body -= box_at(-23.25, 80.47, 27.00, 2.60, 51.36, 4.55).moved(shift)
    body -= (bd.Pos(-23.00, 105.00, 34.40) * teardrop_x(d=2.85, h=6.50)).moved(shift)
    body -= (bd.Pos(-15.40, 83.80, 21.00) * teardrop_x(d=2.85, h=4.50)).moved(shift)

    solid = body.solid()
    solid.label = "base_tray"
    return solid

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


def monolithic_pico_cradle() -> bd.Compound:
    """v8.9 transverse on-edge Pi Pico back wall (world coordinates, Y=[127.25..132.40], X=[-25.80..+25.80], USB exiting -X)."""
    y_back0 = P.PICO_Y_MID + 0.75  # 127.25 mm (0.25 mm clearance behind PCB +Y back face at 127.00)
    y_back1 = 132.40
    with bd.BuildPart() as wall_bp:
        with bd.BuildSketch(bd.Plane.XZ.offset(-y_back1)):
            bd.Polygon(
                [
                    (-25.80, 0.00),
                    (-25.80, 11.40),
                    (-24.20, 11.40),
                    (-24.20, 26.20),
                    (-20.50, 31.50),
                    (25.80, 31.50),
                    (25.80, 0.00),
                ],
                align=None,
            )
        bd.extrude(amount=y_back1 - y_back0)
    back_wall = wall_bp.part.solid()
    # Low front (-Y) bottom retaining lip along X=[-18.00..+25.80], Z=[11.40..13.40], 1.80 mm thick (>=1.65 mm wall!)
    front_lip = box_at(-18.00, P.PICO_Y_MID - 2.55, 11.40, 43.80, 1.80, 2.00)
    return bd.Compound(children=[back_wall, front_lip])


@lru_cache(maxsize=1)
def _cached_base_mechanical_blank() -> bd.Solid:
    """Build and cache the v8.6 symmetric 51.6 mm-wide, 31.8 mm-tall mechanical base blank (0 tall switch towers)."""
    half_x = 25.80  # Symmetric +-25.80 mm outer perimeter (flush with base_electronics & +-28.70 mm clamshell!)
    y_rear = -76.20  # v8.9: internal rear M8 rig bolt at Y=-65.00 (1.90 mm solid rear rim, 0 exposed tab!)
    y_front = 84.2 + P.D_BASE_SHIFT  # +89.00 mm

    # 1. Unified flush symmetric floor plate (Z=0..11.80) + front dovetail stub (0 protruding rear M8 ear!)
    body = bd.Pos(-half_x, y_rear, 0.00) * rbox(half_x * 2.0, y_front - y_rear, 11.80, r=1.6)
    front_stub = bd.Pos(-half_x, 80.00, 0.00) * rbox(half_x * 2.0, 16.00, 11.80, r=1.6)
    body += front_stub.moved(bd.Pos(0.0, P.D_BASE_SHIFT, 0.0))

    # 2. Clean unified spring-cup & switch-mount blocks (Z=11.60..31.80, 0 tall unnecessary +X pillars!)
    #    Spring-cup blocks stop cleanly at X=+15.20 mm (5.3 mm solid cup wall), leaving an open +X shelf (Z=11.80)
    #    with a shallow 4.3 x 4.8 mm open-top floor wire groove (Z=7.0..11.8) routing rear switch leads >5.2 mm below lever_core!
    for sy in (-1.0, 1.0):
        # Full-width monolithic base block connecting spring cup & -X switch pedestal across Y=±[24.70..71.60], Z=11.60..28.80!
        y_mon0 = 24.70 if sy > 0 else -71.60
        body += bd.Pos(-half_x, y_mon0, 11.60) * rbox(half_x + 14.40, 46.90, 17.20, r=1.4)
        # Trim +X outer corner past |Y|=55.50 (keep +X deck open at Z=11.80 for front/rear M8 wells & wire exits)
        y_trim0 = 55.50 if sy > 0 else -72.00
        body -= box_at(-14.00, y_trim0, 11.80, 30.00, 16.50, 18.00)
        # Upper spring-cup rim (Z=26.60..31.80, X=[-12.00..+14.40], Y=±[24.70..52.00] -> clears -X switch & switch_cam!)
        y_cup0 = 24.70 if sy > 0 else -52.00
        body += bd.Pos(-12.00, y_cup0, 26.60) * rbox(12.00 + 14.40, 27.30, 5.20, r=1.4)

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
        bd.extrude(amount=12.85, both=True)
    body -= det_pkt.part.solid()
    body -= box_at(-12.85, -20.95, 6.20, 25.70, 41.90, 10.0)
    body -= box_at(-14.80, -21.10, 7.60, 27.65, 42.20, 8.60)

    # C. Side clearance reliefs for 5537T951 pillars + Slot-8 bosses
    for sx in (-1.0, 1.0):
        xc = 19.95 if sx > 0 else -26.20
        body -= box_at(xc, -18.08, -1.0, 6.25, 36.16, 40.0)
        xb = 17.60 if sx > 0 else -26.20
        body -= box_at(xb, -4.60, 14.80, 8.60, 9.20, 10.40)

    # D. Swing bay (X=±18.90 clears LEVER_CHEEK_X=18.30, Y=±24.70 clears 13.4-deg plunger sweep) + 6.5-deg canted full-height spring cups & coaxial tight 91259A621 sockets
    from cad.b123d.vendor import spring_cant_location

    body -= box_at(-18.90, -24.70, 15.65, 37.80, 49.40, 19.00)
    for sy in (-1.0, 1.0):
        cant = spring_cant_location(sy)
        # Full-height 20.4 mm deep Ø19.80 mm spring cup canted 6.5 deg inward (zero wobble, splits 13.4-deg throw to ±6.5 deg!)
        body -= cant * cylinder_z(d=19.80, h=24.00, z0=P.SPR_SEAT_Z, y=sy * P.SPR_Y)
        # Coaxial tightened Ø14.34 mm snug press-fit socket for 91259A621 9/16" (14.2875 mm) shoulder-bolt head (0 rocking!)
        body -= cant * cylinder_z(d=14.34, h=P.SPR_SEAT_Z - P.PIN_Z_BOT + 0.60, z0=P.PIN_Z_BOT, y=sy * P.SPR_Y)

    # E. 20 mm-deep vertical dovetail receiver pockets + 1x horizontal M3x10 lock nut traps for flat-printed switch_mount_*.stl
    for sy in (-1.0, 1.0):
        body -= switch_mount_dovetail_profile(sy, clr=0.15)
        for s in m3_side_nut_pocket_x(
            x_bore=-17.50,
            x_nut=-18.00,
            y=sy * P.SW_MOUNT_LOCK_Y,
            z=P.SW_MOUNT_LOCK_Z,
            bore_len=12.0,
            nut_w=2.70,
            nut_slot_y=5.75,
            bore_d=3.50,
            drop_h=30.00 - P.SW_MOUNT_LOCK_Z,
            cbore_x=None,
        ).solids():
            body -= s

    # G. Equalized 6.00 mm front & rear M8 top-slot rig mounting wells (both hidden inside clamshell! REQ-RIG-01)
    body -= cylinder_z(d=18.60, h=30.5, z0=6.00, y=P.FRONT_BOLT_Y)
    body -= box_at(-9.5, P.FRONT_BOLT_Y - 4.5, 6.00, 19.0, 11.0, 30.5)
    body -= cylinder_z(d=18.60, h=30.5, z0=6.00, y=P.REAR_BOLT_Y)
    body -= cylinder_z(d=8.5, h=6.2, z0=-P.EPS, y=P.REAR_BOLT_Y)
    body -= cylinder_z(d=8.5, h=6.2, z0=-P.EPS, y=P.FRONT_BOLT_Y)

    # H. Horizontal +-X slide-rail grooves + flat-roofed enclosed +X wire tunnel (X=14.70..18.10, Z=5.40..9.80 -> 3.40 mm flat bridge, 0 gables!)
    #    100% enclosed under 2.00 mm solid plastic across the moving lever_core zone (Y=-26..+26), with WIDE-OPEN easy-access channels Y=±[26..60]!
    body -= box_at(14.70, -26.50, 5.40, 3.40, 53.00, 4.40)
    # Wide-open easy-threading wire access slots on both front & rear +X shelves (Y=±[26..60], 45-deg smooth ramp at Y=±[54..60]!)
    for sy in (-1.0, 1.0):
        with bd.BuildPart() as shaft_bp:
            with bd.BuildSketch(bd.Plane.YZ.offset(14.70)):
                pts_s = [(26.00, 5.40), (54.00, 5.40), (60.00, 9.80), (60.00, 12.20), (26.00, 12.20)]
                if sy < 0:
                    pts_s = [(-y, z) for y, z in reversed(pts_s)]
                bd.Polygon(pts_s, align=None)
            bd.extrude(amount=3.40)
        body -= shaft_bp.part.solid()
    body -= slide_rail_groove_cut(y_rear - 1.0, -20.00)
    body -= slide_rail_groove_cut(20.00, y_front + 8.0)

    return body.solid()


def build_base_mechanical_blank() -> bd.Solid:
    """Return an isolated B-Rep solid of the mechanical base blank."""
    return clone_solid(_cached_base_mechanical_blank(), label="base_mechanical_blank")

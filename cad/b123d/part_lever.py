"""Native build123d B-Rep model for Part 3: Moving Rocker (`lever_core`)."""
from __future__ import annotations

from functools import lru_cache
import math

import build123d as bd

from cad.b123d import params as P
from cad.b123d.features import nyloc_chute_x, x_axis_joint_loc
from cad.b123d.helpers import (
    box_at,
    clone_solid,
    cone_z,
    cylinder_z,
    export_step_and_stl,
    hex_prism,
)

SW_ROLLER_D = P.SW_ROLLER_D
SW_ROLLER_X = P.SW_ROLLER_X
SW_ROLLER_Z = P.SW_ROLLER_Z
SW_PAD_DEP = P.SW_PAD_DEP


def _loft_rboxes(
    x0_a: float, y0_a: float, z0_a: float, sx_a: float, sy_a: float, sz_a: float, ra: float,
    x0_b: float, y0_b: float, z0_b: float, sx_b: float, sy_b: float, sz_b: float, rb: float,
) -> bd.Solid:
    """Ruled B-Rep loft bridging two rounded-rectangle slabs across Z or XY."""
    # Bottom slab at A, lofted transition from top of A to bottom of B (or full span), top slab at B
    cx_a, cy_a = x0_a + sx_a / 2.0, y0_a + sy_a / 2.0
    cx_b, cy_b = x0_b + sx_b / 2.0, y0_b + sy_b / 2.0
    # Ensure A is lower in Z (or handle coplanar Z spans cleanly via 4-section loft)
    z_bot_a, z_top_a = z0_a, z0_a + sz_a
    z_bot_b, z_top_b = z0_b, z0_b + sz_b

    def _rface(cx: float, cy: float, z: float, sx: float, sy: float, r: float) -> bd.Face:
        with bd.BuildSketch(bd.Plane.XY.offset(z)) as sk:
            with bd.Locations((cx, cy)):
                bd.RectangleRounded(sx, sy, radius=min(r, sx / 2.0 - 1e-3, sy / 2.0 - 1e-3))
        return sk.sketch.face()

    if abs(z_bot_a - z_bot_b) < 1e-6 and abs(z_top_a - z_top_b) < 1e-6:
        # Build exact 2D convex hull of the two rectangles in XY and extrude
        with bd.BuildPart() as bp:
            with bd.BuildSketch(bd.Plane.XY.offset(z_bot_a)):
                with bd.Locations((cx_a, cy_a)):
                    bd.RectangleRounded(sx_a, sy_a, radius=ra)
                with bd.Locations((cx_b, cy_b)):
                    bd.RectangleRounded(sx_b, sy_b, radius=rb)
                bd.make_hull()
            bd.extrude(amount=sz_a)
        return bp.part.solid()

    # General Z-separated rboxes: stack bottom prism, lofted middle, top prism
    if z_bot_a > z_bot_b:
        return _loft_rboxes(x0_b, y0_b, z0_b, sx_b, sy_b, sz_b, rb, x0_a, y0_a, z0_a, sx_a, sy_a, sz_a, ra)

    parts: list[bd.Solid] = []
    if z_top_a <= z_bot_b + 1e-6:
        parts.append(bd.extrude(_rface(cx_a, cy_a, z_bot_a, sx_a, sy_a, ra), sz_a))
        parts.append(bd.loft([_rface(cx_a, cy_a, z_top_a, sx_a, sy_a, ra), _rface(cx_b, cy_b, z_bot_b, sx_b, sy_b, rb)], ruled=True))
        parts.append(bd.extrude(_rface(cx_b, cy_b, z_bot_b, sx_b, sy_b, rb), sz_b))
    else:
        # Overlapping Z: loft from z_bot_a -> z_bot_b -> z_top_a -> z_top_b
        parts.append(bd.loft([_rface(cx_a, cy_a, z_bot_a, sx_a, sy_a, ra), _rface(cx_b, cy_b, z_bot_b, sx_b, sy_b, rb)], ruled=True))
        if z_top_b > z_bot_b + 1e-6:
            parts.append(bd.extrude(_rface(cx_b, cy_b, z_bot_b, sx_b, sy_b, rb), z_top_b - z_bot_b))
        if z_top_a > z_bot_a + 1e-6:
            parts.append(bd.extrude(_rface(cx_a, cy_a, z_bot_a, sx_a, sy_a, ra), z_top_a - z_bot_a))
    res = parts[0]
    for p in parts[1:]:
        res = res + p
    return res.solid()


def _striker_pad_with_gusset(sy: float) -> bd.Solid:
    """Flat switch striker pad at +-13.40 deg with seamless 2D-hull bridge to the striker beam."""
    pad_world = box_at(
        -P.LEVER_CHEEK_X,
        sy * P.SW_Y - 3.25,
        SW_ROLLER_Z + SW_ROLLER_D / 2.0 - SW_PAD_DEP,
        5.45,
        6.50,
        3.20,
    )
    rot_loc = bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(sy * P.MAX_THROW_DEG, 0, 0) * bd.Pos(0.0, 0.0, -P.PIVOT_Z)
    pad_local = pad_world.moved(rot_loc)
    y0_anchor = (45.0 + P.D_BASE_SHIFT) if sy > 0 else -(56.0 + P.D_BASE_SHIFT)
    anchor = box_at(-P.LEVER_CHEEK_X, y0_anchor, 53.20, 9.15, 11.00, 8.30)

    # Project pad_local & anchor vertices onto YZ plane and extrude their exact convex hull along X=[-16.15..-10.70]
    yz_pts = [(v.Y, v.Z) for v in pad_local.vertices()] + [
        (y0_anchor, 53.20),
        (y0_anchor + 11.00, 53.20),
        (y0_anchor + 11.00, 61.50),
        (y0_anchor, 61.50),
    ]
    # 2D convex hull (monotone chain)
    pts_sorted = sorted(set((round(y, 5), round(z, 5)) for y, z in yz_pts))

    def _cross(o: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower_h: list[tuple[float, float]] = []
    for p in pts_sorted:
        while len(lower_h) >= 2 and _cross(lower_h[-2], lower_h[-1], p) <= 0:
            lower_h.pop()
        lower_h.append(p)
    upper_h: list[tuple[float, float]] = []
    for p in reversed(pts_sorted):
        while len(upper_h) >= 2 and _cross(upper_h[-2], upper_h[-1], p) <= 0:
            upper_h.pop()
        upper_h.append(p)
    hull_yz = lower_h[:-1] + upper_h[:-1]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-P.LEVER_CHEEK_X)):
            bd.Polygon(hull_yz, align=None)
        bd.extrude(amount=5.45)
    return (bp.part.solid() + anchor).solid()


def _gabled_slot_cut(yc_a: float, z0_a: float, h_a: float, yc_b: float, z0_b: float, h_b: float) -> bd.Solid:
    """45-deg +X-gabled circular counterbore slot bridged via ruled loft."""
    r = 7.20
    # Exact 2D convex hull in XY of circle(r=7.2) + gable apex(x=9.4, r=0.6) extruded & lofted
    def _gable_face(yc: float, z: float) -> bd.Face:
        with bd.BuildSketch(bd.Plane.XY.offset(z)) as sk:
            with bd.Locations((0.0, yc)):
                bd.Circle(r)
            with bd.Locations((9.40, yc)):
                bd.Circle(0.60)
            bd.make_hull()
        return sk.sketch.face()

    s_a = bd.extrude(_gable_face(yc_a, z0_a), h_a)
    s_b = bd.extrude(_gable_face(yc_b, z0_b), h_b)
    # Connect bottom/top across Y via loft
    bridge = bd.loft([_gable_face(yc_a, z0_a), _gable_face(yc_b, z0_b)], ruled=True)
    z_top = max(z0_a + h_a, z0_b + h_b)
    mid_top = bd.loft([_gable_face(yc_a, z0_a + h_a), _gable_face(yc_b, z_top)], ruled=True) if abs(z0_a + h_a - z_top) > 1e-4 else None
    res = s_a + s_b + bridge
    if mid_top is not None:
        res = res + mid_top
    return res.solid()


def _wire_conduit_cutout() -> bd.Solid:
    """Self-supporting +X-peaked teardrop 3D wire conduit swept along smooth filleted centerline."""
    pts = [
        (0.00, 0.00, 71.00),
        (0.00, 0.00, 67.60),
        (9.20, 11.80, 64.60),
        (10.40, 20.50, 60.80),
        (16.20, 28.50, 60.80),
    ]
    wire = bd.FilletPolyline(*pts, radius=4.0)
    r = 3.10
    # Swept circular conduit (self-supporting diameter + exit pocket)
    plane0 = bd.Plane(origin=wire @ 0, z_dir=wire % 0)
    with bd.BuildPart() as bp:
        with bd.BuildSketch(plane0):
            bd.Circle(r)
        bd.sweep(path=wire)
    return bp.part.solid()


@lru_cache(maxsize=1)
def _cached_lever_core() -> bd.Solid:
    """Build and cache the moving rocker core in assembly coordinates."""
    # 1. Central hub
    hub = _loft_rboxes(
        -P.LEVER_CHEEK_X, -18.50, 45.50, 2.0 * P.LEVER_CHEEK_X, 37.00, 3.00, 2.2,
        -P.LEVER_CHEEK_X, -23.60, 53.20, 2.0 * P.LEVER_CHEEK_X, 47.80, 15.30, 2.2,
    )

    # 2. Tapered longitudinal striker beam
    beam_mid = _loft_rboxes(
        -P.LEVER_CHEEK_X, -22.50, 53.20, 2.0 * P.LEVER_CHEEK_X, 45.00, 68.50 - 53.20, 2.0,
        -P.LEVER_CHEEK_X, -38.00, 53.20, P.LEVER_CHEEK_X + 9.20, 76.00, 68.50 - 53.20, 1.6,
    )
    # Outer tapered beam: YZ taper from Z=68.50 at Y=±38 to Z=62.40 at Y=±62.80
    with bd.BuildPart() as outer_bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-P.LEVER_CHEEK_X)):
            bd.Polygon(
                [(-62.80, 53.20), (62.80, 53.20), (62.80, 62.40), (38.00, 68.50), (-38.00, 68.50), (-62.80, 62.40)],
                align=None,
            )
        bd.extrude(amount=P.LEVER_CHEEK_X + 9.20)
    beam_outer = outer_bp.part.solid()

    # 3. Switch striker pads at +-13.40 deg
    pads = _striker_pad_with_gusset(1.0) + _striker_pad_with_gusset(-1.0)

    # 4. Upper brass-hex coupling collar (Z=82.00 clears Z=85.0 clamshell roof across +-13.4 deg)
    collar = _loft_rboxes(
        -P.LEVER_CHEEK_X, -16.50, 67.50, 2.0 * P.LEVER_CHEEK_X, 30.30, 1.00, 2.2,
        -11.20, -15.20, 73.45, 22.40, 27.00, 8.55, 2.0,
    )

    # 5. Lower 5/8"-11 nut housing (full Y=+-14.15 down to z_bot=15.00 -> uniform 2.07 mm walls, 0 thin corners)
    lower = _loft_rboxes(
        -P.LEVER_CHEEK_X, -14.15, 15.00, 2.0 * P.LEVER_CHEEK_X, 28.30, 2.50, 2.0,
        -P.LEVER_CHEEK_X, -14.15, 21.00, 2.0 * P.LEVER_CHEEK_X, 28.30, 27.45, 2.2,
    )

    body = hub + beam_mid + beam_outer + pads + collar + lower

    # A. 47065T259 spine slot
    body -= box_at(-11.24, -75.0, 48.35, 22.48, 150.0, 4.95)

    # B. Y = +-12.70 mm spine clamp bores, stepped Y-slot counterbores & +X nyloc chutes
    for sy in (-1.0, 1.0):
        yc = sy * 12.70
        body -= cylinder_z(d=6.60, h=17.0, z0=46.0, x=0.0, y=yc)
        body -= _gabled_slot_cut(yc, 41.35, 7.07, yc + sy * 8.0, 38.55, 9.87)
        body -= _gabled_slot_cut(yc + sy * 3.6, 32.00, 16.42, yc + sy * 8.8, 22.00, 26.42)
        body -= nyloc_chute_x(yc=yc, z0=53.25, h=9.00, y_exit_off=sy * 1.5)

    # C. 6338K453 flanged bronze bushing seats + 45-deg internal cones + pivot bore
    for sx in (-1.0, 1.0):
        rot = bd.Rotation(0, 90 if sx > 0 else -90, 0)
        body -= bd.Pos(sx * 11.35, 0.0, P.PIVOT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(
            radius=(P.BUSHING_OD + 0.174) / 2.0, height=10.50
        )
        body -= bd.Pos(sx * 5.30, 0.0, P.PIVOT_Z) * rot * bd.Cone(
            bottom_radius=8.40 / 2.0, top_radius=(P.BUSHING_OD + 0.174) / 2.0, height=1.62
        )
        body -= bd.Pos(sx * (P.LEVER_CHEEK_X - 0.10), 0.0, P.PIVOT_Z) * rot * bd.Cone(
            bottom_radius=(P.BUSHING_OD + 0.174) / 2.0, top_radius=(P.BUSHING_OD + 1.05) / 2.0, height=0.60
        )
        body -= bd.Pos(sx * (P.LEVER_CHEEK_X + 1.60), 0.0, P.PIVOT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(
            radius=(P.BUSHING_FLG_D + 0.70) / 2.0, height=3.20
        )
    body -= bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=8.40 / 2.0, height=42.0)

    # D. Tight multi-lot hex socket (16.58 mm AF base + 6x 16.02 mm AF tapered crush ribs) + rear M3 set screw & +X captive M3 nut chute @ Z=77.60
    hex_sock = bd.Pos(0.0, 0.0, P.CPL_BOT_Z0) * hex_prism(19.15, 13.50)
    with bd.BuildPart() as rib_bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(
                [(8.35, 70.00), (8.75, 70.00), (8.75, 80.70), (8.01, 80.70), (8.01, 72.00), (8.35, 70.50)],
                align=None,
            )
        bd.extrude(amount=0.60, both=True)
    rib = rib_bp.part.solid()
    for ang_r in (30.0, 90.0, 150.0, 210.0, 270.0, 330.0):
        hex_sock -= rib.moved(bd.Rotation(0, 0, ang_r))
    body -= hex_sock
    body -= cone_z(19.15, 20.20, 1.30, z0=80.85)
    with bd.BuildPart() as gable_d:
        with bd.BuildSketch(bd.Plane.XY.offset(P.CPL_BOT_Z0)):
            bd.Polygon([(6.80, -3.50), (7.80, -3.50), (10.70, -0.40), (10.70, 0.40), (7.80, 3.50), (6.80, 3.50)], align=None)
        bd.extrude(amount=13.50)
    body -= gable_d.part.solid()
    body -= bd.Pos(0.0, -17.50 + 5.50, 77.40) * bd.Rotation(-90, 0, 0) * bd.Cylinder(radius=1.70, height=11.00)
    # Plane.XZ has x_dir=+X, y_dir=+Z, z_dir=-Y -> offset(+11.95) places chute at Y=-11.95, Z=+77.40!
    with bd.BuildPart() as m3_chute:
        with bd.BuildSketch(bd.Plane.XZ.offset(11.95)):
            with bd.Locations((0.0, 77.40)):
                bd.RegularPolygon(radius=6.75 / 2.0, side_count=6, major_radius=True)
            with bd.Locations((17.00, 77.40)):
                bd.RegularPolygon(radius=6.75 / 2.0, side_count=6, major_radius=True)
            bd.make_hull()
        bd.extrude(amount=1.35, both=True)
    body -= m3_chute.part.solid()

    # E. Wire conduit funnel + swept conduit + exit pocket
    body -= cone_z(8.40, 11.40, 2.20, z0=67.60)
    body -= _wire_conduit_cutout()
    body -= box_at(7.20, 8.00, 60.50, 5.60, 11.50, 3.20)

    # F. Smooth bare Ø16.20 mm plunger recess bore (no threads, Z=14.90..35.50) + +X gable + lowered captive 94846A213 nut pocket (Z=17.00..27.00)
    body -= cylinder_z(d=16.20, h=20.60, z0=14.90)
    with bd.BuildPart() as gable_f:
        with bd.BuildSketch(bd.Plane.XY.offset(14.90)):
            bd.Polygon([(5.55, -3.05), (6.55, -3.05), (9.60, -0.40), (9.60, 0.40), (6.55, 3.05), (5.55, 3.05)], align=None)
        bd.extrude(amount=20.60)
    body -= gable_f.part.solid()
    body -= bd.Pos(0.0, 0.0, 22.00) * hex_prism(27.90, 10.00, center_z=True)
    body -= box_at(0.0, -12.08, 17.00, 18.00, 24.16, 10.00)

    return body.solid()


def build_lever_core(local: bool = False) -> bd.Solid:
    """Return an isolated moving rocker core. `local=True` places origin at pivot axis (0,0,0) with named Joints."""
    solid = clone_solid(_cached_lever_core(), label="lever_core")
    z_off = -P.PIVOT_Z if local else 0.0
    if local:
        solid = solid.moved(bd.Pos(0.0, 0.0, z_off))
    solid.label = "lever_core"
    bd.RigidJoint("pivot", to_part=solid, joint_location=x_axis_joint_loc(0.0, 0.0, P.PIVOT_Z + z_off))
    bd.RigidJoint("upper_coupling_seat", to_part=solid, joint_location=bd.Location((0.0, 0.0, P.CPL_TOP_Z0 + z_off)))
    bd.RigidJoint("lower_coupling_seat", to_part=solid, joint_location=bd.Location((0.0, 0.0, P.CPL_BOT_Z0 + z_off)))
    bd.RigidJoint("yoke_seat", to_part=solid, joint_location=bd.Location((0.0, 0.0, P.SPR_TOP0_Z + z_off)))
    bd.RigidJoint("plunger_seat", to_part=solid, joint_location=bd.Location((0.0, 0.0, 15.00 + z_off)))
    return solid


if __name__ == "__main__":
    part = build_lever_core()
    step_p, _ = export_step_and_stl(part, "lever_core")
    print(f"Built {step_p} | valid={part.is_valid} | vol={part.volume:.2f} mm^3 | math={math.isfinite(part.volume)}")

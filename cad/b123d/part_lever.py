"""Native build123d B-Rep model for Part 3: Moving Rocker (`lever_core`)."""
from __future__ import annotations

from functools import lru_cache
import math

import build123d as bd

from cad.b123d import params as P
from cad.b123d.features import x_axis_joint_loc
from cad.b123d.helpers import (
    box_at,
    clone_solid,
    cone_z,
    cylinder_z,
    export_step_and_stl,
    hex_prism,
)

from cad.b123d.part_switch_cam import CAM_BOLT_YS, CAM_BOLT_Z, CAM_POCKET_X_IN

# Outboard-offset M3x16 steel spine keepers (Y=±39.75 mm bears against outer wall of Ø6.75 mm bar holes -> ~0.2 mm play!)
SPINE_KEEPER_Y = 39.75
SPINE_NUT_Z0 = 56.00
SPINE_NUT_H = 2.65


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


def _teardrop_face_2d(plane: bd.Plane, r: float) -> bd.Face:
    """Analytical 4-edge 45-deg teardrop face (+X peaked w/ 0.40 mm flat crown for clean Gmsh meshing & FDM)."""
    s = r * math.sqrt(0.5)
    p = r * math.sqrt(2.0) - 0.20
    with bd.BuildSketch(plane) as sk:
        with bd.BuildLine():
            bd.CenterArc((0.0, 0.0), r, 45.0, 270.0)
            bd.Line((s, -s), (p, -0.20))
            bd.Line((p, -0.20), (p, 0.20))
            bd.Line((p, 0.20), (s, s))
        bd.make_face()
    return sk.sketch.face()


def _teardrop_z_peak_x(d: float, h: float, z0: float, x: float = 0.0, y: float = 0.0) -> bd.Solid:
    """Vertical Z bore with analytical +X-peaked 45-deg teardrop crown (100% self-supporting when printed on -X)."""
    pl = bd.Plane(origin=(x, y, z0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, 0.0, 1.0))
    return bd.extrude(_teardrop_face_2d(pl, d / 2.0), amount=h).solid()


def _wire_conduit_cutout() -> bd.Solid:
    """Smooth filleted Ø6.80 mm analytical +X-peaked 45-deg teardrop wire conduit (0 supports, >=1.85 mm septum)."""
    pts = [
        (0.00, 0.00, 76.00),
        (0.00, 0.00, 68.95),
        (5.50, 14.50, 67.60),
        (13.50, 29.00, 67.20),
        (16.50, 34.00, 66.70),
    ]
    wire = bd.FilletPolyline(*pts, radius=6.0)
    t0 = wire % 0
    x_dir = bd.Vector(1.0, 0.0, 0.0) - t0 * bd.Vector(1.0, 0.0, 0.0).dot(t0)
    plane0 = bd.Plane(origin=wire @ 0, x_dir=x_dir.normalized(), z_dir=t0)
    return bd.sweep(_teardrop_face_2d(plane0, 3.40), path=wire, is_frenet=False).solid()


@lru_cache(maxsize=1)
def _cached_lever_core() -> bd.Solid:
    """Build and cache the moving rocker core in assembly coordinates."""
    # 1. Central hub
    hub = _loft_rboxes(
        -P.LEVER_CHEEK_X, -18.50, 45.50, 2.0 * P.LEVER_CHEEK_X, 37.00, 3.00, 2.2,
        -P.LEVER_CHEEK_X, -23.60, 53.20, 2.0 * P.LEVER_CHEEK_X, 47.20, 15.30, 2.2,
    )

    # 2. Sleek tapered longitudinal striker beam (bolt-on switch_cam_*.stl seats flush on -X=-18.30 via 2x M3x10!)
    beam_mid = _loft_rboxes(
        -P.LEVER_CHEEK_X, -22.50, 53.20, 2.0 * P.LEVER_CHEEK_X, 45.00, 68.50 - 53.20, 2.5,
        -P.LEVER_CHEEK_X, -38.00, 53.20, P.LEVER_CHEEK_X + 9.20, 76.00, 68.50 - 53.20, 2.2,
    )
    # Outer tapered beam: sleek chamfered top profile out to Y=±46.50 (lands outboard M3x16 keepers at Y=±39.75)
    with bd.BuildPart() as outer_bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-P.LEVER_CHEEK_X)):
            bd.Polygon(
                [(-46.35, 53.20), (46.35, 53.20), (46.50, 62.50), (44.00, 68.50), (-44.00, 68.50), (-46.50, 62.50)],
                align=None,
            )
        bd.extrude(amount=P.LEVER_CHEEK_X + 9.20)
    beam_outer = outer_bp.part.solid()

    # 3. Upper 50785K142 captive 1/4" NPSL brass locknut collar: full-width shoulder to Z=81.80 (wraps brass nut
    #    with 5.33 mm -X wall & 4.97 mm ±Y walls against layer splitting!), then 45-deg self-supporting taper to Z=84.60 (>=1.0 mm case clr!)
    collar = _loft_rboxes(
        -P.LEVER_CHEEK_X, -16.20, 67.50, 2.0 * P.LEVER_CHEEK_X, 32.40, 14.30, 2.8,
        -15.50, -12.60, 84.10, 31.00, 25.20, 0.50, 2.5,
    )

    # 4. Lower 5/8"-11 nut housing (full Y=+-14.15 down to z_bot=15.00 -> uniform 2.07 mm walls, 0 thin corners)
    lower = _loft_rboxes(
        -P.LEVER_CHEEK_X, -14.15, 15.00, 2.0 * P.LEVER_CHEEK_X, 28.30, 2.50, 2.5,
        -P.LEVER_CHEEK_X, -14.15, 21.00, 2.0 * P.LEVER_CHEEK_X, 28.30, 27.45, 2.5,
    )

    body = hub + beam_mid + beam_outer + collar + lower

    # A. 47065T259 spine slot (Z=48.35..53.23) — internal 40-deg +X gable peak (X=11.24->14.15 -> 0 flat bridge, 0 PrusaSlicer warnings!)
    with bd.BuildPart() as spine_slot_bp:
        with bd.BuildSketch(bd.Plane.XZ.offset(-75.0)):
            bd.Polygon(
                [(-11.24, 48.35), (11.24, 48.35), (14.15, 50.79), (11.24, 53.23), (-11.24, 53.23)],
                align=None,
            )
        bd.extrude(amount=150.0)
    body -= spine_slot_bp.part.solid()

    # B. Outboard-offset M3x16 SHCS + above-bar captive M3 hex nuts at Y=±39.75 mm (0 plastic threads, ~0.2 mm play, 0 open slits!)
    for sy in (-1.0, 1.0):
        yc = sy * SPINE_KEEPER_Y
        body -= _teardrop_z_peak_x(3.40, 20.00, 49.00, x=0.0, y=yc)
        body -= _teardrop_z_peak_x(6.00, 3.50, 65.50, x=0.0, y=yc)
        body -= bd.Pos(0.0, yc, SPINE_NUT_Z0) * hex_prism(6.58, SPINE_NUT_H)
        body -= box_at(0.0, yc - 2.85, SPINE_NUT_Z0, 12.00, 5.70, SPINE_NUT_H)

    # B2. 45-deg stepped -X cam-ear pockets (X=-18.30 -> -14.65) + 2-stage bridge + M3x10 captive nut pockets (X=-11.50..-9.10)
    for sy in (-1.0, 1.0):
        for by in CAM_BOLT_YS:
            yc = sy * by
            pts_p = [
                (-18.60, yc - sy * 5.75),
                (-P.LEVER_CHEEK_X, yc - sy * 5.75),
                (CAM_POCKET_X_IN, yc - sy * 2.10),
                (CAM_POCKET_X_IN, yc + sy * 2.10),
                (-P.LEVER_CHEEK_X, yc + sy * 5.75),
                (-18.60, yc + sy * 5.75),
            ]
            if sy < 0:
                pts_p = list(reversed(pts_p))
            with bd.BuildPart() as p_bp:
                with bd.BuildSketch(bd.Plane.XY.offset(52.65)):
                    bd.Polygon(pts_p, align=None)
                bd.extrude(amount=65.40 - 52.65)
            body -= p_bp.part.solid()
            y_s0 = min(yc - sy * 2.11, yc + sy * 2.11)
            body -= box_at(CAM_POCKET_X_IN - 0.01, y_s0, CAM_BOLT_Z - 1.72, 0.41, 4.22, 3.44)
            body -= box_at(CAM_POCKET_X_IN + 0.39, yc - 1.72, CAM_BOLT_Z - 1.72, 0.41, 3.44, 3.44)
            body -= bd.Pos(-10.20, yc, CAM_BOLT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=1.70, height=7.60)
            body -= bd.Pos(-10.125, yc, CAM_BOLT_Z) * bd.Rotation(0, 90, 0) * hex_prism(6.58, 3.05, center_z=True)
            body -= box_at(-11.65, yc - 2.85, CAM_BOLT_Z, 3.05, 5.70, 10.00)
            body -= box_at(-8.61, yc - 1.70, CAM_BOLT_Z - 2.90, 0.41, 3.40, 5.80)

    # C. 6338K453 flanged bronze bushing press/draw seats (Ø11.24 mm) + 45-deg self-supporting cones on BOTH sides (0 pierced ceilings!)
    bushing_bore_xc = P.LEVER_CHEEK_X - 4.80  # 13.50 mm (coaxial with LEVER_CHEEK_X = 18.30)
    bushing_cone_xc = P.LEVER_CHEEK_X - 10.75  # 7.55 mm (cleanly meets bore end at ±8.25 mm with 45-deg taper!)
    for sx in (-1.0, 1.0):
        rot = bd.Rotation(0, 90 if sx > 0 else -90, 0)
        body -= bd.Pos(sx * bushing_bore_xc, 0.0, P.PIVOT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(
            radius=(P.BUSHING_OD + 0.064) / 2.0, height=10.50
        )
        body -= bd.Pos(sx * bushing_cone_xc, 0.0, P.PIVOT_Z) * rot * bd.Cone(
            bottom_radius=8.35 / 2.0, top_radius=(P.BUSHING_OD + 0.064) / 2.0, height=1.65
        )
        body -= bd.Pos(sx * (P.LEVER_CHEEK_X - 0.10), 0.0, P.PIVOT_Z) * rot * bd.Cone(
            bottom_radius=(P.BUSHING_OD + 0.064) / 2.0, top_radius=(P.BUSHING_OD + 1.05) / 2.0, height=0.60
        )
        body -= bd.Pos(sx * (P.LEVER_CHEEK_X + 1.60), 0.0, P.PIVOT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(
            radius=(P.BUSHING_FLG_D + 0.70) / 2.0, height=3.20
        )
    body -= bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=8.40 / 2.0, height=44.0)

    # D. Captive +X side-entry 50785K142 1/4" NPSL brass locknut pocket (22.46 mm AF x 6.60 mm H) + open deep pipe bore (0 plastic stop!)
    nut_af = 22.46
    nut_hex_d = nut_af / math.cos(math.radians(30.0))
    body -= bd.Pos(0.0, 0.0, P.CPL_BOT_Z0 - 0.125) * hex_prism(nut_hex_d, 6.60)
    body -= box_at(0.0, -nut_af / 2.0, P.CPL_BOT_Z0 - 0.125, 22.00, nut_af, 6.60)
    body -= cylinder_z(d=14.00, h=16.00, z0=69.50)  # Open Ø14.0 mm bore well below SHAFT_Z0=71.80 (pipe tightens freely in brass nut, open wire room!)
    body -= cone_z(14.00, 15.30, 1.15, z0=83.50)  # Breaks cleanly above Z=84.60 (0 undercut lip!)
    with bd.BuildPart() as gable_d:
        with bd.BuildSketch(bd.Plane.XY.offset(69.50)):
            bd.Polygon([(5.60, -2.80), (6.50, -2.80), (9.00, -0.40), (9.00, 0.40), (6.50, 2.80), (5.60, 2.80)], align=None)
        bd.extrude(amount=16.00)
    body -= gable_d.part.solid()

    # E. Smooth wire entry funnel (Ø8.4 -> Ø14.0 mm below open pipe bore) + Ø6.80 mm conduit (generous room for wires to escape underneath!)
    body -= cone_z(8.40, 14.00, 2.60, z0=67.30)
    body -= _wire_conduit_cutout()

    # F. Close-fit Ø15.98 mm coaxial plunger guide (Z=14.90..30.50) w/ flat Z=30.50 dead-stop ceiling (0 mm shim = zero rattle; 0.5-1.0 mm shims = med-heavy)
    body -= cylinder_z(d=15.98, h=15.60, z0=14.90)
    body -= cone_z(16.65, 15.98, 0.40, z0=14.95)
    with bd.BuildPart() as gable_f:
        with bd.BuildSketch(bd.Plane.XY.offset(14.90)):
            bd.Polygon([(5.45, -2.95), (6.45, -2.95), (9.50, -0.40), (9.50, 0.40), (6.45, 2.95), (5.45, 2.95)], align=None)
        bd.extrude(amount=15.60)
    body -= gable_f.part.solid()
    body -= bd.Pos(0.0, 0.0, 21.915) * hex_prism(27.70, 9.95, center_z=True)
    body -= box_at(0.0, -11.995, 16.94, 22.00, 23.99, 9.95)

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

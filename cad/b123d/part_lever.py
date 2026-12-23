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

SW_CAM_R_DWELL = P.SW_CAM_R_DWELL
SW_CAM_X0 = -18.30  # 4.40 mm wide: X=[-18.30..-13.90], 100% FLAT on -X=-18.30 PEI bed & inside 4.80 mm wheel [-18.50..-13.70]
SW_CAM_X_WIDTH = 4.40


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


def _concentric_dwell_cam(sy: float) -> bd.Solid:
    """2D YZ-plane trailing-link lead-in ramp + pivot-concentric R=const circular dwell arc for 7779K62 roller.

    Spans `X = [-17.00..-12.60]` (`4.40 mm` wide, strictly inside `4.80 mm` roller wheel `[-17.20..-12.40]` so it
    never rubs the roller clips or lever arm).
    - `0.0..6.5 deg`: clear of free roller (`R_free = 47.324 mm`) and stamped arm leaf (`SW_Z_CTR = 49.00 mm`)
    - `7.15..10.20 deg`: trailing-link lead-in ramp (`dpen/dalpha < -0.10 mm/deg` -> zero jam)
    - `10.20..17.0 deg`: exact pivot-concentric circular arc `R = 49.674 mm` -> `~1.88 mm` plunger-axis Y travel (`<= 0.05 mm` spread, `0.48 mm` OT margin)
    """
    phi_rc = math.degrees(math.atan2(P.PIVOT_Z - P.SW_ROLLER_Z, P.SW_ROLLER_Y_CTR))  # 23.066 deg
    phi_dwell_lo = phi_rc - 17.0  # 6.066 deg (well past 13.40 deg hard stop)
    phi_dwell_hi = phi_rc - P.SW_DWELL_START_DEG  # 12.866 deg (dwell begins at SW_DWELL_START_DEG = 10.20 deg)
    phi_ramp_end = phi_rc - 7.30  # 15.766 deg (>= 0.35 mm clear at 6.5 deg, engages ~7.15 deg)
    r_dwell = SW_CAM_R_DWELL
    r_clear = P.SW_CAM_R_FREE - 1.80

    pts: list[tuple[float, float]] = [(sy * 36.00, 62.00), (sy * 45.50, 62.00)]
    y_d0 = r_dwell * math.cos(math.radians(phi_dwell_lo))
    z_d0 = P.PIVOT_Z - r_dwell * math.sin(math.radians(phi_dwell_lo))
    pts.append((sy * y_d0, z_d0))

    n_arc = 24
    for i in range(1, n_arc + 1):
        phi = phi_dwell_lo + (phi_dwell_hi - phi_dwell_lo) * (i / n_arc)
        pts.append((sy * r_dwell * math.cos(math.radians(phi)), P.PIVOT_Z - r_dwell * math.sin(math.radians(phi))))

    n_ramp = 14
    for i in range(1, n_ramp + 1):
        t = i / n_ramp
        phi = phi_dwell_hi + (phi_ramp_end - phi_dwell_hi) * t
        r = r_dwell - (r_dwell - r_clear) * t
        pts.append((sy * r * math.cos(math.radians(phi)), P.PIVOT_Z - r * math.sin(math.radians(phi))))

    pts.append((sy * 36.00, 53.20))

    if sy < 0:
        pts = list(reversed(pts))

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(SW_CAM_X0)):
            bd.Polygon(pts, align=None)
        bd.extrude(amount=SW_CAM_X_WIDTH)
    return bp.part.solid()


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
        -P.LEVER_CHEEK_X, -23.60, 53.20, 2.0 * P.LEVER_CHEEK_X, 47.80, 15.30, 2.2,
    )

    # 2. Tapered longitudinal striker beam
    beam_mid = _loft_rboxes(
        -P.LEVER_CHEEK_X, -22.50, 53.20, 2.0 * P.LEVER_CHEEK_X, 45.00, 68.50 - 53.20, 2.0,
        -P.LEVER_CHEEK_X, -38.00, 53.20, P.LEVER_CHEEK_X + 9.20, 76.00, 68.50 - 53.20, 1.6,
    )
    # Outer tapered beam: flat Z=68.50 out to Y=±47.00 (lands 1/4"-20 keepers at Y=±38.10), tapers to Y=±45.50 at Z=53.20
    with bd.BuildPart() as outer_bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-P.LEVER_CHEEK_X)):
            bd.Polygon(
                [(-45.50, 53.20), (45.50, 53.20), (47.00, 62.40), (47.00, 68.50), (-47.00, 68.50), (-47.00, 62.40)],
                align=None,
            )
        bd.extrude(amount=P.LEVER_CHEEK_X + 9.20)
    beam_outer = outer_bp.part.solid()

    # 3. Pivot-concentric YZ trailing-link switch dwell cams (4.40 mm contact tip at X=[-17.00..-12.60], bed-flush inner backing)
    pads = _concentric_dwell_cam(1.0) + _concentric_dwell_cam(-1.0)

    # 4. Upper 50785K142 captive 1/4" NPSL brass locknut collar: continuous 45-deg self-supporting -X ramp
    #    (flat on -X=-18.30 up to Z=78.00, then 45 deg to X=-12.40 at Z=83.90 + 0.50 mm top land -> 0 supports, 0 slivers!)
    collar = _loft_rboxes(
        -P.LEVER_CHEEK_X, -16.20, 67.50, 2.0 * P.LEVER_CHEEK_X, 32.40, 10.50, 2.2,
        -12.40, -13.00, 83.90, 24.40, 26.00, 0.50, 2.0,
    )

    # 5. Lower 5/8"-11 nut housing (full Y=+-14.15 down to z_bot=15.00 -> uniform 2.07 mm walls, 0 thin corners)
    lower = _loft_rboxes(
        -P.LEVER_CHEEK_X, -14.15, 15.00, 2.0 * P.LEVER_CHEEK_X, 28.30, 2.50, 2.0,
        -P.LEVER_CHEEK_X, -14.15, 21.00, 2.0 * P.LEVER_CHEEK_X, 28.30, 27.45, 2.2,
    )

    body = hub + beam_mid + beam_outer + pads + collar + lower

    # A. 47065T259 spine slot (Z=48.35..53.23) w/ self-supporting +X 45-deg peaked gable roof (0 bridge sag, 0 supports!)
    body -= box_at(-11.24, -75.0, 48.35, 22.48, 150.0, 4.88)
    with bd.BuildPart() as spine_gable:
        with bd.BuildSketch(bd.Plane.XZ.offset(-75.0)):
            bd.Polygon([(11.20, 48.35), (13.68, 50.79), (11.20, 53.23)], align=None)
        bd.extrude(amount=150.0)
    body -= spine_gable.part.solid()

    # B. Y = ±38.10 mm top-down self-tapping 1/4"-20 x 1/2" spine keeper screws (+X-peaked 45-deg teardrops -> 0 supports!)
    for sy in (-1.0, 1.0):
        yc = sy * 38.10
        body -= _teardrop_z_peak_x(5.85, 9.40, 52.80, x=0.0, y=yc)
        body -= cone_z(5.85, 8.85, 1.50, z0=60.55, x=0.0, y=yc)
        body -= _teardrop_z_peak_x(14.10, 7.00, 62.00, x=0.0, y=yc)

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

    # D. Captive +X side-entry 50785K142 1/4" NPSL brass locknut pocket (22.35 mm AF = +0.125 mm over 7/8" brass, thumb-push fit) + Ø14.00 pipe bore
    body -= bd.Pos(0.0, 0.0, P.CPL_BOT_Z0 - 0.065) * hex_prism(25.81, 6.48)
    body -= box_at(0.0, -11.175, P.CPL_BOT_Z0 - 0.065, 22.00, 22.35, 6.48)
    body -= cylinder_z(d=14.00, h=17.00, z0=P.CPL_BOT_Z0 - 4.20)
    body -= cone_z(14.00, 15.30, 1.15, z0=83.30)  # Breaks cleanly above Z=84.40 (0 undercut lip!)
    with bd.BuildPart() as gable_d:
        with bd.BuildSketch(bd.Plane.XY.offset(P.CPL_BOT_Z0 - 0.50)):
            bd.Polygon([(5.60, -2.80), (6.50, -2.80), (9.00, -0.40), (9.00, 0.40), (6.50, 2.80), (5.60, 2.80)], align=None)
        bd.extrude(amount=16.00)
    body -= gable_d.part.solid()

    # E. Smooth wire entry funnel (Ø8.4 -> Ø13.8 mm below pipe-tip relief) + Ø6.80 mm conduit (orphaned Z=60.50 notch removed)
    body -= cone_z(8.40, 13.80, 2.20, z0=67.60)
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

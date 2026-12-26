"""Native build123d B-Rep models for Part 5: 19 mm Barrel Knob & v8.9 Flat-Printable 24 mm Rally Grip."""
from __future__ import annotations

import math
from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import (
    box_at,
    clone_solid,
    cone_z,
    cylinder_z,
    export_step_and_stl,
    hex_prism,
    metric_thread_bore,
    sequential_bridge_bore_z,
)


def _captive_npt_locknut_cutout() -> bd.Solid:
    """2-stage sequential-bridged -Y side-entry 50785K142 (1/4\" NPSL) locknut chute + Ø14.20 mm pipe bore."""
    z_nut0 = P.CPL_TOP_Z0 - 0.15
    z_nut1 = P.CPL_TOP_Z0 + P.CPL_LEN + 0.45
    cut = cylinder_z(14.20, z_nut1 - (P.KNOB_Z0 - P.EPS), z0=P.KNOB_Z0 - P.EPS)
    # Captive 50785K142 hex pocket (22.46 mm AF = +0.235 mm over 7/8" brass, smooth thumb-push fit)
    cut += bd.Pos(0.0, 0.0, z_nut0) * bd.Rotation(0, 0, 30) * hex_prism(25.93, z_nut1 - z_nut0)
    cut += box_at(-11.23, -22.00, z_nut0, 22.46, 22.00, z_nut1 - z_nut0)
    z_bridge = z_nut1 + 10.60
    with bd.BuildPart() as tap_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z_nut1 - 0.02)):
            with bd.Locations((0.0, -2.50)):
                bd.Rectangle(22.48, 31.60)
        with bd.BuildSketch(bd.Plane.XY.offset(z_bridge)):
            with bd.Locations((0.0, -0.50)):
                bd.Rectangle(14.30, 15.20)
        bd.loft(ruled=True)
    cut += tap_bp.part.solid()
    cut += sequential_bridge_bore_z(14.20, z_roof=z_bridge - 0.01, z_top=P.KNOB_Z0 + 78.60, span_x=14.35, layer_h=0.30)
    return cut.solid()


def _attach_knob_joints(solid: bd.Solid, height: float, local: bool) -> bd.Solid:
    z_off = -P.KNOB_Z0 if local else 0.0
    if local:
        solid = solid.moved(bd.Pos(0.0, 0.0, z_off))
    bd.RigidJoint("coupling_seat", to_part=solid, joint_location=bd.Location((0.0, 0.0, P.CPL_TOP_Z0 + z_off)))
    bd.RigidJoint("button_mount", to_part=solid, joint_location=bd.Location((0.0, 0.0, P.KNOB_Z0 + height - 2.8 + z_off)))
    return solid


@lru_cache(maxsize=1)
def _cached_knob() -> bd.Solid:
    bezel_seat_d = P.BTN_MOUNT_D + 3.6
    dish_top_d = max(26.8, bezel_seat_d + 4.2)

    body = (
        cone_z(25.8, 28.4, 14.0, z0=P.KNOB_Z0)
        + cone_z(28.4, 36.5, 16.0, z0=P.KNOB_Z0 + 14.0)
        + cylinder_z(36.5, 65.0, z0=P.KNOB_Z0 + 30.0)
        + cone_z(36.5, 31.5, 12.0, z0=P.KNOB_Z0 + 95.0)
    )
    body -= cone_z(bezel_seat_d, dish_top_d, 2.9, z0=P.KNOB_Z0 + P.KNOB_H - 2.8)
    body -= bd.Pos(0.0, 0.0, P.KNOB_Z0 + P.KNOB_H - 9.8) * metric_thread_bore(
        d_major=P.BTN_MOUNT_D + 0.30, pitch=P.BTN_PITCH, length=7.3
    )
    body -= cylinder_z(23.0, 12.10, z0=P.KNOB_Z0 + 82.75)
    body -= cone_z(23.0, 18.10, 2.60, z0=P.KNOB_Z0 + 94.80)
    body -= cone_z(14.20, 23.0, 4.40, z0=P.KNOB_Z0 + 78.40)
    body -= _captive_npt_locknut_cutout()
    return body.solid()


def build_knob(local: bool = False) -> bd.Solid:
    """Build the 19 mm motorsport barrel knob. `local=True` sets Z=0 at knob base with RigidJoints."""
    solid = _attach_knob_joints(clone_solid(_cached_knob()), P.KNOB_H, local=local)
    solid.label = "knob"
    return solid


def _rally_grip_face(
    z: float,
    wx: float,
    y_neg: float,
    y_pos: float,
    r_side: float,
    bed_ang_deg: float = 46.0,
) -> bd.Face:
    """10-edge C1-smooth rally cross-section with 46-deg tangent -X bed chamfers (0 bed-edge overhang)."""
    hx = wx / 2.0
    ang = math.radians(bed_ang_deg)
    theta_deg = 180.0 - bed_ang_deg
    th = math.radians(theta_deg)
    xc = -hx + r_side

    yc_p = y_pos - r_side
    xt_p = xc + r_side * math.cos(th)
    yt_p = yc_p + r_side * math.sin(th)
    yb_p = yt_p - (xt_p + hx) / math.tan(ang)

    yc_n = y_neg + r_side
    xt_n = xc + r_side * math.cos(th)
    yt_n = yc_n - r_side * math.sin(th)
    yb_n = yt_n + (xt_n + hx) / math.tan(ang)

    with bd.BuildSketch(bd.Plane.XY.offset(z)) as sk:
        with bd.BuildLine():
            bd.Line((-hx, yb_n), (-hx, yb_p))
            bd.Line((-hx, yb_p), (xt_p, yt_p))
            bd.CenterArc((xc, yc_p), r_side, theta_deg, -(theta_deg - 90.0))
            bd.Line((xc, y_pos), (hx - r_side, y_pos))
            bd.CenterArc((hx - r_side, yc_p), r_side, 90.0, -90.0)
            bd.Line((hx, yc_p), (hx, yc_n))
            bd.CenterArc((hx - r_side, yc_n), r_side, 0.0, -90.0)
            bd.Line((hx - r_side, y_neg), (xc, y_neg))
            bd.CenterArc((xc, yc_n), r_side, -90.0, -(theta_deg - 90.0))
            bd.Line((xt_n, yt_n), (-hx, yb_n))
        bd.make_face()
    return sk.sketch.face()


def _arch_face_xy(z: float, r: float, x_cap: float | None = None, roof_ang_deg: float = 46.0) -> bd.Face:
    """4-edge circle + 46-deg +X tangent roof (consistent 4-edge topology for clean ruled lofting)."""
    ang = math.radians(roof_ang_deg)
    tx = r * math.cos(ang)
    ty = r * math.sin(ang)
    x_apex = r / math.cos(ang)
    if x_cap is None or x_cap >= x_apex - 0.02 * math.tan(ang):
        yc = 0.02
        xc = x_apex - yc * math.tan(ang)
    else:
        xc = x_cap
        yc = max(0.02, (x_apex - xc) / math.tan(ang))
    with bd.BuildSketch(bd.Plane.XY.offset(z)) as sk:
        with bd.BuildLine():
            bd.CenterArc((0.0, 0.0), r, roof_ang_deg, 360.0 - 2.0 * roof_ang_deg)
            bd.Line((tx, -ty), (xc, -yc))
            bd.Line((xc, -yc), (xc, yc))
            bd.Line((xc, yc), (tx, ty))
        bd.make_face()
    return sk.sketch.face()


def _teardrop_cyl_y(d: float, y0: float, y1: float, zc: float, roof_ang_deg: float = 46.0) -> bd.Solid:
    """Horizontal Y-axis bore [y0..y1] at (X=0, Z=zc) with +X-peaked 46-deg self-supporting roof."""
    r = d / 2.0
    ang = math.radians(roof_ang_deg)
    tx = r * math.cos(ang)
    tz = r * math.sin(ang)
    x_apex = r / math.cos(ang)
    pl = bd.Plane(origin=(0.0, y0, zc), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, 1.0, 0.0))
    with bd.BuildSketch(pl) as sk:
        with bd.BuildLine():
            bd.CenterArc((0.0, 0.0), r, roof_ang_deg, 360.0 - 2.0 * roof_ang_deg)
            bd.Line((tx, -tz), (x_apex, 0.0))
            bd.Line((x_apex, 0.0), (tx, tz))
        bd.make_face()
    return bd.extrude(sk.sketch.face(), amount=(y1 - y0)).solid()


def _m3_radial_clamp_cut(z_clamp: float, y_nut0: float, y_cbore0: float, y_bore0: float, half_x: float) -> bd.Solid:
    """Clean straight +X-entry captive M3 hex V-cradle (5.70 mm chute, 0 blocking pip) + teardrop M3x8 SHCS bore."""
    m3_af = 5.68
    m3_corner_d = m3_af / math.cos(math.radians(30.0))
    nut_y_h = 2.65
    cut = bd.Pos(0.0, y_nut0 + nut_y_h, z_clamp) * bd.Rotation(90, 0, 0) * hex_prism(m3_corner_d, nut_y_h)
    cut += box_at(0.0, y_nut0, z_clamp - 2.85, half_x + 1.0, nut_y_h, 5.70)
    cut += _teardrop_cyl_y(3.40, y_bore0, y_cbore0 + 0.30, z_clamp)
    cut += _teardrop_cyl_y(6.20, y_cbore0, 26.00, z_clamp)
    return cut.solid()


@lru_cache(maxsize=1)
def _cached_knob_24mm_arcade() -> bd.Solid:
    """Flat-printable (+X cheek on bed via --rotate-y +90 after 180-deg Z clocking, 0 supports, 0 brim) 24 mm rally grip (v8.9).

    - 46-deg tangent -X bed chamfers (2,931 mm^2 flat contact, 0 bed-edge curling)
    - 22.45 mm AF x 6.60 mm H +X vertical chute for 50785K142 brass locknut (snug, zero wobble)
    - Lower M3x8 SHCS + captive M3 nut at Z_local=22.0 mm clamping onto 1/4" NPT pipe for 360-deg directional clocking
    - Smooth Ø24.40 mm bore (37.2 mm deep) + 360-deg round Ø28.0 mm bezel dish + upper M3x8 barrel clamp (0 printed threads)
    """
    h = 115.0
    wx = 32.0
    half_x = wx / 2.0
    z_nut_rel = P.CPL_TOP_Z0 - P.KNOB_Z0  # 53.20 mm
    z_nut0 = z_nut_rel - 0.10
    z_nut_h = P.CPL_LEN + 0.25  # 6.60 mm
    nut_af = 22.45  # Snug thumb-push fit, zero wobble
    nut_corner_d = nut_af / math.cos(math.radians(30.0))

    sections = [
        _rally_grip_face(0.0, wx, -16.0, 16.0, 9.0),
        _rally_grip_face(16.0, wx, -16.5, 18.2, 9.5),
        _rally_grip_face(28.0, wx, -17.8, 19.0, 10.5),
        _rally_grip_face(34.0, wx, -19.0, 19.0, 11.0),
        _rally_grip_face(84.0, wx, -19.0, 19.0, 11.0),
        _rally_grip_face(96.0, wx, -18.5, 23.6, 10.5),
        _rally_grip_face(109.0, wx, -18.2, 23.6, 10.5),
        _rally_grip_face(h, wx, -17.8, 19.8, 10.0),
    ]
    lofts = [bd.loft([sections[i], sections[i + 1]], ruled=True) for i in range(len(sections) - 1)]
    body = lofts[0]
    for seg in lofts[1:]:
        body = body + seg
    body = body.solid()

    # 1. Lower 1/4" NPT pipe & wire conduit (Ø14.20 mm, 46-deg +X teardrop) + base chamfer
    body -= bd.extrude(_arch_face_xy(-0.2, 14.20 / 2.0), amount=72.85).solid()
    body -= cone_z(15.60, 14.20, 0.70, z0=-0.01)

    # 2. Self-supporting >=47-deg arched wire funnel + 37.2 mm deep Ø24.40 mm button bore + 360-deg round bezel dish
    body -= bd.loft(
        [_arch_face_xy(72.60, 14.20 / 2.0), _arch_face_xy(76.00, 24.40 / 2.0, x_cap=13.80)],
        ruled=True,
    ).solid()
    body -= bd.extrude(_arch_face_xy(76.00, 24.40 / 2.0, x_cap=13.80), amount=37.25).solid()
    body -= cone_z(28.00, 31.80, 1.85, z0=113.20)

    # 3. Captive 50785K142 brass locknut hex pocket & vertical +X chute (22.45 mm AF x 6.60 mm H)
    body -= bd.Pos(0.0, 0.0, z_nut0) * hex_prism(nut_corner_d, z_nut_h)
    body -= box_at(0.0, -nut_af / 2.0, z_nut0, half_x + 1.0, nut_af, z_nut_h)

    # 4. Upper M3x8 button barrel clamp (Z=101.5 mm, 2.40 mm bearing wall, 0.75 mm sub-flush head, clean 5.70 mm chute)
    body -= _m3_radial_clamp_cut(101.50, y_nut0=13.85, y_cbore0=18.90, y_bore0=11.00, half_x=half_x)

    # 5. Lower M3x8 pipe directional-clocking set screw (Z=22.0 mm, clamps 1/4" NPT pipe at any 360-deg angle!)
    body -= _m3_radial_clamp_cut(22.00, y_nut0=9.20, y_cbore0=14.30, y_bore0=6.20, half_x=half_x)

    # Clock 180 deg around Z so ergonomic front & clamps face -Y (downshift/wheelbase side, away from +Y upshift electronics bay!)
    # Flat bed cheek moves to +X (prints flat on +X via --rotate-y +90, 0 supports, 0 brim!).
    return body.moved(bd.Pos(0.0, 0.0, P.KNOB_Z0) * bd.Rotation(0, 0, 180)).solid()


def build_knob_24mm_arcade(local: bool = False) -> bd.Solid:
    """Build the v8.9 flat-printable 24 mm illuminated arcade rally grip. `local=True` sets Z=0 at grip base."""
    solid = _attach_knob_joints(clone_solid(_cached_knob_24mm_arcade()), 115.00, local=local)
    solid.label = "knob_24mm_arcade"
    return solid


if __name__ == "__main__":
    for name, fn in (("knob", build_knob), ("knob_24mm_arcade", build_knob_24mm_arcade)):
        part = fn()
        step_p, _ = export_step_and_stl(part, name)
        print(f"Built {step_p} | valid={part.is_valid} | vol={part.volume:.2f} mm^3")

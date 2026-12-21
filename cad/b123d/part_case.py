"""Native build123d B-Rep models for Part 4B: 2-Piece Hinged Fore/Aft Conforming Clamshell."""
from __future__ import annotations

from functools import lru_cache
import math

import build123d as bd

from cad.b123d import params as P
from cad.b123d.features import x_axis_joint_loc
from cad.b123d.helpers import box_at, clone_solid, teardrop_x


def _rface_xy(x0: float, x1: float, y0: float, y1: float, z: float, cr: float) -> bd.Face:
    sx, sy = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    r = min(cr, sx / 2.0 - 1e-3, sy / 2.0 - 1e-3)
    with bd.BuildSketch(bd.Plane.XY.offset(z)) as sk:
        with bd.Locations((cx, cy)):
            bd.RectangleRounded(sx, sy, radius=r)
    return sk.sketch.face()


def _loft_stations(
    ox_neg: float,
    ox_pos: float,
    stations: list[tuple[float, float, float, float, float, float]],
) -> bd.Solid:
    """Ruled multi-station loft of stacked horizontal rounded-rectangle slices.

    Each station is ``(y0, y1, z0, h, ix, cr)``.
    """
    faces: list[bd.Face] = []
    # Bottom face of first station
    y0, y1, z0, h, ix, cr = stations[0]
    faces.append(_rface_xy(-(ox_neg - ix), ox_pos - ix, y0, y1, z0, cr))
    # Top face of every station
    for y0, y1, z0, h, ix, cr in stations:
        faces.append(_rface_xy(-(ox_neg - ix), ox_pos - ix, y0, y1, z0 + h, cr))
    return bd.loft(faces, ruled=True).solid()


def _box_hull_x(
    x0_a: float, sx_a: float, y0_a: float, sy_a: float, z0_a: float, sz_a: float,
    x0_b: float, sx_b: float, y0_b: float, sy_b: float, z0_b: float, sz_b: float,
) -> bd.Solid:
    """Exact ruled loft between two X-separated boxes (for the -X pivot dome)."""
    # Box A at left (lower X), Box B at right (higher X)
    def _rect_yz(x: float, y0: float, sy: float, z0: float, sz: float) -> bd.Face:
        with bd.BuildSketch(bd.Plane.YZ.offset(x)) as sk:
            with bd.Locations((y0 + sy / 2.0, z0 + sz / 2.0)):
                bd.Rectangle(sy, sz)
        return sk.sketch.face()

    f_a0 = _rect_yz(x0_a, y0_a, sy_a, z0_a, sz_a)
    f_a1 = _rect_yz(x0_a + sx_a, y0_a, sy_a, z0_a, sz_a)
    f_b0 = _rect_yz(x0_b, y0_b, sy_b, z0_b, sz_b)
    f_b1 = _rect_yz(x0_b + sx_b, y0_b, sy_b, z0_b, sz_b)
    if x0_a + sx_a <= x0_b + 1e-6:
        return bd.loft([f_a0, f_a1, f_b0, f_b1], ruled=True).solid()
    return bd.loft([f_a0, f_b0, f_b1], ruled=True).solid()


def _clamshell_outer_body(is_front: bool) -> bd.Solid:
    ox_neg, ox_pos, z_bot = P.CLAMSHELL_OUTER_X_NEG, P.CLAMSHELL_OUTER_X_POS, 0.40
    if not is_front:
        stations = [
            (P.CASE_Y_REAR, 2.0, z_bot, 81.6, 0.0, 7.0),
            (P.CASE_Y_REAR + 0.8, 2.0, 82.0, 4.0, 0.7, 6.5),
            (P.CASE_Y_REAR + 2.4, 2.0, 86.0, 3.0, 2.1, 5.6),
            (P.CASE_Y_REAR + 5.0, 2.0, 89.0, 3.0, 4.6, 4.4),
        ]
    else:
        stations = [
            (-2.0, P.CASE_Y_FRONT, z_bot, 33.6, 0.0, 7.0),
            (-2.0, 134.5 + P.D_BASE_SHIFT, 34.0, 6.0, 0.0, 6.8),
            (-2.0, 126.5 + P.D_BASE_SHIFT, 40.0, 11.0, 0.0, 6.6),
            (-2.0, 113.5 + P.D_BASE_SHIFT, 51.0, 13.0, 0.0, 6.4),
            (-2.0, 95.5 + P.D_BASE_SHIFT, 64.0, 18.0, 0.0, 6.2),
            (-2.0, 91.7 + P.D_BASE_SHIFT, 82.0, 4.0, 0.7, 6.0),
            (-2.0, 89.0 + P.D_BASE_SHIFT, 86.0, 3.0, 2.1, 5.4),
            (-2.0, 86.5 + P.D_BASE_SHIFT, 89.0, 3.0, 4.6, 4.4),
        ]
    body = _loft_stations(ox_neg, ox_pos, stations)
    # Compact <=45-deg local -X pivot-head dome
    body += _box_hull_x(-34.00, 5.50, -6.80, 13.60, 52.80, 14.40, -28.70, 1.00, -12.40, 24.80, 47.00, 26.00)

    # Flush 2.65 mm X-extruded outer clevis hinge ears
    hy = P.HINGE_FRONT_Y if is_front else P.HINGE_REAR_Y
    hz = P.HINGE_FRONT_Z if is_front else P.HINGE_REAR_Z
    sy = 1.0 if is_front else -1.0
    for ex in (-28.70, 36.05):
        with bd.BuildPart() as ear_bp:
            with bd.BuildSketch(bd.Plane.YZ.offset(ex)):
                with bd.Locations((hy, hz)):
                    bd.Circle(5.30)
                with bd.Locations((hy - sy * 5.20, hz + 11.50)):
                    bd.Rectangle(4.80, 4.00)
                with bd.Locations((hy - sy * 4.00, hz + 6.50)):
                    bd.Rectangle(4.80, 4.00)
                bd.make_hull()
            bd.extrude(amount=2.65)
        body += ear_bp.part.solid()
    return body.solid()


def _clamshell_inner_cavity() -> bd.Solid:
    in_x_neg, in_x_pos = P.CLAMSHELL_INNER_X_NEG, P.CLAMSHELL_INNER_X_POS
    stations = [
        (P.CASE_Y_REAR + 2.6, P.CASE_Y_FRONT - 2.6, -P.EPS, 33.0, 0.0, 4.6),
        (P.CASE_Y_REAR + 2.6, 131.0 + P.D_BASE_SHIFT, 33.0, 6.0, 0.0, 4.4),
        (P.CASE_Y_REAR + 2.6, 123.0 + P.D_BASE_SHIFT, 39.0, 11.0, 0.0, 4.2),
        (P.CASE_Y_REAR + 2.6, 110.0 + P.D_BASE_SHIFT, 50.0, 13.0, 0.0, 4.0),
        (P.CASE_Y_REAR + 2.6, 92.0 + P.D_BASE_SHIFT, 63.0, 19.0, 0.0, 3.8),
        (P.CASE_Y_REAR + 3.0, 88.2 + P.D_BASE_SHIFT, 82.0, 3.5, 0.5, 3.6),
        (P.CASE_Y_REAR + 4.4, 85.6 + P.D_BASE_SHIFT, 85.5, 2.5, 1.8, 3.2),
    ]
    cav = _loft_stations(in_x_neg, in_x_pos, stations)
    cav += _box_hull_x(-31.80, 5.70, -6.20, 12.40, 53.60, 12.80, -26.30, 0.40, -9.80, 19.60, 49.80, 20.40)
    return cav.solid()


def _rect_xy(x0: float, x1: float, y0: float, y1: float, z: float) -> bd.Face:
    with bd.BuildSketch(bd.Plane.XY.offset(z)) as sk:
        with bd.Locations(((x0 + x1) / 2.0, (y0 + y1) / 2.0)):
            bd.Rectangle(x1 - x0, y1 - y0)
    return sk.sketch.face()


def _clamshell_magnet_bosses(is_front: bool) -> list[bd.Solid]:
    y0 = 0.15 if is_front else -8.15
    y0_top = 0.15 if is_front else -13.15
    bosses: list[bd.Solid] = []
    # 3x upper bosses anchored to Z=88 roof (shifted to X=-21.00/+20.00 -> >=1.5 mm clearance to lever_core collar at +-13.4 deg)
    for mx, mz in P.CASE_MAG_POSITIONS:
        if mz <= 60.0:
            continue
        f_bot = _rect_xy(mx - 4.6, mx + 4.6, y0, y0 + 8.0, 81.25)
        f_mid = _rect_xy(mx - 5.2, mx + 5.2, y0_top, y0_top + 13.0, 87.50)
        f_top = _rect_xy(mx - 5.2, mx + 5.2, y0_top, y0_top + 13.0, 89.50)
        bosses.append(bd.loft([f_bot, f_mid, f_top], ruled=True).solid())
    # Mid-far boss anchored to +36.30 inner wall with flush 44.4-deg upside-down gusset (0 horizontal shelf)
    f_l = _rect_xy(26.80, 36.80, y0, y0 + 8.0, 33.40)
    f_l2 = _rect_xy(26.80, 36.80, y0, y0 + 8.0, 42.60)
    f_r2 = _rect_xy(36.30, 37.00, y0, y0 + 8.0, 52.30)
    bosses.append(bd.loft([f_l, f_l2, f_r2], ruled=True).solid())
    return bosses


@lru_cache(maxsize=2)
def _cached_case_half(is_front: bool) -> bd.Solid:
    y_split_gap = P.CASE_SPLIT_GAP
    hy = P.HINGE_FRONT_Y if is_front else P.HINGE_REAR_Y
    hz = P.HINGE_FRONT_Z if is_front else P.HINGE_REAR_Z

    clip = box_at(-50.0, y_split_gap, -10.0, 110.0, 200.0, 120.0) if is_front else box_at(
        -50.0, -120.0, -10.0, 110.0, 120.0 - y_split_gap, 120.0
    )

    shell = (_clamshell_outer_body(is_front) - _clamshell_inner_cavity()) & clip
    body = shell
    for boss in _clamshell_magnet_bosses(is_front):
        body += (boss & clip)

    # 2x 45-deg self-centering alignment cones in front half roof
    if is_front:
        for ax in (-14.50, 14.50):
            cone = (
                bd.Pos(ax, y_split_gap + 0.5 - 1.1, 90.00)
                * bd.Rotation(90, 0, 0)
                * bd.Cone(bottom_radius=1.80, top_radius=0.60, height=2.20)
            )
            body += cone

    # 1. Non-impact +-14.15 deg gate slot in roof + top bevel
    # Exact swept capsule slot along Y at Z = 76..92
    y_lim_bot = (78.0 - P.PIVOT_Z) * math.tan(math.radians(P.GATE_SLOT_DEG))
    y_lim_top = (92.0 - P.PIVOT_Z) * math.tan(math.radians(P.GATE_SLOT_DEG))
    with bd.BuildSketch(bd.Plane.XY.offset(78.0)) as sk_b:
        bd.SlotOverall(2.0 * y_lim_bot + 20.80, 20.80, rotation=90)
    with bd.BuildSketch(bd.Plane.XY.offset(92.0)) as sk_t:
        bd.SlotOverall(2.0 * y_lim_top + 20.80, 20.80, rotation=90)
    body -= bd.loft([sk_b.sketch.face(), sk_t.sketch.face()], ruled=True)

    y_ch = (P.CLAMSHELL_Z_TOP - P.PIVOT_Z) * math.tan(math.radians(P.GATE_SLOT_DEG))
    with bd.BuildSketch(bd.Plane.XY.offset(P.CLAMSHELL_Z_TOP - 0.9)) as ch_b:
        bd.SlotOverall(2.0 * y_ch + 20.80, 20.80, rotation=90)
    with bd.BuildSketch(bd.Plane.XY.offset(P.CLAMSHELL_Z_TOP + 0.2)) as ch_t:
        bd.SlotOverall(2.0 * y_ch + 22.60, 22.60, rotation=90)
    body -= bd.loft([ch_b.sketch.face(), ch_t.sketch.face()], ruled=True)

    # 2. 4x flush magnet pockets facing Y = 0 (Z=86.20 leaves >= 1.675 mm floor above Z=81.25 boss bottom)
    for mx, mz in P.CASE_MAG_POSITIONS:
        y_start = (y_split_gap - 0.2) if is_front else -(y_split_gap + P.CASE_MAG_H)
        h_mag = P.CASE_MAG_H + 0.2
        body -= (
            bd.Pos(mx, y_start + h_mag / 2.0, mz)
            * bd.Rotation(-90, 0, 0)
            * bd.Cylinder(radius=P.CASE_MAG_D / 2.0, height=h_mag)
        )

    # 3. Mating alignment dimples in rear half roof
    if not is_front:
        for ax in (-14.50, 14.50):
            dimple = (
                bd.Pos(ax, -(y_split_gap - 0.1) - 1.05, 90.00)
                * bd.Rotation(90, 0, 0)
                * bd.Cone(bottom_radius=2.05, top_radius=0.85, height=2.10)
            )
            body -= dimple

    # 4. Rear M8 arch OR front Micro-USB port arch + hinge lug reliefs
    if not is_front:
        with bd.BuildPart() as arch_bp:
            with bd.BuildSketch(bd.Plane.XZ.offset(-(P.CASE_Y_REAR - 1.5 + 6.0))):
                with bd.Locations((0.0, 16.50 / 2.0)):
                    bd.Rectangle(27.60, 16.50)
                with bd.Locations((0.0, 16.50)):
                    bd.Circle(13.80)
                bd.make_hull()
            bd.extrude(amount=6.0)
        body -= arch_bp.part.solid()
        for lx in (-26.05, 27.90):
            body -= box_at(lx, P.CASE_Y_REAR - 6.0, -P.EPS, 8.15, 14.0, 12.20)
        body -= box_at(-18.50, P.CASE_Y_REAR - 2.0, -P.EPS, 5.50, 6.0, 12.20)
    else:
        # Derived Micro-USB overmold arch (anchored to PICO_X_MID / PICO_Z_MID in params.py)
        body -= box_at(P.USB_ARCH_X0, P.CASE_Y_FRONT - 5.5, -P.EPS, P.USB_ARCH_W, 7.0, P.USB_ARCH_Z_TOP)
        body -= box_at(-26.05, P.CASE_Y_FRONT - 4.0, -P.EPS, 62.10, 6.0, 6.20)
        for lx in (-26.05, 27.90):
            body -= box_at(lx, P.CASE_Y_FRONT - 7.5, -P.EPS, 8.15, 13.5, 15.50)

    # 5. Outer M3 free-running pivot bores
    for ex in (-27.38, 37.38):
        body -= bd.Pos(ex, hy, hz) * teardrop_x(d=3.60, h=5.0, up=-1)

    # 6. Recessed '-' (front) / '+' (rear) shift indicators
    if is_front:
        body -= box_at(-4.5, 35.0, P.CLAMSHELL_Z_TOP - 0.6, 9.0, 2.2, 0.8)
    else:
        body -= box_at(-4.5, -37.2, P.CLAMSHELL_Z_TOP - 0.6, 9.0, 2.2, 0.8)
        body -= box_at(-1.1, -40.6, P.CLAMSHELL_Z_TOP - 0.6, 2.2, 9.0, 0.8)

    # Trim hinge ears strictly above Z = 0.20 mm
    body -= box_at(-50.0, -120.0, -15.0, 110.0, 300.0, 15.20)
    return body.solid()


def _build_case_half(is_front: bool, local: bool = False) -> bd.Solid:
    hy = P.HINGE_FRONT_Y if is_front else P.HINGE_REAR_Y
    hz = P.HINGE_FRONT_Z if is_front else P.HINGE_REAR_Z
    label = "case_front" if is_front else "case_rear"
    solid = clone_solid(_cached_case_half(is_front), label=label)
    if local:
        solid = solid.moved(bd.Pos(0.0, -hy, -hz))
        bd.RigidJoint("hinge", to_part=solid, joint_location=x_axis_joint_loc(0.0, 0.0, 0.0))
    else:
        bd.RigidJoint("hinge", to_part=solid, joint_location=x_axis_joint_loc(0.0, hy, hz))
    solid.label = label
    return solid


def build_case_rear(local: bool = False) -> bd.Solid:
    return _build_case_half(is_front=False, local=local)


def build_case_front(local: bool = False) -> bd.Solid:
    return _build_case_half(is_front=True, local=local)

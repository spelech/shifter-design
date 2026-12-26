"""Native build123d B-Rep models for Part 4B: 2-Piece Symmetric 57.6 mm Slide-In Bolted Clamshell."""
from __future__ import annotations

from functools import lru_cache
import math

import build123d as bd

from cad.b123d import params as P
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


def _clamshell_outer_body(is_front: bool) -> bd.Solid:
    """Symmetric 57.4 mm-wide (±28.70 mm) slide-in fastback shell — 0 hinges, 0 -X dome bump."""
    ox_neg, ox_pos, z_bot = P.CLAMSHELL_OUTER_X_NEG, P.CLAMSHELL_OUTER_X_POS, 0.40
    if not is_front:
        # Subtle matching rear bevel above Z=74 mm (clears rear switch NO/COM flags & gives sleek silhouette)
        stations = [
            (P.CASE_Y_REAR, 2.0, z_bot, 73.6, 0.0, 6.5),
            (P.CASE_Y_REAR + 2.2, 2.0, 74.0, 8.0, 0.0, 6.2),
            (P.CASE_Y_REAR + 4.8, 2.0, 82.0, 4.0, 0.7, 5.6),
            (P.CASE_Y_REAR + 6.4, 2.0, 86.0, 3.0, 2.1, 5.0),
            (P.CASE_Y_REAR + 8.5, 2.0, 89.0, 3.0, 4.4, 4.2),
        ]
    else:
        stations = [
            (-2.0, P.CASE_Y_FRONT, z_bot, 33.6, 0.0, 6.5),
            (-2.0, 134.5 + P.D_BASE_SHIFT, 34.0, 6.0, 0.0, 6.4),
            (-2.0, 126.5 + P.D_BASE_SHIFT, 40.0, 11.0, 0.0, 6.2),
            (-2.0, 113.5 + P.D_BASE_SHIFT, 51.0, 13.0, 0.0, 6.0),
            (-2.0, 95.5 + P.D_BASE_SHIFT, 64.0, 18.0, 0.0, 5.8),
            (-2.0, 91.7 + P.D_BASE_SHIFT, 82.0, 4.0, 0.7, 5.4),
            (-2.0, 89.0 + P.D_BASE_SHIFT, 86.0, 3.0, 2.1, 4.8),
            (-2.0, 86.5 + P.D_BASE_SHIFT, 89.0, 3.0, 4.4, 4.2),
        ]
    return _loft_stations(ox_neg, ox_pos, stations)


def _clamshell_inner_cavity() -> bd.Solid:
    in_x_neg, in_x_pos = P.CLAMSHELL_INNER_X_NEG, P.CLAMSHELL_INNER_X_POS
    stations = [
        (P.CASE_Y_REAR + 2.6, P.CASE_Y_FRONT - 2.6, -P.EPS, 33.0, 0.0, 4.6),
        (P.CASE_Y_REAR + 2.6, 131.0 + P.D_BASE_SHIFT, 33.0, 6.0, 0.0, 4.4),
        (P.CASE_Y_REAR + 2.6, 123.0 + P.D_BASE_SHIFT, 39.0, 11.0, 0.0, 4.2),
        (P.CASE_Y_REAR + 2.6, 110.0 + P.D_BASE_SHIFT, 50.0, 13.0, 0.0, 4.0),
        (P.CASE_Y_REAR + 2.6, 92.0 + P.D_BASE_SHIFT, 63.0, 11.0, 0.0, 3.8),
        (P.CASE_Y_REAR + 4.8, 92.0 + P.D_BASE_SHIFT, 74.0, 8.0, 0.0, 3.8),
        (P.CASE_Y_REAR + 7.2, 88.2 + P.D_BASE_SHIFT, 82.0, 3.5, 0.5, 3.4),
        (P.CASE_Y_REAR + 8.8, 85.6 + P.D_BASE_SHIFT, 85.5, 2.5, 1.8, 3.0),
    ]
    return _loft_stations(in_x_neg, in_x_pos, stations)


def _slide_rail_tongues(is_front: bool) -> list[bd.Solid]:
    """Self-supporting +-X inner slide tongues engaging base_core & base_electronics grooves (0 supports upside-down)."""
    y0, y1 = (20.50, P.CASE_Y_FRONT - 3.50) if is_front else (P.CASE_Y_REAR + 3.50, -20.50)
    z0, z1 = P.CASE_RAIL_Z0 + 0.25, P.CASE_RAIL_Z1 - 0.25  # 0.25 mm Z slide clearance
    tongues: list[bd.Solid] = []
    for sx in (-1.0, 1.0):
        # Attached to inner shell wall X=±26.50, protruding inward to ±24.00 with 45-deg top & bottom bevels (0 supports upside-down!)
        pts = [
            (sx * 26.50, z0 - 2.50),
            (sx * 24.00, z0),
            (sx * 24.00, z1),
            (sx * 26.50, z1 + 2.50),
        ]
        if sx < 0:
            pts = list(reversed(pts))
        with bd.BuildPart() as bp:
            with bd.BuildSketch(bd.Plane.XZ.offset(-y1)):
                bd.Polygon(pts, align=None)
            bd.extrude(amount=y1 - y0)
        tongues.append(bp.part.solid())
    return tongues


@lru_cache(maxsize=2)
def _cached_case_half(is_front: bool) -> bd.Solid:
    y_split_gap = P.CASE_SPLIT_GAP
    clip = box_at(-40.0, y_split_gap, -10.0, 80.0, 200.0, 120.0) if is_front else box_at(
        -40.0, -120.0, -10.0, 80.0, 120.0 - y_split_gap, 120.0
    )

    body = (_clamshell_outer_body(is_front) - _clamshell_inner_cavity()) & clip
    for t in _slide_rail_tongues(is_front):
        body += (t & clip)

    # 2x 45-deg self-centering alignment cones in front half roof (mating dimples in rear)
    if is_front:
        for ax in (-14.50, 14.50):
            cone = (
                bd.Pos(ax, y_split_gap + 0.5 - 0.95, 90.00)
                * bd.Rotation(90, 0, 0)
                * bd.Cone(bottom_radius=1.45, top_radius=0.55, height=1.90)
            )
            body += cone

    # 1. Non-impact +-14.15 deg gate slot in roof + top bevel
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

    # 2. Split Ø17.0 mm (-X) & Ø20.5 mm (+X) self-supporting 45-deg teardrop pass-throughs at (Y=0, Z=60.0) (clears 1/4" SAE/USS washer & 7/16" socket!)
    body -= bd.Pos(-27.50, 0.0, P.PIVOT_Z) * teardrop_x(d=17.00, h=6.0, up=-1)
    body -= bd.Pos(+27.50, 0.0, P.PIVOT_Z) * teardrop_x(d=20.50, h=6.0, up=-1)

    # 3. Mating alignment dimples in rear half roof
    if not is_front:
        for ax in (-14.50, 14.50):
            dimple = (
                bd.Pos(ax, -(y_split_gap - 0.1) - 1.00, 90.00)
                * bd.Rotation(90, 0, 0)
                * bd.Cone(bottom_radius=1.65, top_radius=0.75, height=2.00)
            )
            body -= dimple

    # 4. -X side Micro-USB port window in case_front (exits Skadis side when rotated 180 deg for upshift-side bay; 0 supports upside-down!)
    if is_front:
        y0, y1 = P.USB_ARCH_Y0, P.USB_ARCH_Y0 + P.USB_ARCH_W
        ym = 0.5 * (y0 + y1)
        zb, zt = P.USB_ARCH_Z_BOT, P.USB_ARCH_Z_TOP
        # V-bottom tapers at 45 deg down to Z=zb - 4.0 (which points UP when case_front prints upside-down -> 0 supports!)
        pts_usb = [
            (y0, zt),
            (y1, zt),
            (y1, zb),
            (ym + 3.75, zb - 4.00),
            (ym - 3.75, zb - 4.00),
            (y0, zb),
        ]
        with bd.BuildPart() as usb_bp:
            with bd.BuildSketch(bd.Plane.YZ.offset(-30.50)):
                bd.Polygon(pts_usb, align=None)
            bd.extrude(amount=6.00)
        body -= usb_bp.part.solid()
        # 0.60 mm-deep -X inner slide-clearance relief for Pico USB receptacle lip (X>=-26.45; Y=3.0 clears corner & 120 mm slide!)
        body -= box_at(-26.90, 3.0, 16.50, 0.70, y1 - 3.0, 9.00)

    # 5. 2x semi-flush horizontal M3x10 rail-lock bolt bores (1.5 mm counterbore -> 1.5 mm low-profile head)
    y_lock = P.CASE_LOCK_FRONT_Y if is_front else P.CASE_LOCK_REAR_Y
    for sx in (-1.0, 1.0):
        body -= bd.Pos(sx * 26.20, y_lock, P.CASE_LOCK_Z) * teardrop_x(d=3.50, h=6.5, up=-1)
        body -= bd.Pos(sx * 28.40, y_lock, P.CASE_LOCK_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=3.05, height=2.2)

    # 6. Recessed '+' (upshift, electronics side) / '-' (downshift, solid side) shift indicators (v8.9: electronics on upshift side!)
    if is_front:
        body -= box_at(-4.5, 35.0, P.CLAMSHELL_Z_TOP - 0.6, 9.0, 2.2, 0.8)
        body -= box_at(-1.1, 31.6, P.CLAMSHELL_Z_TOP - 0.6, 2.2, 9.0, 0.8)
    else:
        body -= box_at(-4.5, -37.2, P.CLAMSHELL_Z_TOP - 0.6, 9.0, 2.2, 0.8)

    return body.solid()


def _build_case_half(is_front: bool, local: bool = False) -> bd.Solid:
    label = "case_front" if is_front else "case_rear"
    solid = clone_solid(_cached_case_half(is_front), label=label)
    bd.RigidJoint("slide_rail", to_part=solid, joint_location=bd.Location((0.0, 0.0, P.CASE_LOCK_Z)))
    solid.label = label
    return solid


def build_case_rear(local: bool = False) -> bd.Solid:
    return _build_case_half(is_front=False, local=local)


def build_case_front(local: bool = False) -> bd.Solid:
    return _build_case_half(is_front=True, local=local)

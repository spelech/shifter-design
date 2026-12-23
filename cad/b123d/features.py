"""SolidWorks-style semantic mechanical feature wizards and joint-frame helpers for build123d.

Instead of scattering raw cylinders, cubes, and hex prisms across part files, each wizard
encapsulates a complete printable fastener or mechanical feature (bore + teardrop + head
counterbore + captive hex nut trap + sacrificial bridge / drop-in chute).
"""
from __future__ import annotations

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import box_at, cylinder_z, hex_prism, teardrop_x, teardrop_y


def x_axis_joint_loc(x: float = 0.0, y: float = 0.0, z: float = 0.0) -> bd.Location:
    """Joint location aligned with `bd.Axis((x, y, z), (1, 0, 0))` for X-axis RevoluteJoints."""
    return bd.Location((x, y, z), (0.0, 90.0, 180.0))


def m3_bottom_nut_trap(
    x: float,
    y: float,
    nut_depth: float,
    bore_depth: float,
    nut_hex_d: float = 6.55,
    bore_d: float = 3.40,
) -> bd.Compound:
    """Bottom-entry captive M3 hex nut (flats ±Y) + 1-layer printable bridge slit + vertical through-bore."""
    nut = bd.Pos(x, y, -P.EPS) * hex_prism(nut_hex_d, nut_depth, rot_z_deg=0.0)
    bridge_z = nut_depth - 0.01
    bridge = box_at(x - 2.85, y - 1.70, bridge_z, 5.70, 3.40, 0.24)
    bore = cylinder_z(d=bore_d, h=bore_depth, z0=bridge_z + 0.20, x=x, y=y)
    return bd.Compound(children=[nut, bridge, bore])


def m3_counterbored_hole_z(
    x: float,
    y: float,
    z_bot: float,
    total_h: float,
    cbore_z: float,
    cbore_h: float,
    bore_d: float = 3.40,
    cbore_d: float = 6.20,
) -> bd.Compound:
    """Vertical M3 clearance bore with flush SHCS head counterbore."""
    bore = cylinder_z(d=bore_d, h=total_h, z0=z_bot, x=x, y=y)
    cbore = cylinder_z(d=cbore_d, h=cbore_h, z0=cbore_z, x=x, y=y)
    return bd.Compound(children=[bore, cbore])


def m3_side_nut_pocket_x(
    x_bore: float,
    x_nut: float,
    y: float,
    z: float,
    bore_len: float,
    nut_w: float = 2.70,
    nut_slot_y: float = 5.84,
    drop_h: float = 20.0,
    cbore_x: float | None = None,
    cbore_len: float = 0.0,
    bore_d: float = 3.40,
    cbore_d: float = 6.20,
    slot_z0: float | None = None,
) -> bd.Compound:
    """Horizontal X-axis M3 teardrop bore + optional SHCS counterbore + top- or bottom-entry captive M3 nut."""
    sz0 = z if slot_z0 is None else slot_z0
    cuts: list[bd.Shape] = [
        bd.Pos(x_bore, y, z) * teardrop_x(d=bore_d, h=bore_len),
        bd.Pos(x_nut, y, z) * bd.Rotation(0, 90, 0) * hex_prism(6.60, nut_w, center_z=True),
        box_at(x_nut - nut_w / 2.0, y - nut_slot_y / 2.0, sz0, nut_w, nut_slot_y, drop_h),
    ]
    if cbore_x is not None and cbore_len > 0.0:
        cuts.append(bd.Pos(cbore_x, y, z) * teardrop_x(d=cbore_d, h=cbore_len))
    return bd.Compound(children=cuts)


def m3_side_nut_pocket_y(
    x: float,
    y_bore: float,
    y_nut: float,
    z: float,
    bore_len: float,
    nut_w: float = 2.65,
    nut_slot_x: float = 5.80,
    drop_h: float = 18.0,
    cbore_y: float | None = None,
    cbore_len: float = 0.0,
    bore_d: float = 3.35,
    cbore_d: float = 6.20,
    include_hex: bool = True,
    slot_z0: float | None = None,
) -> bd.Compound:
    """Horizontal Y-axis M3 teardrop bore + optional SHCS counterbore + top-drop captive M3 nut."""
    cuts: list[bd.Shape] = [bd.Pos(x, y_bore, z) * teardrop_y(d=bore_d, h=bore_len)]
    if cbore_y is not None and cbore_len > 0.0:
        cuts.append(bd.Pos(x, cbore_y, z) * teardrop_y(d=cbore_d, h=cbore_len))
    if include_hex:
        cuts.append(
            bd.Pos(x, y_nut, z) * bd.Rotation(90, 0, 0) * hex_prism(6.60, nut_w, rot_z_deg=30.0, center_z=True)
        )
    z0 = z if slot_z0 is None else slot_z0
    cuts.append(box_at(x - nut_slot_x / 2.0, y_nut - nut_w / 2.0, z0, nut_slot_x, nut_w, drop_h))
    return bd.Compound(children=cuts)


def nyloc_chute_x(
    yc: float,
    z0: float,
    h: float = 9.00,
    y_exit_off: float = 0.80,
    hex_d: float = 12.92,
    reach_x: float = 22.0,
) -> bd.Solid:
    """+X open-top captive hex nyloc insertion chute (single straight flare, +0.08..0.23 mm AF fit)."""
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z0)):
            with bd.Locations((0.0, yc)):
                bd.RegularPolygon(radius=hex_d / 2.0, side_count=6, major_radius=True)
            with bd.Locations((reach_x, yc + y_exit_off)):
                bd.RegularPolygon(radius=hex_d / 2.0, side_count=6, major_radius=True)
            bd.make_hull()
        bd.extrude(amount=h)
    return bp.part.solid()


def subtract_feature(body: bd.Shape, feature: bd.Compound | bd.Solid) -> bd.Shape:
    """Subtract every solid in a feature wizard cleanly from `body`."""
    solids = feature.solids() if isinstance(feature, bd.Compound) else [feature]
    for s in solids:
        body = body - s
    return body

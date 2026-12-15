"""Auxiliary OTS hardware, fasteners, springs, switches, and visual wiring in native build123d.

Complements `cad/b123d/vendor.py` so `build_colored_assembly.py`, `build_motion_simulator.py`,
`collision_check.py`, and `inspect_section.py` run 100% natively in `build123d` with zero OpenSCAD.
"""
from __future__ import annotations

import math

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import box_at, cylinder_z, hex_prism
from cad.b123d.vendor import load_vendor_step, vendor_pivot_bolt


def _cyl_x(d: float, h: float, x0: float, y: float, z: float) -> bd.Solid:
    return bd.Pos(x0, y, z) * bd.Rotation(0, 90, 0) * cylinder_z(d, h, 0.0)


def _cyl_y(d: float, h: float, x: float, y0: float, z: float) -> bd.Solid:
    return bd.Pos(x, y0, z) * bd.Rotation(-90, 0, 0) * cylinder_z(d, h, 0.0)


def _wire_tube(pts: list[tuple[float, float, float]], d: float = 1.60) -> bd.Compound:
    segs: list[bd.Solid] = []
    r = d / 2.0
    for p0, p1 in zip(pts[:-1], pts[1:]):
        v = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        length = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
        if length < 1e-4:
            continue
        pl = bd.Plane(origin=p0, z_dir=v)
        segs.append(bd.Solid.make_cylinder(r, length, pl))
    return bd.Compound(children=segs)


def vendor_simlab() -> bd.Shape:
    """Sim-Lab 40x80 Slot-8 aluminum extrusion arm under Z=0."""
    body = box_at(-20.0, -88.0, -80.0, 40.0, 224.2, 80.0)
    body -= box_at(-4.0, -89.0, -4.5, 8.0, 226.2, 4.6)
    body -= box_at(-8.4, -89.0, -12.0, 16.8, 226.2, 7.55)
    for sx in (-1.0, 1.0):
        x_th = 15.5 if sx > 0 else -20.1
        x_cv = 8.0 if sx > 0 else -15.55
        for zz in (-20.0, -60.0):
            body -= box_at(x_th, -89.0, zz - 4.0, 4.6, 226.2, 8.0)
            body -= box_at(x_cv, -89.0, zz - 8.4, 7.55, 226.2, 16.8)
    return body


def vendor_tnuts() -> bd.Compound:
    """6x M8 drop-in T-nuts inside the Sim-Lab 40x80 slots."""
    parts: list[bd.Solid] = []
    for ym in (P.REAR_BOLT_Y, P.FRONT_BOLT_Y):
        parts.append((box_at(-6.8, ym - 10.0, -8.8, 13.6, 20.0, 4.3) - cylinder_z(6.8, 6.0, -10.0, y=ym)).solid())
    for sx in (-1.0, 1.0):
        xt = 11.2 if sx > 0 else -15.5
        for zz in (-20.0, -60.0):
            b = box_at(xt, -10.0, zz - 6.8, 4.3, 20.0, 13.6) - _cyl_x(6.8, 8.0, sx * 13.0 - 4.0, 0.0, zz)
            parts.append(b.solid())
    return bd.Compound(label="OTS_TNuts", children=parts)


def vendor_euro_strip() -> bd.Compound:
    """Genuine McMaster 7618K614.step (Molex M800-01-06-5-M1) 6-pole Euro terminal strip, screws UP (+Z)."""
    strip = load_vendor_step("mcmaster_7618K614.step").moved(bd.Rotation(-90, 0, 0))
    bb = strip.bounding_box()
    return bd.Compound(
        label="OTS_7618K614_EuroStrip",
        children=[strip.moved(bd.Pos(P.TB_XC, P.TB_YC, P.TB_Z0 - bb.min.Z))],
    )


def vendor_return_springs() -> bd.Compound:
    """2x genuine McMaster 9573K32.step Chrome-Silicon die springs at neutral height."""
    spr = load_vendor_step("mcmaster_9573K32.step")
    h_sp = P.SPR_TOP0_Z - P.SPR_SEAT_Z
    scale_z = h_sp / 38.10
    parts = [
        spr.moved(bd.Rotation(90, 0, 0))
        .scale((1.0, 1.0, scale_z))
        .moved(bd.Pos(0.0, sy * P.SPR_Y, P.SPR_SEAT_Z + h_sp / 2.0))
        for sy in (-1.0, 1.0)
    ]
    return bd.Compound(label="OTS_9573K32_DieSprings", children=parts)


def vendor_stop_bolts() -> bd.Compound:
    """2x 1/4-20 flanged button-head hard-stop bolts + genuine 95615A120 locknuts."""
    nut = load_vendor_step("mcmaster_95615A120.step")
    parts: list[bd.Shape] = []
    for sy in (-1.0, 1.0):
        y = sy * P.STOP_Y
        parts.append(nut.moved(bd.Pos(P.STOP_X, y, 23.85 + 3.975) * bd.Rotation(0, 0, 90) * bd.Rotation(90, 0, 0)))
        parts.append(cylinder_z(6.35, 12.70, P.STOP_HEAD_Z - 3.20 - 12.70, x=P.STOP_X, y=y))
        parts.append(
            bd.Pos(P.STOP_X, y, P.STOP_HEAD_Z - 3.20)
            * bd.Cone(13.50 / 2.0, 10.50 / 2.0, 3.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    return bd.Compound(label="OTS_StopBolts", children=parts)


def vendor_yoke_bolts() -> bd.Compound:
    """2x 1/4-20 spine clamp bolts + 95615A120 nylocs + M3 pinch collar & knob lock screws."""
    nut = load_vendor_step("mcmaster_95615A120.step")
    parts: list[bd.Shape] = []
    for yc in (-12.70, 12.70):
        parts.append(cylinder_z(6.35, 12.70, 48.40, y=yc))
        parts.append(cylinder_z(13.50, 3.20, 45.20, y=yc))
        parts.append(nut.moved(bd.Pos(0.0, yc, 54.05 + 3.975) * bd.Rotation(0, 0, 90) * bd.Rotation(90, 0, 0)))
    # M3x12 lower pinch collar screw + nut
    parts.append(_cyl_y(3.0, 9.50, 0.0, -16.20, 75.60))
    parts.append(_cyl_y(5.5, 3.00, 0.0, -19.20, 75.60))
    # M3x10 knob axial lock screw (stops flush at upper brass coupling flat)
    parts.append(_cyl_y(3.0, 6.20, 0.0, -14.60, 241.40))
    parts.append(_cyl_y(5.5, 3.00, 0.0, -17.60, 241.40))
    return bd.Compound(label="OTS_YokeBolts", children=parts)


def vendor_bolts() -> bd.Compound:
    """Pivot axle + 6x M8x16 rig bolts (4x side + 2x top)."""
    parts: list[bd.Shape] = [vendor_pivot_bolt()]
    for sx in (-1.0, 1.0):
        for zz in (-20.0, -60.0):
            x0 = 11.6 if sx > 0 else -27.6
            parts.append(_cyl_x(8.0, 16.0, x0, 0.0, zz))
            parts.append(_cyl_x(14.8, 1.56, sx * 26.8 - 0.78, 0.0, zz))
            parts.append(_cyl_x(13.8, 3.30, sx * 29.2 - 1.65, 0.0, zz))
    for ym in (P.REAR_BOLT_Y, P.FRONT_BOLT_Y):
        parts.append(cylinder_z(8.0, 16.0, -8.40, y=ym))
        parts.append(cylinder_z(14.8, 1.56, 6.05, y=ym))
        parts.append(cylinder_z(13.8, 3.30, 7.61, y=ym))
    return bd.Compound(label="OTS_Bolts", children=parts)


def vendor_btn_bezel() -> bd.Compound:
    bz = P.KNOB_Z0 + P.KNOB_H - 2.8
    parts = [
        cylinder_z(18.8, 21.0, bz - 21.0),
        bd.Pos(0.0, 0.0, bz) * bd.Cone(22.0 / 2.0, 21.4 / 2.0, 1.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
    ]
    return bd.Compound(label="OTS_BtnBezel", children=parts)


def vendor_btn_cap() -> bd.Solid:
    bz = P.KNOB_Z0 + P.KNOB_H - 2.8
    return cylinder_z(14.8, 2.0, bz + 0.2)


def vendor_top_button() -> bd.Compound:
    return bd.Compound(label="OTS_TopButton", children=[vendor_btn_bezel(), vendor_btn_cap()])


def vendor_plunger_body() -> bd.Compound:
    body = cylinder_z(15.875, 25.00, 5.35) - box_at(-9.0, -0.80, 28.65, 18.0, 1.60, 2.00)
    nut = bd.Pos(0.0, 0.0, 21.05) * hex_prism(23.825, 9.83)
    return bd.Compound(label="OTS_PlungerBody", children=[body.solid(), nut])


def vendor_plunger_ball() -> bd.Solid:
    return bd.Pos(0.0, 0.0, 4.7625) * bd.Sphere(9.525 / 2.0)


def vendor_sw_roller(sy: float) -> bd.Compound:
    """Genuine McMaster 7779K62.step hinged roller lever & wheel for animated switch actuation."""
    sw = load_vendor_step("mcmaster_7779K62.step")
    sw_placed = sw.moved(bd.Pos(P.SW_X_OFF, sy * P.SW_Y, P.SW_Z_BOT + P.SW_H / 2.0) * bd.Rotation(90, 0, 0))
    lever_solids = [s for s in sw_placed.solids() if s.bounding_box().max.Z > 32.0]
    return bd.Compound(label=f"OTS_SwRoller_{'F' if sy > 0 else 'R'}", children=lever_solids)


def vendor_pico_screws() -> bd.Compound:
    """2x M3x8 SHCS Pi Pico keeper screws."""
    parts = [
        _cyl_x(2.75, 5.50, -25.00, 105.00 + P.D_BASE_SHIFT, 34.40),
        _cyl_x(5.50, 3.00, -19.50, 105.00 + P.D_BASE_SHIFT, 34.40),
        _cyl_x(2.75, 5.40, -19.45, 83.80 + P.D_BASE_SHIFT, 21.00),
        _cyl_x(5.50, 3.00, -14.00, 83.80 + P.D_BASE_SHIFT, 21.00),
    ]
    return bd.Compound(label="OTS_PicoScrews", children=parts)


def vendor_usb_cable() -> bd.Compound:
    ux = P.PICO_X_MID + 1.76
    uz = P.PICO_Z_MID
    parts = [
        box_at(ux - 0.90, P.PICO_Y_REAR + 48.10, uz - 3.43, 1.80, 3.70, 6.86),
        box_at(ux - 3.50, P.PICO_Y_REAR + 53.40, uz - 5.25, 7.00, 16.00, 10.50),
        _wire_tube([(ux, P.PICO_Y_REAR + 69.40, uz), (ux, P.PICO_Y_REAR + 92.00, uz)], d=4.20),
    ]
    return bd.Compound(label="OTS_USBCable", children=parts)


def vendor_wire_harness() -> bd.Compound:
    """4x 22 AWG thumb-button leads routed down the hollow 1/4-in NPT stainless shaft."""
    wires = [
        _wire_tube([(sx * 1.4, sy * 1.4, 255.0), (sx * 1.4, sy * 1.4, 71.0)], d=1.50)
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1))
    ]
    return bd.Compound(label="OTS_WireHarness", children=wires)


def vendor_sloop_wires() -> bd.Compound:
    """Pivot-height flexible loop bridging the moving lever into the +X raceway."""
    return _wire_tube([(12.5, 23.0, 58.0), (24.0, 34.0, 32.0), (30.2, 42.0, 12.5), (30.2, 82.0, 12.5)], d=2.0)


def vendor_base_wires() -> bd.Compound:
    """4x 22 AWG switch trunk leads: bottom COM straight spades (Pole 4) + upper +X NO 7820K11 flags (Poles 3 & 5)."""
    y_tb = 92.31
    z_tb = 20.565
    wires = [
        # Rear switch (-Y) bottom COM -> +X raceway -> Euro strip Pole 4 (X=23.5)
        _wire_tube(
            [(15.0, -P.SW_Y, 10.88), (22.0, -56.0, 11.4), (29.4, -50.5, 11.8), (29.4, 82.0, 11.8), (23.5, y_tb, z_tb)],
            d=1.5,
        ),
        # Rear switch (-Y) upper NO 7820K11 flag (funnel opening X=21.18, Y=-53.43, Z=22.22) -> Pole 5 (X=31.5)
        _wire_tube(
            [(21.18, -53.43, 22.22), (21.18, -49.5, 20.0), (31.0, -49.5, 13.4), (31.0, 82.0, 13.4), (31.5, y_tb, z_tb)],
            d=1.5,
        ),
        # Front switch (+Y) bottom COM -> +X raceway -> Euro strip Pole 4 (X=23.5)
        _wire_tube(
            [(15.0, P.SW_Y, 10.88), (22.0, 56.0, 11.4), (29.4, 50.5, 11.8), (29.4, 82.0, 11.8), (23.5, y_tb, z_tb)],
            d=1.5,
        ),
        # Front switch (+Y) upper NO 7820K11 flag (funnel opening X=21.18, Y=+53.43, Z=22.22) -> Pole 3 (X=15.5)
        _wire_tube(
            [(21.18, 53.43, 22.22), (21.18, 49.5, 20.0), (31.0, 49.5, 13.4), (31.0, 82.0, 13.4), (15.5, y_tb, z_tb)],
            d=1.5,
        ),
    ]
    return bd.Compound(label="OTS_BaseWires", children=wires)


def vendor_pico_pigtails() -> bd.Compound:
    """6x 22 AWG jumper pigtails mapping all 6 Euro strip +Y poles (0..5) 1-to-1 to Pico Pins 3..8."""
    # Exact BOM.md / ASSEMBLY.md pinout: (pole_x, pico_pin_y, lane_y)
    # Pole 0 (-8.5): Button LED+  -> Pin 7 (GP5, Y=119.60)
    # Pole 1 (-0.5): Button GND   -> Pin 8 (GND, Y=117.06)
    # Pole 2 (+7.5): Button NO    -> Pin 6 (GP4, Y=122.14)
    # Pole 3 (+15.5): Front NO    -> Pin 5 (GP3, Y=124.68)
    # Pole 4 (+23.5): Switch GND  -> Pin 3 (GND, Y=129.76)
    # Pole 5 (+31.5): Rear NO     -> Pin 4 (GP2, Y=127.22)
    routes = (
        (-8.5, 119.60, 114.5),
        (-0.5, 117.06, 113.5),
        (7.5, 122.14, 115.8),
        (15.5, 124.68, 117.2),
        (23.5, 129.76, 120.0),
        (31.5, 127.22, 118.6),
    )
    wires = [
        _wire_tube(
            [
                (px, 110.59, 20.56),
                (px, lane_y, 22.5),
                (-12.0, pin_y, 28.5),
                (-19.2, pin_y, 29.89),
            ],
            d=1.4,
        )
        for px, pin_y, lane_y in routes
    ]
    return bd.Compound(label="OTS_PicoPigtails", children=wires)

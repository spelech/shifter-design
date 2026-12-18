"""Auxiliary OTS hardware, fasteners, springs, switches, and visual wiring in native build123d.

Complements `cad/b123d/vendor.py` so `build_colored_assembly.py`, `build_motion_simulator.py`,
`collision_check.py`, and `inspect_section.py` run 100% natively from `cad/b123d/`.
"""
from __future__ import annotations

import math

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import box_at, cylinder_z
from cad.b123d.vendor import (
    load_vendor_step,
    vendor_pivot_bolt,
    vendor_plunger_ball_step,
    vendor_plunger_body_step,
)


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
    """Genuine McMaster 7618K614.step (Molex M800-01-06-5-M1) 6-pole Euro strip, upright (screws +Z)."""
    strip = load_vendor_step("mcmaster_7618K614.step").moved(bd.Rotation(-90, 0, 0))
    bb = strip.bounding_box()
    return bd.Compound(
        label="OTS_7618K614_EuroStrip",
        children=[strip.moved(bd.Pos(P.TB_XC - bb.center().X, P.TB_YC - bb.center().Y, P.TB_Z0 - bb.min.Z))],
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
        parts.append(nut.moved(bd.Pos(P.STOP_X, y, 21.65 + 3.975) * bd.Rotation(90, 0, 0)))
        parts.append(cylinder_z(6.35, 12.70, P.STOP_HEAD_Z - 3.20 - 12.70, x=P.STOP_X, y=y))
        parts.append(
            bd.Pos(P.STOP_X, y, P.STOP_HEAD_Z - 3.20)
            * bd.Cone(13.50 / 2.0, 10.50 / 2.0, 3.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    return bd.Compound(label="OTS_StopBolts", children=parts)


def vendor_yoke_bolts() -> bd.Compound:
    """2x included 1/4-20 x 1/2\" spine clamp bolts + 95615A120 nylocs (collar DOWN on Z=54.76 CF-PLA shelf)."""
    nut = load_vendor_step("mcmaster_95615A120.step")
    parts: list[bd.Shape] = []
    for yc in (-12.70, 12.70):
        parts.append(cylinder_z(6.35, 12.70, 48.40, y=yc))
        parts.append(cylinder_z(13.50, 3.20, 45.20, y=yc))
        parts.append(nut.moved(bd.Pos(0.0, yc, 54.80 + 3.975) * bd.Rotation(0, 0, 90) * bd.Rotation(-90, 0, 0)))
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
    """Genuine McMaster 3408A125.step threaded slotted body + 94846A213.step hex jam nut."""
    return vendor_plunger_body_step()


def vendor_plunger_ball() -> bd.Solid:
    """Genuine McMaster 3408A125.step Ø3/8in 440C ball centered at (0, 0, 0) for WebGL articulation."""
    return vendor_plunger_ball_step()


def vendor_sw_roller(sy: float) -> bd.Compound:
    """Genuine McMaster 7779K62.step hinged roller lever & wheel for animated switch actuation."""
    sw = load_vendor_step("mcmaster_7779K62.step")
    sw_placed = sw.moved(bd.Pos(P.SW_X_OFF, sy * P.SW_Y, P.SW_Z_BOT + P.SW_H / 2.0) * bd.Rotation(90, 0, 0))
    lever_solids = [s for s in sw_placed.solids() if s.bounding_box().max.Z > 32.0]
    return bd.Compound(label=f"OTS_SwRoller_{'F' if sy > 0 else 'R'}", children=lever_solids)


def vendor_pico_screws() -> bd.Compound:
    """2x M3x8 SHCS Pi Pico keeper screws seated flush against inner Pico cradle ear faces."""
    parts = [
        _cyl_x(2.75, 5.00, -25.75, 105.00 + P.D_BASE_SHIFT, 34.40),
        _cyl_x(5.50, 3.00, -20.75, 105.00 + P.D_BASE_SHIFT, 34.40),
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


def wire_harness_paths() -> list[tuple[str, float, list[tuple[float, float, float]]]]:
    """Return (wire_id, od_mm, waypoints) for 3x 22 AWG (Ø1.70 mm) leads routed from knob through pipe & lever_core conduit."""
    # 3x 22 AWG wires in a tight triangle (offset radius 1.15 mm -> circumcircle Ø4.0 mm inside Ø7.0 mm conduit)
    offsets = ((-0.95, -0.55), (0.95, -0.55), (0.00, 1.10))
    centerline = [
        (0.00, 0.00, P.KNOB_Z0 + 83.00),
        (0.00, 0.00, 75.20),
        (0.55, 1.50, 68.75),
        (5.50, 14.50, 68.55),
        (13.50, 29.00, 67.20),
    ]
    return [
        (f"shaft_22awg_{idx}", 1.70, [(x + dx, y + dy, z) for x, y, z in centerline])
        for idx, (dx, dy) in enumerate(offsets)
    ]


def vendor_wire_harness() -> bd.Compound:
    """4x 22 AWG thumb-button leads routed down the hollow 1/4-in NPT stainless shaft."""
    wires = [_wire_tube(pts, d=od) for _, od, pts in wire_harness_paths()]
    return bd.Compound(label="OTS_WireHarness", children=wires)


def sloop_wire_paths() -> list[tuple[str, float, list[tuple[float, float, float]]]]:
    """Return (wire_id, od_mm, waypoints) for the static pivot-height flexible loop."""
    return [
        (
            "sloop_bundle",
            2.00,
            [(13.5, 29.0, 67.2), (24.0, 36.0, 38.0), (30.2, 44.0, 12.5), (30.2, 82.0, 12.5)],
        ),
    ]


def vendor_sloop_wires() -> bd.Compound:
    """Pivot-height flexible loop bridging the moving lever into the +X raceway."""
    _, od, pts = sloop_wire_paths()[0]
    return _wire_tube(pts, d=od)


def vendor_base_wires() -> bd.Compound:
    """4x 22 AWG microswitch trunk leads anchored to 7779K62 tabs & 7618K614 Poles 3-5."""
    from cad.b123d.electrical import build_base_wires_compound

    return build_base_wires_compound()


def vendor_pico_pigtails() -> bd.Compound:
    """6x 22 AWG jumper bundle anchored to Pico Pins 3-8 & 7618K614 Poles 0-5 (+Y side)."""
    from cad.b123d.electrical import build_pico_pigtails_compound

    return build_pico_pigtails_compound()

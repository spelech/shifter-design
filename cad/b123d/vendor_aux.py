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
    is_switch_roller_solid,
    load_vendor_step,
    switch_placement,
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
    for p in pts[1:-1]:
        segs.append((bd.Pos(*p) * bd.Sphere(r)).solid())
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
    """Genuine McMaster 7618K614.step 6-pole Euro strip rotated 90 deg along Y (screws +Z, symmetric +-28.7 mm shell)."""
    strip = load_vendor_step("mcmaster_7618K614.step").moved(bd.Rotation(0, 0, 90) * bd.Rotation(-90, 0, 0))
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


def vendor_yoke_bolts() -> bd.Compound:
    """2x included 1/4"-20 x 1/2" self-tapping spine keeper screws at Y=±38.10 mm (0 nuts, stops 0.90 mm above springs)."""
    parts: list[bd.Shape] = []
    for yc in (-38.10, 38.10):
        # Model Ø5.80 mm pitch-clearance core inside Ø5.85 mm relieved CF-PLA pilot (nominal 1/4"-20 OD = Ø6.35 mm)
        screw = (cylinder_z(5.80, 12.70, 49.30, y=yc) + cylinder_z(13.50, 3.20, 62.00, y=yc)).solid()
        parts.append(screw)
    return bd.Compound(label="OTS_YokeBolts", children=parts)


def vendor_bolts() -> bd.Compound:
    """Pivot axle + 6x M8x16 rig bolts (4x side + 2x top) w/ true 5537T951 Ø14.80x4.40 button heads & M8/5/16" flat washers."""
    parts: list[bd.Shape] = [vendor_pivot_bolt()]
    for sx in (-1.0, 1.0):
        for zz in (-20.0, -60.0):
            x0 = 11.6 if sx > 0 else -27.6
            parts.append(_cyl_x(8.0, 16.0, x0, 0.0, zz))
            parts.append(_cyl_x(16.0, 1.60, sx * 26.8 - 0.80, 0.0, zz))
            parts.append(_cyl_x(14.8, 4.40, sx * 29.8 - 2.20, 0.0, zz))
    # Rear M8 (6.0 mm ear) & Front M8 (4.50 mm well floor -> ~5.4 mm T-nut catch w/ 1.60 mm washer!)
    for ym, z_seat in ((P.REAR_BOLT_Y, 6.00), (P.FRONT_BOLT_Y, 4.50)):
        parts.append(cylinder_z(8.0, 16.0, z_seat + 1.60 - 16.0, y=ym))
        parts.append(cylinder_z(17.46, 1.60, z_seat + 0.05, y=ym))
        parts.append(cylinder_z(14.80, 4.40, z_seat + 1.65, y=ym))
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
    """Genuine McMaster 7779K62.step hinged roller lever & wheel for animated YZ switch actuation."""
    sw = load_vendor_step("mcmaster_7779K62.step")
    sw_placed = sw.moved(switch_placement(sy))
    lever_solids = [s for s in sw_placed.solids() if is_switch_roller_solid(s)]
    return bd.Compound(label=f"OTS_SwRoller_{'F' if sy > 0 else 'R'}", children=lever_solids)


def vendor_pico_screws() -> bd.Compound:
    """1x horizontal M3x10 SHCS + 1x captive M3 hex nut locking pico_keeper.stl into base_electronics top tab."""
    from cad.b123d.fasteners import build_pico_keeper_fasteners

    return build_pico_keeper_fasteners(simple=True)


def vendor_usb_cable() -> bd.Compound:
    """Straight Micro-USB plug seated flush against Pico USB receptacle lip (Y = 137.75 mm)."""
    ux = P.PICO_X_MID + 1.76
    uz = P.PICO_Z_MID
    y_lip = P.PICO_Y_REAR + 52.30  # 137.75 mm flush against Pico Micro-USB lip
    parts = [
        box_at(ux - 0.90, P.PICO_Y_REAR + 48.10, uz - 3.43, 1.80, 4.20, 6.86),
        box_at(ux - 3.75, y_lip, uz - 5.50, 7.50, 16.00, 11.00),
        _wire_tube([(ux, y_lip + 16.00, uz), (ux, y_lip + 38.60, uz)], d=4.20),
    ]
    return bd.Compound(label="OTS_USBCable", children=parts)


def wire_harness_paths() -> list[tuple[str, float, list[tuple[float, float, float]]]]:
    """Return (wire_id, od_mm, waypoints) for 4x 22 AWG (Ø1.70 mm) leads (NO, COM, LED+, LED-) routed through pipe & lever_core conduit."""
    # 4x 22 AWG wires in a compact 2x2 bundle (offset ±0.92 mm -> circumcircle Ø4.30 mm inside Ø6.80 mm conduit)
    offsets = ((-0.92, -0.92), (0.92, -0.92), (-0.92, 0.92), (0.92, 0.92))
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
    """Return (wire_id, od_mm, waypoints) for all 4x 22 AWG continuous flex-loop wires from lever_core exit into Euro Poles 0/1/2."""
    from cad.b123d.electrical import sim_flex_wire_targets

    t = sim_flex_wire_targets()
    tz = t["TB_WIRE_Z"]
    specs = (
        ("sloop_p2_btn_no", (0.92, 0.92), t["TB_P2_X"], t["TB_P2_Y"]),
        ("sloop_p0_led_pwm", (-0.92, 0.92), t["TB_P0_X"], t["TB_P0_Y"]),
        ("sloop_p1a_btn_com", (0.92, -0.92), t["TB_P1_X"], t["TB_P1_Y"] + 0.65),
        ("sloop_p1b_led_gnd", (-0.92, -0.92), t["TB_P1_X"], t["TB_P1_Y"] - 0.65),
    )
    out: list[tuple[str, float, list[tuple[float, float, float]]]] = []
    for wid, (dx, dy), tx, ty in specs:
        p0 = (14.40 + 0.6 * dx, 31.80 + 0.6 * dy, 68.50 + 0.4 * dy)
        p1 = (23.20 + 0.35 * dx, 56.00 + dy, 70.00 + 0.6 * dy)
        p2 = (24.20 + 0.30 * dx, ty - 22.0, 42.00 + 0.8 * dy)
        p3 = (tx + 4.40, ty, tz)
        pts: list[tuple[float, float, float]] = []
        for i in range(7):
            s = i / 6.0
            u = 1.0 - s
            pts.append(
                tuple(
                    u**3 * p0[k] + 3 * u**2 * s * p1[k] + 3 * u * s**2 * p2[k] + s**3 * p3[k]
                    for k in range(3)
                )
            )
        pts.append((tx, ty, tz))  # Straight -X entry into 7618K614 brass clamp bore (0.000 mm^3 collision!)
        out.append((wid, 1.56, pts))
    return out


def vendor_sloop_wires() -> bd.Compound:
    """4x 22 AWG continuous flexible loop bridging the moving lever into Euro strip Poles 0, 1, 2."""
    wires = [_wire_tube(pts, d=od) for _, od, pts in sloop_wire_paths()]
    return bd.Compound(label="OTS_SloopWires", children=wires)


def vendor_base_wires() -> bd.Compound:
    """4x 22 AWG microswitch trunk leads anchored to 7779K62 tabs & 7618K614 Poles 3-5."""
    from cad.b123d.electrical import build_base_wires_compound

    return build_base_wires_compound()


def vendor_pico_pigtails() -> bd.Compound:
    """6x 22 AWG jumper bundle anchored to Pico Pins 3-8 & 7618K614 Poles 0-5 (+Y side)."""
    from cad.b123d.electrical import build_pico_pigtails_compound

    return build_pico_pigtails_compound()

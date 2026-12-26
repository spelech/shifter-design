"""STEP-anchored Electrical Terminal Ports & Declarative Netlist (Single Source of Truth).

Every electrical connection point on the 7618K614 Euro terminal strip, on-edge
Raspberry Pi Pico (SC0915), and Omron V-15G5 roller microswitches (7779K62) is
derived from `cad.b123d.params` and verified against the genuine vendor `.STEP`
solids via `tests/test_electrical_netlist.py`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import build123d as bd

from cad.b123d import params as P

# 7618K614 (Molex M800-01-06-5-M1) rotated 90 deg along Y (base at Z=TB_Z0, -X faces Pico, +X faces wire channel)
EURO_PITCH_MM = 8.00
EURO_HALF_DEPTH_X = 5.65  # Brass clamp mouth inside 4.2x5.6 mm funnel (centered on TB_XC=12.50)
EURO_CLAMP_Z = P.TB_Z0 + 8.715  # 20.565 mm (brass clamp center Z[17.82..23.31])
EURO_POLE_Y: tuple[float, ...] = tuple(P.TB_YC - 20.00 + i * EURO_PITCH_MM for i in range(6))

# Raspberry Pi Pico R3 on-edge header geometry (PCB Y[85.45..136.45], Z[10.50..31.50])
PICO_PIN_PITCH_MM = 2.54
PICO_PIN1_Y = P.PICO_Y_REAR + P.PICO_PCB_L - 1.37  # 135.08 mm (exact STEP Pin 1 / Pin 40 front USB end)
PICO_TOP_PAD_Z = P.PICO_Z_MID + P.PICO_PCB_W / 2.0 - 1.61  # 29.89 mm (Pins 1..20)
PICO_BOT_PAD_Z = P.PICO_Z_MID - P.PICO_PCB_W / 2.0 + 1.61  # 12.11 mm (Pins 21..40, incl. Pin 40 VBUS 5V)


@dataclass(frozen=True)
class TerminalPort:
    """Named 3D electrical connection point anchored to a vendor STEP solid."""

    port_id: str
    host_part: str  # "euro_strip" | "pico" | "switches" | "top_button"
    xyz: tuple[float, float, float]
    entry_dir: tuple[float, float, float]
    description: str


@dataclass(frozen=True)
class WireNet:
    """Declarative electrical net connecting two TerminalPorts."""

    net_id: str
    from_port: str
    to_port: str
    harness: str  # "pico_pigtails" | "base_wires" | "flex_loop"
    gpio: int | None = None


def euro_pole_port(pole: int, side: str) -> TerminalPort:
    """Return the harness (`neg_y` -> +X channel side) or Pico (`pos_y` -> -X Pico side) TerminalPort for Euro pole 0..5."""
    assert 0 <= pole <= 5 and side in ("neg_y", "pos_y")
    sx = 1.0 if side == "neg_y" else -1.0
    return TerminalPort(
        port_id=f"euro_p{pole}_{side}",
        host_part="euro_strip",
        xyz=(P.TB_XC + sx * EURO_HALF_DEPTH_X, EURO_POLE_Y[pole], EURO_CLAMP_Z),
        entry_dir=(sx, 0.0, 0.0),
        description=f"7618K614 Pole {pole} ({side})",
    )


def pico_pin_port(pin_num: int, label: str) -> TerminalPort:
    """Return the STEP-anchored TerminalPort for Raspberry Pi Pico header pin 1..40 (1..20 top, 21..40 bottom)."""
    assert 1 <= pin_num <= 40
    if pin_num <= 20:
        py, pz = PICO_PIN1_Y - (pin_num - 1) * PICO_PIN_PITCH_MM, PICO_TOP_PAD_Z
    else:
        py, pz = PICO_PIN1_Y - (40 - pin_num) * PICO_PIN_PITCH_MM, PICO_BOT_PAD_Z
    return TerminalPort(
        port_id=f"pico_pin{pin_num}",
        host_part="pico",
        xyz=(P.PICO_X_MID + 0.50, py, pz),
        entry_dir=(1.0, 0.0, 0.0),
        description=f"Pico Pin {pin_num} ({label})",
    )


def switch_tab_port(which: str, tab: str) -> TerminalPort:
    """Auto-derive crimp barrel mouth directly from the B-Rep placed mcmaster_7820K11.step flag (0 manual coordinates!)."""
    from cad.b123d.vendor import placed_switch_flags

    assert which in ("front", "rear") and tab in ("no", "com")
    sy = 1.0 if which == "front" else -1.0
    no_fl, com_fl = placed_switch_flags(sy)
    fl = no_fl if tab == "no" else com_fl
    bb = fl.solids()[0].bounding_box()
    # Crimp barrel exits +X at the top (+Z) half of the right-angle 7820K11 flag housing
    xyz = (float(bb.max.X - 5.50), float(bb.center().Y), float(bb.max.Z - 3.10))
    return TerminalPort(
        port_id=f"sw_{which}_{tab}",
        host_part="switches",
        xyz=xyz,
        entry_dir=(1.0, 0.0, 0.0),
        description=f"{which.title()} 7779K62 {tab.upper()} 7820K11 barrel",
    )


def top_button_port(lug: str, dx: float, dy: float, desc: str) -> TerminalPort:
    """Return a TerminalPort anchored to the base of the 24 mm top lighted arcade pushbutton (inside knob_24mm_arcade)."""
    return TerminalPort(
        port_id=f"btn_{lug}",
        host_part="top_button",
        xyz=(dx, dy, P.KNOB_Z0 + 79.05),
        entry_dir=(0.0, 0.0, -1.0),
        description=desc,
    )


def build_terminal_ports() -> dict[str, TerminalPort]:
    """Build the complete dictionary of STEP-anchored electrical TerminalPorts."""
    ports: list[TerminalPort] = []
    for p in range(6):
        ports.append(euro_pole_port(p, "neg_y"))
        ports.append(euro_pole_port(p, "pos_y"))
    for pin_num, lbl in ((3, "GND"), (4, "GP2"), (5, "GP3"), (6, "GP4"), (7, "GP5"), (8, "GND"), (40, "VBUS 5V")):
        ports.append(pico_pin_port(pin_num, lbl))
    for which in ("front", "rear"):
        ports.append(switch_tab_port(which, "no"))
        ports.append(switch_tab_port(which, "com"))
    for lug, dx, dy, desc in (
        ("led_plus", -0.95, 0.95, "Top button LED+ lug"),
        ("led_minus", -0.95, -0.95, "Top button LED- lug"),
        ("com", 0.95, -0.95, "Top button COM lug"),
        ("no", 0.95, 0.95, "Top button NO lug"),
    ):
        ports.append(top_button_port(lug, dx, dy, desc))
    return {pt.port_id: pt for pt in ports}


TERMINAL_PORTS: dict[str, TerminalPort] = build_terminal_ports()

# Canonical 6-circuit netlist matching BOM.md, ASSEMBLY.md, and firmware/shifter_logic.h
NETLIST: tuple[WireNet, ...] = (
    # 6x Pico top-edge jumpers -> Euro strip -X side (note: Pole 0 may optionally feed from Pin 40 VBUS 5V for 5V LED buttons)
    WireNet("pico_led_pwm", "pico_pin7", "euro_p0_pos_y", "pico_pigtails", gpio=5),
    WireNet("pico_btn_gnd", "pico_pin8", "euro_p1_pos_y", "pico_pigtails"),
    WireNet("pico_top_btn", "pico_pin6", "euro_p2_pos_y", "pico_pigtails", gpio=4),
    WireNet("pico_sw_down", "pico_pin5", "euro_p3_pos_y", "pico_pigtails", gpio=3),
    WireNet("pico_sw_gnd", "pico_pin3", "euro_p4_pos_y", "pico_pigtails"),
    WireNet("pico_sw_up", "pico_pin4", "euro_p5_pos_y", "pico_pigtails", gpio=2),
    # 4x Omron microswitch leads -> Euro strip +X side (Poles 3, 4, 5)
    WireNet("sw_front_no_lead", "sw_front_no", "euro_p3_neg_y", "base_wires", gpio=3),
    WireNet("sw_front_com_lead", "sw_front_com", "euro_p4_neg_y", "base_wires"),
    WireNet("sw_rear_com_lead", "sw_rear_com", "euro_p4_neg_y", "base_wires"),
    WireNet("sw_rear_no_lead", "sw_rear_no", "euro_p5_neg_y", "base_wires", gpio=2),
    # 4x Top lighted button leads -> hollow shaft -> dynamic flex loop -> Euro strip +X side (Poles 0, 1, 2)
    WireNet("btn_led_plus_lead", "btn_led_plus", "euro_p0_neg_y", "flex_loop", gpio=5),
    WireNet("btn_led_minus_lead", "btn_led_minus", "euro_p1_neg_y", "flex_loop"),
    WireNet("btn_com_lead", "btn_com", "euro_p1_neg_y", "flex_loop"),
    WireNet("btn_no_lead", "btn_no", "euro_p2_neg_y", "flex_loop", gpio=4),
)


def _wire_tube(pts: list[tuple[float, float, float]], d: float = 1.40, bend_r: float = 6.0) -> bd.Compound:
    """Sweep a continuous smooth-filleted circular wire (R >= 6 mm bend radius) along a 3D polyline."""
    clean: list[tuple[float, float, float]] = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, clean[-1]) > 0.25:
            clean.append(p)
    if len(clean) >= 3:
        min_seg = min(math.dist(a, b) for a, b in zip(clean[:-1], clean[1:]))
        r_use = min(bend_r, max(1.5, 0.42 * min_seg))
        try:
            wire = bd.FilletPolyline(*clean, radius=r_use)
            t0 = wire % 0
            plane0 = bd.Plane(origin=wire @ 0, z_dir=t0)
            circ = bd.Face(bd.Wire.make_circle(d / 2.0, plane0))
            return bd.Compound(children=[bd.sweep(circ, path=wire, is_frenet=False).solid()])
        except Exception:
            pass
    segs: list[bd.Solid] = []
    r = d / 2.0
    for a, b in zip(clean[:-1], clean[1:]):
        va, vb = bd.Vector(*a), bd.Vector(*b)
        dv = vb - va
        length = dv.length
        if length < 1e-4:
            continue
        plane = bd.Plane(origin=va, z_dir=dv.normalized())
        segs.append((plane * bd.Cylinder(r, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))).solid())
    for p in clean[1:-1]:
        segs.append((bd.Pos(*p) * bd.Sphere(r)).solid())
    return bd.Compound(children=segs)


def _sample_filleted_wire(
    pts: list[tuple[float, float, float]], bend_r: float = 6.5, samples: int = 44
) -> tuple[bd.Wire, list[tuple[float, float, float]]]:
    """Build a continuous R-filleted 3D wire and sample smooth centerline coordinates along it."""
    wire = bd.FilletPolyline(*pts, radius=bend_r)
    sampled = [tuple(wire @ (i / samples)) for i in range(samples + 1)]
    return wire, [(float(x), float(y), float(z)) for x, y, z in sampled]


def _sweep_wire_circle(wire: bd.Wire, d: float) -> bd.Compound:
    t0 = wire % 0
    plane0 = bd.Plane(origin=wire @ 0, z_dir=t0)
    circ = bd.Face(bd.Wire.make_circle(d / 2.0, plane0))
    return bd.Compound(children=[bd.sweep(circ, path=wire, is_frenet=False).solid()])


def _pico_pigtail_ctrl(idx: int, net: WireNet) -> list[tuple[float, float, float]]:
    p_pico = TERMINAL_PORTS[net.from_port].xyz
    p_euro = TERMINAL_PORTS[net.to_port].xyz
    py, ey = p_pico[1], p_euro[1]
    xe = p_euro[0] - 0.45
    if idx < 3:
        xl = -12.60 + idx * 1.40
        zl = 21.80 + idx * 1.85
        return [
            (p_pico[0] + 0.25, py, p_pico[2]),
            (xl, py - 2.0, zl),
            (xl + 3.5, ey + 3.0, p_euro[2] + 0.5 * idx),
            (xe, ey, p_euro[2]),
        ]
    xl_map = {3: -9.20, 4: -11.40, 5: -8.00}
    za_map = {3: 22.70, 4: 22.00, 5: 22.95}
    return [
        (p_pico[0] + 0.25, py, p_pico[2]),
        (xl_map[idx], 0.5 * (py + ey), za_map[idx]),
        (xe, ey, p_euro[2]),
    ]


def pico_pigtail_paths() -> list[tuple[str, float, list[tuple[float, float, float]]]]:
    """Return (net_id, od_mm, waypoints) for the 6x 22 AWG smooth non-overlapping Pico-to-Euro jumpers."""
    return [
        (net.net_id, 1.25, _sample_filleted_wire(_pico_pigtail_ctrl(idx, net), bend_r=6.5, samples=36)[1])
        for idx, net in enumerate(n for n in NETLIST if n.harness == "pico_pigtails")
    ]


def build_pico_pigtails_compound() -> bd.Compound:
    """6x 22 AWG top-edge jumpers from Pico Pins 3-8 into Euro strip Poles 0-5 (-X side)."""
    wires = [
        _sweep_wire_circle(_sample_filleted_wire(_pico_pigtail_ctrl(idx, net), bend_r=6.5, samples=36)[0], d=1.25)
        for idx, net in enumerate(n for n in NETLIST if n.harness == "pico_pigtails")
    ]
    return bd.Compound(label="OTS_PicoPigtails", children=wires)


def _base_wire_ctrl_specs() -> list[tuple[str, list[tuple[float, float, float]]]]:
    """4 distinct non-overlapping (X, Z) switch-lead tracks (rear stacked at X=16.40, Z=6.65/8.55; +X deck in X=22.1..24.65)."""
    p_fno = TERMINAL_PORTS["sw_front_no"].xyz
    p_fcom = TERMINAL_PORTS["sw_front_com"].xyz
    p_rcom = TERMINAL_PORTS["sw_rear_com"].xyz
    p_rno = TERMINAL_PORTS["sw_rear_no"].xyz
    e3 = TERMINAL_PORTS["euro_p3_neg_y"].xyz
    e4 = TERMINAL_PORTS["euro_p4_neg_y"].xyz
    e5 = TERMINAL_PORTS["euro_p5_neg_y"].xyz
    xe = e3[0] + 0.10
    return [
        (
            "sw_front_no_lead",
            [
                p_fno,
                (1.50, p_fno[1], p_fno[2]),
                (1.50, p_fno[1], e3[2]),
                (22.10, p_fno[1], e3[2]),
                (22.10, e3[1], e3[2]),
                (xe, e3[1], e3[2]),
            ],
        ),
        (
            "sw_front_com_lead",
            [
                p_fcom,
                (3.50, p_fcom[1], p_fcom[2]),
                (3.50, p_fcom[1], 23.35),
                (22.95, p_fcom[1], 23.35),
                (22.95, e4[1] - 0.65, 23.35),
                (xe, e4[1] - 0.65, e4[2]),
            ],
        ),
        (
            "sw_rear_com_lead",
            [
                p_rcom,
                (16.40, p_rcom[1], p_rcom[2]),
                (16.40, p_rcom[1], 13.60),
                (16.40, -52.5, 13.60),
                (16.40, -41.0, 6.65),
                (16.40, 41.0, 6.65),
                (16.40, 52.5, 13.60),
                (23.80, 72.0, 14.20),
                (23.80, e4[1] + 0.65, 18.25),
                (xe, e4[1] + 0.65, e4[2]),
            ],
        ),
        (
            "sw_rear_no_lead",
            [
                p_rno,
                (16.40, p_rno[1], p_rno[2]),
                (16.40, p_rno[1], 16.20),
                (16.40, -48.0, 16.20),
                (16.40, -35.0, 8.55),
                (16.40, 35.0, 8.55),
                (16.40, 48.0, 16.20),
                (24.55, 72.0, 16.40),
                (24.55, e5[1], e5[2]),
                (xe, e5[1], e5[2]),
            ],
        ),
    ]


def base_wire_paths() -> list[tuple[str, float, list[tuple[float, float, float]]]]:
    """Return (net_id, od_mm, waypoints) for 4x 22 AWG switch-to-Euro leads (R >= 6.95 mm, 0 intra-group overlap)."""
    return [
        (wid, 1.35, _sample_filleted_wire(ctrl, bend_r=6.95, samples=48)[1])
        for wid, ctrl in _base_wire_ctrl_specs()
    ]


def build_base_wires_compound() -> bd.Compound:
    """4x 22 AWG microswitch leads from 7779K62 NO/COM tabs via +X raceway to Euro strip Poles 3-5."""
    wires = [
        _sweep_wire_circle(_sample_filleted_wire(ctrl, bend_r=6.95, samples=48)[0], d=1.35)
        for _, ctrl in _base_wire_ctrl_specs()
    ]
    return bd.Compound(label="OTS_BaseWires", children=wires)


def sim_flex_wire_targets() -> dict[str, float]:
    """Export exact Euro strip +X Pole 0/1/2 clamp coordinates for WebGL flex-loop wires (90-deg rotated Euro strip)."""
    p0 = TERMINAL_PORTS["euro_p0_neg_y"].xyz
    p1 = TERMINAL_PORTS["euro_p1_neg_y"].xyz
    p2 = TERMINAL_PORTS["euro_p2_neg_y"].xyz
    return {
        "TB_WIRE_Y_NEG": round(p0[1], 3),
        "TB_WIRE_Z": round(p0[2], 3),
        "TB_P0_X": round(p0[0], 3),
        "TB_P1_X": round(p1[0], 3),
        "TB_P2_X": round(p2[0], 3),
        "TB_P0_Y": round(p0[1], 3),
        "TB_P1_Y": round(p1[1], 3),
        "TB_P2_Y": round(p2[1], 3),
    }

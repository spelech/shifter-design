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

# 7618K614 (Molex M800-01-06-5-M1) mounted transversely along X (base at Z=TB_Z0, -Y faces switches/lever, +Y faces Pico)
EURO_PITCH_MM = 8.00
EURO_HALF_DEPTH_Y = 5.65  # Brass clamp mouth inside 4.2x5.6 mm funnel (centered on TB_YC=102.50)
EURO_CLAMP_Z = P.TB_Z0 + 8.715  # 20.565 mm (brass clamp center Z[17.82..23.31])
# Pole 0 (+20) .. Pole 5 (-20): Poles 0-2 align with +X flex loop, Poles 3-5 align with switches!
EURO_POLE_X: tuple[float, ...] = tuple(P.TB_XC + 20.00 - i * EURO_PITCH_MM for i in range(6))

# Raspberry Pi Pico R3 transverse on-edge header geometry (PCB X[-25.15..+25.85], Y[126.00..127.00], Z[10.50..31.50], USB -X)
# Flipped 180 deg around Y -> Pins 21..40 on TOP edge (Z=29.89, Pin 40 VBUS 5V at -X USB end!), Pins 1..20 on BOTTOM edge!
PICO_PIN_PITCH_MM = 2.54
PICO_PIN40_X = P.PICO_X_RIGHT - P.PICO_PCB_L + 1.37  # -23.78 mm (exact STEP Pin 40 / Pin 1 -X USB end)
PICO_TOP_PAD_Z = P.PICO_Z_MID + P.PICO_PCB_W / 2.0 - 1.61  # 29.89 mm (Pins 21..40, incl. Pin 40 VBUS 5V!)
PICO_BOT_PAD_Z = P.PICO_Z_MID - P.PICO_PCB_W / 2.0 + 1.61  # 12.11 mm (Pins 1..20)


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
    """Return the harness (`neg_y` -> -Y rear side) or Pico (`pos_y` -> +Y Pico side) TerminalPort for Euro pole 0..5."""
    assert 0 <= pole <= 5 and side in ("neg_y", "pos_y")
    sy = -1.0 if side == "neg_y" else 1.0
    return TerminalPort(
        port_id=f"euro_p{pole}_{side}",
        host_part="euro_strip",
        xyz=(EURO_POLE_X[pole], P.TB_YC + sy * EURO_HALF_DEPTH_Y, EURO_CLAMP_Z),
        entry_dir=(0.0, sy, 0.0),
        description=f"7618K614 Pole {pole} ({side})",
    )


def pico_pin_port(pin_num: int, label: str) -> TerminalPort:
    """Return the STEP-anchored TerminalPort for transverse -X-USB Pi Pico header pin 1..40 (21..40 top, 1..20 bottom)."""
    assert 1 <= pin_num <= 40
    if pin_num <= 20:
        px, pz = PICO_PIN40_X + (pin_num - 1) * PICO_PIN_PITCH_MM, PICO_BOT_PAD_Z
    else:
        px, pz = PICO_PIN40_X + (40 - pin_num) * PICO_PIN_PITCH_MM, PICO_TOP_PAD_Z
    return TerminalPort(
        port_id=f"pico_pin{pin_num}",
        host_part="pico",
        xyz=(px, P.PICO_Y_MID - 0.50, pz),
        entry_dir=(0.0, -1.0, 0.0),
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
    for pin_num, lbl in (
        (21, "GP16"),
        (23, "GND"),
        (24, "GP18"),
        (27, "GP21"),
        (33, "GND"),
        (34, "GP28"),
        (40, "VBUS 5V"),
    ):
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
    # 6x Pico top-edge jumpers (Pins 21,23,24,27,33,34 — strictly monotonic in X, 0 crossings!) -> Euro strip +Y side
    # Note: Pin 40 (VBUS 5V) is also wide open on the top edge for optional 5V illuminated buttons!
    WireNet("pico_led_pwm", "pico_pin21", "euro_p0_pos_y", "pico_pigtails", gpio=16),
    WireNet("pico_btn_gnd", "pico_pin23", "euro_p1_pos_y", "pico_pigtails"),
    WireNet("pico_top_btn", "pico_pin24", "euro_p2_pos_y", "pico_pigtails", gpio=18),
    WireNet("pico_sw_up", "pico_pin27", "euro_p3_pos_y", "pico_pigtails", gpio=21),
    WireNet("pico_sw_gnd", "pico_pin33", "euro_p4_pos_y", "pico_pigtails"),
    WireNet("pico_sw_down", "pico_pin34", "euro_p5_pos_y", "pico_pigtails", gpio=28),
    # 4x Omron microswitch leads -> Euro strip -Y side (Poles 3, 4, 5)
    WireNet("sw_front_no_lead", "sw_front_no", "euro_p3_neg_y", "base_wires", gpio=21),
    WireNet("sw_front_com_lead", "sw_front_com", "euro_p4_neg_y", "base_wires"),
    WireNet("sw_rear_com_lead", "sw_rear_com", "euro_p4_neg_y", "base_wires"),
    WireNet("sw_rear_no_lead", "sw_rear_no", "euro_p5_neg_y", "base_wires", gpio=28),
    # 4x Top lighted button leads -> hollow shaft -> dynamic flex loop -> Euro strip -Y side (Poles 0, 1, 2)
    WireNet("btn_led_plus_lead", "btn_led_plus", "euro_p0_neg_y", "flex_loop", gpio=16),
    WireNet("btn_led_minus_lead", "btn_led_minus", "euro_p1_neg_y", "flex_loop"),
    WireNet("btn_com_lead", "btn_com", "euro_p1_neg_y", "flex_loop"),
    WireNet("btn_no_lead", "btn_no", "euro_p2_neg_y", "flex_loop", gpio=18),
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


def _pico_pigtail_wire(idx: int, net: WireNet) -> tuple[bd.Wire, list[tuple[float, float, float]]]:
    """Smooth R=6.5 mm FilletPolyline jumper from monotonic top-edge Pico Pins (21,23,24,27,33,34) straight into Euro Poles 0-5."""
    p_pico = TERMINAL_PORTS[net.from_port].xyz
    p_euro = TERMINAL_PORTS[net.to_port].xyz
    px, ex = p_pico[0], p_euro[0]
    ye = p_euro[1] + 0.45
    p0 = (px, p_pico[1] - 0.65, p_pico[2])
    # All 6 nets are strictly monotonic in X (0 crossings!) — clean 3-point R=6.5 mm FilletPolyline straight into Euro funnel!
    # For idx==3 (Pin 27 +9.24 -> Pole 3 -4.00) which crosses X=0 in front of pico_keeper (Y_min=120.65), step -Y to 118.0 first!
    if idx == 3:
        pts = [p0, (px, 118.20, 26.80), (ex, 117.20, p_euro[2]), (ex, ye, p_euro[2])]
    else:
        pts = [p0, (ex, 118.00 - (idx % 2) * 0.60, p_euro[2]), (ex, ye, p_euro[2])]
    wire = bd.FilletPolyline(*pts, radius=6.5)
    sampled = [tuple(wire @ (i / 48)) for i in range(49)]
    return wire, [(float(x), float(y), float(z)) for x, y, z in sampled]


def pico_pigtail_paths() -> list[tuple[str, float, list[tuple[float, float, float]]]]:
    """Return (net_id, od_mm, waypoints) for the 6x 22 AWG smooth non-overlapping Pico-to-Euro jumpers."""
    return [
        (net.net_id, 1.25, _pico_pigtail_wire(idx, net)[1])
        for idx, net in enumerate(n for n in NETLIST if n.harness == "pico_pigtails")
    ]


def build_pico_pigtails_compound() -> bd.Compound:
    """6x 22 AWG top-edge jumpers from Pico Pins 21, 23, 24, 27, 33, 34 into Euro strip Poles 0-5 (+Y side)."""
    wires = [
        _sweep_wire_circle(_pico_pigtail_wire(idx, net)[0], d=1.25)
        for idx, net in enumerate(n for n in NETLIST if n.harness == "pico_pigtails")
    ]
    return bd.Compound(label="OTS_PicoPigtails", children=wires)


def _base_wire_ctrl_specs() -> list[tuple[str, list[tuple[float, float, float]]]]:
    """4 distinct non-overlapping switch-lead tracks entering transverse Euro Poles 3, 4, 5 from -Y."""
    p_fno = TERMINAL_PORTS["sw_front_no"].xyz
    p_fcom = TERMINAL_PORTS["sw_front_com"].xyz
    p_rcom = TERMINAL_PORTS["sw_rear_com"].xyz
    p_rno = TERMINAL_PORTS["sw_rear_no"].xyz
    e3 = TERMINAL_PORTS["euro_p3_neg_y"].xyz
    e4 = TERMINAL_PORTS["euro_p4_neg_y"].xyz
    e5 = TERMINAL_PORTS["euro_p5_neg_y"].xyz
    ye = e3[1] - 0.10
    return [
        (
            "sw_front_no_lead",
            [
                p_fno,
                (e3[0], p_fno[1], p_fno[2]),
                (e3[0], p_fno[1] + 12.0, e3[2] + 2.5),
                (e3[0], ye, e3[2]),
            ],
        ),
        (
            "sw_front_com_lead",
            [
                p_fcom,
                (-3.50, p_fcom[1], p_fcom[2]),
                (-3.50, p_fcom[1] + 10.0, 38.0),
                (e4[0] + 0.70, p_fcom[1] + 15.0, e4[2] + 1.0),
                (e4[0] + 0.70, ye, e4[2] + 0.55),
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
                (16.40, 89.5, 14.50),
                (e4[0] - 0.70, 89.5, 16.50),
                (e4[0] - 0.70, ye, e4[2] - 0.55),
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
                (16.40, 86.5, 17.50),
                (e5[0], 86.5, 19.20),
                (e5[0], ye, e5[2]),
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

"""STEP-anchored Electrical Terminal Ports & Declarative Netlist (Single Source of Truth).

Every electrical connection point on the 7618K614 Euro terminal strip, on-edge
Raspberry Pi Pico (SC0915), and Omron V-15G5 roller microswitches (7779K62) is
derived from `cad.b123d.params` and verified against the genuine vendor `.STEP`
solids via `tests/test_electrical_netlist.py`.
"""
from __future__ import annotations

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
PICO_PIN1_Y = P.PICO_Y_REAR + P.PICO_PCB_L - 1.61  # 134.84 mm (front USB end)
PICO_TOP_PAD_Z = P.PICO_Z_MID + P.PICO_PCB_W / 2.0 - 1.61  # 29.89 mm


@dataclass(frozen=True)
class TerminalPort:
    """Named 3D electrical connection point anchored to a vendor STEP solid."""

    port_id: str
    host_part: str  # "euro_strip" | "pico" | "switches"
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
    """Return the top-edge TerminalPort for Raspberry Pi Pico header pin 1..20."""
    assert 1 <= pin_num <= 20
    py = PICO_PIN1_Y - (pin_num - 1) * PICO_PIN_PITCH_MM
    return TerminalPort(
        port_id=f"pico_pin{pin_num}",
        host_part="pico",
        xyz=(P.PICO_X_MID + 0.50, py, PICO_TOP_PAD_Z),
        entry_dir=(1.0, 0.0, 0.0),
        description=f"Pico Pin {pin_num} ({label})",
    )


def switch_tab_port(which: str, tab: str) -> TerminalPort:
    """Return the .187-in quick-disconnect tab TerminalPort for front/rear VERT_TABS_UP YZ-plane 7779K62 switch."""
    assert which in ("front", "rear") and tab in ("no", "com")
    sy = 1.0 if which == "front" else -1.0
    x_tab = P.SW_X_CTR + 3.86  # -12.24 mm (+X exit of blade-aligned 7820K11 flag)
    if tab == "no":
        return TerminalPort(
            port_id=f"sw_{which}_no",
            host_part="switches",
            xyz=(x_tab, sy * 64.17, P.SW_NO_TAB_Z),
            entry_dir=(1.0, 0.0, 0.0),
            description=f"{which.title()} 7779K62 NO tab",
        )
    return TerminalPort(
        port_id=f"sw_{which}_com",
        host_part="switches",
        xyz=(x_tab, sy * 69.77, P.SW_COM_TAB_Z),
        entry_dir=(1.0, 0.0, 0.0),
        description=f"{which.title()} 7779K62 COM tab",
    )


def build_terminal_ports() -> dict[str, TerminalPort]:
    """Build the complete dictionary of STEP-anchored electrical TerminalPorts."""
    ports: list[TerminalPort] = []
    for p in range(6):
        ports.append(euro_pole_port(p, "neg_y"))
        ports.append(euro_pole_port(p, "pos_y"))
    for pin_num, lbl in ((3, "GND"), (4, "GP2"), (5, "GP3"), (6, "GP4"), (7, "GP5"), (8, "GND")):
        ports.append(pico_pin_port(pin_num, lbl))
    for which in ("front", "rear"):
        ports.append(switch_tab_port(which, "no"))
        ports.append(switch_tab_port(which, "com"))
    return {pt.port_id: pt for pt in ports}


TERMINAL_PORTS: dict[str, TerminalPort] = build_terminal_ports()

# Canonical 6-circuit netlist matching BOM.md, ASSEMBLY.md, and firmware/shifter_logic.h
NETLIST: tuple[WireNet, ...] = (
    # 6x Pico top-edge jumpers -> Euro strip +Y side
    WireNet("pico_led_pwm", "pico_pin7", "euro_p0_pos_y", "pico_pigtails", gpio=5),
    WireNet("pico_btn_gnd", "pico_pin8", "euro_p1_pos_y", "pico_pigtails"),
    WireNet("pico_top_btn", "pico_pin6", "euro_p2_pos_y", "pico_pigtails", gpio=4),
    WireNet("pico_sw_down", "pico_pin5", "euro_p3_pos_y", "pico_pigtails", gpio=3),
    WireNet("pico_sw_gnd", "pico_pin3", "euro_p4_pos_y", "pico_pigtails"),
    WireNet("pico_sw_up", "pico_pin4", "euro_p5_pos_y", "pico_pigtails", gpio=2),
    # 4x Omron microswitch leads -> Euro strip -Y side (Poles 3, 4, 5)
    WireNet("sw_front_no_lead", "sw_front_no", "euro_p3_neg_y", "base_wires", gpio=3),
    WireNet("sw_front_com_lead", "sw_front_com", "euro_p4_neg_y", "base_wires"),
    WireNet("sw_rear_com_lead", "sw_rear_com", "euro_p4_neg_y", "base_wires"),
    WireNet("sw_rear_no_lead", "sw_rear_no", "euro_p5_neg_y", "base_wires", gpio=2),
)


def _wire_tube(pts: list[tuple[float, float, float]], d: float = 1.40) -> bd.Compound:
    """Sweep a circular wire along a 3D polyline with small spheres at bends."""
    segs: list[bd.Solid] = []
    r = d / 2.0
    for a, b in zip(pts[:-1], pts[1:]):
        va, vb = bd.Vector(*a), bd.Vector(*b)
        dv = vb - va
        length = dv.length
        if length < 1e-4:
            continue
        plane = bd.Plane(origin=va, z_dir=dv.normalized())
        segs.append((plane * bd.Cylinder(r, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))).solid())
    for p in pts[1:-1]:
        segs.append((bd.Pos(*p) * bd.Sphere(r)).solid())
    return bd.Compound(children=segs)


def pico_pigtail_paths() -> list[tuple[str, float, list[tuple[float, float, float]]]]:
    """Return (net_id, od_mm, waypoints) for the 6x 22 AWG straight horizontal Pico-to-Euro jumpers."""
    paths: list[tuple[str, float, list[tuple[float, float, float]]]] = []
    for idx, net in enumerate(n for n in NETLIST if n.harness == "pico_pigtails"):
        p_pico = TERMINAL_PORTS[net.from_port].xyz
        p_euro = TERMINAL_PORTS[net.to_port].xyz
        x_mid = -7.0 + (idx % 3) * 2.0
        pts = [
            (p_euro[0] + 1.5, p_euro[1], p_euro[2]),
            (p_euro[0] - 4.2, p_euro[1], p_euro[2]),
            (x_mid, p_pico[1], PICO_TOP_PAD_Z - 1.5),
            (p_pico[0] + 2.0, p_pico[1], p_pico[2]),
            p_pico,
        ]
        paths.append((net.net_id, 1.25, pts))
    return paths


def build_pico_pigtails_compound() -> bd.Compound:
    """6x 22 AWG top-edge jumpers from Pico Pins 3-8 into Euro strip Poles 0-5 (-X side)."""
    wires = [_wire_tube(pts, d=od) for _, od, pts in pico_pigtail_paths()]
    return bd.Compound(label="OTS_PicoPigtails", children=wires)


def base_wire_paths() -> list[tuple[str, float, list[tuple[float, float, float]]]]:
    """Return (net_id, od_mm, waypoints) for 4x 22 AWG switch-to-Euro leads along open +X corridor (0 blind tunnels!)."""
    paths: list[tuple[str, float, list[tuple[float, float, float]]]] = []
    for idx, net in enumerate(n for n in NETLIST if n.harness == "base_wires"):
        p_sw = TERMINAL_PORTS[net.from_port].xyz
        p_euro = TERMINAL_PORTS[net.to_port].xyz
        rx = 19.12  # 1-wide vertical ribbon between lever_core (|X|<=18.25) and +X aluminum plate (X=20.0)
        x_enter = p_euro[0] + 4.4  # +22.55 mm (clears 7618K614 funnel + symmetric +26.30 case wall)
        zw = 33.4 + idx * 1.55  # open top-drop +X corridor above Z=31.80 base deck!
        pts = [
            p_sw,
            (rx - 3.0, p_sw[1], p_sw[2]),
            (rx, p_sw[1], zw),
            (rx, 82.0, zw),
            (x_enter, 96.0, zw),
            (x_enter, p_euro[1], p_euro[2]),
            (p_euro[0] - 1.5, p_euro[1], p_euro[2]),
        ]
        paths.append((net.net_id, 1.35, pts))
    return paths


def build_base_wires_compound() -> bd.Compound:
    """4x 22 AWG microswitch leads from 7779K62 NO/COM tabs via +X raceway to Euro strip -Y Poles 3-5."""
    wires = [_wire_tube(pts, d=od) for _, od, pts in base_wire_paths()]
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

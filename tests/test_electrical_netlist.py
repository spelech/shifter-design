"""Automated B-Rep verification for STEP-anchored electrical TerminalPorts & Netlist."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

bd = pytest.importorskip("build123d")
BRepExtrema_DistShapeShape = pytest.importorskip("OCP.BRepExtrema").BRepExtrema_DistShapeShape

from cad.b123d.electrical import NETLIST, TERMINAL_PORTS  # noqa: E402
from cad.b123d.vendor import vendor_pico, vendor_switches  # noqa: E402
from cad.b123d.vendor_aux import vendor_euro_strip  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent


def _min_distance_to_shape(pt: tuple[float, float, float], shape: bd.Shape) -> float:
    vtx = bd.Vertex(*pt)
    ext = BRepExtrema_DistShapeShape(vtx.wrapped, shape.wrapped)
    assert ext.IsDone(), f"BRepExtrema failed for point {pt}"
    return float(ext.Value())


def test_euro_strip_is_oriented_upright_with_screws_facing_up() -> None:
    """7618K614 Euro strip must sit upright (19.05 mm Z height, 18.29 mm Y wire-entry depth, screws on top)."""
    strip = vendor_euro_strip()
    bb = strip.bounding_box()
    assert abs(bb.size.X - 45.46) <= 0.25, f"Unexpected Euro strip length X={bb.size.X:.2f}"
    assert abs(bb.size.Y - 18.29) <= 0.25, f"Euro strip appears sideways: Y={bb.size.Y:.2f} (expected 18.29 mm)"
    assert abs(bb.size.Z - 19.05) <= 0.25, f"Euro strip height Z={bb.size.Z:.2f} (expected 19.05 mm)"


@pytest.mark.slow
def test_every_terminal_port_anchors_to_its_genuine_vendor_step_solid() -> None:
    """Every declared electrical TerminalPort must lie within 1.5 mm of its host vendor STEP geometry."""
    hosts = {
        "euro_strip": vendor_euro_strip(),
        "pico": vendor_pico(),
        "switches": vendor_switches(),
    }
    for port in TERMINAL_PORTS.values():
        dist = _min_distance_to_shape(port.xyz, hosts[port.host_part])
        assert dist <= 1.50, (
            f"TerminalPort {port.port_id!r} at {port.xyz} is {dist:.2f} mm away from "
            f"{port.host_part} STEP solid (floating terminal!)"
        )


def test_netlist_gpio_assignments_match_firmware_header() -> None:
    """Declarative CAD NETLIST GPIO pin numbers must stay in lockstep with firmware/shifter_logic.h."""
    hdr = (REPO_ROOT / "firmware" / "shifter_logic.h").read_text(encoding="utf-8")
    fw_pins = {
        name: int(val)
        for name, val in re.findall(r"#define\s+(SHIFTER_PIN_\w+)\s+(\d+)U?", hdr)
    }
    net_by_id = {n.net_id: n for n in NETLIST}
    assert net_by_id["pico_sw_up"].gpio == fw_pins["SHIFTER_PIN_UP"]
    assert net_by_id["pico_sw_down"].gpio == fw_pins["SHIFTER_PIN_DOWN"]
    assert net_by_id["pico_top_btn"].gpio == fw_pins["SHIFTER_PIN_TOP_BTN"]
    assert net_by_id["pico_led_pwm"].gpio == fw_pins["SHIFTER_PIN_LED_PWM"]
    # Every net endpoint must reference a valid declared TerminalPort
    for net in NETLIST:
        assert net.from_port in TERMINAL_PORTS, f"Unknown from_port {net.from_port!r} in {net.net_id}"
        assert net.to_port in TERMINAL_PORTS, f"Unknown to_port {net.to_port!r} in {net.net_id}"

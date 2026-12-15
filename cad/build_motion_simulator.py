#!/usr/bin/env python3
"""
Builds the self-contained interactive 3D WebGL Motion Simulator
(`cad/motion_simulator.html` & `cad/motion_simulator_hub/index.html`)
directly from the native `build123d` B-Rep geometry (zero OpenSCAD dependency).
"""
from __future__ import annotations

import base64
from concurrent.futures import ProcessPoolExecutor
import json
import os
import struct
import tempfile
import zlib
from pathlib import Path

import numpy as np

from cad.b123d.registry import export_named_stl

CAD_DIR = Path(__file__).resolve().parent
OUT_HTML = CAD_DIR / "motion_simulator.html"
VIEWER_DIR = CAD_DIR / "sim_viewer"

# (id, label, registry_name, is_printed, color, alpha, group, alpha_xray)
MESH_SPECS: list[tuple[str, str, str, bool, str, float, str, float]] = [
    ("simlab",          "Sim-Lab 40x80 Slot-8 Arm",          "ots_simlab",                 False, "#475569", 0.38, "rig",          0.16),
    ("tnuts",           "Free M8 Drop-In T-Nuts (6x)",       "ots_tnuts",                  False, "#EAB308", 1.00, "tnuts",        0.85),
    ("pillars",         "5537T951 Anodized Cheeks (2x)",     "ots_pillars",                False, "#E2E8F0", 0.94, "pillars",      0.20),
    ("base_core_rear",  "Modular Base Core Rear (37g)",      "base_core_rear",             True,  "#2563EB", 1.00, "fixed",        0.30),
    ("base_core_ctr",   "Modular Base Core Center (12g)",    "base_core_center",           True,  "#7C3AED", 1.00, "fixed",        0.30),
    ("base_core_front", "Modular Base Core Front (39g)",     "base_core_front",            True,  "#0891B2", 1.00, "fixed",        0.30),
    ("base_elec",       "Front Electronics Tray (Hinge Lugs)", "base_electronics",         True,  "#0D9488", 1.00, "fixed",        0.30),
    ("sw_cart_f",       "Front Switch Cartridge",            "switch_cartridge_front_asm", True,  "#D97706", 1.00, "fixed",        0.45),
    ("sw_cart_r",       "Rear Switch Cartridge",             "switch_cartridge_rear_asm",  True,  "#EA580C", 1.00, "fixed",        0.45),
    ("detent_insert",   "Top-Drop Bolt-In Detent Insert",    "detent_insert",              True,  "#F97316", 1.00, "cassette",     0.78),
    ("detent_washers",  "3x #10 SAE Grade-8 Washers",        "ots_detent_washers",         False, "#FACC15", 1.00, "cassette_w",   1.00),
    ("spring_pins",     "Hardened 3/8\" Steel Spring Pins",  "ots_spring_pins",            False, "#334155", 1.00, "fixed",        1.00),
    ("stop_bolts",      "2x 1/4\"-20 Steel Hard-Stop Bolts", "ots_stop_bolts",             False, "#F59E0B", 1.00, "fixed",        1.00),
    ("fixed_bolts",     "Rig & Main Pivot M8/5/16\" Bolts",  "ots_bolts",                  False, "#334155", 1.00, "fixed",        0.88),
    ("hinge_bolts",     "4x M3x16 Clamshell Hinge Bolts",    "ots_hinge_bolts",            False, "#FBBF24", 1.00, "fixed",        1.00),
    ("dovetail_bolts",  "2x M3x16 + Nuts (Elec Dovetail)",   "ots_dovetail_bolts",         False, "#F472B6", 1.00, "fixed",        1.00),
    ("detent_bolts",    "2x M3x8 + Nuts (Detent Insert)",    "ots_detent_bolts",           False, "#FB923C", 1.00, "cassette",     1.00),
    ("switch_bolts",    "4x M3x16 + Nuts (Omron Switches)",  "ots_switch_bolts",           False, "#34D399", 1.00, "fixed",        1.00),
    ("euro_bolts",      "2x M3x20 + Nuts (Euro Strip)",      "ots_euro_bolts",             False, "#A78BFA", 1.00, "fixed",        1.00),
    ("sw_base",         "Omron V-15G5 Switch Bodies & Flags", "ots_switches",              False, "#18181B", 1.00, "fixed",        1.00),
    ("sw_roller_f",     "Front Switch Hinged Roller Lever",  "ots_sw_roller_f",            False, "#CBD5E1", 1.00, "sw_roller_f",  1.00),
    ("sw_roller_r",     "Rear Switch Hinged Roller Lever",   "ots_sw_roller_r",            False, "#CBD5E1", 1.00, "sw_roller_r",  1.00),
    ("raceway_wires",   "22AWG Base Switch Leads",           "ots_base_wires",             False, "#38BDF8", 1.00, "fixed",        1.00),
    ("wagos",           "7618K614 6-Circuit Euro Strip",     "ots_wagos",                  False, "#F1F5F9", 1.00, "fixed",        0.95),
    ("pico_pigtails",   "22AWG Top-Edge Pico Jumpers",       "ots_pico_pigtails",          False, "#FACC15", 1.00, "fixed",        1.00),
    ("pico_screws",     "2x M3x8 Horizontal Pico Keepers",   "ots_pico_screws",            False, "#334155", 1.00, "fixed",        1.00),
    ("usb_cable",       "Micro-USB Straight Cable",          "ots_usb_cable",              False, "#18181B", 1.00, "fixed",        1.00),
    ("pico",            "On-Edge Raspberry Pi Pico",         "ots_pico",                   False, "#16A34A", 1.00, "fixed",        0.95),
    ("lever_core",      "Rocker Core (Pinch Collar + Cam)",  "lever_core",                 True,  "#06B6D4", 1.00, "lever",        0.44),
    ("yoke_plates",     "Anodized Aluminum Spine Bar",       "ots_yoke",                   False, "#94A3B8", 0.95, "plate_lever",  0.34),
    ("plunger_body",    "5/8\"-11 Steel/440C Ball Plunger",  "ots_plunger_body",           False, "#CBD5E1", 1.00, "lever",        1.00),
    ("plunger_ball",    "Ø3/8\" 440C Hardened Ball",         "ots_plunger_ball",           False, "#F8FAFC", 1.00, "ball",         1.00),
    ("couplings",       "Brass 1/4\" NPTF Hex Couplings",    "ots_couplings",              False, "#D97706", 1.00, "lever",        0.96),
    ("stick",           "1/4\" NPTx6\" 304SS Pipe Shaft",    "ots_stick",                  False, "#E2E8F0", 1.00, "shaft",        0.30),
    ("wire_harness",    "20AWG Internal Stick Conduit Pair", "ots_wire_harness",           False, "#EF4444", 1.00, "wires",        1.00),
    ("bearings",        "Flanged Bronze Bushings (2x)",      "ots_bearings",               False, "#C88A3B", 1.00, "lever",        0.95),
    ("yoke_bolts",      "1/4\"-20 Spine Clamp Bolts",        "ots_yoke_bolts",             False, "#334155", 1.00, "lever",        0.90),
    ("knob",            "Clean Barrel Knob (1/4\" NPT)",     "knob",                       True,  "#EF4444", 1.00, "knob",         0.38),
    ("btn_bezel",       "19mm Flush Stainless Switch",       "ots_btn_bezel",              False, "#CBD5E1", 1.00, "btn_body",     0.92),
    ("btn_cap",         "Momentary Thumb Cap",               "ots_btn_cap",                False, "#38BDF8", 1.00, "btn_cap",      1.00),
    ("case_rear",       "Hinged Clamshell Rear Half",        "case_rear",                  True,  "#1E293B", 1.00, "case_rear",    0.22),
    ("case_front",      "Hinged Clamshell Front Fastback",   "case_front",                 True,  "#1E3A5F", 1.00, "case_front",   0.22),
]


def load_stl_tris(p: Path) -> np.ndarray:
    data = p.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
    arr = np.frombuffer(data, dtype=dt, count=n, offset=84)
    return np.stack([arr["v0"], arr["v1"], arr["v2"]], axis=1).astype(np.float32)


def _export_sim_mesh(spec: tuple[str, str, str, bool, str, float, str, float]) -> tuple[dict, bytes]:
    mid, label, reg_name, _is_printed, color, alpha, group, alpha_xray = spec
    with tempfile.TemporaryDirectory() as td:
        stl_p = Path(td) / f"{mid}.stl"
        export_named_stl(reg_name, stl_p, is_printed=False)
        tris = load_stl_tris(stl_p)
    q = np.round(tris.reshape(-1, 3) * 50.0).astype(np.int16)
    uniq, inv = np.unique(q, axis=0, return_inverse=True)
    inv16 = inv.astype(np.uint16)
    chunk = struct.pack("<II", len(uniq), len(tris)) + uniq.tobytes() + inv16.tobytes()
    meta_item = {
        "id": mid,
        "label": label,
        "printed": _is_printed,
        "color": color,
        "alpha": alpha,
        "alphaXray": alpha_xray,
        "group": group,
        "nv": int(len(uniq)),
        "nt": int(len(tris)),
    }
    return meta_item, chunk


def export_meshes() -> tuple[list[dict], str]:
    blob = bytearray()
    meta = []
    workers = min(8, os.cpu_count() or 4)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for meta_item, chunk in pool.map(_export_sim_mesh, MESH_SPECS):
            blob.extend(chunk)
            meta.append(meta_item)
            print(f"Packed {meta_item['id']:16s}: {meta_item['nt']:5d} tris, {meta_item['nv']:5d} verts")

    comp = zlib.compress(bytes(blob), level=9)
    b64 = base64.b64encode(comp).decode("ascii")
    print(f"Compressed geometry blob: {len(blob)//1024} KB -> {len(comp)//1024} KB zlib -> {len(b64)//1024} KB base64")
    return meta, b64


def render_simulator_html(meta: list[dict], geom_b64: str) -> str:
    tpl = (VIEWER_DIR / "template.html").read_text(encoding="utf-8")
    kin_js = (VIEWER_DIR / "sim_kinematics.js").read_text(encoding="utf-8")
    ctrl_js = (VIEWER_DIR / "sim_controls.js").read_text(encoding="utf-8")
    loop_js = (VIEWER_DIR / "sim_render_loop.js").read_text(encoding="utf-8")
    return (
        tpl.replace("__META_JSON__", json.dumps(meta))
        .replace("__GEOM_B64__", geom_b64)
        .replace("// __SIM_KINEMATICS_JS__", kin_js)
        .replace("// __SIM_CONTROLS_JS__", ctrl_js)
        .replace("// __SIM_RENDER_LOOP_JS__", loop_js)
    )


HUB_CSS = """
<style>
  html, body { background: #0b1120; color: #e2e8f0; padding: 18px 20px 28px; }
  .hub-hdr {
    max-width: 1240px; margin: 0 auto 14px; display: flex; justify-content: space-between; align-items: baseline;
    gap: 12px; flex-wrap: wrap; border-bottom: 1px solid rgba(148, 163, 184, 0.18); padding-bottom: 10px;
  }
  .hub-hdr h1 { margin: 0; font-size: 18px; font-weight: 700; letter-spacing: -0.01em; color: #f8fafc; }
  .hub-hdr span { font-size: 12px; color: #94a3b8; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
  .sim-root {
    max-width: 1240px; margin: 0 auto; display: grid;
    grid-template-columns: minmax(0, 1.35fr) minmax(370px, 1fr);
    grid-template-areas: "view ctrl" "view chart"; gap: 14px; align-items: start;
  }
  .viewport-wrap { grid-area: view; }
  .controls-grid { grid-area: ctrl; }
  .sim-root > .panel:last-child { grid-area: chart; }
  #glCanvas { height: 620px; }
  @media (max-width: 960px) {
    .sim-root { grid-template-columns: 1fr; grid-template-areas: "view" "ctrl" "chart"; }
    #glCanvas { height: 430px; }
  }
</style>
"""


def main() -> None:
    meta, b64 = export_meshes()
    html = render_simulator_html(meta, b64)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")

    hub_dir = CAD_DIR / "motion_simulator_hub"
    hub_dir.mkdir(parents=True, exist_ok=True)
    hub_hdr = (
        '<div class="hub-hdr">'
        '<h1>Sequential Sim Shifter &mdash; Interactive 3D Kinematics &amp; Force Explorer</h1>'
        '<span>All-Metal Load Path &middot; Ball-Plunger Steel Detent &middot; Chrome-Silicon Die-Spring Centering</span>'
        '</div>'
    )
    hub_html = html.replace("</head>", HUB_CSS + "\n</head>").replace('<div class="sim-root">', hub_hdr + '\n<div class="sim-root">', 1)
    hub_index = hub_dir / "index.html"
    hub_index.write_text(hub_html, encoding="utf-8")
    print(f"Wrote {hub_index} ({hub_index.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

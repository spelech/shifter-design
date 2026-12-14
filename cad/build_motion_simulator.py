#!/usr/bin/env python3
"""
Builds a self-contained interactive 3D WebGL + Motorsport Protective Case Sleeve (`Opaque` / `X-Ray` / `Lifted Off`)
+ Real-Time Deforming +X Wire Loop + Curved 3-Pocket (#10 Grade-8) Force Curve + WebAudio "CLACK"
motion simulator (`cad/motion_simulator.html` & `cad/motion_simulator_hub/index.html`)
directly from the OpenSCAD v6.0 Enclosed geometry in `sequential_shifter.scad`.
"""
from __future__ import annotations

import base64
from concurrent.futures import ProcessPoolExecutor
import json
import os
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path
import numpy as np

from cad.openscad_cli import openscad_cmd

CAD_DIR = Path(__file__).resolve().parent
SCAD_FILE = CAD_DIR / "sequential_shifter.scad"
OUT_HTML = CAD_DIR / "motion_simulator.html"

PLUNGER_BODY_SCAD = """
union() {
    difference() {
        translate([0, 0, 5.35]) cylinder(d=15.875, h=25.00);
        translate([-9.0, -0.80, 28.65]) cube([18.0, 1.60, 2.00]);
    }
    translate([0, 0, 21.05]) cylinder(d=27.51, h=9.83, $fn=6);
}
"""

BTN_BEZEL_SCAD = """
union() {
    translate([0, 0, 260.2]) cylinder(d=18.8, h=21.0);
    translate([0, 0, 281.2]) cylinder(d1=22.0, d2=21.4, h=1.8);
    for (a = btn_term_ang)
        rotate([0, 0, a]) translate([btn_term_r - 0.25, -1.40, 254.0]) cube([0.50, 2.80, 6.2]);
}
"""

BTN_CAP_SCAD = """
translate([0, 0, 281.4]) cylinder(d=14.8, h=2.0);
"""

SW_BODY_ONLY_SCAD = """
for (sy = [-1, 1]) {
    yc = sy * sw_y;
    translate([sw_x_off - sw_len/2, yc - sw_w/2, sw_z_bot]) cube([sw_len, sw_w, sw_h]);
    for (tz = sw_tab_z)
        translate([sw_tab_x0, yc - 2.375, tz - 0.38]) cube([10.00, 4.75, 0.76]);
    translate([-2.35, yc - 3.86, sw_z_bot - 2.64]) cube([0.76, 7.72, 2.64]);
    translate([-2.35, yc - 2.375, sw_z_bot - 2.64]) cube([10.00, 4.75, 0.76]);
    translate([0, yc, sw_com_z])    flag_7820K11(sy, sw_com_flag_mouth);
    translate([0, yc, sw_tab_z[0]]) flag_7820K11(sy, sw_flag_mouth);
}
"""

def _sw_roller_scad(sy: int) -> str:
    return f"""
    yc = ({sy}) * sw_y;
    hull() {{
        translate([sw_x_off - 0.60, yc - 3.04, sw_z_bot + sw_h]) cube([3.40, 6.08, 0.80]);
        translate([sw_roller_x - 0.60, yc - 3.04, sw_roller_z - 0.40]) cube([1.20, 6.08, 0.80]);
    }}
    translate([sw_roller_x, yc, sw_roller_z]) rotate([90, 0, 0]) cylinder(d=sw_roller_d, h=4.80, center=true);
    """

MESH_SPECS = [
    ("simlab",          "Sim-Lab 40x80 Slot-8 Arm",          "ots_simlab();",                  "#475569", 0.38, "rig",          0.16),
    ("tnuts",           "Free M8 Drop-In T-Nuts (6x)",       "ots_tnuts();",                   "#EAB308", 1.00, "tnuts",        0.85),
    ("pillars",         "5537T951 Anodized Cheeks (2x)",     "ots_pillars();",                 "#E2E8F0", 0.94, "pillars",      0.20),

    ("base_core_rear",  "Modular Base Core Rear (37g)",       "part_base_core_rear();",         "#2563EB", 1.00, "fixed",        0.30),
    ("base_core_ctr",   "Modular Base Core Center (12g)",     "part_base_core_center();",       "#7C3AED", 1.00, "fixed",        0.30),
    ("base_core_front", "Modular Base Core Front (39g)",      "part_base_core_front();",        "#0891B2", 1.00, "fixed",        0.30),
    ("base_elec",       "Front Electronics Tray (Hinge Lugs)","part_base_electronics();",       "#0D9488", 1.00, "fixed",        0.30),
    ("sw_cart_f",       "Front Switch Cartridge",             "part_switch_cartridge(1, for_print=false);",  "#D97706", 1.00, "fixed", 0.45),
    ("sw_cart_r",       "Rear Switch Cartridge",              "part_switch_cartridge(-1, for_print=false);", "#EA580C", 1.00, "fixed", 0.45),
    ("detent_insert",   "Top-Drop Bolt-In Detent Insert",    "part_detent_insert();",          "#F97316", 1.00, "cassette",     0.78),
    ("detent_washers",  "3x #10 SAE Grade-8 Washers",        "ots_detent_washers();",          "#FACC15", 1.00, "cassette_w",   1.00),
    ("spring_pins",     "Hardened 3/8\" Steel Spring Pins",  "ots_spring_pins();",             "#334155", 1.00, "fixed",        1.00),
    ("stop_bolts",      "2x 1/4\"-20 Steel Hard-Stop Bolts", "ots_stop_bolts();",              "#F59E0B", 1.00, "fixed",        1.00),
    ("fixed_bolts",     "Rig, Shoulder Pivot & M3 SHCS",     "ots_bolts();",                   "#334155", 1.00, "fixed",        0.88),
    ("sw_base",         "Omron V-15G5 Switch Bodies & Flags",SW_BODY_ONLY_SCAD,                "#18181B", 1.00, "fixed",        1.00),
    ("sw_roller_f",     "Front Switch Hinged Roller Lever",  _sw_roller_scad(1),               "#CBD5E1", 1.00, "sw_roller_f",  1.00),
    ("sw_roller_r",     "Rear Switch Hinged Roller Lever",   _sw_roller_scad(-1),              "#CBD5E1", 1.00, "sw_roller_r",  1.00),
    ("raceway_wires",   "22AWG Base Switch Leads",           "ots_base_wires();",              "#38BDF8", 1.00, "fixed",        1.00),
    ("wagos",           "7618K614 6-Circuit Euro Strip",     "ots_wagos();",                   "#F1F5F9", 1.00, "fixed",        0.95),
    ("pico_pigtails",   "22AWG Top-Edge Pico Jumpers",       "ots_pico_pigtails();",           "#FACC15", 1.00, "fixed",        1.00),
    ("pico_screws",     "4x M2x5 Horizontal Pico Screws",    "ots_pico_screws();",             "#334155", 1.00, "fixed",        1.00),
    ("usb_cable",       "90-deg Micro-USB Cable",            "ots_usb_cable();",               "#18181B", 1.00, "fixed",        1.00),
    ("pico",            "On-Edge Raspberry Pi Pico",         "ots_pico();",                    "#16A34A", 1.00, "fixed",        0.95),

    ("lever_core",      "Rocker Core (Pinch Collar + Cam)",  "part_lever_core();",             "#06B6D4", 1.00, "lever",        0.44),
    ("yoke_plates",     "Anodized Aluminum Spine Bar",       "ots_yoke();",                    "#94A3B8", 0.95, "plate_lever",  0.34),
    ("plunger_body",    "5/8\"-11 Steel/440C Ball Plunger",  PLUNGER_BODY_SCAD,               "#CBD5E1", 1.00, "lever",        1.00),
    ("plunger_ball",    "Ø3/8\" 440C Hardened Ball",         "sphere(d=9.525, $fn=28);",       "#F8FAFC", 1.00, "ball",         1.00),
    ("couplings",       "Brass 1/4\" NPTF Hex Couplings",    "ots_couplings();",               "#D97706", 1.00, "lever",        0.96),
    ("stick",           "1/4\" NPTx6\" 304SS Pipe Shaft",    "ots_stick();",                   "#E2E8F0", 1.00, "shaft",        0.30),
    ("wire_harness",    "20AWG Internal Stick Conduit Pair", "ots_wire_harness();",            "#EF4444", 1.00, "wires",        1.00),
    ("bearings",        "Flanged Bronze Bushings (2x)",      "ots_bearings();",                "#C88A3B", 1.00, "lever",        0.95),
    ("yoke_bolts",      "1/4\"-20 Spine Clamp Bolts",        "ots_yoke_bolts();",              "#334155", 1.00, "lever",        0.90),
    ("knob",            "Clean Barrel Knob (1/4\" NPT)",     "part_knob();",                   "#EF4444", 1.00, "knob",         0.38),
    ("btn_bezel",       "19mm Flush Stainless Switch",       BTN_BEZEL_SCAD,                   "#CBD5E1", 1.00, "btn_body",     0.92),
    ("btn_cap",         "Momentary Thumb Cap",               BTN_CAP_SCAD,                     "#38BDF8", 1.00, "btn_cap",      1.00),

    # 2-Piece Hinged Fore/Aft Conforming Clamshell (rendered last in translucent mode so internal mechanism glows cleanly!)
    ("case_rear",       "Hinged Clamshell Rear Half",        "part_case_rear();",              "#1E293B", 1.00, "case_rear",    0.22),
    ("case_front",      "Hinged Clamshell Front Fastback",   "part_case_front();",             "#1E3A5F", 1.00, "case_front",   0.22),
]


def load_stl_tris(p: Path) -> np.ndarray:
    data = p.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
    arr = np.frombuffer(data, dtype=dt, count=n, offset=84)
    return np.stack([arr["v0"], arr["v1"], arr["v2"]], axis=1).astype(np.float32)


def _export_sim_mesh(spec: tuple[str, str, str, str, float, str, float]) -> tuple[dict, bytes]:
    mid, label, expr, color, alpha, group, alpha_xray = spec
    with tempfile.TemporaryDirectory() as td:
        scad_p = Path(td) / f"{mid}.scad"
        stl_p = Path(td) / f"{mid}.stl"
        scad_p.write_text(f"include <{SCAD_FILE}>\n{expr}\n")
        res = subprocess.run(
            openscad_cmd("--export-format", "binstl", "-D", 'part_select="none"', "-D", "$fn=28", "-o", str(stl_p), str(scad_p)),
            capture_output=True, text=True
        )
        if res.returncode != 0 or not stl_p.exists():
            raise RuntimeError(f"OpenSCAD failed on {mid}: {res.stderr}")
        tris = load_stl_tris(stl_p)
    q = np.round(tris.reshape(-1, 3) * 50.0).astype(np.int16)
    uniq, inv = np.unique(q, axis=0, return_inverse=True)
    inv16 = inv.astype(np.uint16)
    chunk = struct.pack("<II", len(uniq), len(tris)) + uniq.tobytes() + inv16.tobytes()
    meta_item = {
        "id": mid,
        "label": label,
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


VIEWER_DIR = CAD_DIR / "sim_viewer"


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

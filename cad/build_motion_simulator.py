#!/usr/bin/env python3
"""
Builds a self-contained interactive 3D WebGL + Motorsport Protective Case Sleeve (`Opaque` / `X-Ray` / `Lifted Off`)
+ Real-Time Deforming +X Wire Loop + Curved 3-Pocket (#10 Grade-8) Force Curve + WebAudio "CLACK"
motion simulator (`cad/motion_simulator.html` & `cad/motion_simulator_hub/index.html`)
directly from the OpenSCAD v6.0 Enclosed geometry in `sequential_shifter.scad`.
"""
from __future__ import annotations

import base64
import json
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path
import numpy as np

CAD_DIR = Path(__file__).resolve().parent
SCAD_FILE = CAD_DIR / "sequential_shifter.scad"
OUT_HTML = CAD_DIR / "motion_simulator.html"

PLUNGER_BODY_SCAD = """
union() {
    translate([0, 0, 4.85]) cylinder(d=15.88, h=25.0);
    translate([0, 0, 21.5]) cylinder(d=27.2, h=9.53, $fn=6);
    translate([0, 0,  9.5]) cylinder(d=27.2, h=6.8, $fn=6);
}
"""

BTN_BEZEL_SCAD = """
union() {
    translate([0, 0, 250.2]) cylinder(d=18.8, h=21.0);
    translate([0, 0, 271.2]) cylinder(d1=22.0, d2=21.4, h=1.8);
}
"""

BTN_CAP_SCAD = """
translate([0, 0, 271.4]) cylinder(d=14.8, h=2.0);
"""

BASE_RACEWAY_WIRES_SCAD = """
union() {
    wire_polyline([[10.2, 58.6, 18.8],[15.0, 57.5, 13.5],[15.0, 53.0, 4.2],[15.0,-74.0, 4.2],[ 9.5,-76.5, 18.0]], d=2.15);
    wire_polyline([[10.2,-58.6, 18.8],[15.0,-59.5, 13.5],[15.0,-63.0, 7.2],[15.0,-74.0, 7.2],[ 9.5,-76.5, 26.0]], d=2.15);
}
"""

MESH_SPECS = [
    ("simlab",          "Sim-Lab 40x80 Slot-8 Arm",          "ots_simlab();",                  "#475569", 0.38, "rig",          0.16),
    ("tnuts",           "Free M8 Drop-In T-Nuts (6x)",       "ots_tnuts();",                   "#EAB308", 1.00, "tnuts",        0.85),
    ("pillars",         "5537T951 Anodized Cheeks (2x)",     "ots_pillars();",                 "#E2E8F0", 0.94, "pillars",      0.20),

    ("base_tray",       "Unified Base + Stop Pedestals",     "part_base_tray();",              "#2563EB", 1.00, "fixed",        0.30),
    ("detent_cassette", "Curved R=56mm 3-Pocket Cassette",   "part_detent_cassette();",        "#F97316", 1.00, "cassette",     0.78),
    ("detent_washers",  "3x #10 SAE Grade-8 Washers",        "ots_detent_washers();",          "#FACC15", 1.00, "cassette_w",   1.00),
    ("bearing_sleeve",  "Stepped Pivot Sleeves (2x)",        "part_bearing_sleeve();",         "#14B8A6", 1.00, "fixed",        0.90),
    ("spring_pins",     "91259A617 3/8\" Steel Spring Pins", "ots_spring_pins();",             "#334155", 1.00, "fixed",        1.00),
    ("stop_bolts",      "2x 1/4\"-20 Steel Hard-Stop Bolts", "ots_stop_bolts();",              "#F59E0B", 1.00, "fixed",        1.00),
    ("fixed_bolts",     "Free M8x16 Rig & Pivot Bolts",      "ots_bolts();",                   "#334155", 1.00, "fixed",        0.88),
    ("sw_base",         "7779K62 Omron Roller Switches (2x)","ots_sw_base();",                 "#18181B", 1.00, "fixed",        1.00),
    ("raceway_wires",   "20AWG +X Switch Raceway Trunk",     BASE_RACEWAY_WIRES_SCAD,          "#38BDF8", 1.00, "fixed",        1.00),
    ("pico",            "Raspberry Pi Pico",                 "ots_pico();",                    "#16A34A", 1.00, "fixed",        0.95),

    ("lever_core",      "Rocker Core (Dwell Cam + +X Wire)", "part_lever_core();",             "#06B6D4", 1.00, "lever",        0.44),
    ("yoke_plates",     "47065T259 7/8\"x4\" Anodized Spine","ots_yoke();",                    "#94A3B8", 0.95, "plate_lever",  0.34),
    ("plunger_body",    "3408A87 5/8\"-11 Steel/440C Plunger",PLUNGER_BODY_SCAD,               "#CBD5E1", 1.00, "lever",        1.00),
    ("plunger_ball",    "Ø3/8\" 440C Hardened Ball",         "sphere(d=9.525, $fn=28);",       "#F8FAFC", 1.00, "ball",         1.00),
    ("couplings",       "50785K92 Brass 1/4\" NPTF Hex (2x)","ots_couplings();",               "#D97706", 1.00, "lever",        0.96),
    ("stick",           "4830K138 1/4\" NPTx6\" 304SS Shaft","ots_stick();",                   "#E2E8F0", 1.00, "shaft",        0.30),
    ("wire_harness",    "20AWG Internal Stick Conduit Pair", "ots_wire_harness();",            "#EF4444", 1.00, "wires",        1.00),
    ("bearings",        "User 608-2RS Bearings (2x)",        "ots_bearings();",                "#64748B", 1.00, "lever",        0.90),
    ("yoke_bolts",      "1/4\"-20 Spine Clamp Bolts",        "ots_yoke_bolts();",              "#334155", 1.00, "lever",        0.90),
    ("knob",            "Clean Barrel Knob (1/4\" NPT)",     "part_knob();",                   "#EF4444", 1.00, "knob",         0.38),
    ("btn_bezel",       "19mm Flush Stainless Switch",       BTN_BEZEL_SCAD,                   "#CBD5E1", 1.00, "btn_body",     0.92),
    ("btn_cap",         "Momentary Thumb Cap",               BTN_CAP_SCAD,                     "#38BDF8", 1.00, "btn_cap",      1.00),

    # Motorsport Protective Case Sleeve (rendered last in translucent mode so internal mechanism glows cleanly!)
    ("case_sleeve",     "1-Pc Motorsport Case Sleeve",       "part_case_sleeve();",            "#1E293B", 1.00, "case_sleeve",  0.22),
]


def load_stl_tris(p: Path) -> np.ndarray:
    data = p.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
    arr = np.frombuffer(data, dtype=dt, count=n, offset=84)
    return np.stack([arr["v0"], arr["v1"], arr["v2"]], axis=1).astype(np.float32)


def export_meshes() -> tuple[list[dict], str]:
    blob = bytearray()
    meta = []
    with tempfile.TemporaryDirectory() as td:
        for mid, label, expr, color, alpha, group, alpha_xray in MESH_SPECS:
            scad_p = Path(td) / f"{mid}.scad"
            stl_p = Path(td) / f"{mid}.stl"
            scad_p.write_text(f"include <{SCAD_FILE}>\n{expr}\n")
            res = subprocess.run(
                ["openscad", "--export-format", "binstl", "-D", 'part_select="none"', "-D", "$fn=28", "-o", str(stl_p), str(scad_p)],
                capture_output=True, text=True
            )
            if res.returncode != 0 or not stl_p.exists():
                raise RuntimeError(f"OpenSCAD failed on {mid}: {res.stderr}")
            tris = load_stl_tris(stl_p)
            q = np.round(tris.reshape(-1, 3) * 50.0).astype(np.int16)
            uniq, inv = np.unique(q, axis=0, return_inverse=True)
            inv16 = inv.astype(np.uint16)
            blob.extend(struct.pack("<II", len(uniq), len(tris)))
            blob.extend(uniq.tobytes())
            blob.extend(inv16.tobytes())
            meta.append({
                "id": mid,
                "label": label,
                "color": color,
                "alpha": alpha,
                "alphaXray": alpha_xray,
                "group": group,
                "nv": int(len(uniq)),
                "nt": int(len(tris)),
            })
            print(f"Packed {mid:16s}: {len(tris):5d} tris, {len(uniq):5d} verts")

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
        '<h1>Sequential Sim Shifter v6.4 &mdash; Brass 1/4&quot; NPTF Hex Couplings + 3/8&quot; Steel Spring Pins + All-Metal Stops</h1>'
        '<span>50785K92 ($2.17 MSRP) Brass Shaft/Knob Couplings &middot; 91259A617 ($3.38 MSRP) 3/8&quot; Ground Shoulder Pins &middot; $84.88 Core Kit MSRP</span>'
        '</div>'
    )
    hub_html = html.replace("</head>", HUB_CSS + "\n</head>").replace('<div class="sim-root">', hub_hdr + '\n<div class="sim-root">', 1)
    hub_index = hub_dir / "index.html"
    hub_index.write_text(hub_html, encoding="utf-8")
    print(f"Wrote {hub_index} ({hub_index.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

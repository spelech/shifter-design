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


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sequential Sim Shifter v6.2 (All-Metal Steel Bolt Hard Stops + Constant-Dwell Switch Cams &middot; 6 Printed Parts) — Simulator</title>
<style>
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0;
    color: var(--foreground, #e2e8f0);
    font-family: var(--font-sans, Inter, ui-sans-serif, system-ui, -apple-system, sans-serif);
    font-size: 13px; line-height: 1.4;
  }
  .sim-root { width: 100%; max-width: 728px; display: flex; flex-direction: column; gap: 10px; }
  .panel {
    background: var(--card, #162033);
    border: 1px solid var(--border, rgba(148, 163, 184, 0.22));
    border-radius: var(--radius, 10px);
    padding: 15px;
  }
  .viewport-wrap {
    position: relative; padding: 0; overflow: hidden;
    background: radial-gradient(circle at 32% 24%, color-mix(in srgb, var(--primary, #38bdf8) 12%, var(--card, #162033)), var(--card, #162033) 72%);
  }
  #glCanvas { display: block; width: 100%; height: 420px; cursor: grab; touch-action: none; }
  #glCanvas:active { cursor: grabbing; }
  .hud-top { position: absolute; top: 10px; left: 10px; right: 10px; display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; pointer-events: none; }
  .hud-chips { display: flex; flex-wrap: wrap; gap: 6px; pointer-events: auto; }
  .btn-chip {
    appearance: none; border: 1px solid var(--border, rgba(148,163,184,0.28));
    background: rgba(15, 23, 42, 0.82); color: #e2e8f0; border-radius: 7px;
    padding: 4px 9px; font-size: 11px; font-weight: 600; cursor: pointer; backdrop-filter: blur(6px);
  }
  .btn-chip:hover { border-color: #38bdf8; }
  .btn-chip.active { background: #0284c7; color: #f8fafc; border-color: #38bdf8; }
  .hud-bottom { position: absolute; left: 10px; right: 10px; bottom: 10px; display: flex; justify-content: space-between; align-items: center; gap: 8px; pointer-events: none; }
  .hud-hint { font-size: 11px; color: #94a3b8; background: rgba(15, 23, 42, 0.82); border: 1px solid rgba(148,163,184,0.22); border-radius: 6px; padding: 3px 8px; backdrop-filter: blur(6px); }
  .badge-state { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 999px; border: 1px solid rgba(148,163,184,0.28); background: rgba(15, 23, 42, 0.88); backdrop-filter: blur(6px); }
  .badge-state.locked { border-color: #f59e0b; color: #fbbf24; }
  .badge-state.reverse { border-color: #ef4444; color: #f87171; }
  .badge-state.active-gear { border-color: #22c55e; color: #4ade80; }
  .controls-grid { display: grid; grid-template-columns: 1fr; gap: 11px; }
  .transport-row { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }
  .btn-group { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .btn { appearance: none; border: 1px solid rgba(148,163,184,0.26); background: #1e293b; color: #e2e8f0; border-radius: 7px; padding: 6px 10px; font-size: 12px; font-weight: 600; cursor: pointer; }
  .btn:hover { border-color: #38bdf8; }
  .btn.primary { background: #0284c7; color: #f8fafc; border-color: #38bdf8; }
  .btn.btn-hold.active { background: #dc2626; border-color: #f87171; color: #fff; }
  .sliders-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 11px; }
  .slider-box { display: flex; flex-direction: column; gap: 4px; }
  .slider-head { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; font-size: 12px; font-weight: 600; }
  .mono-val { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; color: #38bdf8; }
  input[type="range"] { width: 100%; accent-color: #38bdf8; cursor: pointer; }
  .select-inline { background: #1e293b; color: #e2e8f0; border: 1px solid rgba(148,163,184,0.26); border-radius: 6px; padding: 4px 8px; font-size: 11px; width: 100%; }
  .telemetry-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(135px, 1fr)); gap: 8px; }
  .stat-cell { background: #1e293b; border: 1px solid rgba(148,163,184,0.2); border-radius: 8px; padding: 7px 10px; }
  .stat-label { font-size: 10px; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8; }
  .stat-value { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px; font-weight: 700; margin-top: 2px; }
  .switches-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
  .sw-pill { display: flex; align-items: center; justify-content: space-between; padding: 7px 10px; border-radius: 8px; border: 1px solid rgba(148,163,184,0.22); background: #1e293b; font-size: 11px; font-weight: 600; }
  .sw-dot { width: 9px; height: 9px; border-radius: 50%; background: #64748b; opacity: 0.45; }
  .sw-pill.on { border-color: #22c55e; }
  .sw-pill.on .sw-dot { background: #22c55e; opacity: 1; box-shadow: 0 0 8px #22c55e; }
  .sw-pill.rev.on { border-color: #ef4444; }
  .sw-pill.rev.on .sw-dot { background: #ef4444; box-shadow: 0 0 8px #ef4444; }
  .chart-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; gap: 8px; flex-wrap: wrap; }
  .chart-title { font-size: 12px; font-weight: 700; }
  .chart-legend { display: flex; gap: 12px; font-size: 10.5px; color: #94a3b8; margin-bottom: 4px; flex-wrap: wrap; }
  #forceCanvas { display: block; width: 100%; height: 180px; }
</style>
</head>
<body>
<div class="sim-root">
  <div class="panel viewport-wrap">
    <canvas id="glCanvas"></canvas>
    <div class="hud-top">
      <div class="hud-chips">
        <button class="btn-chip active" data-cam="iso">Iso Case</button>
        <button class="btn-chip" data-cam="pivot">+X Protected Loop</button>
        <button class="btn-chip" data-cam="rear">Rear USB &amp; Pico</button>
        <button class="btn-chip" data-cam="button">Top Button</button>
        <button class="btn-chip" data-cam="detent">Front Cassette</button>
      </div>
      <div class="hud-chips">
        <button class="btn-chip active" id="btnCaseMode">Case: Solid</button>
        <button class="btn-chip" id="btnXray">X-Ray Internals</button>
        <button class="btn-chip" id="btnCassette">Pull Cassette</button>
        <button class="btn-chip" id="btnExplode">Exploded</button>
        <button class="btn-chip active" id="btnSound">&#128266; Clack</button>
      </div>
    </div>
    <div class="hud-bottom">
      <div class="hud-hint">Drag: Orbit &middot; Shift+Drag / Right-Drag: Pan &middot; Wheel: Zoom</div>
      <div class="badge-state" id="gearBadge">CENTER LOCKED (0.0&deg;)</div>
    </div>
  </div>

  <div class="panel controls-grid">
    <div class="transport-row">
      <div class="btn-group">
        <button class="btn primary" id="btnPlay">Pause Cycle</button>
        <button class="btn" data-pose="-12.94,0">Upshift (-12.9&deg;)</button>
        <button class="btn" data-pose="0,0">Center (0&deg;)</button>
        <button class="btn" data-pose="12.94,0">Downshift (+12.9&deg;)</button>
        <button class="btn" data-pose="12.94,2.0">Btn+Dn: Reverse</button>
        <button class="btn" data-pose="-12.94,2.0">Btn+Up: Neutral</button>
        <button class="btn btn-hold" id="btnTopToggle">&#128308; Hold Top Button</button>
        <button class="btn" id="btnFlickDn">&#9889; Release +13.2&deg;</button>
        <button class="btn" id="btnFlickUp">&#9889; Release -13.2&deg;</button>
      </div>
      <div class="btn-group">
        <select id="speedSel" class="select-inline" style="width:auto">
          <option value="0.25">0.25x Slow-Mo</option>
          <option value="0.5">0.5x Speed</option>
          <option value="1" selected>1.0x Speed</option>
        </select>
      </div>
    </div>

    <div class="sliders-row">
      <div class="slider-box">
        <div class="slider-head">
          <span>GT3 / Rally Throw (&plusmn;13.4&deg; Stop &middot; &plusmn;12.94&deg; Pocket Clack)</span>
          <span class="mono-val" id="angleVal">0.0&deg;</span>
        </div>
        <input id="angleSlider" type="range" min="-13.4" max="13.4" step="0.05" value="0">
      </div>
      <div class="slider-box">
        <div class="slider-head">
          <span>Parametric Top Thumb Pushbutton (19/16/12mm)</span>
          <span class="mono-val" id="btnVal">Released (0.0 mm)</span>
        </div>
        <input id="btnSlider" type="range" min="0" max="2.0" step="0.1" value="0">
      </div>
    </div>

    <div class="sliders-row">
      <div class="slider-box">
        <div class="slider-head">
          <span>Curved R=56mm Cassette (#10 SAE Grade-8)</span>
          <span class="mono-val" id="plungerPreVal">1.65 mm preload</span>
        </div>
        <select id="cassetteModeSel" class="select-inline">
          <option value="3pocket" selected>3-Pocket: 3x #10 SAE Grade-8 (-12.94&deg;, 0&deg;, +12.94&deg; Lock + Clack)</option>
          <option value="2pocket">2-Pocket: Shift-Activation Only (-12.94&deg; &amp; +12.94&deg; Clack)</option>
          <option value="center">1-Pocket: Center Lock Only (0&deg; Breakaway)</option>
        </select>
        <input id="plungerPreSlider" type="range" min="1.10" max="2.05" step="0.05" value="1.65">
      </div>

      <div class="slider-box">
        <div class="slider-head">
          <span>Universal &Oslash;20.6mm Die Springs (Amazon or McMaster)</span>
          <span class="mono-val" id="retPreloadVal">1.5 mm @ 0&deg;</span>
        </div>
        <select id="retSpringSel" class="select-inline">
          <option value="35.03" selected>Blue Medium (McMaster 9573K32 200 lb/in &middot; 2.3x Return SF)</option>
          <option value="56.04">Red Heavy (McMaster 9584K32 320 lb/in &middot; 3.6x Return SF)</option>
        </select>
        <input id="retPreloadSlider" type="range" min="1.0" max="3.0" step="0.1" value="1.5">
      </div>
    </div>

    <div class="switches-row">
      <div class="sw-pill" id="swUp">
        <span>SW_UP 7779K62 (Pull &le;-11.4&deg;)</span>
        <span class="sw-dot"></span>
      </div>
      <div class="sw-pill" id="swDown">
        <span>SW_DOWN 7779K62 (Push &ge;+11.4&deg;)</span>
        <span class="sw-dot"></span>
      </div>
      <div class="sw-pill rev" id="swRev">
        <span id="swAltLabel">SW_ALT (Top Button)</span>
        <span class="sw-dot"></span>
      </div>
    </div>

    <div class="telemetry-row">
      <div class="stat-cell">
        <div class="stat-label">Palm Throw / Net Force</div>
        <div class="stat-value" id="statForce">0.0 mm &middot; 0.0 lbf</div>
      </div>
      <div class="stat-cell">
        <div class="stat-label">3408A87 Plunger ($9.96)</div>
        <div class="stat-value" id="statPlunger">Drop 0.89mm &middot; 20 lbf</div>
      </div>
      <div class="stat-cell">
        <div class="stat-label">All-Metal v6.4 Load Path</div>
        <div class="stat-value" id="statShaft">Brass Hex + 3/8&quot; Pins</div>
      </div>
      <div class="stat-cell">
        <div class="stat-label">McMaster Kit Cost</div>
        <div class="stat-value" id="statSafety">$84.88 MSRP &middot; 13 SKUs</div>
      </div>
    </div>
  </div>

  <div class="panel">
    <div class="chart-head">
      <div class="chart-title">v6.4 GT3/Rally Force Curve (50785K92 Brass Couplings + 91259A617 3/8&quot; Steel Pins + All-Metal Stops)</div>
      <div class="mono-val" id="peakForceLabel">0&deg; Lock + &plusmn;12.94&deg; Audible Shift CLACK!</div>
    </div>
    <div class="chart-legend">
      <span><strong style="color:#f97316">&#9473;&#9473;</strong> Net Hand Force</span>
      <span><strong style="color:#60a5fa">&#9476;&#9476;</strong> Pure Vertical Die-Spring Return</span>
      <span><strong style="color:#4ade80">&#9476;&#9476;</strong> Curved 3x #10 Grade-8 Detent (0.00mm secant loss @ &plusmn;12.94&deg; CLACK!)</span>
    </div>
    <canvas id="forceCanvas"></canvas>
  </div>
</div>

<script>
const META = __META_JSON__;
const GEOM_B64 = "__GEOM_B64__";

const PIVOT_Z = 60.0;
const WASHER_TOP_Z = 4.00;
const R_DET = PIVOT_Z - WASHER_TOP_Z;
const BALL_R = 4.7625;
const HOLE_A = 2.778;
const WASHER_R_OUT = 6.35;
const POCKET_DEG = 2 * Math.atan(WASHER_R_OUT / R_DET) * 180 / Math.PI;
const MAX_THROW_DEG = 13.40;
const PL_F_INIT_LBF = 7.0;
const PL_K_LBF_MM = (50.0 - 7.0) / 2.44;
const MU_STEEL = 0.10;

const SPR_Y = 29.0;
const SPR_SEAT_Z = 15.40;
const SPR_TOP0_Z = 48.40;
const KNOB_ARM_MM = 158.0;
const WIRE_CORRIDOR_X = 16.0;

const EXPLODE_VEC = {
  simlab: [0, 0, -28],
  tnuts: [0, 0, -18],
  pillars: [0, 0, 0],
  base_tray: [0, 0, 0],
  detent_cassette: [0, 68, 0],
  detent_washers: [0, 68, 10],
  bearing_sleeve: [0, 0, 0],
  spring_pins: [0, 0, 12],
  stop_bolts: [0, 0, 10],
  fixed_bolts: [0, 0, 0],
  sw_base: [0, 0, 0],
  raceway_wires: [0, 0, 0],
  pico: [0, 0, 0],
  lever_core: [0, 0, 22],
  yoke_plates: [0, 0, 22],
  plunger_body: [0, 0, 22],
  plunger_ball: [0, 0, 22],
  couplings: [0, 0, 34],
  stick: [0, 0, 48],
  wire_harness: [0, 0, 48],
  bearings: [0, 0, 22],
  yoke_bolts: [0, 0, 22],
  case_sleeve: [0, 0, 96],
  knob: [0, 0, 150],
  btn_body: [0, 0, 182],
  btn_bezel: [0, 0, 182],
  btn_cap: [0, 0, 186],
};

// caseMode: "solid" | "ghost" | "off"
const state = {
  angle: 0,
  btnMm: 0,
  btnLatched: false,
  playing: true,
  flickActive: false,
  flickOmega: 0,
  viscDamp: 0.12,
  playTime: 0,
  speed: 1.0,
  cassetteMode: "3pocket",
  plungerFlatComp: 1.65,
  retRate: 35.03,
  retPreload: 1.5,
  caseMode: "solid",
  xray: false,
  cassetteOut: false,
  cassetteSlide: 0,
  exploded: false,
  explodeFactor: 0,
  soundOn: true,
  lastPocketIdx: 0,
  camYaw: -0.68,
  camPitch: 0.22,
  camDist: 385,
  camTarget: [0, -6, 96],
  camGoal: null,
};

let audioCtx = null;
function playSteelClack(intensity = 1.0) {
  if (!state.soundOn) return;
  try {
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    if (audioCtx.state === "suspended") return;
    const t0 = audioCtx.currentTime;
    const gain = audioCtx.createGain();
    gain.gain.setValueAtTime(0.30 * intensity, t0);
    gain.gain.exponentialRampToValueAtTime(0.001, t0 + 0.045);
    gain.connect(audioCtx.destination);
    [2750, 5240, 1380].forEach((freq, idx) => {
      const osc = audioCtx.createOscillator();
      osc.type = idx === 2 ? "triangle" : "sine";
      osc.frequency.setValueAtTime(freq, t0);
      osc.frequency.exponentialRampToValueAtTime(freq * 0.72, t0 + 0.036);
      const g2 = audioCtx.createGain();
      g2.gain.value = idx === 0 ? 0.55 : idx === 1 ? 0.30 : 0.42;
      osc.connect(g2); g2.connect(gain);
      osc.start(t0); osc.stop(t0 + 0.048);
    });
  } catch (_) {}
}
window.addEventListener("pointerdown", () => {
  if (!audioCtx) {
    try { audioCtx = new (window.AudioContext || window.webkitAudioContext)(); } catch (_) {}
  } else if (audioCtx.state === "suspended") {
    audioCtx.resume();
  }
}, { once: false });

function m4Identity() { return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]); }
function m4Mul(a, b) {
  const o = new Float32Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++)
    o[c*4+r] = a[0*4+r]*b[c*4+0] + a[1*4+r]*b[c*4+1] + a[2*4+r]*b[c*4+2] + a[3*4+r]*b[c*4+3];
  return o;
}
function m4Translate(x, y, z) { const m = m4Identity(); m[12] = x; m[13] = y; m[14] = z; return m; }
function m4RotX(deg) {
  const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
  return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]);
}
function m4Perspective(fovy, aspect, near, far) {
  const f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
  return new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,(2*far*near)*nf,0]);
}
function m4LookAt(eye, target, up) {
  let zx = eye[0]-target[0], zy = eye[1]-target[1], zz = eye[2]-target[2];
  let len = Math.hypot(zx, zy, zz) || 1; zx /= len; zy /= len; zz /= len;
  let xx = up[1]*zz - up[2]*zy, xy = up[2]*zx - up[0]*zz, xz = up[0]*zy - up[1]*zx;
  len = Math.hypot(xx, xy, xz) || 1; xx /= len; xy /= len; xz /= len;
  const yx = zy*xz - zz*xy, yy = zz*xx - zx*xz, yz = zx*xy - zy*xx;
  return new Float32Array([
    xx, yx, zx, 0, xy, yy, zy, 0, xz, yz, zz, 0,
    -(xx*eye[0]+xy*eye[1]+xz*eye[2]), -(yx*eye[0]+yy*eye[1]+yz*eye[2]), -(zx*eye[0]+zy*eye[1]+zz*eye[2]), 1
  ]);
}
function hexToRgb(hex) {
  const v = parseInt(hex.slice(1), 16);
  return [(v >> 16 & 255)/255, (v >> 8 & 255)/255, (v & 255)/255];
}

function getKinematics(angDeg) {
  const sgn = angDeg >= 0 ? 1 : -1;
  const uDeg = Math.abs(angDeg);
  const rad = uDeg * Math.PI / 180;

  const onOuter = uDeg > (POCKET_DEG * 0.5);
  const wCenterDeg = onOuter ? POCKET_DEG : 0.0;
  const daRad = (uDeg - wCenterDeg) * Math.PI / 180;
  const uSigned = R_DET * Math.tan(daRad);
  const uAbs = Math.abs(uSigned);
  const secLocal = R_DET * (1.0 / Math.cos(daRad) - 1.0);

  const holeEnabled = (!onOuter && state.cassetteMode !== "2pocket") ||
                      (onOuter && state.cassetteMode !== "center");

  let zDrop = 0.0, slopeRad = 0.0;
  if (holeEnabled && uAbs < HOLE_A) {
    const q = HOLE_A - uAbs;
    zDrop = BALL_R - Math.sqrt(BALL_R * BALL_R - q * q);
    if (!onOuter) {
      const qSmooth = q * Math.min(1.0, uAbs / 0.10);
      slopeRad = +Math.asin(Math.max(-0.95, Math.min(0.95, qSmooth / BALL_R)));
    } else if (uSigned < 0) {
      const qSmooth = q * Math.min(1.0, uAbs / 0.08);
      slopeRad = -Math.asin(Math.max(-0.95, Math.min(0.95, qSmooth / BALL_R)));
    } else {
      const qSmooth = q * Math.min(1.0, uAbs / 0.06);
      slopeRad = +Math.asin(Math.max(-0.95, Math.min(0.95, qSmooth / BALL_R)));
    }
  }

  const compBall = Math.max(0.0, state.plungerFlatComp - zDrop - secLocal);
  const fnLbf = PL_F_INIT_LBF + PL_K_LBF_MM * compBall;
  const fnN = fnLbf * 4.44822;
  const fric = zDrop > 0.002 ? MU_STEEL : 0.035;
  const phi = slopeRad + (uDeg > 0.04 ? Math.atan(fric) : 0.0);
  const detKnobN = sgn * fnN * Math.tan(phi) * (R_DET / KNOB_ARM_MM);

  const dzFront = -SPR_Y * Math.sin(angDeg * Math.PI / 180);
  const fLen = Math.max(24.0, (SPR_TOP0_Z + dzFront) - SPR_SEAT_Z);
  const rLen = Math.max(24.0, (SPR_TOP0_Z - dzFront) - SPR_SEAT_Z);

  const activeComp = state.retPreload + SPR_Y * Math.sin(rad);
  const oppComp = Math.max(0.0, state.retPreload - SPR_Y * Math.sin(rad));
  const netSprForceN = state.retRate * (activeComp - oppComp);
  const retKnobN = sgn * netSprForceN * (SPR_Y * Math.cos(rad) / KNOB_ARM_MM);

  const alphaShift = Math.asin(HOLE_A / BALL_R);
  const zdShift = BALL_R - Math.sqrt(BALL_R*BALL_R - HOLE_A*HOLE_A);
  const fnShiftLbf = PL_F_INIT_LBF + PL_K_LBF_MM * Math.max(0, state.plungerFlatComp - zdShift);
  const holdKnobLbf = (state.cassetteMode === "center")
    ? 0.01
    : fnShiftLbf * Math.tan(alphaShift + Math.atan(MU_STEEL)) * (R_DET / KNOB_ARM_MM);
  const pRad = POCKET_DEG * Math.PI / 180;
  const retAtShiftLbf = (state.retRate * (state.retPreload + SPR_Y * Math.sin(pRad)) / 4.44822) * (SPR_Y * Math.cos(pRad) / KNOB_ARM_MM);
  const safetyFactor = holdKnobLbf > 0.05 ? (retAtShiftLbf / holdKnobLbf) : 9.9;

  return {
    zDrop, fnLbf, fLen, rLen, activeComp, retKnobN, detKnobN,
    knobForceN: retKnobN + detKnobN,
    safetyFactor,
    zBallLocal: WASHER_TOP_Z + BALL_R - zDrop - secLocal,
  };
}

function buildBezierWireMesh(p0, p1, p2, p3, p4, radius = 1.05, steps = 20, ringSegs = 6) {
  const centers = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, u = 1 - t;
    const b0 = u*u*u, b1 = 3*u*u*t, b2 = 3*u*t*t, b3 = t*t*t;
    centers.push([
      b0*p0[0] + b1*p1[0] + b2*p2[0] + b3*p3[0],
      b0*p0[1] + b1*p1[1] + b2*p2[1] + b3*p3[1],
      b0*p0[2] + b1*p1[2] + b2*p2[2] + b3*p3[2],
    ]);
  }
  centers.push(p4);
  const total = centers.length - 1;
  const tangs = [];
  for (let i = 0; i <= total; i++) {
    const a = centers[Math.max(0, i - 1)], b = centers[Math.min(total, i + 1)];
    const dx = b[0]-a[0], dy = b[1]-a[1], dz = b[2]-a[2], l = Math.hypot(dx, dy, dz) || 1;
    tangs.push([dx/l, dy/l, dz/l]);
  }
  const rings = [];
  for (let i = 0; i <= total; i++) {
    const t = tangs[i], up = Math.abs(t[0]) < 0.9 ? [1, 0, 0] : [0, 0, 1];
    let bx = up[1]*t[2] - up[2]*t[1], by = up[2]*t[0] - up[0]*t[2], bz = up[0]*t[1] - up[1]*t[0];
    const bl = Math.hypot(bx, by, bz) || 1; bx /= bl; by /= bl; bz /= bl;
    const nx = t[1]*bz - t[2]*by, ny = t[2]*bx - t[0]*bz, nz = t[0]*by - t[1]*bx;
    const c = centers[i], ring = [];
    for (let j = 0; j < ringSegs; j++) {
      const ang = (j / ringSegs) * Math.PI * 2, ca = Math.cos(ang), sa = Math.sin(ang);
      const rx = bx*ca + nx*sa, ry = by*ca + ny*sa, rz = bz*ca + nz*sa;
      ring.push([c[0]+radius*rx, c[1]+radius*ry, c[2]+radius*rz, rx, ry, rz]);
    }
    rings.push(ring);
  }
  const pos = [], nrm = [];
  for (let i = 0; i < total; i++) {
    const r0 = rings[i], r1 = rings[i+1];
    for (let j = 0; j < ringSegs; j++) {
      const jn = (j + 1) % ringSegs, a = r0[j], b = r0[jn], c = r1[jn], d = r1[j];
      pos.push(a[0],a[1],a[2], b[0],b[1],b[2], c[0],c[1],c[2]);
      nrm.push(a[3],a[4],a[5], b[3],b[4],b[5], c[3],c[4],c[5]);
      pos.push(a[0],a[1],a[2], c[0],c[1],c[2], d[0],d[1],d[2]);
      nrm.push(a[3],a[4],a[5], c[3],c[4],c[5], d[3],d[4],d[5]);
    }
  }
  return { pos: new Float32Array(pos), nrm: new Float32Array(nrm), count: pos.length / 3 };
}

function buildSpringMeshZ(len, od = 19.2, wireD = 3.1, turns = 6.5, segsPerTurn = 12) {
  const R = (od - wireD) * 0.5, rw = wireD * 0.5;
  const steps = Math.round(turns * segsPerTurn), ringSegs = 6;
  const pos = [], nrm = [], centers = [], tangs = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, th = t * turns * Math.PI * 2;
    const z = rw + t * Math.max(3, len - wireD);
    centers.push([R * Math.cos(th), R * Math.sin(th), z]);
    const dx = -R * Math.sin(th) * turns * Math.PI * 2, dy = R * Math.cos(th) * turns * Math.PI * 2;
    const l = Math.hypot(dx, dy, len) || 1;
    tangs.push([dx/l, dy/l, len/l]);
  }
  const rings = [];
  for (let i = 0; i <= steps; i++) {
    const t = tangs[i], up = Math.abs(t[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0];
    let bx = up[1]*t[2] - up[2]*t[1], by = up[2]*t[0] - up[0]*t[2], bz = up[0]*t[1] - up[1]*t[0];
    const bl = Math.hypot(bx, by, bz) || 1; bx /= bl; by /= bl; bz /= bl;
    const nx = t[1]*bz - t[2]*by, ny = t[2]*bx - t[0]*bz, nz = t[0]*by - t[1]*bx;
    const c = centers[i], ring = [];
    for (let j = 0; j < ringSegs; j++) {
      const a = (j / ringSegs) * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      const rx = bx*ca + nx*sa, ry = by*ca + ny*sa, rz = bz*ca + nz*sa;
      ring.push([c[0]+rw*rx, c[1]+rw*ry, c[2]+rw*rz, rx, ry, rz]);
    }
    rings.push(ring);
  }
  for (let i = 0; i < steps; i++) {
    const r0 = rings[i], r1 = rings[i+1];
    for (let j = 0; j < ringSegs; j++) {
      const jn = (j + 1) % ringSegs, a = r0[j], b = r0[jn], c = r1[jn], d = r1[j];
      pos.push(a[0],a[1],a[2], b[0],b[1],b[2], c[0],c[1],c[2]);
      nrm.push(a[3],a[4],a[5], b[3],b[4],b[5], c[3],c[4],c[5]);
      pos.push(a[0],a[1],a[2], c[0],c[1],c[2], d[0],d[1],d[2]);
      nrm.push(a[3],a[4],a[5], c[3],c[4],c[5], d[3],d[4],d[5]);
    }
  }
  return { pos: new Float32Array(pos), nrm: new Float32Array(nrm), count: pos.length / 3 };
}

async function decodeMeshes() {
  const binStr = atob(GEOM_B64), bytes = new Uint8Array(binStr.length);
  for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
  const ds = new DecompressionStream("deflate"), writer = ds.writable.getWriter();
  writer.write(bytes); writer.close();
  const ab = await new Response(ds.readable).arrayBuffer(), dv = new DataView(ab);
  let off = 0; const meshes = [];
  for (const m of META) {
    const nv = dv.getUint32(off, true); off += 4;
    const nt = dv.getUint32(off, true); off += 4;
    const verts = new Float32Array(nv * 3);
    for (let i = 0; i < nv * 3; i++) { verts[i] = dv.getInt16(off, true) / 50.0; off += 2; }
    const idx = new Uint16Array(nt * 3);
    for (let i = 0; i < nt * 3; i++) { idx[i] = dv.getUint16(off, true); off += 2; }
    const pos = new Float32Array(nt * 9), nrm = new Float32Array(nt * 9);
    for (let t = 0; t < nt; t++) {
      const i0 = idx[t*3]*3, i1 = idx[t*3+1]*3, i2 = idx[t*3+2]*3;
      const ax = verts[i0], ay = verts[i0+1], az = verts[i0+2];
      const bx = verts[i1], by = verts[i1+1], bz = verts[i1+2];
      const cx = verts[i2], cy = verts[i2+1], cz = verts[i2+2];
      const ux = bx-ax, uy = by-ay, uz = bz-az, vx = cx-ax, vy = cy-ay, vz = cz-az;
      let nx = uy*vz - uz*vy, ny = uz*vx - ux*vz, nz = ux*vy - uy*vx;
      const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
      const o = t * 9;
      pos[o]=ax; pos[o+1]=ay; pos[o+2]=az; pos[o+3]=bx; pos[o+4]=by; pos[o+5]=bz; pos[o+6]=cx; pos[o+7]=cy; pos[o+8]=cz;
      nrm[o]=nx; nrm[o+1]=ny; nrm[o+2]=nz; nrm[o+3]=nx; nrm[o+4]=ny; nrm[o+5]=nz; nrm[o+6]=nx; nrm[o+7]=ny; nrm[o+8]=nz;
    }
    meshes.push({ ...m, pos, nrm, count: nt * 3, rgb: hexToRgb(m.color) });
  }
  return meshes;
}

async function init() {
  const glCanvas = document.getElementById("glCanvas");
  const gl = glCanvas.getContext("webgl", { antialias: true, alpha: true });
  if (!gl) return;

  const vsSrc = `
    attribute vec3 aPos; attribute vec3 aNrm;
    uniform mat4 uProj; uniform mat4 uView; uniform mat4 uModel;
    varying vec3 vNrm; varying vec3 vWorld;
    void main() {
      vec4 wp = uModel * vec4(aPos, 1.0);
      vWorld = wp.xyz; vNrm = mat3(uModel) * aNrm;
      gl_Position = uProj * uView * wp;
    }
  `;
  const fsSrc = `
    precision mediump float;
    varying vec3 vNrm; varying vec3 vWorld;
    uniform vec4 uColor; uniform vec3 uCamPos;
    void main() {
      vec3 N = normalize(vNrm); if (!gl_FrontFacing) N = -N;
      vec3 V = normalize(uCamPos - vWorld);
      vec3 L1 = normalize(vec3(0.55, -0.65, 0.85));
      vec3 L2 = normalize(vec3(-0.70, 0.55, 0.35));
      float d1 = max(dot(N, L1), 0.0), d2 = max(dot(N, L2), 0.0) * 0.35;
      float spec = pow(max(dot(N, normalize(L1 + V)), 0.0), 28.0) * 0.25;
      gl_FragColor = vec4(uColor.rgb * (0.34 + 0.62 * d1 + d2) + vec3(spec), uColor.a);
    }
  `;
  function compile(type, src) {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }
  const prog = gl.createProgram();
  gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
  gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
  gl.linkProgram(prog); gl.useProgram(prog);

  const aPos = gl.getAttribLocation(prog, "aPos"), aNrm = gl.getAttribLocation(prog, "aNrm");
  const uProj = gl.getUniformLocation(prog, "uProj"), uView = gl.getUniformLocation(prog, "uView");
  const uModel = gl.getUniformLocation(prog, "uModel"), uColor = gl.getUniformLocation(prog, "uColor"), uCamPos = gl.getUniformLocation(prog, "uCamPos");

  const meshes = await decodeMeshes();
  for (const m of meshes) {
    m.posBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, m.posBuf); gl.bufferData(gl.ARRAY_BUFFER, m.pos, gl.STATIC_DRAW);
    m.nrmBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, m.nrmBuf); gl.bufferData(gl.ARRAY_BUFFER, m.nrm, gl.STATIC_DRAW);
  }

  const frontSpringBuf = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };
  const rearSpringBuf  = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };
  const flexWireRedBuf = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };
  const flexWireBlkBuf = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };

  const gridVerts = [];
  for (let i = -120; i <= 120; i += 20) gridVerts.push(-100, i, -80,  100, i, -80);
  for (let j = -100; j <= 100; j += 20) gridVerts.push(j, -120, -80,  j, 120, -80);
  const gridNrms = new Float32Array(gridVerts.length);
  for (let i = 2; i < gridNrms.length; i += 3) gridNrms[i] = 1;
  const gridPosBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, gridPosBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(gridVerts), gl.STATIC_DRAW);
  const gridNrmBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, gridNrmBuf); gl.bufferData(gl.ARRAY_BUFFER, gridNrms, gl.STATIC_DRAW);

  function drawBuffer(posBuf, nrmBuf, count, modelMat, rgb, alpha) {
    gl.uniformMatrix4fv(uModel, false, modelMat);
    gl.uniform4f(uColor, rgb[0], rgb[1], rgb[2], alpha);
    gl.bindBuffer(gl.ARRAY_BUFFER, posBuf); gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, nrmBuf); gl.enableVertexAttribArray(aNrm); gl.vertexAttribPointer(aNrm, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, count);
  }

  let dragging = false, panning = false, lastX = 0, lastY = 0;
  glCanvas.addEventListener("contextmenu", e => e.preventDefault());
  glCanvas.addEventListener("pointerdown", e => {
    dragging = true; panning = e.shiftKey || e.button === 2;
    lastX = e.clientX; lastY = e.clientY; state.camGoal = null;
    glCanvas.setPointerCapture(e.pointerId);
  });
  glCanvas.addEventListener("pointermove", e => {
    if (!dragging) return;
    const dx = e.clientX - lastX, dy = e.clientY - lastY; lastX = e.clientX; lastY = e.clientY;
    if (panning) {
      const cy = Math.cos(state.camYaw), sy = Math.sin(state.camYaw), scale = state.camDist * 0.0014;
      state.camTarget[0] -= (-sy * dx) * scale; state.camTarget[1] -= (cy * dx) * scale; state.camTarget[2] += dy * scale;
    } else {
      state.camYaw -= dx * 0.008;
      state.camPitch = Math.max(-1.25, Math.min(1.42, state.camPitch + dy * 0.008));
    }
  });
  glCanvas.addEventListener("pointerup", () => { dragging = false; });
  glCanvas.addEventListener("wheel", e => {
    e.preventDefault();
    state.camDist = Math.max(80, Math.min(580, state.camDist * (1 + e.deltaY * 0.001)));
  }, { passive: false });

  const angleSlider = document.getElementById("angleSlider");
  const btnSlider = document.getElementById("btnSlider");
  const angleVal = document.getElementById("angleVal");
  const btnVal = document.getElementById("btnVal");
  const gearBadge = document.getElementById("gearBadge");
  const btnPlay = document.getElementById("btnPlay");
  const btnTopToggle = document.getElementById("btnTopToggle");
  const speedSel = document.getElementById("speedSel");
  const btnFlickDn = document.getElementById("btnFlickDn");
  const btnFlickUp = document.getElementById("btnFlickUp");
  const cassetteModeSel = document.getElementById("cassetteModeSel");
  const plungerPreSlider = document.getElementById("plungerPreSlider");
  const plungerPreVal = document.getElementById("plungerPreVal");
  const retSpringSel = document.getElementById("retSpringSel");
  const retPreloadSlider = document.getElementById("retPreloadSlider");
  const retPreloadVal = document.getElementById("retPreloadVal");
  const btnCaseMode = document.getElementById("btnCaseMode");
  const btnXray = document.getElementById("btnXray");

  function checkPocketClack(ang) {
    let cur = null;
    if (ang >= 12.75 && state.cassetteMode !== "center") cur = 1;
    else if (ang <= -12.75 && state.cassetteMode !== "center") cur = -1;
    else if (Math.abs(ang) <= 0.45 && state.cassetteMode !== "2pocket") cur = 0;
    if (cur !== null && cur !== state.lastPocketIdx) playSteelClack(cur === 0 ? 0.68 : 1.0);
    state.lastPocketIdx = cur;
  }

  function setAngleAndBtn(reqAngle, reqBtn) {
    const ang = Math.max(-MAX_THROW_DEG, Math.min(MAX_THROW_DEG, reqAngle));
    const bm = state.btnLatched ? 2.0 : Math.max(0, Math.min(2.0, reqBtn));
    state.angle = ang; state.btnMm = bm;
    angleSlider.value = ang.toFixed(2);
    btnSlider.value = bm.toFixed(1);
    checkPocketClack(ang);
  }

  function triggerFlick(startDeg) {
    state.playing = false; state.flickActive = true; state.flickOmega = 0;
    state.angle = startDeg; angleSlider.value = startDeg.toFixed(2);
    btnPlay.textContent = "Play Cycle";
  }

  btnFlickDn.addEventListener("click", () => triggerFlick(13.2));
  btnFlickUp.addEventListener("click", () => triggerFlick(-13.2));

  btnTopToggle.addEventListener("click", () => {
    state.btnLatched = !state.btnLatched;
    btnTopToggle.classList.toggle("active", state.btnLatched);
    btnTopToggle.textContent = state.btnLatched ? "\ud83d\udd34 Top Button HELD" : "\ud83d\udd34 Hold Top Button";
    state.btnMm = state.btnLatched ? 2.0 : 0.0;
    btnSlider.value = state.btnMm.toFixed(1);
  });

  angleSlider.addEventListener("input", () => {
    state.playing = false; state.flickActive = false; btnPlay.textContent = "Play Cycle";
    setAngleAndBtn(parseFloat(angleSlider.value), parseFloat(btnSlider.value));
  });
  btnSlider.addEventListener("input", () => {
    state.playing = false; state.flickActive = false; state.btnLatched = false;
    btnTopToggle.classList.remove("active"); btnTopToggle.textContent = "\ud83d\udd34 Hold Top Button";
    btnPlay.textContent = "Play Cycle";
    setAngleAndBtn(parseFloat(angleSlider.value), parseFloat(btnSlider.value));
  });
  btnPlay.addEventListener("click", () => {
    state.flickActive = false; state.playing = !state.playing;
    btnPlay.textContent = state.playing ? "Pause Cycle" : "Play Cycle";
  });
  speedSel.addEventListener("change", () => { state.speed = parseFloat(speedSel.value); });

  cassetteModeSel.addEventListener("change", () => { state.cassetteMode = cassetteModeSel.value; drawForceChart(); });
  plungerPreSlider.addEventListener("input", () => {
    state.plungerFlatComp = parseFloat(plungerPreSlider.value);
    plungerPreVal.textContent = `${state.plungerFlatComp.toFixed(2)} mm preload`;
    drawForceChart();
  });
  retSpringSel.addEventListener("change", () => { state.retRate = parseFloat(retSpringSel.value); drawForceChart(); });
  retPreloadSlider.addEventListener("input", () => {
    state.retPreload = parseFloat(retPreloadSlider.value);
    retPreloadVal.textContent = `${state.retPreload.toFixed(1)} mm @ 0\u00b0`;
    drawForceChart();
  });

  document.querySelectorAll("[data-pose]").forEach(b => {
    b.addEventListener("click", () => {
      state.playing = false; state.flickActive = false; state.btnLatched = false;
      btnTopToggle.classList.remove("active"); btnTopToggle.textContent = "\ud83d\udd34 Hold Top Button";
      btnPlay.textContent = "Play Cycle";
      const [a, bm] = b.dataset.pose.split(",").map(Number);
      setAngleAndBtn(a, bm);
    });
  });

  const camPresets = {
    iso:     { yaw: -0.68, pitch: 0.22, dist: 385, target: [0, -6, 96] },
    pivot:   { yaw: -0.20, pitch: 0.16, dist: 165, target: [8, -32, 56] },
    rear:    { yaw: -2.45, pitch: 0.20, dist: 215, target: [0, -45, 42] },
    button:  { yaw: -0.52, pitch: 0.30, dist: 165, target: [0, 0, 218] },
    detent:  { yaw: -0.35, pitch: 0.16, dist: 155, target: [0, 12, 16] },
  };
  document.querySelectorAll("[data-cam]").forEach(b => {
    b.addEventListener("click", () => {
      document.querySelectorAll("[data-cam]").forEach(x => x.classList.remove("active"));
      b.classList.add("active");
      const key = b.dataset.cam;
      state.camGoal = camPresets[key];
      if (key === "pivot" || key === "detent") {
        if (state.caseMode === "solid") {
          state.caseMode = "ghost";
          btnCaseMode.textContent = "Case: Translucent";
        }
      }
    });
  });

  btnCaseMode.addEventListener("click", () => {
    if (state.caseMode === "solid") {
      state.caseMode = "ghost"; btnCaseMode.textContent = "Case: Translucent"; btnCaseMode.classList.add("active");
    } else if (state.caseMode === "ghost") {
      state.caseMode = "off"; btnCaseMode.textContent = "Case: Hidden"; btnCaseMode.classList.remove("active");
    } else {
      state.caseMode = "solid"; btnCaseMode.textContent = "Case: Solid"; btnCaseMode.classList.add("active");
    }
  });

  btnXray.addEventListener("click", () => {
    state.xray = !state.xray;
    btnXray.classList.toggle("active", state.xray);
    if (state.xray && state.caseMode === "solid") {
      state.caseMode = "ghost"; btnCaseMode.textContent = "Case: Translucent";
    }
  });

  const btnCassette = document.getElementById("btnCassette");
  btnCassette.addEventListener("click", () => {
    state.cassetteOut = !state.cassetteOut; btnCassette.classList.toggle("active", state.cassetteOut);
    if (state.cassetteOut) state.camGoal = { yaw: -0.48, pitch: 0.22, dist: 215, target: [0, 32, 12] };
  });
  const btnExplode = document.getElementById("btnExplode");
  btnExplode.addEventListener("click", () => { state.exploded = !state.exploded; btnExplode.classList.toggle("active", state.exploded); });
  const btnSound = document.getElementById("btnSound");
  btnSound.addEventListener("click", () => { state.soundOn = !state.soundOn; btnSound.classList.toggle("active", state.soundOn); });

  const forceCanvas = document.getElementById("forceCanvas");
  function drawForceChart() {
    const dpr = window.devicePixelRatio || 1, w = forceCanvas.clientWidth || 680, h = 180;
    if (forceCanvas.width !== Math.round(w*dpr) || forceCanvas.height !== Math.round(h*dpr)) {
      forceCanvas.width = Math.round(w*dpr); forceCanvas.height = Math.round(h*dpr);
    }
    const ctx = forceCanvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);

    const padL = 46, padR = 14, padT = 16, padB = 26, pw = w - padL - padR, ph = h - padT - padB;
    const minA = -MAX_THROW_DEG, maxA = MAX_THROW_DEG, pts = [];
    let maxAbsN = 10, breakPushLbf = 0, preClackLbf = 99, clackWallLbf = 0;
    for (let a = minA; a <= maxA + 0.001; a += 0.10) {
      const k = getKinematics(a);
      pts.push({ a, fNet: k.knobForceN, fRet: k.retKnobN, fDet: k.detKnobN });
      maxAbsN = Math.max(maxAbsN, Math.abs(k.knobForceN), Math.abs(k.retKnobN), Math.abs(k.detKnobN));
      const lbf = k.knobForceN * 0.224809;
      if (a >= 0.1 && a <= 3.0) breakPushLbf = Math.max(breakPushLbf, lbf);
      if (a >= 10.5 && a <= 12.85) preClackLbf = Math.min(preClackLbf, lbf);
      if (a >= 12.95 && a <= 13.38) clackWallLbf = Math.max(clackWallLbf, lbf);
    }
    const yMax = Math.ceil((maxAbsN * 1.12) / 10) * 10;
    const xOf = a => padL + ((a - minA) / (maxA - minA)) * pw;
    const yOf = f => padT + ph * 0.5 - (f / yMax) * (ph * 0.46);

    ctx.strokeStyle = "rgba(148,163,184,0.18)"; ctx.lineWidth = 1;
    [-yMax*0.5, 0, yMax*0.5].forEach(v => {
      const yy = yOf(v);
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(w - padR, yy); ctx.stroke();
      ctx.fillStyle = "#94a3b8"; ctx.font = "10px ui-monospace, monospace"; ctx.textAlign = "right";
      ctx.fillText((v * 0.224809).toFixed(1) + "lb", padL - 5, yy + 3);
    });

    [[-POCKET_DEG, "CLACK -12.9\u00b0", "#22c55e"], [POCKET_DEG, "CLACK +12.9\u00b0", "#22c55e"]].forEach(([a, lbl, col]) => {
      const xx = xOf(a);
      ctx.strokeStyle = col; ctx.globalAlpha = 0.50; ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(xx, padT); ctx.lineTo(xx, h - padB); ctx.stroke();
      ctx.setLineDash([]); ctx.globalAlpha = 0.95; ctx.fillStyle = col;
      ctx.font = "bold 9px sans-serif"; ctx.textAlign = a < 0 ? "left" : "right";
      ctx.fillText(lbl, xx + (a < 0 ? 4 : -4), padT + 9);
    });
    ctx.globalAlpha = 1;

    ctx.strokeStyle = "#60a5fa"; ctx.lineWidth = 1.4; ctx.setLineDash([4, 3]);
    ctx.beginPath(); pts.forEach((p, idx) => { const x = xOf(p.a), y = yOf(p.fRet); if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }); ctx.stroke();

    ctx.strokeStyle = "#4ade80"; ctx.lineWidth = 1.4;
    ctx.beginPath(); pts.forEach((p, idx) => { const x = xOf(p.a), y = yOf(p.fDet); if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }); ctx.stroke();
    ctx.setLineDash([]);

    ctx.strokeStyle = "#f97316"; ctx.lineWidth = 2.6;
    ctx.beginPath(); pts.forEach((p, idx) => { const x = xOf(p.a), y = yOf(p.fNet); if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }); ctx.stroke();

    ctx.fillStyle = "#94a3b8"; ctx.font = "10px ui-monospace, monospace"; ctx.textAlign = "center";
    [-12, -6, 0, 6, 12].forEach(a => { ctx.fillText(a + "\u00b0", xOf(a), h - 8); });

    const kNow = getKinematics(state.angle), cx = xOf(state.angle), cy = yOf(kNow.knobForceN);
    ctx.strokeStyle = "rgba(226,232,240,0.35)";
    ctx.beginPath(); ctx.moveTo(cx, padT); ctx.lineTo(cx, h - padB); ctx.stroke();
    ctx.fillStyle = "#f97316"; ctx.beginPath(); ctx.arc(cx, cy, 4.5, 0, Math.PI*2); ctx.fill();
    ctx.strokeStyle = "#f8fafc"; ctx.lineWidth = 1.5; ctx.stroke();

    document.getElementById("peakForceLabel").textContent =
      `0\u00b0 Break: ${breakPushLbf.toFixed(1)} lbf \u00b7 Shift Snap: ${preClackLbf.toFixed(1)} \u2192 ${clackWallLbf.toFixed(1)} lbf CLACK!`;
  }

  function evalCycle(tSec) {
    const T = 9.2, t = ((tSec % T) + T) % T;
    const ease = u => u <= 0 ? 0 : u >= 1 ? 1 : u*u*(3 - 2*u);
    if (t < 0.6) return [0, 0];
    if (t < 1.5) return [-13.1 * ease((t-0.6)/0.9), 0];
    if (t < 2.0) return [-13.1, 0];
    if (t < 2.7) return [-13.1 * (1 - ease((t-2.0)/0.7)), 0];
    if (t < 3.1) return [0, 0];
    if (t < 4.0) return [13.1 * ease((t-3.1)/0.9), 0];
    if (t < 4.5) return [13.1, 0];
    if (t < 5.2) return [13.1 * (1 - ease((t-4.5)/0.7)), 0];
    if (t < 5.7) return [0, 2.0 * ease((t-5.2)/0.5)];
    if (t < 6.6) return [13.1 * ease((t-5.7)/0.9), 2.0];
    if (t < 7.3) return [13.1, 2.0];
    if (t < 8.4) { const u = ease((t-7.3)/1.1); return [13.1 * (1 - u), 2.0 * (1 - u)]; }
    return [0, 0];
  }

  function stepFlickODE(dtReal) {
    const I_LEVER = 0.00148, subSteps = 24, h = (dtReal * state.speed) / subSteps;
    for (let s = 0; s < subSteps; s++) {
      const thRad = state.angle * Math.PI / 180, om = state.flickOmega;
      const k = getKinematics(state.angle);
      let tauSpr = -(k.retKnobN * (KNOB_ARM_MM * 1e-3));
      if (Math.abs(state.angle) < 2.8 && state.cassetteMode !== "2pocket") tauSpr -= 0.45 * thRad;
      const tauFric = -0.025 * Math.tanh(om / 0.05) - state.viscDamp * om;
      state.flickOmega = om + ((tauSpr + tauFric) / I_LEVER) * h;
      let nextDeg = (thRad + state.flickOmega * h) * 180 / Math.PI;
      if (nextDeg > MAX_THROW_DEG) { nextDeg = MAX_THROW_DEG; state.flickOmega *= -0.3; }
      if (nextDeg < -MAX_THROW_DEG) { nextDeg = -MAX_THROW_DEG; state.flickOmega *= -0.3; }
      state.angle = nextDeg;
    }
    if (Math.abs(state.angle) < 0.06 && Math.abs(state.flickOmega) < 0.08) {
      state.angle = 0; state.flickOmega = 0; state.flickActive = false; checkPocketClack(0);
    }
    angleSlider.value = state.angle.toFixed(2);
  }

  let lastTs = performance.now();
  function frame(ts) {
    const dt = Math.min(0.05, (ts - lastTs) / 1000); lastTs = ts;
    if (state.flickActive) stepFlickODE(dt);
    else if (state.playing) {
      state.playTime += dt * state.speed;
      const [a, bm] = evalCycle(state.playTime);
      setAngleAndBtn(a, bm);
    }

    if (state.camGoal) {
      state.camYaw += (state.camGoal.yaw - state.camYaw) * 0.14;
      state.camPitch += (state.camGoal.pitch - state.camPitch) * 0.14;
      state.camDist += (state.camGoal.dist - state.camDist) * 0.14;
      for (let i = 0; i < 3; i++) state.camTarget[i] += (state.camGoal.target[i] - state.camTarget[i]) * 0.14;
    }
    state.explodeFactor += ((state.exploded ? 1.0 : 0.0) - state.explodeFactor) * 0.14;
    state.cassetteSlide += ((state.cassetteOut ? 58.0 : 0.0) - state.cassetteSlide) * 0.14;

    const dpr = window.devicePixelRatio || 1, cw = glCanvas.clientWidth || 728, ch = glCanvas.clientHeight || 420;
    if (glCanvas.width !== Math.round(cw*dpr) || glCanvas.height !== Math.round(ch*dpr)) {
      glCanvas.width = Math.round(cw*dpr); glCanvas.height = Math.round(ch*dpr);
    }
    gl.viewport(0, 0, glCanvas.width, glCanvas.height);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST);

    const eye = [
      state.camTarget[0] + state.camDist * Math.cos(state.camPitch) * Math.cos(state.camYaw),
      state.camTarget[1] - state.camDist * Math.cos(state.camPitch) * Math.sin(state.camYaw),
      state.camTarget[2] + state.camDist * Math.sin(state.camPitch),
    ];
    gl.uniformMatrix4fv(uProj, false, m4Perspective(38 * Math.PI / 180, cw / ch, 5, 1900));
    gl.uniformMatrix4fv(uView, false, m4LookAt(eye, state.camTarget, [0, 0, 1]));
    gl.uniform3f(uCamPos, eye[0], eye[1], eye[2]);

    gl.uniformMatrix4fv(uModel, false, m4Identity());
    gl.uniform4f(uColor, 0.58, 0.64, 0.72, 0.18);
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindBuffer(gl.ARRAY_BUFFER, gridPosBuf); gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, gridNrmBuf); gl.enableVertexAttribArray(aNrm); gl.vertexAttribPointer(aNrm, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.LINES, 0, gridVerts.length / 3);

    const kin = getKinematics(state.angle);
    const ef = state.explodeFactor;
    const leverRot = m4Mul(m4Translate(0, 0, PIVOT_Z), m4Mul(m4RotX(-state.angle), m4Translate(0, 0, -PIVOT_Z)));

    const ar = state.angle * Math.PI / 180, ca = Math.cos(ar), sa = Math.sin(ar);
    function rotExit(yL, dzL) {
      return [
        WIRE_CORRIDOR_X,
        yL * ca + dzL * sa,
        PIVOT_Z - yL * sa + dzL * ca + 48 * ef,
      ];
    }
    const p0R = rotExit(-18.5,  1.1), p1R = rotExit(-31.0,  1.1);
    const p0B = rotExit(-18.5, -1.1), p1B = rotExit(-31.0, -1.1);

    const wRed = buildBezierWireMesh(
      p0R, p1R,
      [WIRE_CORRIDOR_X, -56.0, 56.0],
      [WIRE_CORRIDOR_X, -72.0, 56.0],
      [7.5, -76.5, 44.0],
      1.05
    );
    gl.bindBuffer(gl.ARRAY_BUFFER, flexWireRedBuf.pos); gl.bufferData(gl.ARRAY_BUFFER, wRed.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, flexWireRedBuf.nrm); gl.bufferData(gl.ARRAY_BUFFER, wRed.nrm, gl.DYNAMIC_DRAW);
    flexWireRedBuf.count = wRed.count;

    const wBlk = buildBezierWireMesh(
      p0B, p1B,
      [WIRE_CORRIDOR_X, -56.0, 53.8],
      [WIRE_CORRIDOR_X, -72.0, 53.8],
      [9.0, -76.5, 41.0],
      1.05
    );
    gl.bindBuffer(gl.ARRAY_BUFFER, flexWireBlkBuf.pos); gl.bufferData(gl.ARRAY_BUFFER, wBlk.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, flexWireBlkBuf.nrm); gl.bufferData(gl.ARRAY_BUFFER, wBlk.nrm, gl.DYNAMIC_DRAW);
    flexWireBlkBuf.count = wBlk.count;

    const sFront = buildSpringMeshZ(kin.fLen, 19.2, 3.1, 6.5, 12);
    gl.bindBuffer(gl.ARRAY_BUFFER, frontSpringBuf.pos); gl.bufferData(gl.ARRAY_BUFFER, sFront.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, frontSpringBuf.nrm); gl.bufferData(gl.ARRAY_BUFFER, sFront.nrm, gl.DYNAMIC_DRAW);
    frontSpringBuf.count = sFront.count;

    const sRear = buildSpringMeshZ(kin.rLen, 19.2, 3.1, 6.5, 12);
    gl.bindBuffer(gl.ARRAY_BUFFER, rearSpringBuf.pos); gl.bufferData(gl.ARRAY_BUFFER, sRear.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, rearSpringBuf.nrm); gl.bufferData(gl.ARRAY_BUFFER, sRear.nrm, gl.DYNAMIC_DRAW);
    rearSpringBuf.count = sRear.count;

    const sprRgb = state.retRate > 45 ? [0.86, 0.16, 0.16] : [0.18, 0.52, 0.96];

    function getModelAndAlpha(m) {
      if (m.group === "case_sleeve" && state.caseMode === "off" && ef < 0.02) {
        return { model: m4Identity(), rgb: m.rgb, alpha: 0.0 };
      }
      const ev = EXPLODE_VEC[m.id] || [0,0,0];
      let dx = ev[0]*ef, dy = ev[1]*ef, dz = ev[2]*ef;
      if (m.group === "cassette" || m.group === "cassette_w") dy += state.cassetteSlide;
      const expMat = m4Translate(dx, dy, dz);
      let model = expMat;
      if (["lever", "plate_lever", "shaft", "wires", "knob", "btn_body"].includes(m.group)) {
        model = m4Mul(leverRot, expMat);
      } else if (m.group === "ball") {
        model = m4Mul(leverRot, m4Mul(expMat, m4Translate(0, 0, kin.zBallLocal)));
      } else if (m.group === "btn_cap") {
        model = m4Mul(leverRot, m4Mul(expMat, m4Translate(0, 0, -state.btnMm)));
      }
      const rgb = (m.group === "btn_cap" && state.btnMm >= 1.1) ? [0.96, 0.25, 0.25] : m.rgb;
      let alpha = state.xray ? m.alphaXray : m.alpha;
      if (m.group === "case_sleeve") {
        alpha = state.caseMode === "solid" ? 1.0 : (state.caseMode === "ghost" ? 0.22 : (ef > 0.02 ? 0.65 : 0.0));
      }
      return { model, rgb, alpha };
    }

    const items = meshes.map(m => ({ m, ...getModelAndAlpha(m) })).filter(it => it.alpha > 0.01);
    gl.disable(gl.BLEND); gl.depthMask(true);
    for (const it of items) if (it.alpha >= 0.99) drawBuffer(it.m.posBuf, it.m.nrmBuf, it.m.count, it.model, it.rgb, 1.0);
    drawBuffer(flexWireRedBuf.pos, flexWireRedBuf.nrm, flexWireRedBuf.count, m4Identity(), [0.96, 0.24, 0.24], 1.0);
    drawBuffer(flexWireBlkBuf.pos, flexWireBlkBuf.nrm, flexWireBlkBuf.count, m4Identity(), [0.22, 0.25, 0.30], 1.0);
    drawBuffer(frontSpringBuf.pos, frontSpringBuf.nrm, frontSpringBuf.count, m4Translate(0, SPR_Y + 14*ef, SPR_SEAT_Z), sprRgb, 1.0);
    drawBuffer(rearSpringBuf.pos,  rearSpringBuf.nrm,  rearSpringBuf.count,  m4Translate(0, -SPR_Y - 14*ef, SPR_SEAT_Z), sprRgb, 1.0);
    gl.enable(gl.BLEND); gl.depthMask(false);
    for (const it of items) if (it.alpha < 0.99) drawBuffer(it.m.posBuf, it.m.nrmBuf, it.m.count, it.model, it.rgb, it.alpha);
    gl.depthMask(true);

    angleVal.textContent = `${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}\u00b0`;
    btnVal.textContent = state.btnMm >= 1.1 ? `PRESSED (-${state.btnMm.toFixed(1)} mm)` : `Released (-${state.btnMm.toFixed(1)} mm)`;

    const swUp = state.angle <= -11.40, swDown = state.angle >= 11.40, swAlt = state.btnMm >= 1.1;
    document.getElementById("swUp").classList.toggle("on", swUp);
    document.getElementById("swDown").classList.toggle("on", swDown);
    document.getElementById("swRev").classList.toggle("on", swAlt);
    document.getElementById("swAltLabel").textContent = swAlt
      ? (swDown ? "BTN+DN \u2192 REVERSE!" : swUp ? "BTN+UP \u2192 NEUTRAL!" : "TOP BTN ON (Alt Mode)")
      : "SW_ALT (Top Button)";

    gearBadge.className = "badge-state";
    if (swAlt && swDown) { gearBadge.textContent = `USB BTN 3: REVERSE (+${state.angle.toFixed(1)}\u00b0 \u00b7 CLACK!)`; gearBadge.classList.add("reverse"); }
    else if (swAlt && swUp) { gearBadge.textContent = `USB BTN 4: NEUTRAL (${state.angle.toFixed(1)}\u00b0 \u00b7 CLACK!)`; gearBadge.classList.add("locked"); }
    else if (swDown) { gearBadge.textContent = `USB BTN 2: DOWNSHIFT (+${state.angle.toFixed(1)}\u00b0 \u00b7 CLACK!)`; gearBadge.classList.add("active-gear"); }
    else if (swUp) { gearBadge.textContent = `USB BTN 1: UPSHIFT (${state.angle.toFixed(1)}\u00b0 \u00b7 CLACK!)`; gearBadge.classList.add("active-gear"); }
    else if (swAlt) { gearBadge.textContent = `TOP BUTTON HELD (${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}\u00b0)`; gearBadge.classList.add("locked"); }
    else { gearBadge.textContent = Math.abs(state.angle) < 0.45 ? "CENTER LOCKED (0.0\u00b0)" : `CURVED BRIDGE (${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}\u00b0)`; }

    const throwMm = Math.abs(KNOB_ARM_MM * Math.sin(state.angle * Math.PI / 180));
    const fN = Math.abs(kin.knobForceN);
    document.getElementById("statForce").textContent = `${throwMm.toFixed(1)} mm \u00b7 ${(fN*0.224809).toFixed(1)} lbf (${fN.toFixed(0)} N)`;
    document.getElementById("statPlunger").textContent = `Drop ${kin.zDrop.toFixed(2)}mm \u00b7 ${kin.fnLbf.toFixed(0)} lbf`;
    document.getElementById("statShaft").textContent = `2x Steel Bolts + Dwell Cam`;
    document.getElementById("statSafety").textContent = `11 Lines \u00b7 ${kin.safetyFactor.toFixed(1)}x SF`;

    drawForceChart();
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
init();
</script>
</body>
</html>
"""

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
    html = HTML_TEMPLATE.replace("__META_JSON__", json.dumps(meta)).replace("__GEOM_B64__", b64)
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

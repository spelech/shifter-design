#!/usr/bin/env python3
"""
Builds a self-contained interactive 3D WebGL + force-curve HTML motion simulator
(`/home/steve/.t3/projects/shifter-design/cad/motion_simulator.html`) directly from
the real OpenSCAD v3 geometry in `sequential_shifter.scad`.
"""
from __future__ import annotations

import base64
import json
import math
import re
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path
import numpy as np

CAD_DIR = Path(__file__).resolve().parent
SCAD_FILE = CAD_DIR / "sequential_shifter.scad"
OUT_HTML = CAD_DIR / "motion_simulator.html"

# (id, label, scad_expr, rgba_hex, group, alpha_xray_override)
# group: "fixed" | "rig" | "lever" | "collar" | "rod" | "cam_rocker" | "plate_fixed" | "plate_lever"
MESH_SPECS = [
    # Fixed housing & electronics
    ("simlab",         "Sim-Lab 40x80 Arm",        "ots_simlab();",                                  "#475569", 0.38, "rig",         0.20),
    ("spine",          "5537T951 Base Spine",      "ots_4305();",                                    "#CBD5E1", 1.00, "fixed",       0.55),
    ("anchor",         "5537T937 Spring Anchor",   "ots_25_4132(); translate([0,100,spring_z]) rotate([-90,0,0]) cylinder(d=18,h=1.5);", "#CBD5E1", 1.00, "fixed", 0.55),
    ("base_spacer",    "Printed Base Spacer",      "part_base_spacer();",                            "#2563EB", 1.00, "fixed",       0.85),
    ("gate",           "Printed Lockout Gate",     "part_gate();",                                   "#10B981", 1.00, "fixed",       0.55),
    ("pico_mount",     "Printed Pico Cradle",      "part_pico_mount();",                             "#8B5CF6", 1.00, "fixed",       0.65),
    ("spring_bushing", "Printed Spring Bushing",   "part_spring_bushing();",                         "#EC4899", 1.00, "fixed",       0.95),
    ("bearing_sleeve", "608 Pivot Sleeves (2x)",   "part_bearing_sleeve_main();",                    "#14B8A6", 1.00, "fixed",       1.00),
    ("bearings",       "608-2RS Pivot Bearings",   "ots_bearings();",                                "#64748B", 1.00, "fixed",       1.00),
    ("cam_cradle",     "Printed Front Cam Cradle", "part_cam_cradle();",                             "#0EA5E9", 1.00, "fixed",       0.48),
    ("fixed_bolts",    "Fixed Bolts (M6/M8)",      "ots_bolts();",                                   "#334155", 1.00, "fixed",       0.85),
    ("switches",       "7779K62 Microswitches",    "ots_switches();",                                "#18181B", 1.00, "switches",    1.00),
    ("pico",           "Raspberry Pi Pico",        "ots_pico();",                                    "#16A34A", 1.00, "fixed",       0.85),
    ("outer_plates",   "4844N125 Outer Towers",    "ots_25_4140();",                                 "#E2E8F0", 0.52, "plate_fixed", 0.16),

    # Articulated front-nose 2x 7804K113 V-Cam Rocker (rotates around (0, 80.5, 53.0))
    ("cam_rocker",     "Printed V-Cam Rocker Arm",  "part_cam_rocker();",                             "#84CC16", 1.00, "cam_rocker",  1.00),
    ("cam_shims",      "7804K113 Clamp Shims (2x)", "part_cam_shims();",                              "#F97316", 1.00, "cam_rocker",  1.00),
    ("cam_roller",     "2x 7804K113 + M6x25 Bolt",  "ots_cam_roller();",                              "#64748B", 1.00, "cam_rocker",  1.00),

    # Moving lever group (rotates around (0, 0, pivot_z))
    ("lever_core",     "Printed Lever Core + Cam", "part_lever_core();",                             "#06B6D4", 1.00, "lever",       1.00),
    ("rod_spacer",     "Printed Rod Spacers",      "part_rod_spacer();",                             "#F97316", 1.00, "lever",       1.00),
    ("stick",          "M10x200 Shift Stick",      "ots_stick();",                                   "#F1F5F9", 1.00, "lever",       1.00),
    ("knob",           "Printed Shift Knob",       "part_knob();",                                   "#EF4444", 1.00, "lever",       1.00),
    ("yoke_bolts",     "Yoke Cross-Bolts",         "translate([0,0,spring_z]) rotate([0,90,0]) cylinder(d=6,h=22,center=true); translate([0,25,pivot_z]) rotate([0,90,0]) cylinder(d=6,h=24,center=true); translate([0,50,pivot_z]) rotate([0,90,0]) cylinder(d=6,h=24,center=true);", "#334155", 1.00, "lever", 1.00),
    ("yoke_plates",    "4844N132 Yoke Cheeks",     "ots_25_4150();",                                 "#94A3B8", 0.92, "plate_lever", 0.30),

    # Collar (rotates with lever + translates along stick axis)
    ("collar",         "Printed Reverse Collar",   "part_collar();",                                 "#F59E0B", 1.00, "collar",      1.00),

    # Articulated rod end + M6x150 stud (origin at (0,0,0), placed at (0, ry, rz) & tilted by ra)
    ("rod_end",        "M6 Rod End + M6x150 Stud", "ots_rod_end();",                                 "#94A3B8", 1.00, "rod",         1.00),
]


def compute_cam_table() -> list[dict]:
    """Solve exact 0.25-deg V-cam rocker kinematics directly from sequential_shifter.scad."""
    txt = SCAD_FILE.read_text(encoding="utf-8")
    m = re.search(r"5\.\s*Forward.*?polygon\(\[(.*?)\]\);", txt, re.S)
    if not m:
        raise RuntimeError("Could not find V-cam polygon in sequential_shifter.scad")
    pts = [(float(y), float(z)) for y, z in re.findall(r"\[([0-9.\-]+),\s*([0-9.\-]+)\]", m.group(1))]
    pivot_z, yp, zp, rb = 76.5, 80.5, 53.0, 6.5
    l_arm = math.hypot(75.5 - yp, 76.5 - zp)
    th0 = math.degrees(math.atan2(76.5 - zp, 75.5 - yp))

    def seg_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
        vx, vy = bx - ax, by - ay
        wx, wy = px - ax, py - ay
        l2 = vx * vx + vy * vy
        t = 0.0 if l2 == 0.0 else max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
        return math.hypot(px - (ax + t * vx), py - (ay + t * vy))

    def rot_pt(y: float, z: float, ang_deg: float) -> tuple[float, float]:
        a = math.radians(ang_deg)
        dz = z - pivot_z
        return (y * math.cos(a) + dz * math.sin(a), pivot_z - y * math.sin(a) + dz * math.cos(a))

    rows = []
    for i in range(int((17.0 - (-10.0)) / 0.25) + 1):
        ang = round(-10.0 + i * 0.25, 4)
        rpts = [rot_pt(y, z, ang) for y, z in pts]
        lo, hi = 60.0, 145.0
        for _ in range(44):
            mid = 0.5 * (lo + hi)
            rcy = yp + l_arm * math.cos(math.radians(mid))
            rcz = zp + l_arm * math.sin(math.radians(mid))
            md = min(
                seg_dist(rcy, rcz, rpts[j][0], rpts[j][1], rpts[(j + 1) % len(rpts)][0], rpts[(j + 1) % len(rpts)][1])
                for j in range(len(rpts))
            )
            if md > rb:
                lo = mid
            else:
                hi = mid
        th = 0.5 * (lo + hi)
        dth_deg = th - th0
        dth_rad = math.radians(dth_deg)
        sy0, sz0 = 88.4 - yp, 76.5 - zp
        sy = yp + sy0 * math.cos(dth_rad) - sz0 * math.sin(dth_rad)
        sz = zp + sy0 * math.sin(dth_rad) + sz0 * math.cos(dth_rad)
        rows.append({
            "a": ang,
            "d": round(dth_deg, 4),
            "sy": round(sy, 4),
            "sz": round(sz, 4),
        })
    return rows


def load_stl_tris(p: Path) -> np.ndarray:
    data = p.read_bytes()
    if len(data) >= 84 and data[:5].lower() != b"solid":
        n = struct.unpack("<I", data[80:84])[0]
        dt = np.dtype([("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
        arr = np.frombuffer(data, dtype=dt, count=n, offset=84)
        return np.stack([arr["v0"], arr["v1"], arr["v2"]], axis=1).astype(np.float32)

    tris, cur = [], []
    for line in data.decode("ascii", errors="ignore").splitlines():
        s = line.strip().split()
        if len(s) == 4 and s[0] == "vertex":
            cur.append([float(s[1]), float(s[2]), float(s[3])])
            if len(cur) == 3:
                tris.append(cur)
                cur = []
    return np.array(tris, dtype=np.float32)


def export_meshes() -> tuple[list[dict], str]:
    blob = bytearray()
    meta = []
    with tempfile.TemporaryDirectory() as td:
        for mid, label, expr, color, alpha, group, alpha_xray in MESH_SPECS:
            scad_p = Path(td) / f"{mid}.scad"
            stl_p = Path(td) / f"{mid}.stl"
            scad_p.write_text(f"include <{SCAD_FILE}>\n{expr}\n")
            res = subprocess.run(
                ["openscad", "-D", 'part_select="none"', "-D", "$fn=20", "-o", str(stl_p), str(scad_p)],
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
<title>Sequential Sim Shifter v3 — Interactive Motion Simulation</title>
<style>
  * { box-sizing: border-box; }

  html, body {
    margin: 0;
    padding: 0;
    color: var(--foreground, #e2e8f0);
    font-family: var(--font-sans, Inter, ui-sans-serif, system-ui, -apple-system, sans-serif);
    font-size: 13px;
    line-height: 1.4;
  }

  .sim-root {
    width: 100%;
    max-width: 728px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .panel {
    background: var(--card, #162033);
    border: 1px solid var(--border, rgba(148, 163, 184, 0.22));
    border-radius: var(--radius, 10px);
    padding: 16px;
  }

  .viewport-wrap {
    position: relative;
    padding: 0;
    overflow: hidden;
    background: radial-gradient(circle at 32% 24%, color-mix(in srgb, var(--primary, #38bdf8) 12%, var(--card, #162033)), var(--card, #162033) 72%);
  }

  #glCanvas {
    display: block;
    width: 100%;
    height: 410px;
    cursor: grab;
    touch-action: none;
  }
  #glCanvas:active { cursor: grabbing; }

  .hud-top {
    position: absolute;
    top: 10px;
    left: 10px;
    right: 10px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
    pointer-events: none;
  }

  .hud-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    pointer-events: auto;
  }

  .btn-chip {
    appearance: none;
    border: 1px solid var(--border);
    background: color-mix(in srgb, var(--secondary) 86%, transparent);
    color: var(--foreground);
    border-radius: 7px;
    padding: 4px 9px;
    font-size: 11px;
    font-weight: 600;
    font-family: var(--font-sans);
    cursor: pointer;
    backdrop-filter: blur(6px);
    transition: border-color 0.15s, background 0.15s, color 0.15s;
  }
  .btn-chip:hover { border-color: var(--primary); }
  .btn-chip.active {
    background: var(--primary);
    color: var(--primary-foreground);
    border-color: var(--primary);
  }

  .hud-bottom {
    position: absolute;
    left: 10px;
    right: 10px;
    bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    pointer-events: none;
  }

  .hud-hint {
    font-size: 11px;
    color: var(--muted-foreground);
    background: color-mix(in srgb, var(--card) 82%, transparent);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 3px 8px;
    backdrop-filter: blur(6px);
  }

  .badge-state {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: color-mix(in srgb, var(--card) 88%, transparent);
    backdrop-filter: blur(6px);
  }
  .badge-state.locked {
    border-color: var(--warning);
    color: var(--warning);
  }
  .badge-state.reverse {
    border-color: var(--destructive);
    color: var(--destructive);
  }
  .badge-state.active-gear {
    border-color: var(--success);
    color: var(--success);
  }

  .controls-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .transport-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .btn-group {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
  }

  .btn {
    appearance: none;
    border: 1px solid var(--border);
    background: var(--secondary);
    color: var(--foreground);
    border-radius: 7px;
    padding: 6px 11px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    font-family: var(--font-sans);
    transition: border-color 0.15s, background 0.15s;
  }
  .btn:hover { border-color: var(--primary); }
  .btn.primary {
    background: var(--primary);
    color: var(--primary-foreground);
    border-color: var(--primary);
  }
  .btn.active {
    border-color: var(--primary);
    box-shadow: inset 0 0 0 1px var(--primary);
  }

  .sliders-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 12px;
  }

  .slider-box {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .slider-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8px;
    font-size: 12px;
    font-weight: 600;
  }

  .mono-val {
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--primary);
  }

  input[type="range"] {
    width: 100%;
    accent-color: var(--primary);
    cursor: pointer;
  }

  .select-inline {
    background: var(--secondary);
    color: var(--foreground);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 11px;
    font-family: var(--font-sans);
  }

  .telemetry-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
    gap: 8px;
  }

  .stat-cell {
    background: var(--secondary);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px 10px;
  }

  .stat-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted-foreground);
  }

  .stat-value {
    font-family: var(--font-mono);
    font-size: 13px;
    font-weight: 700;
    margin-top: 2px;
  }

  .switches-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }

  .sw-pill {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 7px 10px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--secondary);
    font-size: 11px;
    font-weight: 600;
  }

  .sw-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: var(--muted-foreground);
    opacity: 0.4;
  }

  .sw-pill.on {
    border-color: var(--success);
  }
  .sw-pill.on .sw-dot {
    background: var(--success);
    opacity: 1;
    box-shadow: 0 0 8px var(--success);
  }
  .sw-pill.rev.on {
    border-color: var(--destructive);
  }
  .sw-pill.rev.on .sw-dot {
    background: var(--destructive);
    box-shadow: 0 0 8px var(--destructive);
  }

  .chart-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
    gap: 8px;
    flex-wrap: wrap;
  }

  .chart-title {
    font-size: 12px;
    font-weight: 700;
  }

  #forceCanvas {
    display: block;
    width: 100%;
    height: 155px;
  }

  .toggle-label {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 11px;
    color: var(--muted-foreground);
    cursor: pointer;
    user-select: none;
  }
</style>
</head>
<body>
<div class="sim-root">
  <div class="panel viewport-wrap">
    <canvas id="glCanvas"></canvas>
    <div class="hud-top">
      <div class="hud-chips">
        <button class="btn-chip active" data-cam="iso">Iso</button>
        <button class="btn-chip" data-cam="side">Side Cutaway</button>
        <button class="btn-chip" data-cam="gate">Top Gate</button>
        <button class="btn-chip" data-cam="spring">V-Cam &amp; Springs</button>
      </div>
      <div class="hud-chips">
        <button class="btn-chip active" id="btnXray">X-Ray Plates</button>
        <button class="btn-chip" id="btnExplode">Exploded</button>
        <button class="btn-chip active" id="btnRig">40x80 Rig</button>
      </div>
    </div>
    <div class="hud-bottom">
      <div class="hud-hint">Drag: Orbit · Shift+Drag / Right-Drag: Pan · Wheel: Zoom</div>
      <div class="badge-state" id="gearBadge">NEUTRAL (0.0°)</div>
    </div>
  </div>

  <div class="panel controls-grid">
    <div class="transport-row">
      <div class="btn-group">
        <button class="btn primary" id="btnPlay">Pause Cycle</button>
        <button class="btn" data-pose="-10,0">Upshift (-10°)</button>
        <button class="btn" data-pose="0,0">Neutral (0°)</button>
        <button class="btn" data-pose="10,0">Downshift (+10°)</button>
        <button class="btn" data-pose="17,13">Reverse (+17°)</button>
      </div>
      <div class="btn-group">
        <select id="speedSel" class="select-inline" title="Playback Speed">
          <option value="0.5">0.5x Speed</option>
          <option value="1" selected>1.0x Speed</option>
          <option value="1.8">1.8x Speed</option>
        </select>
        <select id="springSel" class="select-inline" title="Base Centering Spring Rate">
          <option value="28.4" selected>Base: 1804N119 Green (28.4 N/mm)</option>
          <option value="16.0">Base: Medium Blue (16.0 N/mm)</option>
          <option value="9.0">Base: Light Yellow (9.0 N/mm)</option>
        </select>
        <select id="camSpringSel" class="select-inline" title="V-Cam Kthunk Die Spring (12.5x25 mm)">
          <option value="42.1" selected>Kthunk: 1804N19 Red (42.1 N/mm)</option>
          <option value="30.0">Kthunk: 1804N159 Blue (30.0 N/mm)</option>
          <option value="17.9">Kthunk: 1804N115 Green (17.9 N/mm)</option>
          <option value="0">Kthunk: Off (Base Springs Only)</option>
        </select>
      </div>
    </div>

    <div class="sliders-row">
      <div class="slider-box">
        <div class="slider-head">
          <span>Lever Angle (Throw)</span>
          <span class="mono-val" id="angleVal">0.0°</span>
        </div>
        <input id="angleSlider" type="range" min="-10" max="17" step="0.1" value="0">
      </div>
      <div class="slider-box">
        <div class="slider-head">
          <span>Reverse Lockout Collar Lift</span>
          <span class="mono-val" id="collarVal">0.0 mm</span>
        </div>
        <input id="collarSlider" type="range" min="0" max="14" step="0.2" value="0">
        <label class="toggle-label">
          <input type="checkbox" id="chkAutoCollar" checked>
          Auto-lift collar for Reverse (+11° to +17°) &amp; enforce +10° gate stop
        </label>
      </div>
      <div class="slider-box">
        <div class="slider-head">
          <span>V-Cam Preload Screw (Y Seat)</span>
          <span class="mono-val" id="camPreloadVal">5.4 mm @ 0°</span>
        </div>
        <input id="camPreloadSlider" type="range" min="3.9" max="7.4" step="0.1" value="5.4">
      </div>
    </div>

    <div class="switches-row">
      <div class="sw-pill" id="swUp">
        <span>UPSHIFT (-Y Pull, &le;-8°)</span>
        <span class="sw-dot"></span>
      </div>
      <div class="sw-pill" id="swDown">
        <span>DOWNSHIFT (+Y Push, &ge;+8°)</span>
        <span class="sw-dot"></span>
      </div>
      <div class="sw-pill rev" id="swRev">
        <span>REVERSE (+Y Gate, &ge;+15°)</span>
        <span class="sw-dot"></span>
      </div>
    </div>

    <div class="telemetry-row">
      <div class="stat-cell">
        <div class="stat-label">Knob Throw / Force</div>
        <div class="stat-value" id="statForce">0.0 mm · 0.0 lbf</div>
      </div>
      <div class="stat-cell">
        <div class="stat-label">Base Springs (Min 33.1)</div>
        <div class="stat-value" id="statRearSpr">48.0 / 48.5 mm</div>
      </div>
      <div class="stat-cell">
        <div class="stat-label">Kthunk Cam Spring (Min 15.7)</div>
        <div class="stat-value" id="statCamSpr">19.6 mm</div>
      </div>
      <div class="stat-cell">
        <div class="stat-label">Rocker / Gate Clear</div>
        <div class="stat-value" id="statRod">0.0° · Free</div>
      </div>
    </div>
  </div>

  <div class="panel">
    <div class="chart-head">
      <div class="chart-title">Shift Knob Hand Force vs. Angle (Solid: 2&times; 7804K113 V-Cam "Kthunk" Total &middot; Dashed: Base Springs Only)</div>
      <div class="mono-val" id="peakForceLabel">Kthunk Peak @ &plusmn;3.0°: 0.0 lbf</div>
    </div>
    <canvas id="forceCanvas"></canvas>
  </div>
</div>

<script>
const META = __META_JSON__;
const GEOM_B64 = "__GEOM_B64__";
const CAM_TABLE = __CAM_TABLE_JSON__;

// Exact OpenSCAD geometric constants (mm)
const PIVOT_Z = 76.5;
const SPRING_Z = 26.5;
const STICK_Y = 12.5;
const ARM_LEN = PIVOT_Z - SPRING_Z; // 50.0 mm
const ANCHOR_Y = 97.0;
const KNOB_ARM_MM = 128.5; // Center of grip (Z=205) above pivot (Z=76.5)
const FREE_LEN = 51.0;
const SOLID_MIN_LEN = 33.1;
const CAM_PIVOT_Y = 80.5;
const CAM_PIVOT_Z = 53.0;
const CAM_FREE_LEN = 25.0;
const CAM_SOLID_MIN = 15.7;

const EXPLODE_VEC = {
  simlab: [0, 0, -28],
  spine: [0, 0, -10],
  anchor: [0, 18, 0],
  base_spacer: [0, 0, 0],
  gate: [0, 0, 42],
  pico_mount: [0, -34, 0],
  spring_bushing: [0, 18, 0],
  bearing_sleeve: [0, 0, 0],
  bearings: [0, 0, 0],
  cam_cradle: [0, 34, 0],
  fixed_bolts: [0, 0, 0],
  switches: [0, 0, 0],
  pico: [0, -34, 0],
  outer_plates: [0, 0, 0],
  cam_rocker: [0, 18, 24],
  cam_shims: [0, 18, 24],
  cam_roller: [0, 18, 24],
  lever_core: [0, 0, 24],
  rod_spacer: [0, 0, 24],
  stick: [0, 0, 24],
  knob: [0, 0, 96],
  yoke_bolts: [0, 0, 24],
  yoke_plates: [0, 0, 24],
  collar: [0, 0, 68],
  rod_end: [0, 12, 12],
};

// State
const state = {
  angle: 0,
  collarLift: 0,
  playing: true,
  playTime: 0,
  speed: 1.0,
  springRate: 28.4, // N/mm (1804N119)
  camSpringRate: 42.1, // N/mm (1804N19 Red)
  camSeatRearY: 108.0, // adjustable M6 preload seat (109.5..106.0 mm)
  xray: true,
  exploded: false,
  explodeFactor: 0,
  showRig: true,
  autoCollar: true,
  gateBlocked: false,
  camYaw: -0.78,
  camPitch: 0.34,
  camDist: 295,
  camTarget: [0, 38, 92],
  camGoal: null,
};

// Math helpers (column-major 4x4 matrices for WebGL)
function m4Identity() {
  return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]);
}
function m4Mul(a, b) {
  const o = new Float32Array(16);
  for (let c = 0; c < 4; c++) {
    for (let r = 0; r < 4; r++) {
      o[c*4+r] = a[0*4+r]*b[c*4+0] + a[1*4+r]*b[c*4+1] + a[2*4+r]*b[c*4+2] + a[3*4+r]*b[c*4+3];
    }
  }
  return o;
}
function m4Translate(x, y, z) {
  const m = m4Identity();
  m[12] = x; m[13] = y; m[14] = z;
  return m;
}
function m4RotX(deg) {
  const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
  return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]);
}
function m4Perspective(fovy, aspect, near, far) {
  const f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
  return new Float32Array([
    f/aspect, 0, 0, 0,
    0, f, 0, 0,
    0, 0, (far+near)*nf, -1,
    0, 0, (2*far*near)*nf, 0
  ]);
}
function m4LookAt(eye, target, up) {
  let zx = eye[0]-target[0], zy = eye[1]-target[1], zz = eye[2]-target[2];
  let len = Math.hypot(zx, zy, zz) || 1;
  zx /= len; zy /= len; zz /= len;
  let xx = up[1]*zz - up[2]*zy, xy = up[2]*zx - up[0]*zz, xz = up[0]*zy - up[1]*zx;
  len = Math.hypot(xx, xy, xz) || 1;
  xx /= len; xy /= len; xz /= len;
  const yx = zy*xz - zz*xy, yy = zz*xx - zx*xz, yz = zx*xy - zy*xx;
  return new Float32Array([
    xx, yx, zx, 0,
    xy, yy, zy, 0,
    xz, yz, zz, 0,
    -(xx*eye[0]+xy*eye[1]+xz*eye[2]),
    -(yx*eye[0]+yy*eye[1]+yz*eye[2]),
    -(zx*eye[0]+zy*eye[1]+zz*eye[2]),
    1
  ]);
}

function hexToRgb(hex) {
  const v = parseInt(hex.slice(1), 16);
  return [(v >> 16 & 255)/255, (v >> 8 & 255)/255, (v & 255)/255];
}

function evalCamPose(angDeg) {
  const cl = Math.max(-10, Math.min(17, angDeg));
  const f = (cl + 10.0) / 0.25;
  const i0 = Math.min(CAM_TABLE.length - 2, Math.max(0, Math.floor(f)));
  const t = f - i0;
  const r0 = CAM_TABLE[i0], r1 = CAM_TABLE[i0 + 1];
  const dRock = r0.d + t * (r1.d - r0.d);
  const sy = r0.sy + t * (r1.sy - r0.sy);
  const sz = r0.sz + t * (r1.sz - r0.sz);
  const lCam = Math.hypot(state.camSeatRearY - sy, PIVOT_Z - sz);
  const camTiltDeg = Math.atan2(PIVOT_Z - sz, state.camSeatRearY - sy) * 180 / Math.PI;
  return { dRock, sy, sz, lCam, camTiltDeg };
}

// Kinematics matching sequential_shifter.scad + virtual-work Option 2 V-cam
function getKinematics(angDeg) {
  const rad = angDeg * Math.PI / 180;
  const ry = -ARM_LEN * Math.sin(rad);
  const rz = PIVOT_Z - ARM_LEN * Math.cos(rad);
  const raDeg = Math.atan2(SPRING_Z - rz, ANCHOR_Y - ry) * 180 / Math.PI;
  const yRearEnd = 92.5 - ry;
  const yFrontStart = 101.5 - ry;
  const lRear = Math.max(SOLID_MIN_LEN, Math.min(FREE_LEN, yRearEnd - 44.5));
  const lFront = Math.max(SOLID_MIN_LEN, Math.min(FREE_LEN, 150.0 - yFrontStart));
  const fRear = state.springRate * Math.max(0, FREE_LEN - lRear);
  const fFront = state.springRate * Math.max(0, FREE_LEN - lFront);
  const rodNetN = fFront - fRear;
  const baseKnobForceN = (rodNetN * ARM_LEN * Math.cos(rad)) / KNOB_ARM_MM;

  const cam = evalCamPose(angDeg);
  const da = 0.08;
  const c1 = evalCamPose(Math.max(-10, angDeg - da));
  const c2 = evalCamPose(Math.min(17, angDeg + da));
  const dRad = Math.max(1e-5, ((Math.min(17, angDeg + da) - Math.max(-10, angDeg - da)) * Math.PI) / 180);
  const dLdrad = (c2.lCam - c1.lCam) / dRad;
  const camComp = Math.max(0, CAM_FREE_LEN - cam.lCam);
  const camKnobForceN = (-state.camSpringRate * camComp * dLdrad) / KNOB_ARM_MM;
  const knobForceN = baseKnobForceN + camKnobForceN;
  return { ry, rz, raDeg, lRear, lFront, fRear, fFront, baseKnobForceN, camKnobForceN, knobForceN, ...cam };
}

// Build dynamic helical coil mesh in local rod coords (spanning Y = y0..y1 along +Y)
function buildSpringMesh(y0, y1, od = 12.21, wireD = 2.05, turns = 8.5, segsPerTurn = 14) {
  const R = (od - wireD) * 0.5;
  const rw = wireD * 0.5;
  const steps = Math.round(turns * segsPerTurn);
  const ringSegs = 6;
  const pos = [];
  const nrm = [];
  const len = y1 - y0;

  const centers = [];
  const tangs = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const th = t * turns * Math.PI * 2;
    const y = y0 + rw + t * Math.max(2, len - wireD);
    const x = R * Math.cos(th);
    const z = R * Math.sin(th);
    centers.push([x, y, z]);
    const dx = -R * Math.sin(th) * turns * Math.PI * 2;
    const dy = len;
    const dz = R * Math.cos(th) * turns * Math.PI * 2;
    const l = Math.hypot(dx, dy, dz) || 1;
    tangs.push([dx/l, dy/l, dz/l]);
  }

  const rings = [];
  for (let i = 0; i <= steps; i++) {
    const t = tangs[i];
    // radial basis vector perpendicular to tangent
    const up = Math.abs(t[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    let bx = up[1]*t[2] - up[2]*t[1];
    let by = up[2]*t[0] - up[0]*t[2];
    let bz = up[0]*t[1] - up[1]*t[0];
    const bl = Math.hypot(bx, by, bz) || 1;
    bx /= bl; by /= bl; bz /= bl;
    const nx = t[1]*bz - t[2]*by;
    const ny = t[2]*bx - t[0]*bz;
    const nz = t[0]*by - t[1]*bx;
    const c = centers[i];
    const ring = [];
    for (let j = 0; j < ringSegs; j++) {
      const a = (j / ringSegs) * Math.PI * 2;
      const ca = Math.cos(a), sa = Math.sin(a);
      const rx = bx*ca + nx*sa, ry = by*ca + ny*sa, rz = bz*ca + nz*sa;
      ring.push([c[0]+rw*rx, c[1]+rw*ry, c[2]+rw*rz, rx, ry, rz]);
    }
    rings.push(ring);
  }

  for (let i = 0; i < steps; i++) {
    const r0 = rings[i], r1 = rings[i+1];
    for (let j = 0; j < ringSegs; j++) {
      const jn = (j + 1) % ringSegs;
      const a = r0[j], b = r0[jn], c = r1[jn], d = r1[j];
      pos.push(a[0],a[1],a[2], b[0],b[1],b[2], c[0],c[1],c[2]);
      nrm.push(a[3],a[4],a[5], b[3],b[4],b[5], c[3],c[4],c[5]);
      pos.push(a[0],a[1],a[2], c[0],c[1],c[2], d[0],d[1],d[2]);
      nrm.push(a[3],a[4],a[5], c[3],c[4],c[5], d[3],d[4],d[5]);
    }
  }
  return { pos: new Float32Array(pos), nrm: new Float32Array(nrm), count: pos.length / 3 };
}

async function decodeMeshes() {
  const binStr = atob(GEOM_B64);
  const bytes = new Uint8Array(binStr.length);
  for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
  const ds = new DecompressionStream("deflate");
  const writer = ds.writable.getWriter();
  writer.write(bytes);
  writer.close();
  const ab = await new Response(ds.readable).arrayBuffer();
  const dv = new DataView(ab);
  let off = 0;
  const meshes = [];
  for (const m of META) {
    const nv = dv.getUint32(off, true); off += 4;
    const nt = dv.getUint32(off, true); off += 4;
    const verts = new Float32Array(nv * 3);
    for (let i = 0; i < nv * 3; i++) {
      verts[i] = dv.getInt16(off, true) / 50.0;
      off += 2;
    }
    const idx = new Uint16Array(nt * 3);
    for (let i = 0; i < nt * 3; i++) {
      idx[i] = dv.getUint16(off, true);
      off += 2;
    }
    // Expand to flat-shaded triangles with crisp face normals
    const pos = new Float32Array(nt * 9);
    const nrm = new Float32Array(nt * 9);
    for (let t = 0; t < nt; t++) {
      const i0 = idx[t*3]*3, i1 = idx[t*3+1]*3, i2 = idx[t*3+2]*3;
      const ax = verts[i0], ay = verts[i0+1], az = verts[i0+2];
      const bx = verts[i1], by = verts[i1+1], bz = verts[i1+2];
      const cx = verts[i2], cy = verts[i2+1], cz = verts[i2+2];
      const ux = bx-ax, uy = by-ay, uz = bz-az;
      const vx = cx-ax, vy = cy-ay, vz = cz-az;
      let nx = uy*vz - uz*vy, ny = uz*vx - ux*vz, nz = ux*vy - uy*vx;
      const nl = Math.hypot(nx, ny, nz) || 1;
      nx /= nl; ny /= nl; nz /= nl;
      const o = t * 9;
      pos[o]=ax; pos[o+1]=ay; pos[o+2]=az;
      pos[o+3]=bx; pos[o+4]=by; pos[o+5]=bz;
      pos[o+6]=cx; pos[o+7]=cy; pos[o+8]=cz;
      nrm[o]=nx; nrm[o+1]=ny; nrm[o+2]=nz;
      nrm[o+3]=nx; nrm[o+4]=ny; nrm[o+5]=nz;
      nrm[o+6]=nx; nrm[o+7]=ny; nrm[o+8]=nz;
    }
    meshes.push({ ...m, pos, nrm, count: nt * 3, rgb: hexToRgb(m.color) });
  }
  return meshes;
}

async function init() {
  const glCanvas = document.getElementById("glCanvas");
  const gl = glCanvas.getContext("webgl", { antialias: true, alpha: true });
  if (!gl) {
    console.error("WebGL not supported");
    return;
  }

  const vsSrc = `
    attribute vec3 aPos;
    attribute vec3 aNrm;
    uniform mat4 uProj;
    uniform mat4 uView;
    uniform mat4 uModel;
    varying vec3 vNrm;
    varying vec3 vWorld;
    void main() {
      vec4 wp = uModel * vec4(aPos, 1.0);
      vWorld = wp.xyz;
      vNrm = mat3(uModel) * aNrm;
      gl_Position = uProj * uView * wp;
    }
  `;
  const fsSrc = `
    precision mediump float;
    varying vec3 vNrm;
    varying vec3 vWorld;
    uniform vec4 uColor;
    uniform vec3 uCamPos;
    void main() {
      vec3 N = normalize(vNrm);
      if (!gl_FrontFacing) N = -N;
      vec3 V = normalize(uCamPos - vWorld);
      vec3 L1 = normalize(vec3(0.55, -0.65, 0.85));
      vec3 L2 = normalize(vec3(-0.70, 0.55, 0.35));
      float d1 = max(dot(N, L1), 0.0);
      float d2 = max(dot(N, L2), 0.0) * 0.35;
      vec3 H1 = normalize(L1 + V);
      float spec = pow(max(dot(N, H1), 0.0), 28.0) * 0.25;
      vec3 col = uColor.rgb * (0.34 + 0.62 * d1 + d2) + vec3(spec);
      gl_FragColor = vec4(col, uColor.a);
    }
  `;
  function compile(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }
  const prog = gl.createProgram();
  gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
  gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
  gl.linkProgram(prog);
  gl.useProgram(prog);

  const aPos = gl.getAttribLocation(prog, "aPos");
  const aNrm = gl.getAttribLocation(prog, "aNrm");
  const uProj = gl.getUniformLocation(prog, "uProj");
  const uView = gl.getUniformLocation(prog, "uView");
  const uModel = gl.getUniformLocation(prog, "uModel");
  const uColor = gl.getUniformLocation(prog, "uColor");
  const uCamPos = gl.getUniformLocation(prog, "uCamPos");

  const meshes = await decodeMeshes();
  for (const m of meshes) {
    m.posBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, m.posBuf);
    gl.bufferData(gl.ARRAY_BUFFER, m.pos, gl.STATIC_DRAW);
    m.nrmBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, m.nrmBuf);
    gl.bufferData(gl.ARRAY_BUFFER, m.nrm, gl.STATIC_DRAW);
  }

  // Dynamic spring buffers
  const rearSpringBuf = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };
  const frontSpringBuf = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };
  const camSpringBuf = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };

  // Build simple floor grid
  const gridVerts = [];
  for (let i = -120; i <= 160; i += 20) {
    gridVerts.push(-100, i, -80,  100, i, -80);
  }
  for (let j = -100; j <= 100; j += 20) {
    gridVerts.push(j, -120, -80,  j, 160, -80);
  }
  const gridNrms = new Float32Array(gridVerts.length);
  for (let i = 2; i < gridNrms.length; i += 3) gridNrms[i] = 1;
  const gridPosBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, gridPosBuf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(gridVerts), gl.STATIC_DRAW);
  const gridNrmBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, gridNrmBuf);
  gl.bufferData(gl.ARRAY_BUFFER, gridNrms, gl.STATIC_DRAW);

  function drawBuffer(posBuf, nrmBuf, count, modelMat, rgb, alpha) {
    gl.uniformMatrix4fv(uModel, false, modelMat);
    gl.uniform4f(uColor, rgb[0], rgb[1], rgb[2], alpha);
    gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
    gl.enableVertexAttribArray(aPos);
    gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, nrmBuf);
    gl.enableVertexAttribArray(aNrm);
    gl.vertexAttribPointer(aNrm, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, count);
  }

  // Camera pointer interactions
  let dragging = false, panning = false, lastX = 0, lastY = 0;
  glCanvas.addEventListener("contextmenu", e => e.preventDefault());
  glCanvas.addEventListener("pointerdown", e => {
    dragging = true;
    panning = e.shiftKey || e.button === 2;
    lastX = e.clientX; lastY = e.clientY;
    state.camGoal = null;
    glCanvas.setPointerCapture(e.pointerId);
  });
  glCanvas.addEventListener("pointermove", e => {
    if (!dragging) return;
    const dx = e.clientX - lastX, dy = e.clientY - lastY;
    lastX = e.clientX; lastY = e.clientY;
    if (panning) {
      const cy = Math.cos(state.camYaw), sy = Math.sin(state.camYaw);
      const scale = state.camDist * 0.0014;
      state.camTarget[0] -= (-sy * dx) * scale;
      state.camTarget[1] -= (cy * dx) * scale;
      state.camTarget[2] += dy * scale;
    } else {
      state.camYaw -= dx * 0.008;
      state.camPitch = Math.max(-1.25, Math.min(1.42, state.camPitch + dy * 0.008));
    }
  });
  glCanvas.addEventListener("pointerup", () => { dragging = false; });
  glCanvas.addEventListener("wheel", e => {
    e.preventDefault();
    state.camDist = Math.max(95, Math.min(540, state.camDist * (1 + e.deltaY * 0.001)));
  }, { passive: false });

  // UI hooks
  const angleSlider = document.getElementById("angleSlider");
  const collarSlider = document.getElementById("collarSlider");
  const angleVal = document.getElementById("angleVal");
  const collarVal = document.getElementById("collarVal");
  const gearBadge = document.getElementById("gearBadge");
  const btnPlay = document.getElementById("btnPlay");
  const chkAutoCollar = document.getElementById("chkAutoCollar");
  const speedSel = document.getElementById("speedSel");
  const springSel = document.getElementById("springSel");
  const camSpringSel = document.getElementById("camSpringSel");
  const camPreloadSlider = document.getElementById("camPreloadSlider");
  const camPreloadVal = document.getElementById("camPreloadVal");

  function setAngleAndCollar(reqAngle, reqCollar, fromUser = true) {
    let ang = Math.max(-10, Math.min(17, reqAngle));
    let col = Math.max(0, Math.min(14, reqCollar));
    let blocked = false;
    if (fromUser && state.autoCollar && ang > 10.0) {
      col = Math.max(col, 13.0);
    }
    if (ang > 10.0 && col < 3.5) {
      ang = 10.0;
      blocked = true;
    }
    state.angle = ang;
    state.collarLift = col;
    state.gateBlocked = blocked;
    angleSlider.value = ang.toFixed(1);
    collarSlider.value = col.toFixed(1);
  }

  angleSlider.addEventListener("input", () => {
    state.playing = false;
    btnPlay.textContent = "Play Cycle";
    setAngleAndCollar(parseFloat(angleSlider.value), parseFloat(collarSlider.value), true);
  });
  collarSlider.addEventListener("input", () => {
    state.playing = false;
    btnPlay.textContent = "Play Cycle";
    setAngleAndCollar(parseFloat(angleSlider.value), parseFloat(collarSlider.value), false);
  });
  chkAutoCollar.addEventListener("change", () => {
    state.autoCollar = chkAutoCollar.checked;
    setAngleAndCollar(state.angle, state.collarLift, true);
  });
  btnPlay.addEventListener("click", () => {
    state.playing = !state.playing;
    btnPlay.textContent = state.playing ? "Pause Cycle" : "Play Cycle";
  });
  speedSel.addEventListener("change", () => { state.speed = parseFloat(speedSel.value); });
  springSel.addEventListener("change", () => {
    state.springRate = parseFloat(springSel.value);
    drawForceChart();
  });
  camSpringSel.addEventListener("change", () => {
    state.camSpringRate = parseFloat(camSpringSel.value);
    drawForceChart();
  });
  camPreloadSlider.addEventListener("input", () => {
    const comp0 = parseFloat(camPreloadSlider.value);
    state.camSeatRearY = 113.4 - comp0;
    camPreloadVal.textContent = `${comp0.toFixed(1)} mm @ 0\u00b0`;
    drawForceChart();
  });

  document.querySelectorAll("[data-pose]").forEach(b => {
    b.addEventListener("click", () => {
      state.playing = false;
      btnPlay.textContent = "Play Cycle";
      const [a, c] = b.dataset.pose.split(",").map(Number);
      setAngleAndCollar(a, c, false);
    });
  });

  const camPresets = {
    iso:    { yaw: -0.78, pitch: 0.34, dist: 295, target: [0, 38, 92] },
    side:   { yaw: 0.02, pitch: 0.04, dist: 265, target: [0, 34, 80] },
    gate:   { yaw: -0.52, pitch: 1.18, dist: 195, target: [0, 14, 102] },
    spring: { yaw: -0.78, pitch: 0.24, dist: 215, target: [0, 74, 58] },
  };
  document.querySelectorAll("[data-cam]").forEach(b => {
    b.addEventListener("click", () => {
      document.querySelectorAll("[data-cam]").forEach(x => x.classList.remove("active"));
      b.classList.add("active");
      state.camGoal = camPresets[b.dataset.cam];
    });
  });

  const btnXray = document.getElementById("btnXray");
  btnXray.addEventListener("click", () => {
    state.xray = !state.xray;
    btnXray.classList.toggle("active", state.xray);
  });
  const btnExplode = document.getElementById("btnExplode");
  btnExplode.addEventListener("click", () => {
    state.exploded = !state.exploded;
    btnExplode.classList.toggle("active", state.exploded);
  });
  const btnRig = document.getElementById("btnRig");
  btnRig.addEventListener("click", () => {
    state.showRig = !state.showRig;
    btnRig.classList.toggle("active", state.showRig);
  });

  // 2D Force Chart
  const forceCanvas = document.getElementById("forceCanvas");
  function drawForceChart() {
    const dpr = window.devicePixelRatio || 1;
    const w = forceCanvas.clientWidth || 680;
    const h = 155;
    if (forceCanvas.width !== Math.round(w*dpr) || forceCanvas.height !== Math.round(h*dpr)) {
      forceCanvas.width = Math.round(w*dpr);
      forceCanvas.height = Math.round(h*dpr);
    }
    const ctx = forceCanvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const padL = 44, padR = 14, padT = 14, padB = 26;
    const pw = w - padL - padR, ph = h - padT - padB;
    const minA = -10, maxA = 17;
    const pts = [];
    let maxAbsN = 10;
    let peakBreakN = 0;
    for (let a = minA; a <= maxA + 0.001; a += 0.25) {
      const k = getKinematics(a);
      pts.push({ a, fN: k.knobForceN, baseN: k.baseKnobForceN });
      maxAbsN = Math.max(maxAbsN, Math.abs(k.knobForceN), Math.abs(k.baseKnobForceN));
      if (Math.abs(a) <= 6.5) peakBreakN = Math.max(peakBreakN, Math.abs(k.knobForceN));
    }
    const yMax = Math.ceil((maxAbsN * 1.15) / 10) * 10;
    const xOf = a => padL + ((a - minA) / (maxA - minA)) * pw;
    const yOf = f => padT + ph * 0.5 - (f / yMax) * (ph * 0.48);

    // Subtle horizontal zero + grid
    const cs = getComputedStyle(document.documentElement);
    const fg = cs.getPropertyValue("--foreground").trim() || "#e2e8f0";
    const muted = cs.getPropertyValue("--muted-foreground").trim() || "#94a3b8";
    const c1 = cs.getPropertyValue("--chart-1").trim() || "#38bdf8";
    const c2 = cs.getPropertyValue("--chart-2").trim() || "#22c55e";
    const c3 = cs.getPropertyValue("--chart-3").trim() || "#f59e0b";
    const revCol = cs.getPropertyValue("--destructive").trim() || "#ef4444";

    ctx.strokeStyle = "rgba(148,163,184,0.18)";
    ctx.lineWidth = 1;
    [-yMax*0.5, 0, yMax*0.5].forEach(v => {
      const yy = yOf(v);
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(w - padR, yy); ctx.stroke();
      ctx.fillStyle = muted;
      ctx.font = "10px ui-monospace, monospace";
      ctx.textAlign = "right";
      ctx.fillText((v * 0.224809).toFixed(1) + "lb", padL - 5, yy + 3);
    });

    // Gate stop & switch markers
    [[-8, "Up", c2], [8, "Dn", c2], [10, "Gate", c3], [15, "Rev", revCol]].forEach(([a, lbl, col]) => {
      const xx = xOf(a);
      ctx.strokeStyle = col;
      ctx.globalAlpha = 0.45;
      ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(xx, padT); ctx.lineTo(xx, h - padB); ctx.stroke();
      ctx.setLineDash([]);
      ctx.globalAlpha = 0.9;
      ctx.fillStyle = col;
      ctx.font = "bold 9px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(lbl, xx, padT + 8);
    });
    ctx.globalAlpha = 1;

    // Dashed base-spring reference curve
    ctx.strokeStyle = muted;
    ctx.globalAlpha = 0.65;
    ctx.lineWidth = 1.5;
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    pts.forEach((p, idx) => {
      const x = xOf(p.a), y = yOf(p.baseN);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.globalAlpha = 1;

    // Solid total Kthunk curve
    ctx.strokeStyle = c1;
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    pts.forEach((p, idx) => {
      const x = xOf(p.a), y = yOf(p.fN);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // X labels
    ctx.fillStyle = muted;
    ctx.font = "10px ui-monospace, monospace";
    ctx.textAlign = "center";
    [-10, -5, 0, 5, 10, 15, 17].forEach(a => {
      ctx.fillText(a + "°", xOf(a), h - 8);
    });

    // Live cursor
    const kNow = getKinematics(state.angle);
    const cx = xOf(state.angle), cy = yOf(kNow.knobForceN);
    ctx.strokeStyle = fg;
    ctx.globalAlpha = 0.35;
    ctx.beginPath(); ctx.moveTo(cx, padT); ctx.lineTo(cx, h - padB); ctx.stroke();
    ctx.globalAlpha = 1;
    ctx.fillStyle = c1;
    ctx.beginPath(); ctx.arc(cx, cy, 4.5, 0, Math.PI*2); ctx.fill();
    ctx.strokeStyle = fg; ctx.lineWidth = 1.5; ctx.stroke();

    const peak17N = Math.abs(getKinematics(17).knobForceN);
    document.getElementById("peakForceLabel").textContent =
      `Kthunk Break: ${(peakBreakN*0.224809).toFixed(1)} lbf · @+17°: ${(peak17N*0.224809).toFixed(1)} lbf`;
  }

  // Smooth shift-cycle timeline (seconds -> [angle, collarLift])
  // Cycle: 0->-10 (Upshift)->0 -> +10 (Downshift hit gate) -> lift collar -> +17 (Reverse) -> 0
  function evalCycle(tSec) {
    const T = 8.4;
    const t = ((tSec % T) + T) % T;
    const ease = (u) => u <= 0 ? 0 : u >= 1 ? 1 : u*u*(3 - 2*u);
    if (t < 0.7) return [0, 0];
    if (t < 1.7) return [-10 * ease((t-0.7)/1.0), 0];
    if (t < 2.2) return [-10, 0];
    if (t < 3.0) return [-10 * (1 - ease((t-2.2)/0.8)), 0];
    if (t < 3.4) return [0, 0];
    if (t < 4.3) return [10 * ease((t-3.4)/0.9), 0];
    if (t < 4.9) return [10, 13 * ease((t-4.3)/0.6)];
    if (t < 5.9) return [10 + 7 * ease((t-4.9)/1.0), 13];
    if (t < 6.6) return [17, 13];
    if (t < 7.8) {
      const u = ease((t-6.6)/1.2);
      return [17 * (1 - u), 13 * (1 - u)];
    }
    return [0, 0];
  }

  let lastTs = performance.now();
  function frame(ts) {
    const dt = Math.min(0.05, (ts - lastTs) / 1000);
    lastTs = ts;

    if (state.playing) {
      state.playTime += dt * state.speed;
      const [a, c] = evalCycle(state.playTime);
      setAngleAndCollar(a, c, false);
    }

    // Smooth camera preset glide & explode animation
    if (state.camGoal) {
      state.camYaw += (state.camGoal.yaw - state.camYaw) * 0.14;
      state.camPitch += (state.camGoal.pitch - state.camPitch) * 0.14;
      state.camDist += (state.camGoal.dist - state.camDist) * 0.14;
      for (let i = 0; i < 3; i++) state.camTarget[i] += (state.camGoal.target[i] - state.camTarget[i]) * 0.14;
    }
    const expTarget = state.exploded ? 1.0 : 0.0;
    state.explodeFactor += (expTarget - state.explodeFactor) * 0.14;

    // Resize WebGL canvas sharply
    const dpr = window.devicePixelRatio || 1;
    const cw = glCanvas.clientWidth || 728, ch = glCanvas.clientHeight || 410;
    if (glCanvas.width !== Math.round(cw*dpr) || glCanvas.height !== Math.round(ch*dpr)) {
      glCanvas.width = Math.round(cw*dpr);
      glCanvas.height = Math.round(ch*dpr);
    }
    gl.viewport(0, 0, glCanvas.width, glCanvas.height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);

    const eye = [
      state.camTarget[0] + state.camDist * Math.cos(state.camPitch) * Math.cos(state.camYaw),
      state.camTarget[1] - state.camDist * Math.cos(state.camPitch) * Math.sin(state.camYaw),
      state.camTarget[2] + state.camDist * Math.sin(state.camPitch),
    ];
    const proj = m4Perspective(38 * Math.PI / 180, cw / ch, 5, 1800);
    const view = m4LookAt(eye, state.camTarget, [0, 0, 1]);
    gl.uniformMatrix4fv(uProj, false, proj);
    gl.uniformMatrix4fv(uView, false, view);
    gl.uniform3f(uCamPos, eye[0], eye[1], eye[2]);

    // Reference grid lines
    gl.uniformMatrix4fv(uModel, false, m4Identity());
    gl.uniform4f(uColor, 0.58, 0.64, 0.72, 0.20);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindBuffer(gl.ARRAY_BUFFER, gridPosBuf);
    gl.enableVertexAttribArray(aPos);
    gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, gridNrmBuf);
    gl.enableVertexAttribArray(aNrm);
    gl.vertexAttribPointer(aNrm, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.LINES, 0, gridVerts.length / 3);

    // Kinematic matrices
    const kin = getKinematics(state.angle);
    const pivToOrigin = m4Translate(0, 0, -PIVOT_Z);
    const originToPiv = m4Translate(0, 0, PIVOT_Z);
    const leverRot = m4Mul(originToPiv, m4Mul(m4RotX(-state.angle), pivToOrigin));
    const camPivToOrig = m4Translate(0, -CAM_PIVOT_Y, -CAM_PIVOT_Z);
    const camOrigToPiv = m4Translate(0, CAM_PIVOT_Y, CAM_PIVOT_Z);
    const camRockerRot = m4Mul(camOrigToPiv, m4Mul(m4RotX(kin.dRock), camPivToOrig));
    const rodModel = m4Mul(m4Translate(0, kin.ry, kin.rz), m4RotX(kin.raDeg));
    const camSpringModel = m4Mul(m4Translate(0, kin.sy, kin.sz), m4RotX(kin.camTiltDeg));

    // Update dynamic helical coils
    const yRearEnd = 92.5 - kin.ry;
    const sRear = buildSpringMesh(yRearEnd - kin.lRear, yRearEnd, 12.21, 2.0, 7.5, 12);
    gl.bindBuffer(gl.ARRAY_BUFFER, rearSpringBuf.pos);
    gl.bufferData(gl.ARRAY_BUFFER, sRear.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, rearSpringBuf.nrm);
    gl.bufferData(gl.ARRAY_BUFFER, sRear.nrm, gl.DYNAMIC_DRAW);
    rearSpringBuf.count = sRear.count;

    const yFrontStart = 101.5 - kin.ry;
    const sFront = buildSpringMesh(yFrontStart, yFrontStart + kin.lFront, 12.21, 2.0, 7.5, 12);
    gl.bindBuffer(gl.ARRAY_BUFFER, frontSpringBuf.pos);
    gl.bufferData(gl.ARRAY_BUFFER, sFront.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, frontSpringBuf.nrm);
    gl.bufferData(gl.ARRAY_BUFFER, sFront.nrm, gl.DYNAMIC_DRAW);
    frontSpringBuf.count = sFront.count;

    const sCam = buildSpringMesh(0, kin.lCam, 12.50, 2.1, 5.5, 12);
    gl.bindBuffer(gl.ARRAY_BUFFER, camSpringBuf.pos);
    gl.bufferData(gl.ARRAY_BUFFER, sCam.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, camSpringBuf.nrm);
    gl.bufferData(gl.ARRAY_BUFFER, sCam.nrm, gl.DYNAMIC_DRAW);
    camSpringBuf.count = sCam.count;

    function getModelAndAlpha(m) {
      const ev = EXPLODE_VEC[m.id] || [0,0,0];
      const ef = state.explodeFactor;
      const expMat = m4Translate(ev[0]*ef, ev[1]*ef, ev[2]*ef);
      let model = expMat;
      if (m.group === "lever" || m.group === "plate_lever") {
        model = m4Mul(leverRot, expMat);
      } else if (m.group === "cam_rocker") {
        model = m4Mul(expMat, camRockerRot);
      } else if (m.group === "collar") {
        model = m4Mul(leverRot, m4Mul(m4Translate(0, 0, state.collarLift), expMat));
      } else if (m.group === "rod") {
        model = m4Mul(expMat, rodModel);
      }
      const alpha = state.xray ? m.alphaXray : m.alpha;
      return { model, alpha };
    }

    // Two-pass render: opaque first, translucent second
    const items = meshes
      .filter(m => state.showRig || m.group !== "rig")
      .map(m => ({ m, ...getModelAndAlpha(m) }));

    gl.disable(gl.BLEND);
    gl.depthMask(true);
    for (const it of items) {
      if (it.alpha < 0.99) continue;
      drawBuffer(it.m.posBuf, it.m.nrmBuf, it.m.count, it.model, it.m.rgb, 1.0);
    }
    // Dynamic coaxial base springs (opaque pass)
    const sprExp = EXPLODE_VEC.rod_end;
    const sprModel = m4Mul(m4Translate(sprExp[0]*state.explodeFactor, sprExp[1]*state.explodeFactor, sprExp[2]*state.explodeFactor), rodModel);
    drawBuffer(rearSpringBuf.pos, rearSpringBuf.nrm, rearSpringBuf.count, sprModel, [0.10, 0.72, 0.30], 1.0);
    drawBuffer(frontSpringBuf.pos, frontSpringBuf.nrm, frontSpringBuf.count, sprModel, [0.10, 0.72, 0.30], 1.0);

    // Dynamic V-Cam Kthunk spring (Red 1804N19 / Blue 1804N159 / Green 1804N115)
    if (state.camSpringRate > 0) {
      const camExpModel = m4Mul(m4Translate(0, 28*state.explodeFactor, 12*state.explodeFactor), camSpringModel);
      const camRgb = state.camSpringRate >= 38 ? [0.86, 0.16, 0.16]
                   : state.camSpringRate >= 25 ? [0.15, 0.45, 0.90]
                   : [0.10, 0.72, 0.30];
      drawBuffer(camSpringBuf.pos, camSpringBuf.nrm, camSpringBuf.count, camExpModel, camRgb, 1.0);
    }

    gl.enable(gl.BLEND);
    gl.depthMask(false);
    for (const it of items) {
      if (it.alpha >= 0.99) continue;
      drawBuffer(it.m.posBuf, it.m.nrmBuf, it.m.count, it.model, it.m.rgb, it.alpha);
    }
    gl.depthMask(true);

    // Update UI readouts
    angleVal.textContent = `${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}°`;
    collarVal.textContent = `${state.collarLift.toFixed(1)} mm`;

    const swUp = state.angle <= -8.0;
    const swDown = state.angle >= 8.0 && state.angle < 14.5;
    const swRev = state.angle >= 15.0;
    document.getElementById("swUp").classList.toggle("on", swUp);
    document.getElementById("swDown").classList.toggle("on", swDown || state.angle >= 8.0);
    document.getElementById("swRev").classList.toggle("on", swRev);

    gearBadge.className = "badge-state";
    if (state.gateBlocked) {
      gearBadge.textContent = "LOCKED AT GATE (+10.0°) — Lift Collar!";
      gearBadge.classList.add("locked");
    } else if (swRev) {
      gearBadge.textContent = `REVERSE (+${state.angle.toFixed(1)}°)`;
      gearBadge.classList.add("reverse");
    } else if (swDown) {
      gearBadge.textContent = `DOWNSHIFT (+${state.angle.toFixed(1)}°)`;
      gearBadge.classList.add("active-gear");
    } else if (swUp) {
      gearBadge.textContent = `UPSHIFT (${state.angle.toFixed(1)}°)`;
      gearBadge.classList.add("active-gear");
    } else {
      gearBadge.textContent = `TRAVEL (${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}°)`;
      if (Math.abs(state.angle) < 0.4) gearBadge.textContent = "NEUTRAL (0.0°)";
    }

    const throwMm = Math.abs(KNOB_ARM_MM * Math.sin(state.angle * Math.PI / 180));
    const fN = Math.abs(kin.knobForceN);
    document.getElementById("statForce").textContent =
      `${throwMm.toFixed(1)} mm · ${(fN*0.224809).toFixed(1)} lbf (${fN.toFixed(0)} N)`;
    document.getElementById("statRearSpr").textContent = `${kin.lRear.toFixed(1)} / ${kin.lFront.toFixed(1)} mm`;
    const camComp = Math.max(0, CAM_FREE_LEN - kin.lCam);
    document.getElementById("statCamSpr").textContent =
      state.camSpringRate > 0 ? `${kin.lCam.toFixed(1)} mm (${camComp.toFixed(1)} comp)` : "Off";
    const gateTxt = state.collarLift >= 3.5 ? "Rev Cleared" : (state.angle >= 9.9 ? "Gate Stop" : "Locked <=10°");
    document.getElementById("statRod").textContent = `${kin.dRock >= 0 ? "+" : ""}${kin.dRock.toFixed(1)}° · ${gateTxt}`;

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
  html, body {
    background: #0b1120;
    color: #e2e8f0;
    padding: 18px 20px 28px;
  }
  .hub-hdr {
    max-width: 1240px;
    margin: 0 auto 14px;
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
    flex-wrap: wrap;
    border-bottom: 1px solid rgba(148, 163, 184, 0.18);
    padding-bottom: 10px;
  }
  .hub-hdr h1 {
    margin: 0;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.01em;
    color: #f8fafc;
  }
  .hub-hdr span {
    font-size: 12px;
    color: #94a3b8;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  .sim-root {
    max-width: 1240px;
    margin: 0 auto;
    display: grid;
    grid-template-columns: minmax(0, 1.35fr) minmax(360px, 1fr);
    grid-template-areas:
      "view ctrl"
      "view chart";
    gap: 14px;
    align-items: start;
  }
  .viewport-wrap { grid-area: view; }
  .controls-grid { grid-area: ctrl; }
  .sim-root > .panel:last-child { grid-area: chart; }
  #glCanvas { height: 590px; }
  @media (max-width: 960px) {
    .sim-root {
      grid-template-columns: 1fr;
      grid-template-areas: "view" "ctrl" "chart";
    }
    #glCanvas { height: 430px; }
  }
</style>
"""


def main() -> None:
    meta, b64 = export_meshes()
    cam_table = compute_cam_table()
    html = (
        HTML_TEMPLATE
        .replace("__META_JSON__", json.dumps(meta))
        .replace("__GEOM_B64__", b64)
        .replace("__CAM_TABLE_JSON__", json.dumps(cam_table))
    )
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")

    hub_dir = CAD_DIR / "motion_simulator_hub"
    hub_dir.mkdir(parents=True, exist_ok=True)
    hub_hdr = (
        '<div class="hub-hdr">'
        '<h1>Sequential Sim Shifter v3 &mdash; Interactive 3D Motion &amp; Spring Simulator</h1>'
        '<span>25-Series Open Frame &middot; 2&times; 608-2RS + 2&times; 7804K113 Bearings &middot; V-Cam Kthunk + Coaxial Springs</span>'
        '</div>'
    )
    hub_html = (
        html
        .replace("</head>", HUB_CSS + "\n</head>")
        .replace("<body>", "<body>\n" + hub_hdr)
    )
    hub_index = hub_dir / "index.html"
    hub_index.write_text(hub_html, encoding="utf-8")
    print(f"Wrote {hub_index} ({hub_index.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

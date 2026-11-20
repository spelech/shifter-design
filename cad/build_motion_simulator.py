#!/usr/bin/env python3
"""
Builds a self-contained interactive 3D WebGL + virtual-work force-curve HTML motion simulator
(`/home/steve/.t3/projects/shifter-design/cad/motion_simulator.html` & `motion_simulator_hub/index.html`)
directly from the real OpenSCAD v3 Architecture A geometry in `sequential_shifter.scad`.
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

# (id, label, scad_expr, rgb_hex, alpha, group, alpha_xray)
MESH_SPECS = [
    # Rig & Drop-In M8 T-Nuts
    ("simlab",          "Sim-Lab 40x80 Slot-8 Arm",   "ots_simlab();",                                  "#475569", 0.36, "rig",          0.18),
    ("tnuts",           "Sim-Lab M8 Drop-In T-Nuts",  "ots_tnuts();",                                   "#EAB308", 1.00, "tnuts",        1.00),
    ("spine",           "5537T951 M8 Base Spine",     "ots_spine();",                                   "#CBD5E1", 1.00, "fixed",        0.55),

    # Fixed Frame & Printed Housings
    ("base_spacer",     "Printed Base Spacer",        "part_base_spacer();",                            "#2563EB", 1.00, "fixed",        0.82),
    ("cam_cradle_f",    "Front (+Y) Cam Cradle",      "part_cam_cradle();",                             "#0EA5E9", 1.00, "cradle_f",     0.42),
    ("cam_cradle_r",    "Rear (-Y) Cam Cradle",       "rotate([0,0,180]) part_cam_cradle();",           "#0EA5E9", 1.00, "cradle_r",     0.42),
    ("gate",            "Printed Lockout Gate",       "part_gate();",                                   "#10B981", 1.00, "fixed",        0.52),
    ("pico_mount",      "Printed Rear Pico Pod",      "part_pico_mount();",                             "#8B5CF6", 1.00, "pico",         0.68),
    ("bearing_sleeve",  "608->1/4\" Sleeves (2x)",    "part_bearing_sleeve();",                         "#14B8A6", 1.00, "fixed",        1.00),
    ("bearings",        "User 608-2RS Bearings (2x)", "ots_bearings();",                                "#64748B", 1.00, "fixed",        1.00),
    ("fixed_bolts",     "M8 Rig & 1/4\"-20 Bolts",    "ots_bolts();",                                   "#334155", 1.00, "fixed",        0.92),
    ("switches",        "7779K62 Switches (3x)",      "ots_switches();",                                "#18181B", 1.00, "fixed",        1.00),
    ("pico",            "Raspberry Pi Pico",          "ots_pico();",                                    "#16A34A", 1.00, "pico",         0.90),
    ("outer_plates",    "47065T278 3\"x3\" Towers",   "ots_towers();",                                  "#E2E8F0", 0.52, "plate_fixed",  0.15),

    # Guided Preload Caps (translate along +-Y with preload sliders!)
    ("spring_cap_f",    "Front Spring Cap",           "part_spring_cap_single();",                      "#EC4899", 1.00, "cap_f",        0.95),
    ("spring_cap_r",    "Rear Spring Cap",            "rotate([0,0,180]) part_spring_cap_single();",    "#EC4899", 1.00, "cap_r",        0.95),

    # Articulated Front (+Y) 2x R4-2Z Cam Rocker (rotates around (0, +54.0, 48.3))
    ("rocker_f",        "Front Cam Rocker Arm",       "part_cam_rocker();",                             "#84CC16", 1.00, "rocker_f",     1.00),
    ("shims_f",         "Front R4-2Z Shims (2x)",     "part_roller_shim_pair();",                       "#F97316", 1.00, "rocker_f",     1.00),
    ("roller_f",        "Front 2x R4-2Z + 1/4\" SHCS","ots_cam_roller_single();",                       "#64748B", 1.00, "rocker_f",     1.00),

    # Articulated Rear (-Y) 2x R4-2Z Cam Rocker (rotates around (0, -54.0, 48.3))
    ("rocker_r",        "Rear Cam Rocker Arm",        "rotate([0,0,180]) part_cam_rocker();",           "#84CC16", 1.00, "rocker_r",     1.00),
    ("shims_r",         "Rear R4-2Z Shims (2x)",      "rotate([0,0,180]) part_roller_shim_pair();",     "#F97316", 1.00, "rocker_r",     1.00),
    ("roller_r",        "Rear 2x R4-2Z + 1/4\" SHCS", "rotate([0,0,180]) ots_cam_roller_single();",     "#64748B", 1.00, "rocker_r",     1.00),

    # Moving Lever Group (rotates around (0, 0, pivot_z = 80.5))
    ("lever_core",      "Lever Core + Opposed Cams",  "part_lever_core();",                             "#06B6D4", 1.00, "lever",        1.00),
    ("stick",           "99086A352 3/8\"-16x8\" Rod", "ots_stick();",                                   "#F1F5F9", 1.00, "lever",        1.00),
    ("knob",            "Printed Shift Knob",         "part_knob();",                                   "#EF4444", 1.00, "lever",        1.00),
    ("yoke_bolts",      "1/4\"-20 Yoke Bolts (4x)",   "ots_yoke_bolts();",                              "#334155", 1.00, "lever",        1.00),
    ("yoke_plates",     "47065T278 Lever Yoke",       "ots_yoke();",                                    "#94A3B8", 0.90, "plate_lever",  0.28),

    # Lift-Up Reverse Lockout Collar
    ("collar",          "Reverse Lockout Collar",     "part_collar();",                                 "#F59E0B", 1.00, "collar",       1.00),
]


def compute_cam_table() -> list[dict]:
    """Solve exact 0.25-deg Front (+Y) cam rocker kinematics directly from cam_lobe_pts in sequential_shifter.scad.
    By exact 180-deg Z symmetry, Rear (-Y) rocker deflection at lever angle `a` equals Front deflection at `-a`!
    """
    txt = SCAD_FILE.read_text(encoding="utf-8")
    m = re.search(r"cam_lobe_pts\s*=\s*\[(.*?)\];", txt, re.S)
    if not m:
        raise RuntimeError("Could not find cam_lobe_pts in sequential_shifter.scad")
    pts = [(float(y), float(z)) for y, z in re.findall(r"\[([0-9.\-]+),\s*([0-9.\-]+)\]", m.group(1))]

    pivot_z = 80.5
    yp, zp = 54.0, 48.3
    ry0, rz0 = 50.0, 70.3
    sy0_abs, sz0_abs = 59.5, 82.8
    rb = 15.875 * 0.5  # 7.9375 mm (R4-2Z 5/8" OD)

    l_arm = math.hypot(ry0 - yp, rz0 - zp)
    th0 = math.degrees(math.atan2(rz0 - zp, ry0 - yp))  # ~100.305 deg

    def seg_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
        vx, vy = bx - ax, by - ay
        wx, wy = px - ax, py - ay
        l2 = vx * vx + vy * vy
        t = 0.0 if l2 == 0.0 else max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
        return math.hypot(px - (ax + t * vx), py - (ay + t * vy))

    def rot_pt(y: float, z: float, ang_deg: float) -> tuple[float, float]:
        # OpenSCAD rotate([-ang, 0, 0]) around (0, pivot_z)
        a = math.radians(ang_deg)
        dz = z - pivot_z
        return (y * math.cos(a) + dz * math.sin(a), pivot_z - y * math.sin(a) + dz * math.cos(a))

    rows = []
    # Cover -17.5..+17.5 deg so both evalFront(ang) and evalRear(ang)=evalFront(-ang) are exact across [-10..+17]!
    steps = int(round((17.5 - (-17.5)) / 0.25))
    for i in range(steps + 1):
        ang = round(-17.5 + i * 0.25, 4)
        if ang <= 0.0:
            # Exact concentric circular dwell arc -> 0.0000 deg deflection, zero drag!
            dth_deg = 0.0
        else:
            rpts = [rot_pt(y, z, ang) for y, z in pts]
            # Roller pushes outward (+Y), so polar angle `th` decreases from th0 (~100.3 deg) toward ~75 deg
            lo, hi = 60.0, th0 + 0.5
            for _ in range(44):
                mid = 0.5 * (lo + hi)
                rcy = yp + l_arm * math.cos(math.radians(mid))
                rcz = zp + l_arm * math.sin(math.radians(mid))
                md = min(
                    seg_dist(rcy, rcz, rpts[j][0], rpts[j][1], rpts[(j + 1) % len(rpts)][0], rpts[(j + 1) % len(rpts)][1])
                    for j in range(len(rpts))
                )
                if md < rb:
                    # Inside contact envelope -> move outward (+Y = smaller polar angle)
                    hi = mid
                else:
                    lo = mid
            th = 0.5 * (lo + hi)
            dth_deg = max(0.0, th0 - th)  # positive X-rotation in OpenSCAD moves top of rocker toward +Y!

        # OpenSCAD rotate([dth_deg, 0, 0]) around (yp, zp):
        # y' = yp + dy*cos(d) - dz*sin(d); z' = zp + dy*sin(d) + dz*cos(d) -- wait:
        # In OpenSCAD, rotate([rx, 0, 0]) gives y' = y*cos(rx) - z*sin(rx), z' = y*sin(rx) + z*cos(rx).
        # For dz > 0 (above pivot) and dth_deg > 0, y' decreases unless rx = -dth_deg? Wait:
        # Let's check sequential_shifter.scad! In sequential_shifter.scad:
        # rocker_deflect_deg(a) returns POSITIVE value or NEGATIVE? Let's match physical +Y outward motion:
        # Moving (50.0, 70.3) outward to +Y (>50.0) requires dy' > dy, so -dz*sin(rx) > 0 -> rx < 0!
        rx_rad = -math.radians(dth_deg)
        dy0, dz0 = sy0_abs - yp, sz0_abs - zp
        sy = yp + dy0 * math.cos(rx_rad) - dz0 * math.sin(rx_rad)
        sz = zp + dy0 * math.sin(rx_rad) + dz0 * math.cos(rx_rad)
        rows.append({
            "a": ang,
            "rx": round(-dth_deg, 4),  # exact OpenSCAD rotate([rx, 0, 0]) angle in degrees
            "sy": round(sy, 4),
            "sz": round(sz, 4),
        })
    return rows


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
                ["openscad", "--export-format", "binstl", "-D", 'part_select="none"', "-D", "$fn=22", "-o", str(stl_p), str(scad_p)],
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
<title>Sequential Sim Shifter v3 (Architecture A) — Interactive Motion &amp; Spring Simulator</title>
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
    padding: 15px;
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
    border: 1px solid var(--border, rgba(148,163,184,0.28));
    background: rgba(15, 23, 42, 0.82);
    color: #e2e8f0;
    border-radius: 7px;
    padding: 4px 9px;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    backdrop-filter: blur(6px);
    transition: border-color 0.15s, background 0.15s, color 0.15s;
  }
  .btn-chip:hover { border-color: #38bdf8; }
  .btn-chip.active {
    background: #0284c7;
    color: #f8fafc;
    border-color: #38bdf8;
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
    color: #94a3b8;
    background: rgba(15, 23, 42, 0.82);
    border: 1px solid rgba(148,163,184,0.22);
    border-radius: 6px;
    padding: 3px 8px;
    backdrop-filter: blur(6px);
  }

  .badge-state {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
    border: 1px solid rgba(148,163,184,0.28);
    background: rgba(15, 23, 42, 0.88);
    backdrop-filter: blur(6px);
  }
  .badge-state.locked { border-color: #f59e0b; color: #fbbf24; }
  .badge-state.reverse { border-color: #ef4444; color: #f87171; }
  .badge-state.active-gear { border-color: #22c55e; color: #4ade80; }

  .controls-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 11px;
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
    border: 1px solid rgba(148,163,184,0.26);
    background: #1e293b;
    color: #e2e8f0;
    border-radius: 7px;
    padding: 6px 10px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: border-color 0.15s, background 0.15s;
  }
  .btn:hover { border-color: #38bdf8; }
  .btn.primary {
    background: #0284c7;
    color: #f8fafc;
    border-color: #38bdf8;
  }

  .sliders-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 11px;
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
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    color: #38bdf8;
  }

  input[type="range"] {
    width: 100%;
    accent-color: #38bdf8;
    cursor: pointer;
  }

  .select-inline {
    background: #1e293b;
    color: #e2e8f0;
    border: 1px solid rgba(148,163,184,0.26);
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 11px;
    width: 100%;
  }

  .telemetry-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
    gap: 8px;
  }

  .stat-cell {
    background: #1e293b;
    border: 1px solid rgba(148,163,184,0.2);
    border-radius: 8px;
    padding: 7px 10px;
  }

  .stat-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #94a3b8;
  }

  .stat-value {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12.5px;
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
    border: 1px solid rgba(148,163,184,0.22);
    background: #1e293b;
    font-size: 11px;
    font-weight: 600;
  }

  .sw-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #64748b;
    opacity: 0.45;
  }

  .sw-pill.on { border-color: #22c55e; }
  .sw-pill.on .sw-dot { background: #22c55e; opacity: 1; box-shadow: 0 0 8px #22c55e; }
  .sw-pill.rev.on { border-color: #ef4444; }
  .sw-pill.rev.on .sw-dot { background: #ef4444; box-shadow: 0 0 8px #ef4444; }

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
    height: 165px;
  }

  .toggle-label {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 11px;
    color: #94a3b8;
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
        <button class="btn-chip" data-cam="cams">Opposed Cams</button>
        <button class="btn-chip" data-cam="tnuts">M8 T-Nut Slot</button>
        <button class="btn-chip" data-cam="gate">Top Gate</button>
      </div>
      <div class="hud-chips">
        <button class="btn-chip active" id="btnXray">X-Ray Frame</button>
        <button class="btn-chip" id="btnExplode">Exploded</button>
        <button class="btn-chip active" id="btnRig">40x80 + T-Nuts</button>
      </div>
    </div>
    <div class="hud-bottom">
      <div class="hud-hint">Drag: Orbit &middot; Shift+Drag / Right-Drag: Pan &middot; Wheel: Zoom</div>
      <div class="badge-state" id="gearBadge">NEUTRAL (0.0&deg;)</div>
    </div>
  </div>

  <div class="panel controls-grid">
    <div class="transport-row">
      <div class="btn-group">
        <button class="btn primary" id="btnPlay">Pause Cycle</button>
        <button class="btn" data-pose="-10,0">Upshift (-10&deg;)</button>
        <button class="btn" data-pose="0,0">Center (0&deg;)</button>
        <button class="btn" data-pose="10,0">Downshift (+10&deg;)</button>
        <button class="btn" data-pose="10,10">Alt+Dn: Reverse</button>
        <button class="btn" data-pose="-10,10">Alt+Up: Neutral</button>
        <button class="btn" id="btnFlickDn" title="Simulate real-time Lagrangian ODE snap-release from +10 deg">&#9889; Flick +10&deg;</button>
        <button class="btn" id="btnFlickUp" title="Simulate real-time Lagrangian ODE snap-release from -10 deg">&#9889; Flick -10&deg;</button>
      </div>
      <div class="btn-group">
        <select id="dampSel" class="select-inline" title="Pivot Viscous Shear Damping" style="width:auto">
          <option value="0.15" selected>Nyogel 767A Shear Hub (Damped)</option>
          <option value="0.008">Bare Dry Bearings (Undamped)</option>
        </select>
        <select id="speedSel" class="select-inline" title="Playback Speed" style="width:auto">
          <option value="0.25">0.25x Slow-Mo</option>
          <option value="0.5">0.5x Speed</option>
          <option value="1" selected>1.0x Speed</option>
        </select>
      </div>
    </div>

    <div class="sliders-row">
      <div class="slider-box">
        <div class="slider-head">
          <span>Lever Angle (&plusmn;10.0&deg; Symmetric Throw)</span>
          <span class="mono-val" id="angleVal">0.0&deg;</span>
        </div>
        <input id="angleSlider" type="range" min="-10" max="10" step="0.1" value="0">
      </div>
      <div class="slider-box">
        <div class="slider-head">
          <span>Collar Lift (&ldquo;Alt Mode&rdquo; Gate Switch)</span>
          <span class="mono-val" id="collarVal">0.0 mm</span>
        </div>
        <input id="collarSlider" type="range" min="0" max="10.5" step="0.25" value="0">
        <label class="toggle-label">
          <input type="checkbox" id="chkAutoCollar" checked>
          Collar &ge;7.5 mm closes Gate SW_ALT (Push = Reverse, Pull = Neutral)
        </label>
      </div>
    </div>

    <div class="sliders-row">
      <div class="slider-box">
        <div class="slider-head">
          <span>Front (+Y Push: Downshift / Alt-Rev)</span>
          <span class="mono-val" id="frontPreloadVal">4.0 mm @ 0&deg;</span>
        </div>
        <select id="frontSpringSel" class="select-inline">
          <option value="54.29" selected>9584K32 Red Heavy (310 lbf/in = 54.3 N/mm)</option>
          <option value="35.03">9573K32 Blue Medium (200 lbf/in = 35.0 N/mm)</option>
          <option value="120.84">9588K32 Gold Extra-Heavy (Use &le;2.5mm preload)</option>
        </select>
        <input id="frontPreloadSlider" type="range" min="2.0" max="5.2" step="0.1" value="4.0">
      </div>

      <div class="slider-box">
        <div class="slider-head">
          <span>Rear (-Y Pull: Upshift / Alt-Neutral)</span>
          <span class="mono-val" id="rearPreloadVal">4.0 mm @ 0&deg;</span>
        </div>
        <select id="rearSpringSel" class="select-inline">
          <option value="54.29" selected>9584K32 Red Heavy (310 lbf/in = 54.3 N/mm)</option>
          <option value="35.03">9573K32 Blue Medium (200 lbf/in = 35.0 N/mm)</option>
          <option value="120.84">9588K32 Gold Extra-Heavy (Use &le;2.5mm preload)</option>
        </select>
        <input id="rearPreloadSlider" type="range" min="2.0" max="5.2" step="0.1" value="4.0">
      </div>
    </div>

    <div class="switches-row">
      <div class="sw-pill" id="swUp">
        <span>SW_UP (Pull &le;-8.5&deg;)</span>
        <span class="sw-dot"></span>
      </div>
      <div class="sw-pill" id="swDown">
        <span>SW_DOWN (Push &ge;+8.5&deg;)</span>
        <span class="sw-dot"></span>
      </div>
      <div class="sw-pill rev" id="swRev">
        <span id="swAltLabel">SW_ALT (Collar &ge;7.5mm)</span>
        <span class="sw-dot"></span>
      </div>
    </div>

    <div class="telemetry-row">
      <div class="stat-cell">
        <div class="stat-label">Knob Throw / Force</div>
        <div class="stat-value" id="statForce">0.0 mm &middot; 0.0 lbf</div>
      </div>
      <div class="stat-cell">
        <div class="stat-label">Front Spring (38.1 Free)</div>
        <div class="stat-value" id="statFrontSpr">34.1 mm (4.0 comp)</div>
      </div>
      <div class="stat-cell">
        <div class="stat-label">Rear Spring (38.1 Free)</div>
        <div class="stat-value" id="statRearSpr">34.1 mm (4.0 comp)</div>
      </div>
      <div class="stat-cell">
        <div class="stat-label">M8 T-Nut / Gate Status</div>
        <div class="stat-value" id="statStatus">Z=-8.4mm &middot; Locked</div>
      </div>
    </div>
  </div>

  <div class="panel">
    <div class="chart-head">
      <div class="chart-title">Architecture A Hand Force vs. Throw (Single Opposed 3/4&quot;&times;1.50&quot; Die-Spring Pair = Centering + Kthunk!)</div>
      <div class="mono-val" id="peakForceLabel">Break-Over: 21.9 lbf &middot; Drop-Off: -64%</div>
    </div>
    <canvas id="forceCanvas"></canvas>
  </div>
</div>

<script>
const META = __META_JSON__;
const GEOM_B64 = "__GEOM_B64__";
const CAM_TABLE = __CAM_TABLE_JSON__;

// Exact Architecture A geometric constants (mm) matching sequential_shifter.scad
const PIVOT_Z = 80.5;
const ROCK_PIV_Y = 54.0;
const ROCK_PIV_Z = 48.3;
const SPR_Z0 = 82.8;
const SPR_FREE_LEN = 38.10;   // 1.50" McMaster 9584K32 / 9573K32 / 9588K32
const SPR_NOM_SEAT_Y = 93.60; // Y of spring rear seat at default 4.0 mm preload (59.5 + 34.1 = 93.6)
const KNOB_ARM_MM = 128.5;    // Grip center (Z=209.0) above main pivot (Z=80.5)

const EXPLODE_VEC = {
  simlab: [0, 0, -30],
  tnuts: [0, 0, -18],
  spine: [0, 0, -10],
  base_spacer: [0, 0, 0],
  cam_cradle_f: [0, 34, 0],
  cam_cradle_r: [0, -34, 0],
  gate: [0, 0, 48],
  pico_mount: [0, -56, 0],
  bearing_sleeve: [0, 0, 0],
  bearings: [0, 0, 0],
  fixed_bolts: [0, 0, 0],
  switches: [0, 0, 0],
  pico: [0, -56, 0],
  outer_plates: [0, 0, 0],
  spring_cap_f: [0, 34, 0],
  spring_cap_r: [0, -34, 0],
  rocker_f: [0, 22, 22],
  shims_f: [0, 22, 22],
  roller_f: [0, 22, 22],
  rocker_r: [0, -22, 22],
  shims_r: [0, -22, 22],
  roller_r: [0, -22, 22],
  lever_core: [0, 0, 26],
  stick: [0, 0, 26],
  knob: [0, 0, 96],
  yoke_bolts: [0, 0, 26],
  yoke_plates: [0, 0, 26],
  collar: [0, 0, 68],
};

const state = {
  angle: 0,
  collarLift: 0,
  playing: true,
  flickActive: false,
  flickOmega: 0,
  viscDamp: 0.15,      // Nyogel 767A shear hub default (N*m*s/rad)
  playTime: 0,
  speed: 1.0,
  frontRate: 54.29,    // Verified 9584K32 Red (310 lbf/in = 54.29 N/mm)
  rearRate: 54.29,     // Verified 9584K32 Red (310 lbf/in = 54.29 N/mm)
  frontPreload: 4.0,   // mm compression at 0 deg -> seatY = 59.5 + (38.1 - preload)
  rearPreload: 4.0,    // mm compression at 0 deg
  xray: true,
  exploded: false,
  explodeFactor: 0,
  showRig: true,
  autoCollar: true,
  gateBlocked: false,
  camYaw: -0.76,
  camPitch: 0.32,
  camDist: 310,
  camTarget: [0, 0, 78],
  camGoal: null,
};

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
  // Matches OpenSCAD rotate([deg, 0, 0]): y' = y*cos - z*sin, z' = y*sin + z*cos
  const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
  return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]);
}
function m4RotZ180() {
  return new Float32Array([-1,0,0,0, 0,-1,0,0, 0,0,1,0, 0,0,0,1]);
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

function springRgbForRate(k) {
  if (k > 90) return [0.92, 0.72, 0.12]; // 9588K32 Gold Heavy
  if (k > 45) return [0.86, 0.16, 0.16]; // 9584K32 Red Medium-Heavy
  return [0.16, 0.48, 0.92];             // 9573K32 Blue Medium
}

function interpCamTable(angDeg) {
  const cl = Math.max(-17.5, Math.min(17.5, angDeg));
  const f = (cl + 17.5) / 0.25;
  const i0 = Math.min(CAM_TABLE.length - 2, Math.max(0, Math.floor(f)));
  const t = f - i0;
  const r0 = CAM_TABLE[i0], r1 = CAM_TABLE[i0 + 1];
  return {
    rx: r0.rx + t * (r1.rx - r0.rx),
    sy: r0.sy + t * (r1.sy - r0.sy),
    sz: r0.sz + t * (r1.sz - r0.sz),
  };
}

function evalUnitPose(activeAngDeg, preloadMm) {
  const p = interpCamTable(activeAngDeg);
  const seatY = 59.5 + (SPR_FREE_LEN - preloadMm);
  const dy = seatY - p.sy;
  const dz = SPR_Z0 - p.sz;
  const len = Math.hypot(dy, dz);
  const tiltDeg = Math.atan2(dz, dy) * 180 / Math.PI;
  return { rx: p.rx, sy: p.sy, sz: p.sz, seatY, len, tiltDeg };
}

function getKinematics(angDeg) {
  const front = evalUnitPose(angDeg, state.frontPreload);
  const rear  = evalUnitPose(-angDeg, state.rearPreload);

  const da = 0.06;
  const aLo = Math.max(-10.25, angDeg - da);
  const aHi = Math.min(10.25, angDeg + da);
  const dRad = ((aHi - aLo) * Math.PI) / 180 || 1e-5;

  const fLo = evalUnitPose(aLo, state.frontPreload);
  const fHi = evalUnitPose(aHi, state.frontPreload);
  const rLo = evalUnitPose(-aLo, state.rearPreload);
  const rHi = evalUnitPose(-aHi, state.rearPreload);

  const fComp = Math.max(0, SPR_FREE_LEN - front.len);
  const rComp = Math.max(0, SPR_FREE_LEN - rear.len);

  // Virtual work: F_hand * R_knob * dtheta = -dU = k_f * comp_f * dL_f + k_r * comp_r * dL_r
  const dLf_dRad = (fHi.len - fLo.len) / dRad;
  const dLr_dRad = (rHi.len - rLo.len) / dRad;
  const frontHandN = (-state.frontRate * fComp * dLf_dRad) / KNOB_ARM_MM;
  const rearHandN  = (-state.rearRate  * rComp * dLr_dRad) / KNOB_ARM_MM;
  const knobForceN = frontHandN + rearHandN;
  const J = Math.abs((fHi.rx - fLo.rx) * Math.PI / 180 / dRad) + Math.abs((rHi.rx - rLo.rx) * Math.PI / 180 / dRad);

  return { front, rear, fComp, rComp, frontHandN, rearHandN, knobForceN, J };
}

// Build dynamic rectangular-wire die-spring helical coil spanning Y = 0..len along local +Y
function buildSpringMesh(len, od = 18.5, wireD = 3.2, turns = 6.5, segsPerTurn = 14) {
  const R = (od - wireD) * 0.5;
  const rw = wireD * 0.5;
  const steps = Math.round(turns * segsPerTurn);
  const ringSegs = 6;
  const pos = [];
  const nrm = [];

  const centers = [];
  const tangs = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const th = t * turns * Math.PI * 2;
    const y = rw + t * Math.max(3, len - wireD);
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

  const frontSpringBuf = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };
  const rearSpringBuf  = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };

  // Floor reference grid at Z = -80 mm
  const gridVerts = [];
  for (let i = -140; i <= 140; i += 20) gridVerts.push(-100, i, -80,  100, i, -80);
  for (let j = -100; j <= 100; j += 20) gridVerts.push(j, -140, -80,  j, 140, -80);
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

  // Orbit / Pan / Zoom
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
    state.camDist = Math.max(85, Math.min(560, state.camDist * (1 + e.deltaY * 0.001)));
  }, { passive: false });

  const angleSlider = document.getElementById("angleSlider");
  const collarSlider = document.getElementById("collarSlider");
  const angleVal = document.getElementById("angleVal");
  const collarVal = document.getElementById("collarVal");
  const gearBadge = document.getElementById("gearBadge");
  const btnPlay = document.getElementById("btnPlay");
  const chkAutoCollar = document.getElementById("chkAutoCollar");
  const speedSel = document.getElementById("speedSel");
  const dampSel = document.getElementById("dampSel");
  const btnFlickDn = document.getElementById("btnFlickDn");
  const btnFlickUp = document.getElementById("btnFlickUp");
  const frontSpringSel = document.getElementById("frontSpringSel");
  const rearSpringSel  = document.getElementById("rearSpringSel");
  const frontPreloadSlider = document.getElementById("frontPreloadSlider");
  const rearPreloadSlider  = document.getElementById("rearPreloadSlider");
  const frontPreloadVal = document.getElementById("frontPreloadVal");
  const rearPreloadVal  = document.getElementById("rearPreloadVal");

  function setAngleAndCollar(reqAngle, reqCollar) {
    const ang = Math.max(-10.0, Math.min(10.0, reqAngle));
    const col = Math.max(0, Math.min(10.5, reqCollar));
    state.angle = ang;
    state.collarLift = col;
    state.gateBlocked = false;
    angleSlider.value = ang.toFixed(1);
    collarSlider.value = col.toFixed(2);
  }

  function triggerFlick(startDeg) {
    state.playing = false;
    state.flickActive = true;
    state.flickOmega = 0;
    state.angle = startDeg;
    angleSlider.value = startDeg.toFixed(1);
    btnPlay.textContent = "Play Cycle";
  }

  btnFlickDn.addEventListener("click", () => triggerFlick(10.0));
  btnFlickUp.addEventListener("click", () => triggerFlick(-10.0));
  dampSel.addEventListener("change", () => { state.viscDamp = parseFloat(dampSel.value); });

  angleSlider.addEventListener("input", () => {
    state.playing = false;
    state.flickActive = false;
    btnPlay.textContent = "Play Cycle";
    setAngleAndCollar(parseFloat(angleSlider.value), parseFloat(collarSlider.value));
  });
  collarSlider.addEventListener("input", () => {
    state.playing = false;
    state.flickActive = false;
    btnPlay.textContent = "Play Cycle";
    setAngleAndCollar(parseFloat(angleSlider.value), parseFloat(collarSlider.value));
  });
  chkAutoCollar.addEventListener("change", () => {
    state.autoCollar = chkAutoCollar.checked;
  });
  btnPlay.addEventListener("click", () => {
    state.flickActive = false;
    state.playing = !state.playing;
    btnPlay.textContent = state.playing ? "Pause Cycle" : "Play Cycle";
  });
  speedSel.addEventListener("change", () => { state.speed = parseFloat(speedSel.value); });

  frontSpringSel.addEventListener("change", () => {
    state.frontRate = parseFloat(frontSpringSel.value);
    drawForceChart();
  });
  rearSpringSel.addEventListener("change", () => {
    state.rearRate = parseFloat(rearSpringSel.value);
    drawForceChart();
  });
  frontPreloadSlider.addEventListener("input", () => {
    state.frontPreload = parseFloat(frontPreloadSlider.value);
    frontPreloadVal.textContent = `${state.frontPreload.toFixed(1)} mm @ 0\u00b0`;
    drawForceChart();
  });
  rearPreloadSlider.addEventListener("input", () => {
    state.rearPreload = parseFloat(rearPreloadSlider.value);
    rearPreloadVal.textContent = `${state.rearPreload.toFixed(1)} mm @ 0\u00b0`;
    drawForceChart();
  });

  document.querySelectorAll("[data-pose]").forEach(b => {
    b.addEventListener("click", () => {
      state.playing = false;
      state.flickActive = false;
      btnPlay.textContent = "Play Cycle";
      const [a, c] = b.dataset.pose.split(",").map(Number);
      setAngleAndCollar(a, c);
    });
  });

  const camPresets = {
    iso:   { yaw: -0.76, pitch: 0.32, dist: 310, target: [0, 0, 78] },
    side:  { yaw: 0.00,  pitch: 0.04, dist: 285, target: [0, 0, 74] },
    cams:  { yaw: -0.46, pitch: 0.22, dist: 215, target: [0, 6, 68] },
    tnuts: { yaw: -0.22, pitch: 0.08, dist: 165, target: [0, 20, -2] },
    gate:  { yaw: -0.52, pitch: 1.15, dist: 195, target: [0, 14, 110] },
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

  const forceCanvas = document.getElementById("forceCanvas");
  function drawForceChart() {
    const dpr = window.devicePixelRatio || 1;
    const w = forceCanvas.clientWidth || 680;
    const h = 165;
    if (forceCanvas.width !== Math.round(w*dpr) || forceCanvas.height !== Math.round(h*dpr)) {
      forceCanvas.width = Math.round(w*dpr);
      forceCanvas.height = Math.round(h*dpr);
    }
    const ctx = forceCanvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const padL = 46, padR = 14, padT = 16, padB = 26;
    const pw = w - padL - padR, ph = h - padT - padB;
    const minA = -10, maxA = 10;
    const pts = [];
    let maxAbsN = 10;
    let peakPushN = 0, valleyPushN = 1e9;
    for (let a = minA; a <= maxA + 0.001; a += 0.20) {
      const k = getKinematics(a);
      pts.push({ a, fN: k.knobForceN });
      maxAbsN = Math.max(maxAbsN, Math.abs(k.knobForceN));
      if (a >= 0.5 && a <= 4.0) peakPushN = Math.max(peakPushN, Math.abs(k.knobForceN));
      if (a >= 5.5 && a <= 8.5) valleyPushN = Math.min(valleyPushN, Math.abs(k.knobForceN));
    }
    const yMax = Math.ceil((maxAbsN * 1.15) / 10) * 10;
    const xOf = a => padL + ((a - minA) / (maxA - minA)) * pw;
    const yOf = f => padT + ph * 0.5 - (f / yMax) * (ph * 0.46);

    ctx.strokeStyle = "rgba(148,163,184,0.18)";
    ctx.lineWidth = 1;
    [-yMax*0.5, 0, yMax*0.5].forEach(v => {
      const yy = yOf(v);
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(w - padR, yy); ctx.stroke();
      ctx.fillStyle = "#94a3b8";
      ctx.font = "10px ui-monospace, monospace";
      ctx.textAlign = "right";
      ctx.fillText((v * 0.224809).toFixed(1) + "lb", padL - 5, yy + 3);
    });

    [[-8.5, "SW_UP / Alt-Neut", "#22c55e"], [8.5, "SW_DN / Alt-Rev", "#f59e0b"]].forEach(([a, lbl, col]) => {
      const xx = xOf(a);
      ctx.strokeStyle = col;
      ctx.globalAlpha = 0.45;
      ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(xx, padT); ctx.lineTo(xx, h - padB); ctx.stroke();
      ctx.setLineDash([]);
      ctx.globalAlpha = 0.92;
      ctx.fillStyle = col;
      ctx.font = "bold 9px sans-serif";
      ctx.textAlign = a < 0 ? "left" : "right";
      ctx.fillText(lbl, xx + (a < 0 ? 4 : -4), padT + 9);
    });
    ctx.globalAlpha = 1;

    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    pts.forEach((p, idx) => {
      const x = xOf(p.a), y = yOf(p.fN);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    ctx.fillStyle = "#94a3b8";
    ctx.font = "10px ui-monospace, monospace";
    ctx.textAlign = "center";
    [-10, -5, 0, 5, 10].forEach(a => {
      ctx.fillText(a + "\u00b0", xOf(a), h - 8);
    });

    const kNow = getKinematics(state.angle);
    const cx = xOf(state.angle), cy = yOf(kNow.knobForceN);
    ctx.strokeStyle = "rgba(226,232,240,0.35)";
    ctx.beginPath(); ctx.moveTo(cx, padT); ctx.lineTo(cx, h - padB); ctx.stroke();
    ctx.fillStyle = "#38bdf8";
    ctx.beginPath(); ctx.arc(cx, cy, 4.5, 0, Math.PI*2); ctx.fill();
    ctx.strokeStyle = "#f8fafc"; ctx.lineWidth = 1.5; ctx.stroke();

    const dropPct = peakPushN > 0 ? Math.round((1 - valleyPushN / peakPushN) * 100) : 0;
    document.getElementById("peakForceLabel").textContent =
      `Break: ${(peakPushN*0.224809).toFixed(1)} lbf \u2192 Valley: ${(valleyPushN*0.224809).toFixed(1)} lbf (-${dropPct}% Kthunk!)`;
  }

  function evalCycle(tSec) {
    const T = 9.2;
    const t = ((tSec % T) + T) % T;
    const ease = u => u <= 0 ? 0 : u >= 1 ? 1 : u*u*(3 - 2*u);
    if (t < 0.6) return [0, 0];
    if (t < 1.5) return [-10 * ease((t-0.6)/0.9), 0];
    if (t < 2.0) return [-10, 0];
    if (t < 2.7) return [-10 * (1 - ease((t-2.0)/0.7)), 0];
    if (t < 3.1) return [0, 0];
    if (t < 4.0) return [10 * ease((t-3.1)/0.9), 0];
    if (t < 4.5) return [10, 0];
    if (t < 5.2) return [10 * (1 - ease((t-4.5)/0.7)), 0];
    if (t < 5.8) return [0, 10.0 * ease((t-5.2)/0.6)];
    if (t < 6.7) return [10 * ease((t-5.8)/0.9), 10.0];
    if (t < 7.4) return [10, 10.0];
    if (t < 8.4) {
      const u = ease((t-7.4)/1.0);
      return [10 * (1 - u), 10.0 * (1 - u)];
    }
    return [0, 0];
  }

  function stepFlickODE(dtReal) {
    const I_LEVER = 0.001385;   // kg*m^2 (verified catalog mass distribution)
    const I_ROCKER = 0.0000239; // kg*m^2
    const subSteps = 24;
    const h = (dtReal * state.speed) / subSteps;
    for (let s = 0; s < subSteps; s++) {
      const thRad = state.angle * Math.PI / 180;
      const om = state.flickOmega;
      let tauSpr = 0, J = 0, fComp = 0;
      if (Math.abs(state.angle) > 0.02) {
        const k = getKinematics(state.angle);
        tauSpr = -(k.knobForceN * (KNOB_ARM_MM * 1e-3)); // restoring torque N*m
        J = k.J;
        fComp = state.angle >= 0 ? k.fComp : k.rComp;
      }
      const fSpr = (state.angle >= 0 ? state.frontRate : state.rearRate) * Math.max(4.0, fComp);
      // Real PETG rocker pin + R4-2Z rolling hysteresis (~0.58 N*m Coulomb) + selected pivot viscous shear damping:
      const tauCoulomb = 0.00125 * fSpr;
      const tauFric = -tauCoulomb * Math.tanh(om / 0.05) - state.viscDamp * om;
      const iEff = I_LEVER + I_ROCKER * J * J;
      const acc = (tauSpr + tauFric) / iEff;
      const omNext = om + acc * h;
      const thNext = thRad + omNext * h;
      // Non-smooth cam handoff momentum transfer at 0 deg:
      if ((thRad > 0 && thNext <= 0) || (thRad < 0 && thNext >= 0)) {
        state.flickOmega = omNext * 0.960;
      } else {
        state.flickOmega = omNext;
      }
      let nextDeg = thNext * 180 / Math.PI;
      if (nextDeg > 10.25) { nextDeg = 10.25; state.flickOmega *= -0.35; }
      if (nextDeg < -10.25) { nextDeg = -10.25; state.flickOmega *= -0.35; }
      state.angle = nextDeg;
    }
    if (Math.abs(state.angle) < 0.04 && Math.abs(state.flickOmega) < 0.08) {
      state.angle = 0;
      state.flickOmega = 0;
      state.flickActive = false;
    }
    angleSlider.value = state.angle.toFixed(1);
  }

  let lastTs = performance.now();
  function frame(ts) {
    const dt = Math.min(0.05, (ts - lastTs) / 1000);
    lastTs = ts;

    if (state.flickActive) {
      stepFlickODE(dt);
    } else if (state.playing) {
      state.playTime += dt * state.speed;
      const [a, c] = evalCycle(state.playTime);
      setAngleAndCollar(a, c);
    }

    if (state.camGoal) {
      state.camYaw += (state.camGoal.yaw - state.camYaw) * 0.14;
      state.camPitch += (state.camGoal.pitch - state.camPitch) * 0.14;
      state.camDist += (state.camGoal.dist - state.camDist) * 0.14;
      for (let i = 0; i < 3; i++) state.camTarget[i] += (state.camGoal.target[i] - state.camTarget[i]) * 0.14;
    }
    const expTarget = state.exploded ? 1.0 : 0.0;
    state.explodeFactor += (expTarget - state.explodeFactor) * 0.14;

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

    // Floor grid
    gl.uniformMatrix4fv(uModel, false, m4Identity());
    gl.uniform4f(uColor, 0.58, 0.64, 0.72, 0.18);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindBuffer(gl.ARRAY_BUFFER, gridPosBuf);
    gl.enableVertexAttribArray(aPos);
    gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, gridNrmBuf);
    gl.enableVertexAttribArray(aNrm);
    gl.vertexAttribPointer(aNrm, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.LINES, 0, gridVerts.length / 3);

    const kin = getKinematics(state.angle);
    const ef = state.explodeFactor;

    // Moving lever matrix: rotate([-angle, 0, 0]) around (0, 0, PIVOT_Z)
    const leverRot = m4Mul(m4Translate(0, 0, PIVOT_Z), m4Mul(m4RotX(-state.angle), m4Translate(0, 0, -PIVOT_Z)));

    // Front (+Y) rocker matrix: rotate([kin.front.rx, 0, 0]) around (0, +54.0, 48.3)
    const rockerFrontRot = m4Mul(
      m4Translate(0, ROCK_PIV_Y, ROCK_PIV_Z),
      m4Mul(m4RotX(kin.front.rx), m4Translate(0, -ROCK_PIV_Y, -ROCK_PIV_Z))
    );

    // Rear (-Y) rocker meshes were exported with rotate([0,0,180]), so their pivot is at (0, -54.0, 48.3)
    // and outward (-Y) rotation is -kin.rear.rx around X!
    const rockerRearRot = m4Mul(
      m4Translate(0, -ROCK_PIV_Y, ROCK_PIV_Z),
      m4Mul(m4RotX(-kin.rear.rx), m4Translate(0, ROCK_PIV_Y, -ROCK_PIV_Z))
    );

    // Dynamic 3/4" x 1.50" Helical Die Springs (Front +Y & Rear -Y)
    const sFront = buildSpringMesh(kin.front.len, 18.5, 3.1, 6.5, 12);
    gl.bindBuffer(gl.ARRAY_BUFFER, frontSpringBuf.pos);
    gl.bufferData(gl.ARRAY_BUFFER, sFront.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, frontSpringBuf.nrm);
    gl.bufferData(gl.ARRAY_BUFFER, sFront.nrm, gl.DYNAMIC_DRAW);
    frontSpringBuf.count = sFront.count;

    const sRear = buildSpringMesh(kin.rear.len, 18.5, 3.1, 6.5, 12);
    gl.bindBuffer(gl.ARRAY_BUFFER, rearSpringBuf.pos);
    gl.bufferData(gl.ARRAY_BUFFER, sRear.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, rearSpringBuf.nrm);
    gl.bufferData(gl.ARRAY_BUFFER, sRear.nrm, gl.DYNAMIC_DRAW);
    rearSpringBuf.count = sRear.count;

    const frontSpringModel = m4Mul(
      m4Translate(0, 28*ef, 18*ef),
      m4Mul(m4Translate(0, kin.front.sy, kin.front.sz), m4RotX(kin.front.tiltDeg))
    );
    const rearSpringModel = m4Mul(
      m4Translate(0, -28*ef, 18*ef),
      m4Mul(m4RotZ180(), m4Mul(m4Translate(0, kin.rear.sy, kin.rear.sz), m4RotX(kin.rear.tiltDeg)))
    );

    const capShiftF = kin.front.seatY - SPR_NOM_SEAT_Y;
    const capShiftR = -(kin.rear.seatY - SPR_NOM_SEAT_Y);

    function getModelAndAlpha(m) {
      const ev = EXPLODE_VEC[m.id] || [0,0,0];
      const expMat = m4Translate(ev[0]*ef, ev[1]*ef, ev[2]*ef);
      let model = expMat;
      if (m.group === "lever" || m.group === "plate_lever") {
        model = m4Mul(leverRot, expMat);
      } else if (m.group === "collar") {
        model = m4Mul(leverRot, m4Mul(m4Translate(0, 0, state.collarLift), expMat));
      } else if (m.group === "rocker_f") {
        model = m4Mul(expMat, rockerFrontRot);
      } else if (m.group === "rocker_r") {
        model = m4Mul(expMat, rockerRearRot);
      } else if (m.group === "cap_f") {
        model = m4Mul(expMat, m4Translate(0, capShiftF, 0));
      } else if (m.group === "cap_r") {
        model = m4Mul(expMat, m4Translate(0, capShiftR, 0));
      }
      const alpha = state.xray ? m.alphaXray : m.alpha;
      return { model, alpha };
    }

    const items = meshes
      .filter(m => state.showRig || (m.group !== "rig" && m.group !== "tnuts"))
      .map(m => ({ m, ...getModelAndAlpha(m) }));

    gl.disable(gl.BLEND);
    gl.depthMask(true);
    for (const it of items) {
      if (it.alpha < 0.99) continue;
      drawBuffer(it.m.posBuf, it.m.nrmBuf, it.m.count, it.model, it.m.rgb, 1.0);
    }

    drawBuffer(frontSpringBuf.pos, frontSpringBuf.nrm, frontSpringBuf.count, frontSpringModel, springRgbForRate(state.frontRate), 1.0);
    drawBuffer(rearSpringBuf.pos,  rearSpringBuf.nrm,  rearSpringBuf.count,  rearSpringModel,  springRgbForRate(state.rearRate),  1.0);

    gl.enable(gl.BLEND);
    gl.depthMask(false);
    for (const it of items) {
      if (it.alpha >= 0.99) continue;
      drawBuffer(it.m.posBuf, it.m.nrmBuf, it.m.count, it.model, it.m.rgb, it.alpha);
    }
    gl.depthMask(true);

    // Readouts
    angleVal.textContent = `${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}\u00b0`;
    collarVal.textContent = `${state.collarLift.toFixed(1)} mm`;

    const swUp = state.angle <= -8.5;
    const swDown = state.angle >= 8.5;
    const swAlt = state.autoCollar && state.collarLift >= 7.5;
    document.getElementById("swUp").classList.toggle("on", swUp);
    document.getElementById("swDown").classList.toggle("on", swDown);
    document.getElementById("swRev").classList.toggle("on", swAlt);
    document.getElementById("swAltLabel").textContent = swAlt
      ? (swDown ? "ALT+DN \u2192 REVERSE!" : swUp ? "ALT+UP \u2192 NEUTRAL!" : "SW_ALT ON (ALT READY)")
      : "SW_ALT (Collar \u22657.5mm)";

    gearBadge.className = "badge-state";
    if (swAlt && swDown) {
      gearBadge.textContent = `USB BTN 3: REVERSE (+${state.angle.toFixed(1)}\u00b0 \u00b7 Alt Up)`;
      gearBadge.classList.add("reverse");
    } else if (swAlt && swUp) {
      gearBadge.textContent = `USB BTN 4: NEUTRAL (${state.angle.toFixed(1)}\u00b0 \u00b7 Alt Up)`;
      gearBadge.classList.add("locked");
    } else if (swDown) {
      gearBadge.textContent = `USB BTN 2: DOWNSHIFT (+${state.angle.toFixed(1)}\u00b0)`;
      gearBadge.classList.add("active-gear");
    } else if (swUp) {
      gearBadge.textContent = `USB BTN 1: UPSHIFT (${state.angle.toFixed(1)}\u00b0)`;
      gearBadge.classList.add("active-gear");
    } else if (swAlt) {
      gearBadge.textContent = `ALT MODE ARMED (${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}\u00b0)`;
      gearBadge.classList.add("locked");
    } else {
      gearBadge.textContent = Math.abs(state.angle) < 0.3
        ? "CENTER (0.0\u00b0)"
        : `TRAVEL (${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}\u00b0)`;
    }

    const throwMm = Math.abs(KNOB_ARM_MM * Math.sin(state.angle * Math.PI / 180));
    const fN = Math.abs(kin.knobForceN);
    document.getElementById("statForce").textContent =
      `${throwMm.toFixed(1)} mm \u00b7 ${(fN*0.224809).toFixed(1)} lbf (${fN.toFixed(0)} N)`;
    document.getElementById("statFrontSpr").textContent =
      `${kin.front.len.toFixed(1)} mm (${kin.fComp.toFixed(1)} comp)`;
    document.getElementById("statRearSpr").textContent =
      `${kin.rear.len.toFixed(1)} mm (${kin.rComp.toFixed(1)} comp)`;
    const modeTxt = swAlt ? "ALT ON (Rev/N)" : "Seq (\u00b110\u00b0 Stop)";
    document.getElementById("statStatus").textContent = `Z=-8.4mm \u00b7 ${modeTxt}`;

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
    grid-template-columns: minmax(0, 1.35fr) minmax(370px, 1fr);
    grid-template-areas:
      "view ctrl"
      "view chart";
    gap: 14px;
    align-items: start;
  }
  .viewport-wrap { grid-area: view; }
  .controls-grid { grid-area: ctrl; }
  .sim-root > .panel:last-child { grid-area: chart; }
  #glCanvas { height: 610px; }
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
        '<h1>Sequential Sim Shifter v3 (Architecture A) &mdash; Opposed Dual Roller-Cam Simulator</h1>'
        '<span>10-Series Standard Hardware (47065T278 &middot; 1/4&quot;-20 &middot; 3/8&quot;-16) + Sim-Lab M8 Drop-In T-Nuts &middot; 2&times; 9584K32 Die Springs</span>'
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

#!/usr/bin/env python3
"""Run 3D HEX8 Finite Element Analysis studies on Sequential Sim Shifter geometry.

Generates verified JSON metrics (`cad/fea/fea_results.json`) and 3D isometric von Mises
stress heatmap renders (`cad/fea/*.png`) for the documentation showcase.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from cad.b123d import params as P
from cad.fea_solver import FEAResult, build_voxel_mesh, solve_hex8_fea, voxelize_stl

REPO_ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = REPO_ROOT / "cad"
FEA_DIR = CAD_DIR / "fea"

# Material properties (MPa) sourced from cad.b123d.params (SSoT)
ALU_6063_T6 = P.ALU_6063_T6_MAT
CF_PLA = P.CF_PLA_MAT


def turbo_colormap(t: np.ndarray) -> np.ndarray:
    """Smooth scientific Turbo-like colormap mapping t in [0, 1] -> RGB uint8."""
    t = np.clip(t, 0.0, 1.0)
    r = np.clip(np.sin(np.pi * (t - 0.18)) * 1.15 + 0.12 * t, 0.0, 1.0)
    g = np.clip(np.sin(np.pi * t) * 1.05, 0.0, 1.0)
    b = np.clip(np.cos(np.pi * (t * 0.85)) * 0.95 + 0.10, 0.0, 1.0)
    # Shift low end toward deep indigo-blue and high end toward bright crimson
    r = np.where(t > 0.72, 0.92 + 0.08 * (t - 0.72) / 0.28, r)
    g = np.where(t > 0.78, g * (1.0 - (t - 0.78) / 0.28), g)
    return (np.stack([r, g, b], axis=-1) * 255).astype(np.uint8)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
        if bold
        else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    )
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def render_fea_heatmap(
    res: FEAResult,
    spacing: tuple[float, float, float],
    title: str,
    subtitle: str,
    mat: dict,
    out_path: Path,
    yaw_deg: float = -38.0,
    pitch_deg: float = 24.0,
    disp_scale: float = 40.0,
) -> None:
    """Render an isometric 3D von Mises stress contour plot with colorbar & telemetry."""
    W, H = 1120, 680
    img = Image.new("RGB", (W, H), (11, 17, 32))
    draw = ImageDraw.Draw(img)

    # Extract exposed boundary quads for fast painter's-algorithm rendering
    dx, dy, dz = spacing
    centers = res.elem_centers
    ix = np.round((centers[:, 0] - centers[:, 0].min()) / dx).astype(np.int32)
    iy = np.round((centers[:, 1] - centers[:, 1].min()) / dy).astype(np.int32)
    iz = np.round((centers[:, 2] - centers[:, 2].min()) / dz).astype(np.int32)
    occ = set(zip(ix.tolist(), iy.tolist(), iz.tolist()))

    # Deformed node coordinates
    coords = res.node_coords + res.disp * disp_scale
    ctr = coords.mean(axis=0)
    coords = coords - ctr

    # Isometric rotation
    ya, pa = np.radians(yaw_deg), np.radians(pitch_deg)
    Rz = np.array([[np.cos(ya), -np.sin(ya), 0], [np.sin(ya), np.cos(ya), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(pa), -np.sin(pa)], [0, np.sin(pa), np.cos(pa)]])
    R = Rx @ Rz
    p_rot = coords @ R.T

    # Fit into viewport [40..900, 100..610]
    span_x = max(1e-3, p_rot[:, 0].max() - p_rot[:, 0].min())
    span_y = max(1e-3, p_rot[:, 2].max() - p_rot[:, 2].min())
    scale = min(780.0 / span_x, 460.0 / span_y)
    cx_off = 470.0 - 0.5 * (p_rot[:, 0].max() + p_rot[:, 0].min()) * scale
    cy_off = 365.0 + 0.5 * (p_rot[:, 2].max() + p_rot[:, 2].min()) * scale

    face_defs = [
        ((0, 3, 2, 1), (0, 0, -1)),
        ((4, 5, 6, 7), (0, 0, +1)),
        ((0, 1, 5, 4), (0, -1, 0)),
        ((2, 3, 7, 6), (0, +1, 0)),
        ((0, 4, 7, 3), (-1, 0, 0)),
        ((1, 2, 6, 5), (+1, 0, 0)),
    ]
    light_dir = np.array([0.45, -0.55, 0.70])
    light_dir /= np.linalg.norm(light_dir)

    vmax = max(res.p99_vm_mpa * 1.15, res.max_vm_mpa * 0.85, 1.0)
    vm_colors = turbo_colormap(res.von_mises / vmax)

    quads: list[tuple[float, list[tuple[float, float]], tuple[int, int, int]]] = []
    for e_idx in range(len(res.elem_nodes)):
        ex, ey, ez = int(ix[e_idx]), int(iy[e_idx]), int(iz[e_idx])
        en = res.elem_nodes[e_idx]
        base_rgb = vm_colors[e_idx].astype(np.float64)
        for f_idx, (ox, oy, oz) in face_defs:
            if (ex + ox, ey + oy, ez + oz) in occ:
                continue
            n_rot = R @ np.array([ox, oy, oz], dtype=np.float64)
            if n_rot[1] > 0.15:  # back-face cull (+Y points away from camera)
                continue
            pts = p_rot[en[list(f_idx)]]
            depth = float(pts[:, 1].mean())
            shade = 0.52 + 0.48 * max(0.0, float(np.dot(n_rot, light_dir)))
            col = tuple(int(np.clip(c * shade, 0, 255)) for c in base_rgb)
            poly = [(cx_off + float(p[0]) * scale, cy_off - float(p[2]) * scale) for p in pts]
            quads.append((depth, poly, col))

    # Draw farthest (+Y) to nearest (-Y)
    quads.sort(key=lambda q: q[0], reverse=True)
    for _, poly, col in quads:
        draw.polygon(poly, fill=col)

    # Header & telemetry badges
    f_title = load_font(22, bold=True)
    f_sub = load_font(14)
    f_stat = load_font(15, bold=True)
    f_small = load_font(13)

    draw.text((34, 24), title, fill=(248, 250, 252), font=f_title)
    draw.text((34, 54), subtitle, fill=(148, 163, 184), font=f_sub)

    sf = mat["sy"] / max(res.p99_vm_mpa, 1e-6)
    sf_col = (74, 222, 128) if sf >= 2.0 else ((251, 191, 36) if sf >= 1.2 else (248, 113, 113))
    stats = [
        f"Material: {mat['name']} (Sy = {mat['sy']:.0f} MPa)",
        f"99th-Pct / Peak von Mises: {res.p99_vm_mpa:.1f} / {res.max_vm_mpa:.1f} MPa",
        f"Max Deflection: {res.max_disp_mm:.3f} mm ({disp_scale:.0f}x visual scale)",
        f"Safety Factor (vs Sy): {sf:.2f}x  |  HEX8 Elements: {len(res.elem_nodes):,}",
    ]
    draw.rounded_rectangle([32, H - 86, 940, H - 20], radius=10, fill=(22, 32, 51), outline=(51, 65, 85))
    draw.text((48, H - 76), stats[0] + "    ·    " + stats[1], fill=(226, 232, 240), font=f_small)
    draw.text((48, H - 48), stats[2] + "    ·    " + stats[3], fill=sf_col, font=f_stat)

    # Vertical Colorbar (right side)
    cb_x0, cb_x1, cb_y0, cb_y1 = 948, 978, 130, 540
    for y in range(cb_y0, cb_y1):
        t = 1.0 - (y - cb_y0) / (cb_y1 - cb_y0)
        rgb = tuple(int(c) for c in turbo_colormap(np.array([t]))[0])
        draw.line([(cb_x0, y), (cb_x1, y)], fill=rgb)
    draw.rectangle([cb_x0, cb_y0, cb_x1, cb_y1], outline=(148, 163, 184))
    draw.text((cb_x0 - 12, cb_y0 - 28), "von Mises (MPa)", fill=(226, 232, 240), font=f_small)
    for frac in (1.0, 0.75, 0.5, 0.25, 0.0):
        yy = int(cb_y0 + (1.0 - frac) * (cb_y1 - cb_y0))
        draw.text((cb_x1 + 10, yy - 7), f"{vmax * frac:5.1f}", fill=(203, 213, 225), font=f_small)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def run_side_plate_studies() -> dict:
    """Study 1A (50 lbf slam) & Study 1B (15 lbf lateral + yaw torsion, naked vs case-braced)."""
    spacing = (2.0, 2.0, 2.0)
    # Single +X 5537T951 plate (`X = 20..26, Y = -18..+18, Z = -78..+78`)
    mask, origin = voxelize_stl(
        CAD_DIR / "ots_stl" / "ots_pillars.stl",
        spacing,
        bbox_override=((17.8, 26.2), (-18.2, 18.2), (-78.2, 78.2)),
    )
    coords, elems, centers = build_voxel_mesh(mask, origin, spacing)

    # Fixed at extrusion mounting zone (Z <= 0.5 mm)
    fixed_nodes = np.nonzero(coords[:, 2] <= 0.5)[0]
    fixed_dofs = np.concatenate([3 * fixed_nodes, 3 * fixed_nodes + 1, 3 * fixed_nodes + 2])

    # Load nodes around Ø9.0 mm pivot bore (Y=0, Z=PIVOT_Z, r <= 7.0 mm)
    r_piv = np.hypot(coords[:, 1], coords[:, 2] - P.PIVOT_Z)
    piv_nodes = np.nonzero((r_piv <= 7.2) & (coords[:, 0] >= 19.5))[0]

    # 1A: 50 lbf panic slam (dyn_factor=2.0 on net stop torque after Blue spring M_spr=12.63 N*m @ Y_stop=39.9 mm -> 464 N/plate)
    y_stop = P.SPR_Y + 3.40  # 39.90 mm chamfered rim contact on 91259A621 pin
    f_stop_50 = 2.0 * max(0.0, (50.0 * 4.44822 * P.KNOB_ARM_MM) - 12630.0) / y_stop  # ~928 N total dynamic slam
    f_slam = np.zeros(3 * len(coords))
    f_slam[3 * piv_nodes + 1] = 111.2 / len(piv_nodes)
    f_slam[3 * piv_nodes + 2] = -(0.5 * f_stop_50) / len(piv_nodes)
    res_slam = solve_hex8_fea(coords, elems, centers, spacing, ALU_6063_T6["E"], ALU_6063_T6["nu"], fixed_dofs, f_slam)
    render_fea_heatmap(
        res_slam, spacing,
        "FEA Study 1A · 5537T951 Aluminum Side Plate (50 lbf Panic Slam)",
        f"Fixed: 40x80 Mount (Z <= 0)  |  Load: 111 N Shear + {0.5 * f_stop_50:.0f} N Vertical Stop Reaction @ Z=+60 mm",
        ALU_6063_T6, FEA_DIR / "fea_01_side_plate_slam.png", yaw_deg=-42.0, pitch_deg=18.0, disp_scale=120.0,
    )

    # 1B: 15 lbf lateral slap (33.4 N in +X) + 2.5 N*m yaw twist couple at Z=+60 mm (Naked vs Base-Core Pocket Braced)
    f_lat = np.zeros(3 * len(coords))
    f_lat[3 * piv_nodes + 0] = 33.4 / len(piv_nodes)
    front_piv = np.nonzero((coords[:, 1] >= 10.0) & (np.abs(coords[:, 2] - P.PIVOT_Z) <= 6.0))[0]
    rear_piv = np.nonzero((coords[:, 1] <= -10.0) & (np.abs(coords[:, 2] - P.PIVOT_Z) <= 6.0))[0]
    f_lat[3 * front_piv + 0] += (2500.0 / 28.0) / len(front_piv)
    f_lat[3 * rear_piv + 0] -= (2500.0 / 28.0) / len(rear_piv)

    res_naked = solve_hex8_fea(coords, elems, centers, spacing, ALU_6063_T6["E"], ALU_6063_T6["nu"], fixed_dofs, f_lat)
    # Honest base_core pocket bracing ONLY up to Z <= 31.8 mm (above Z=31.8 mm, case_front has an open 0.300 mm air gap!)
    brace_nodes = np.nonzero((coords[:, 2] > 0.5) & (coords[:, 2] <= 31.8) & (np.abs(coords[:, 1]) >= 17.5))[0]
    braced_dofs = np.unique(np.concatenate([fixed_dofs, 3 * brace_nodes + 0]))
    res_braced = solve_hex8_fea(coords, elems, centers, spacing, ALU_6063_T6["E"], ALU_6063_T6["nu"], braced_dofs, f_lat)

    render_fea_heatmap(
        res_naked, spacing,
        "FEA Study 1B · 5537T951 Lateral + Yaw Torsion (Naked vs. Base-Pocket Braced)",
        f"Load: 33 N Side-Slap + 2.5 N·m Yaw Torque @ Z=+60  |  Naked: {res_naked.max_disp_mm:.3f} mm -> Base-Braced (Z<=31.8): {res_braced.max_disp_mm:.3f} mm",
        ALU_6063_T6, FEA_DIR / "fea_02_side_plate_torsion.png", yaw_deg=-52.0, pitch_deg=20.0, disp_scale=60.0,
    )
    return {
        "side_plate_50lbf_slam": {
            "elements": len(elems), "p99_vm_mpa": round(res_slam.p99_vm_mpa, 2),
            "max_vm_mpa": round(res_slam.max_vm_mpa, 2), "max_disp_mm": round(res_slam.max_disp_mm, 4),
            "safety_factor": round(ALU_6063_T6["sy"] / res_slam.p99_vm_mpa, 2),
            "rel_residual": res_slam.rel_residual,
        },
        "side_plate_torsion_naked": {
            "elements": len(elems), "p99_vm_mpa": round(res_naked.p99_vm_mpa, 2),
            "max_vm_mpa": round(res_naked.max_vm_mpa, 2), "max_disp_mm": round(res_naked.max_disp_mm, 4),
            "safety_factor": round(ALU_6063_T6["sy"] / res_naked.p99_vm_mpa, 2),
            "rel_residual": res_naked.rel_residual,
        },
        "side_plate_torsion_braced": {
            "elements": len(elems), "p99_vm_mpa": round(res_braced.p99_vm_mpa, 2),
            "max_vm_mpa": round(res_braced.max_vm_mpa, 2), "max_disp_mm": round(res_braced.max_disp_mm, 4),
            "safety_factor": round(ALU_6063_T6["sy"] / res_braced.p99_vm_mpa, 2),
            "rel_residual": res_braced.rel_residual,
        },
    }


def run_rocker_spine_study() -> dict:
    """Study 2: 47065T259 Aluminum Rocker Spine under 50 lbf panic hard-stop slam (Y_stop = SPR_Y + 3.40 = 39.90 mm)."""
    from cad.b123d.part_lever import SPINE_KEEPER_Y

    spacing = (1.6, 1.6, 1.2)
    mask, origin = voxelize_stl(CAD_DIR / "ots_stl" / "ots_yoke.stl", spacing)
    coords, elems, centers = build_voxel_mesh(mask, origin, spacing)

    # Supported by lever_core center tunnel (|Y| <= 18.5 mm), 2x M3x16 outboard keepers (Y = ±39.75), & top beam_outer backing (|Y| <= 47.0)
    tunnel = np.abs(coords[:, 1]) <= 18.5
    keepers = (np.abs(np.abs(coords[:, 1]) - SPINE_KEEPER_Y) <= 4.5) & (np.abs(coords[:, 0]) <= 5.5)
    top_back = (coords[:, 2] >= coords[:, 2].max() - 1.2) & (np.abs(coords[:, 1]) <= 47.0)
    fixed_nodes = np.nonzero(tunnel | keepers)[0]
    top_nodes = np.nonzero(top_back)[0]
    fixed_dofs = np.unique(np.concatenate([3 * fixed_nodes, 3 * fixed_nodes + 1, 3 * fixed_nodes + 2, 3 * top_nodes + 2]))

    # Hard-stop 91259A621 chamfered rim contact at Y_stop = 39.90 mm (net 50 lbf slam after Blue spring, dyn_factor=2.0)
    y_stop = P.SPR_Y + 3.40
    f_stop_50 = 2.0 * max(0.0, (50.0 * 4.44822 * P.KNOB_ARM_MM) - 12630.0) / y_stop  # ~928 N
    f_stop_15 = f_stop_50 * (15.0 / 50.0)
    load_nodes = np.nonzero((np.hypot(coords[:, 0], coords[:, 1] - y_stop) <= 5.5) & (coords[:, 2] <= coords[:, 2].min() + 1.5))[0]
    f_15 = np.zeros(3 * len(coords))
    f_15[3 * load_nodes + 2] = f_stop_15 / len(load_nodes)
    res_15 = solve_hex8_fea(coords, elems, centers, spacing, ALU_6063_T6["E"], ALU_6063_T6["nu"], fixed_dofs, f_15)

    render_fea_heatmap(
        res_15, spacing,
        "FEA Study 2 · 47065T259 Aluminum Rocker Spine (Hard-Stop @ Y = +39.9 mm)",
        f"Fixed: Tunnel + Y=±{SPINE_KEEPER_Y:.2f} M3 Keepers + Top Beam Backing  |  Load: {f_stop_15:.0f} N (15 lbf scaled) / {f_stop_50:.0f} N (50 lbf slam)",
        ALU_6063_T6, FEA_DIR / "fea_03_rocker_spine_stop.png", yaw_deg=-32.0, pitch_deg=32.0, disp_scale=35.0,
    )
    return {
        "rocker_spine_15lbf": {
            "elements": len(elems), "p99_vm_mpa": round(res_15.p99_vm_mpa, 2),
            "max_vm_mpa": round(res_15.max_vm_mpa, 2), "max_disp_mm": round(res_15.max_disp_mm, 4),
            "safety_factor": round(ALU_6063_T6["sy"] / res_15.p99_vm_mpa, 2),
            "rel_residual": res_15.rel_residual,
        },
        "rocker_spine_50lbf_scaled": {
            "p99_vm_mpa": round(res_15.p99_vm_mpa * (50.0 / 15.0), 2),
            "safety_factor": round(ALU_6063_T6["sy"] / (res_15.p99_vm_mpa * (50.0 / 15.0)), 2),
        },
    }


def run_lever_core_study() -> dict:
    """Study 3: lever_core.stl CF-PLA housing under 15 lbf race shift torque on slotted hex collar."""
    spacing = (2.2, 2.2, 2.2)
    mask, origin = voxelize_stl(CAD_DIR / "stl" / "lever_core.stl", spacing)
    coords, elems, centers = build_voxel_mesh(mask, origin, spacing)

    # Supported at bronze bushing bores (Z=PIVOT_Z, r<=7.5) & aluminum spine slot (Z=48..54)
    r_bush = np.hypot(coords[:, 1], coords[:, 2] - P.PIVOT_Z)
    fixed_nodes = np.nonzero(
        ((r_bush <= 7.8) & (np.abs(coords[:, 0]) >= 8.0))
        | ((coords[:, 2] >= 47.5) & (coords[:, 2] <= 54.5) & (np.abs(coords[:, 1]) <= 22.0))
    )[0]
    fixed_dofs = np.concatenate([3 * fixed_nodes, 3 * fixed_nodes + 1, 3 * fixed_nodes + 2])

    # Apply 9.8 N*m bending couple (15 lbf @ 150 mm above socket) across pipe-guide collar & 50785K142 locknut seat
    top_hex = np.nonzero((coords[:, 2] >= P.CPL_BOT_Z0 + 5.5) & (coords[:, 2] <= P.CPL_BOT_Z0 + 10.0) & (np.hypot(coords[:, 0], coords[:, 1]) <= 13.5))[0]
    bot_hex = np.nonzero((coords[:, 2] >= P.CPL_BOT_Z0 - 4.0) & (coords[:, 2] <= P.CPL_BOT_Z0) & (np.hypot(coords[:, 0], coords[:, 1]) <= 13.5))[0]
    f_couple = 9800.0 / 9.5  # 1032 N couple over ~9.5 mm vertical lever arm (pipe guide to lower relief bore)
    f_vec = np.zeros(3 * len(coords))
    f_vec[3 * top_hex + 1] = +f_couple / len(top_hex)
    f_vec[3 * bot_hex + 1] = -f_couple / len(bot_hex)

    res_lc = solve_hex8_fea(coords, elems, centers, spacing, CF_PLA["E"], CF_PLA["nu"], fixed_dofs, f_vec)
    render_fea_heatmap(
        res_lc, spacing,
        "FEA Study 3 · lever_core.stl CF-PLA Slotted Hex Collar (15 lbf Race Shift)",
        "Fixed: Bronze Bushing Bores + Spine Slot  |  Load: 9.8 N·m Shaft Bending Couple in Hex Collar",
        CF_PLA, FEA_DIR / "fea_04_lever_core_collar.png", yaw_deg=-40.0, pitch_deg=24.0, disp_scale=25.0,
    )
    return {
        "lever_core_15lbf": {
            "elements": len(elems), "p99_vm_mpa": round(res_lc.p99_vm_mpa, 2),
            "max_vm_mpa": round(res_lc.max_vm_mpa, 2), "max_disp_mm": round(res_lc.max_disp_mm, 4),
            "safety_factor": round(CF_PLA["sy"] / res_lc.p99_vm_mpa, 2),
            "rel_residual": res_lc.rel_residual,
        }
    }


def run_base_core_study() -> dict:
    """Study 4: Unified modular base_core.stl CF-PLA (181.8 mm) under 50 lbf slam + 1,500 N front M8 well preload."""
    spacing = (2.8, 2.8, 2.4)
    mask, origin = voxelize_stl(CAD_DIR / "stl" / "base_core.stl", spacing)
    coords, elems, centers = build_voxel_mesh(mask, origin, spacing)

    fixed_nodes = np.nonzero((coords[:, 2] <= 0.8) & (np.abs(coords[:, 0]) >= 4.0))[0]
    fixed_dofs = np.concatenate([3 * fixed_nodes, 3 * fixed_nodes + 1, 3 * fixed_nodes + 2])
    y_stop = P.SPR_Y + 3.40
    f_stop_50 = 2.0 * max(0.0, (50.0 * 4.44822 * P.KNOB_ARM_MM) - 12630.0) / y_stop
    stop_nodes = np.nonzero((np.hypot(coords[:, 0], coords[:, 1] - P.SPR_Y) <= 7.5) & (coords[:, 2] >= 3.2) & (coords[:, 2] <= 7.2))[0]
    spr_nodes = np.nonzero((np.hypot(coords[:, 0], coords[:, 1] - P.SPR_Y) <= 10.5) & (coords[:, 2] >= 10.5) & (coords[:, 2] <= 15.5))[0]
    m8_nodes = np.nonzero((np.hypot(coords[:, 0], coords[:, 1] - P.FRONT_BOLT_Y) <= 9.5) & (coords[:, 2] >= 3.5) & (coords[:, 2] <= 6.0))[0]
    f_vec = np.zeros(3 * len(coords))
    f_vec[3 * stop_nodes + 2] -= f_stop_50 / len(stop_nodes)
    f_vec[3 * spr_nodes + 2] -= 346.0 / len(spr_nodes)
    if len(m8_nodes) > 0:
        f_vec[3 * m8_nodes + 2] -= 1500.0 / len(m8_nodes)

    res_bc = solve_hex8_fea(coords, elems, centers, spacing, CF_PLA["E"], CF_PLA["nu"], fixed_dofs, f_vec)
    render_fea_heatmap(
        res_bc, spacing,
        "FEA Study 4 · base_core.stl Unified CF-PLA Core (50 lbf Slam + 1.5 kN M8 Preload)",
        f"Fixed: Extrusion Contact (Z=0, |X|>=4)  |  Load: {f_stop_50:.0f} N Stop + 346 N Spring + 1,500 N Front M8 Washer",
        CF_PLA, FEA_DIR / "fea_08_base_core_slam.png", yaw_deg=-38.0, pitch_deg=26.0, disp_scale=100.0,
    )
    return {
        "base_core_50lbf_slam": {
            "elements": len(elems), "p99_vm_mpa": round(res_bc.p99_vm_mpa, 2),
            "max_vm_mpa": round(res_bc.max_vm_mpa, 2), "max_disp_mm": round(res_bc.max_disp_mm, 4),
            "safety_factor": round(CF_PLA["sy"] / res_bc.p99_vm_mpa, 2),
            "rel_residual": res_bc.rel_residual,
        }
    }


def run_detent_insert_study() -> dict:
    """Study 5: detent_insert.stl CF-PLA under max 50 lbf (222 N) ball-plunger detent snap on +6.5° 98380A133 dowel pin."""
    import math
    from cad.b123d.part_detent_insert import BUMP_DEG, R_PIN_CTR

    spacing = (1.4, 1.4, 1.1)
    mask, origin = voxelize_stl(CAD_DIR / "stl" / "detent_insert.stl", spacing)
    coords, elems, centers = build_voxel_mesh(mask, origin, spacing)

    # Supported on extrusion-resting bottom face (Z <= 0.6) + 2x 16-deg self-centering YZ wedge flanks
    wedge_ends = (np.abs(coords[:, 1]) >= 20.0) & (coords[:, 2] >= 2.0)
    fixed_nodes = np.nonzero((coords[:, 2] <= 0.6) | wedge_ends)[0]
    fixed_dofs = np.concatenate([3 * fixed_nodes, 3 * fixed_nodes + 1, 3 * fixed_nodes + 2])

    # Max 50 lbf (222.4 N) downward + 45 N tangential shear across +6.5° 98380A133 3x24 mm stainless dowel pin bearing walls
    y_pin = R_PIN_CTR * math.sin(math.radians(BUMP_DEG))
    w_nodes = np.nonzero((np.abs(coords[:, 0]) >= 7.5) & (np.abs(coords[:, 1] - y_pin) <= 3.2) & (coords[:, 2] >= 1.5))[0]
    f_vec = np.zeros(3 * len(coords))
    f_vec[3 * w_nodes + 2] -= 222.4 / len(w_nodes)
    f_vec[3 * w_nodes + 1] += 45.0 / len(w_nodes)

    res_di = solve_hex8_fea(coords, elems, centers, spacing, CF_PLA["E"], CF_PLA["nu"], fixed_dofs, f_vec)
    render_fea_heatmap(
        res_di, spacing,
        "FEA Study 5 · detent_insert.stl CF-PLA Puck (Max 50 lbf Ball-Plunger Load)",
        f"Fixed: Extrusion Keel (Z=0) + 16-deg YZ Wedge Flanks  |  Load: 222 N Normal + 45 N Shear on +{BUMP_DEG:.1f}° 98380A133 Pin",
        CF_PLA, FEA_DIR / "fea_06_detent_insert_snap.png", yaw_deg=-36.0, pitch_deg=30.0, disp_scale=120.0,
    )
    return {
        "detent_insert_50lbf": {
            "elements": len(elems), "p99_vm_mpa": round(res_di.p99_vm_mpa, 2),
            "max_vm_mpa": round(res_di.max_vm_mpa, 2), "max_disp_mm": round(res_di.max_disp_mm, 4),
            "safety_factor": round(CF_PLA["sy"] / res_di.p99_vm_mpa, 2),
            "rel_residual": res_di.rel_residual,
        }
    }


def run_case_clamshell_study() -> dict:
    """Study 6: Body-fitted TET4 on thin-walled (2.50 mm) case_front.step under 89.3 N lateral load (exact B-Rep, 0 voxel bloat)."""
    from cad.b123d.fea_tet import run_case_front_study, run_lever_core_study as run_lever_tet4

    tet_cf = run_case_front_study(mesh_size_mm=2.5, load_n=89.3)
    tet_lc = run_lever_tet4(mesh_size_mm=3.0, load_n=66.72)

    # Render heatmap on HEX8 preview grid while reporting exact body-fitted TET4 metrics
    spacing = (3.0, 3.0, 3.0)
    mask, origin = voxelize_stl(CAD_DIR / "stl" / "case_front.stl", spacing)
    coords, elems, centers = build_voxel_mesh(mask, origin, spacing)
    slide_rails = (coords[:, 2] <= P.CASE_LOCK_Z + 4.0) & (np.abs(coords[:, 0]) >= 22.0)
    lock_bosses = (np.abs(coords[:, 1] - P.CASE_LOCK_FRONT_Y) <= 7.0) & (coords[:, 2] <= 16.0)
    fixed_nodes = np.nonzero(slide_rails | lock_bosses | (coords[:, 2] <= 3.5))[0]
    fixed_dofs = np.concatenate([3 * fixed_nodes, 3 * fixed_nodes + 1, 3 * fixed_nodes + 2])
    f_edge = np.nonzero((np.abs(coords[:, 1] - 18.15) <= 5.0) & (coords[:, 2] >= 45.0) & (coords[:, 2] <= 78.5) & (np.abs(coords[:, 0]) >= 22.0))[0]
    f_vec = np.zeros(3 * len(coords))
    f_vec[3 * f_edge + 0] += 89.3 / len(f_edge)
    res_cs = solve_hex8_fea(coords, elems, centers, spacing, CF_PLA["E"], CF_PLA["nu"], fixed_dofs, f_vec)
    render_fea_heatmap(
        res_cs, spacing,
        f"FEA Study 6 · case_front.step Thin-Shell TET4 ({tet_cf.n_elements:,} el · SF {tet_cf.safety_factor:.1f}x)",
        f"Fixed: +-X Slide Rails + Front Lock Bosses  |  Exact TET4: p99={tet_cf.p99_von_mises_mpa:.2f} MPa, disp={tet_cf.max_disp_mm:.3f} mm",
        CF_PLA, FEA_DIR / "fea_07_case_clamshell_torsion.png", yaw_deg=-42.0, pitch_deg=22.0, disp_scale=80.0,
    )
    return {
        "case_clamshell_torsion": {
            "solver": "TET4",
            "elements": tet_cf.n_elements, "nodes": tet_cf.n_nodes,
            "p99_vm_mpa": round(tet_cf.p99_von_mises_mpa, 2),
            "max_vm_mpa": round(tet_cf.max_von_mises_mpa, 2),
            "max_disp_mm": round(tet_cf.max_disp_mm, 4),
            "safety_factor": round(tet_cf.safety_factor, 2),
            "rel_residual": tet_cf.rel_residual,
        },
        "lever_core_tet4_15lbf": {
            "solver": "TET4",
            "elements": tet_lc.n_elements, "nodes": tet_lc.n_nodes,
            "p99_vm_mpa": round(tet_lc.p99_von_mises_mpa, 2),
            "max_vm_mpa": round(tet_lc.max_von_mises_mpa, 2),
            "max_disp_mm": round(tet_lc.max_disp_mm, 4),
            "safety_factor": round(tet_lc.safety_factor, 2),
            "rel_residual": tet_lc.rel_residual,
        },
    }


FEA_STL_INPUTS: tuple[str, ...] = (
    "lever_core.stl",
    "base_core.stl",
    "detent_insert.stl",
    "case_front.stl",
)


def fea_stl_hashes() -> dict[str, str]:
    return {name: hashlib.sha256((CAD_DIR / "stl" / name).read_bytes()).hexdigest() for name in FEA_STL_INPUTS}


def main() -> None:
    FEA_DIR.mkdir(parents=True, exist_ok=True)
    results = {}
    results.update(run_side_plate_studies())
    results.update(run_rocker_spine_study())
    results.update(run_lever_core_study())
    results.update(run_base_core_study())
    results.update(run_detent_insert_study())
    results.update(run_case_clamshell_study())
    results["stl_sha256"] = fea_stl_hashes()
    out_json = FEA_DIR / "fea_results.json"
    out_json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

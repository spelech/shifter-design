#!/usr/bin/env python3
"""2D engineering cross-section slicer for fast visual CAD inspection.

Slices the assembled printed + genuine STEP-converted OTS meshes at any X, Y, or Z
datum plane and lever angle, rendering a millimeter-gridded 2D cross-section PNG so
walls, nut seats, USB openings, and moving clearances can be verified in < 1 second.

Examples:
    python -m scripts.inspect_section --presets
    python -m scripts.inspect_section --plane x=0 --angle 13.4 --out cad/sections/throw_x0.png
    python -m scripts.inspect_section --plane x=-20 --zoom 75 150 0 45 --out cad/sections/pico_usb.png
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.collections import LineCollection
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import trimesh
from trimesh.intersections import mesh_plane

from cad.collision_check import MOVING_PARTS, OTS_DIR, PIVOT_Z, STATIC_PARTS, STL_DIR

OUT_DEFAULT_DIR = Path(__file__).resolve().parent.parent / "cad" / "sections"

PART_COLORS: dict[str, str] = {
    "base_core_rear": "#2563EB",
    "base_core_center": "#7C3AED",
    "base_core_front": "#0284C7",
    "base_electronics": "#0D9488",
    "switch_cartridge_front": "#D97706",
    "switch_cartridge_rear": "#EA580C",
    "detent_insert": "#F97316",
    "case_rear": "#334155",
    "case_front": "#1E3A5F",
    "lever_core": "#06B6D4",
    "knob": "#EF4444",
    "ots_pillars": "#94A3B8",
    "ots_yoke": "#64748B",
    "ots_ball_plunger": "#F59E0B",
    "ots_detent_washers": "#EAB308",
    "ots_couplings": "#B45309",
    "ots_stick": "#CBD5E1",
    "ots_bearings": "#D97706",
    "ots_spring_pins": "#475569",
    "ots_stop_bolts": "#F59E0B",
    "ots_bolts": "#1E293B",
    "ots_yoke_bolts": "#1E293B",
    "ots_switches": "#111827",
    "ots_wagos": "#A8A29E",
    "ots_pico": "#16A34A",
    "ots_usb_cable": "#DC2626",
    "ots_base_wires": "#38BDF8",
    "ots_wire_harness": "#FB7185",
    "ots_pico_pigtails": "#FACC15",
    "ots_pico_screws": "#475569",
    "ots_simlab": "#64748B",
    "ots_tnuts": "#CA8A04",
    "ots_top_button": "#94A3B8",
}

PRESETS: dict[str, tuple[str, float, tuple[float, float, float, float] | None]] = {
    "centerline_x0_neutral": ("x=0.0", 0.0, (-85.0, 145.0, -5.0, 105.0)),
    "centerline_x0_throw13": ("x=0.0", 13.4, (-85.0, 145.0, -5.0, 105.0)),
    "pico_usb_x_m20": ("x=-20.0", 0.0, (70.0, 155.0, -5.0, 50.0)),
    "pivot_z60": ("z=60.0", 0.0, (-38.0, 42.0, -65.0, 65.0)),
    "switch_front_y63": ("y=63.4", 13.4, (-32.0, 38.0, -2.0, 55.0)),
}


def _parse_plane(spec: str) -> tuple[str, float, np.ndarray, np.ndarray, tuple[int, int], tuple[str, str]]:
    axis_s, val_s = spec.strip().lower().split("=", 1)
    val = float(val_s)
    if axis_s == "x":
        return "x", val, np.array([val, 0.0, 0.0]), np.array([1.0, 0.0, 0.0]), (1, 2), ("Y (mm)", "Z (mm)")
    if axis_s == "y":
        return "y", val, np.array([0.0, val, 0.0]), np.array([0.0, 1.0, 0.0]), (0, 2), ("X (mm)", "Z (mm)")
    if axis_s == "z":
        return "z", val, np.array([0.0, 0.0, val]), np.array([0.0, 0.0, 1.0]), (0, 1), ("X (mm)", "Y (mm)")
    raise ValueError(f"Unsupported plane {spec!r}; use x=<mm>, y=<mm>, or z=<mm>")


def _load_mesh(part_id: str, is_printed: bool, z_offset: float, angle_deg: float | None) -> trimesh.Trimesh:
    p = (STL_DIR if is_printed else OTS_DIR) / f"{part_id}.stl"
    m = trimesh.load(p, force="mesh")
    if z_offset != 0.0:
        m.apply_translation([0.0, 0.0, z_offset])
    if angle_deg is not None and abs(angle_deg) > 1e-9:
        rot = trimesh.transformations.rotation_matrix(
            math.radians(-angle_deg), [1.0, 0.0, 0.0], point=[0.0, 0.0, PIVOT_Z]
        )
        m.apply_transform(rot)
    return m


def render_section(
    plane_spec: str,
    angle_deg: float = 0.0,
    out_path: Path = OUT_DEFAULT_DIR / "section.png",
    zoom: tuple[float, float, float, float] | None = None,
) -> Path:
    axis, val, origin, normal, (iu, iv), (ulabel, vlabel) = _parse_plane(plane_spec)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(12, 8), dpi=150)
    ax.set_facecolor("#0F172A")
    fig.patch.set_facecolor("#0F172A")

    legend_handles: list[Patch] = []
    all_parts = [(pid, is_p, zoff, None) for pid, is_p, zoff in STATIC_PARTS] + [
        (pid, is_p, zoff, angle_deg) for pid, is_p, zoff in MOVING_PARTS
    ]

    for pid, is_p, zoff, ang in all_parts:
        m = _load_mesh(pid, is_p, zoff, ang)
        bmin, bmax = m.bounds
        ax_idx = {"x": 0, "y": 1, "z": 2}[axis]
        if val < bmin[ax_idx] - 1e-4 or val > bmax[ax_idx] + 1e-4:
            continue
        segs = mesh_plane(m, plane_normal=normal, plane_origin=origin)
        if len(segs) == 0:
            continue
        color = PART_COLORS.get(pid, "#E2E8F0")
        segs_2d = segs[:, :, [iu, iv]]
        lc = LineCollection(segs_2d, colors=color, linewidths=1.5 if is_p else 1.1, alpha=0.95)
        ax.add_collection(lc)
        legend_handles.append(Patch(facecolor=color, edgecolor=color, alpha=0.75, label=pid))

    ax.set_aspect("equal", adjustable="box")
    if zoom is not None:
        ax.set_xlim(zoom[0], zoom[1])
        ax.set_ylim(zoom[2], zoom[3])
    ax.grid(True, which="major", color="#334155", linewidth=0.6, alpha=0.8)
    ax.minorticks_on()
    ax.grid(True, which="minor", color="#1E293B", linewidth=0.3, alpha=0.6)
    ax.set_xlabel(ulabel, color="#E2E8F0", fontsize=10)
    ax.set_ylabel(vlabel, color="#E2E8F0", fontsize=10)
    ax.tick_params(colors="#CBD5E1")
    ax.set_title(
        f"Cross-Section {axis.upper()} = {val:.2f} mm  |  Lever Angle = {angle_deg:+.2f}°",
        color="#F8FAFC",
        fontsize=12,
        fontweight="bold",
        pad=10,
    )
    if legend_handles:
        ax.legend(
            handles=legend_handles,
            loc="upper left",
            bbox_to_anchor=(1.01, 1.0),
            fontsize=8,
            facecolor="#1E293B",
            edgecolor="#475569",
            labelcolor="#F1F5F9",
        )
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    print(f"Wrote {out_path} ({len(legend_handles)} parts sliced)")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 2D engineering cross-section PNGs from assembled STLs.")
    parser.add_argument("--plane", help="Datum plane, e.g. x=0, y=63.4, or z=60.")
    parser.add_argument("--angle", type=float, default=0.0, help="Lever throw angle in degrees (default: 0.0).")
    parser.add_argument("--zoom", nargs=4, type=float, metavar=("UMIN", "UMAX", "VMIN", "VMAX"), help="Axis bounds.")
    parser.add_argument("--out", type=Path, help="Output PNG path.")
    parser.add_argument("--presets", action="store_true", help="Render all standard engineering cross-section presets.")
    args = parser.parse_args()

    if args.presets:
        for name, (plane_spec, ang, zoom) in PRESETS.items():
            render_section(plane_spec, angle_deg=ang, out_path=OUT_DEFAULT_DIR / f"{name}.png", zoom=zoom)
    elif args.plane:
        out = args.out or (OUT_DEFAULT_DIR / f"section_{args.plane.replace('=', '_')}_a{args.angle:+.1f}.png")
        render_section(args.plane, angle_deg=args.angle, out_path=out, zoom=tuple(args.zoom) if args.zoom else None)
    else:
        parser.error("Provide either --presets or --plane <axis=mm>")


if __name__ == "__main__":
    main()

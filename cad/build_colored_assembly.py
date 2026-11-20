#!/usr/bin/env python3
"""
Export individual OpenSCAD printed & OTS part STLs and pack them into
color-coded multi-part .glb assemblies for Sequential Shifter v3 (Architecture A:
Dual Opposed Roller-Cam Die-Spring Units on 10-Series Standard Hardware + Sim-Lab M8 Drop-In T-Nuts).
"""
from __future__ import annotations

import json
import struct
import subprocess
from pathlib import Path
import numpy as np

CAD_DIR = Path(__file__).resolve().parent
SCAD_FILE = CAD_DIR / "sequential_shifter.scad"
STL_DIR = CAD_DIR / "stl"
OTS_DIR = CAD_DIR / "ots_stl"

# Unique OpenSCAD export targets -> saved to cad/stl/*.stl (printed) or cad/ots_stl/*.stl (OTS)
EXPORT_TARGETS = [
    # 11 Printable STL files (cam_cradle.stl & cam_rocker.stl are printed 2x each: Front +Y & Rear -Y!)
    ("base_spacer", True),
    ("lever_core", True),
    ("cam_cradle", True),
    ("cam_rocker", True),
    ("gate", True),
    ("collar", True),
    ("knob", True),
    ("pico_mount", True),
    ("bearing_sleeve", True),
    ("spring_cap", True),
    ("roller_shim", True),
    # 13 Off-The-Shelf (OTS) Hardware STL files
    ("ots_simlab", False),
    ("ots_tnuts", False),
    ("ots_spine", False),
    ("ots_towers", False),
    ("ots_yoke", False),
    ("ots_stick", False),
    ("ots_bearings", False),
    ("ots_cam_roller_front", False),
    ("ots_cam_roller_rear", False),
    ("ots_cam_springs", False),
    ("ots_yoke_bolts", False),
    ("ots_bolts", False),
    ("ots_switches", False),
    ("ots_pico", False),
]

# Scene instances in the assembled & exploded GLBs:
# (stl_stem, is_printed, node_name, hex_rgba, metallic, roughness, rot_z_180, explode_xyz)
GLB_NODES = [
    # --- 3D-Printed Parts (Vibrant Distinct Matte Plastic Colors) ---
    ("base_spacer",    True,  "Printed_Base_Spacer_Carrier",     "#2563EBFF", 0.05, 0.50, False, (0.0,   0.0,   0.0)),
    ("lever_core",     True,  "Printed_Lever_Core_Dual_Cams",    "#06B6D4FF", 0.05, 0.45, False, (0.0,   0.0,  26.0)),
    ("cam_cradle",     True,  "Printed_Front_Cam_Cradle",        "#0EA5E9FF", 0.05, 0.45, False, (0.0,  34.0,   0.0)),
    ("cam_cradle",     True,  "Printed_Rear_Cam_Cradle",         "#0EA5E9FF", 0.05, 0.45, True,  (0.0, -34.0,   0.0)),
    ("cam_rocker",     True,  "Printed_Front_Cam_Rocker",        "#84CC16FF", 0.05, 0.45, False, (0.0,  22.0,  22.0)),
    ("cam_rocker",     True,  "Printed_Rear_Cam_Rocker",         "#84CC16FF", 0.05, 0.45, True,  (0.0, -22.0,  22.0)),
    ("gate",           True,  "Printed_Lockout_Gate_Bridge",     "#10B981FF", 0.05, 0.45, False, (0.0,   0.0,  52.0)),
    ("collar",         True,  "Printed_Reverse_Collar",          "#F59E0BFF", 0.05, 0.45, False, (0.0,   0.0,  78.0)),
    ("knob",           True,  "Printed_Shift_Knob",              "#EF4444FF", 0.05, 0.40, False, (0.0,   0.0, 112.0)),
    ("pico_mount",     True,  "Printed_Rear_Pico_Pod",           "#8B5CF6FF", 0.05, 0.45, False, (0.0, -56.0,   0.0)),
    ("bearing_sleeve", True,  "Printed_608_1in4_Sleeves_2x",     "#14B8A6FF", 0.05, 0.45, False, (0.0,   0.0,   0.0)),
    ("spring_cap",     True,  "Printed_DieSpring_Caps_2x",       "#EC4899FF", 0.05, 0.45, False, (0.0,   0.0,  18.0)),
    ("roller_shim",    True,  "Printed_R4_Roller_Shims_4x",      "#F97316FF", 0.05, 0.45, False, (0.0,   0.0,  22.0)),

    # --- Off-The-Shelf (OTS) Hardware (Metallic / Neutral / Translucent Rig) ---
    ("ots_simlab",           False, "OTS_SimLab_40x80_Slot8_Arm",     "#33415566", 0.60, 0.40, False, (0.0,   0.0, -28.0)),
    ("ots_tnuts",            False, "OTS_SimLab_M8_DropIn_TNuts_4x",  "#D4AF37FF", 0.85, 0.25, False, (0.0,   0.0, -18.0)),
    ("ots_spine",            False, "OTS_McMaster_5537T951_Spine",    "#CBD5E1FF", 0.85, 0.25, False, (0.0,   0.0, -10.0)),
    ("ots_towers",           False, "OTS_McMaster_47065T278_Towers",  "#E2E8F0AA", 0.85, 0.25, False, (0.0,   0.0,   0.0)),
    ("ots_yoke",             False, "OTS_McMaster_47065T278_Yoke",    "#94A3B8FF", 0.90, 0.20, False, (0.0,   0.0,  26.0)),
    ("ots_stick",            False, "OTS_McMaster_99086A352_3in8_8in","#F1F5F9FF", 0.90, 0.18, False, (0.0,   0.0,  26.0)),
    ("ots_bearings",         False, "OTS_User_608_2RS_Pivot_2x",      "#475569FF", 0.90, 0.20, False, (0.0,   0.0,   0.0)),
    ("ots_cam_roller_front", False, "OTS_McMaster_60355K246_Front_2x","#475569FF", 0.90, 0.20, False, (0.0,  22.0,  22.0)),
    ("ots_cam_roller_rear",  False, "OTS_McMaster_60355K246_Rear_2x", "#475569FF", 0.90, 0.20, False, (0.0, -22.0,  22.0)),
    ("ots_cam_springs",      False, "OTS_McMaster_9584K32_Springs_2x","#DC2626FF", 0.50, 0.35, False, (0.0,   0.0,  18.0)),
    ("ots_yoke_bolts",       False, "OTS_SAE_1in4_20_Yoke_Bolts",     "#334155FF", 0.85, 0.30, False, (0.0,   0.0,  26.0)),
    ("ots_bolts",            False, "OTS_M8_Rig_And_SAE_Frame_Bolts", "#334155FF", 0.85, 0.30, False, (0.0,   0.0,   0.0)),
    ("ots_switches",         False, "OTS_McMaster_7779K62_Switches",  "#18181BFF", 0.10, 0.65, False, (0.0,   0.0,   0.0)),
    ("ots_pico",             False, "OTS_Raspberry_Pi_Pico",          "#15803DFF", 0.15, 0.50, False, (0.0, -56.0,   0.0)),
]


def hex_to_rgba(h: str) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    a = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0
    return (r, g, b, a)


def export_stl(part_select: str, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "openscad",
        "--export-format", "binstl",
        "-D", "$fn=48",
        "-o", str(out_path),
        "-D", f'part_select="{part_select}"',
        str(SCAD_FILE),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"OpenSCAD failed for {part_select}:\n{res.stderr}\n{res.stdout}")


def load_binary_stl(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Return (positions Nx3 float32, normals Nx3 float32) for triangle soup."""
    data = path.read_bytes()
    tri_count = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([
        ("normal", "<f4", 3),
        ("v0", "<f4", 3),
        ("v1", "<f4", 3),
        ("v2", "<f4", 3),
        ("attr", "<u2"),
    ])
    arr = np.frombuffer(data, dtype=dt, count=tri_count, offset=84)
    pos = np.stack([arr["v0"], arr["v1"], arr["v2"]], axis=1).reshape(-1, 3).astype(np.float32)
    v0 = arr["v0"]
    cross = np.cross(arr["v1"] - v0, arr["v2"] - v0)
    lens = np.linalg.norm(cross, axis=1, keepdims=True)
    lens[lens == 0] = 1.0
    unit_n = (cross / lens).astype(np.float32)
    nrm = np.repeat(unit_n, 3, axis=0)
    return pos, nrm


def check_manifold(stl_path: Path) -> tuple[int, int]:
    """Return (triangles, unmatched_half_edges) using exact float32 vertex pairing."""
    pos, _ = load_binary_stl(stl_path)
    _, inv = np.unique(pos, axis=0, return_inverse=True)
    tris = inv.reshape(-1, 3)
    directed: dict[tuple[int, int], int] = {}
    for a, b, c in tris:
        for u, v in ((int(a), int(b)), (int(b), int(c)), (int(c), int(a))):
            directed[(u, v)] = directed.get((u, v), 0) + 1
    bad = sum(1 for (u, v), cnt in directed.items() if directed.get((v, u), 0) != cnt)
    return len(tris), bad


def build_glb(out_glb: Path, exploded: bool = False) -> None:
    bin_chunks = bytearray()
    buffer_views = []
    accessors = []
    materials = []
    meshes = []
    nodes = []

    for idx, (stem, is_printed, name, hex_col, metallic, roughness, rot180, exp_vec) in enumerate(GLB_NODES):
        stl_path = (STL_DIR if is_printed else OTS_DIR) / f"{stem}.stl"
        pos_zup, nrm_zup = load_binary_stl(stl_path)
        if rot180:
            pos_zup = np.column_stack([-pos_zup[:, 0], -pos_zup[:, 1], pos_zup[:, 2]]).astype(np.float32)
            nrm_zup = np.column_stack([-nrm_zup[:, 0], -nrm_zup[:, 1], nrm_zup[:, 2]]).astype(np.float32)
        if exploded:
            pos_zup = pos_zup + np.array(exp_vec, dtype=np.float32)

        # Convert OpenSCAD Z-up -> glTF Y-up: (x, y, z) -> (x, z, -y)
        pos = np.column_stack([pos_zup[:, 0], pos_zup[:, 2], -pos_zup[:, 1]]).astype(np.float32)
        nrm = np.column_stack([nrm_zup[:, 0], nrm_zup[:, 2], -nrm_zup[:, 1]]).astype(np.float32)

        r, g, b, a = hex_to_rgba(hex_col)

        def srgb_to_lin(c: float) -> float:
            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

        mat = {
            "name": f"mat_{name}",
            "pbrMetallicRoughness": {
                "baseColorFactor": [srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), a],
                "metallicFactor": metallic,
                "roughnessFactor": roughness,
            },
            "doubleSided": True,
        }
        if a < 0.99:
            mat["alphaMode"] = "BLEND"
        materials.append(mat)

        pos_bytes = pos.tobytes()
        while len(bin_chunks) % 4 != 0:
            bin_chunks.append(0)
        pos_off = len(bin_chunks)
        bin_chunks.extend(pos_bytes)
        bv_pos = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": pos_off, "byteLength": len(pos_bytes), "target": 34962})
        acc_pos = len(accessors)
        accessors.append({
            "bufferView": bv_pos,
            "componentType": 5126,
            "count": len(pos),
            "type": "VEC3",
            "min": pos.min(axis=0).tolist(),
            "max": pos.max(axis=0).tolist(),
        })

        nrm_bytes = nrm.tobytes()
        while len(bin_chunks) % 4 != 0:
            bin_chunks.append(0)
        nrm_off = len(bin_chunks)
        bin_chunks.extend(nrm_bytes)
        bv_nrm = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": nrm_off, "byteLength": len(nrm_bytes), "target": 34962})
        acc_nrm = len(accessors)
        accessors.append({
            "bufferView": bv_nrm,
            "componentType": 5126,
            "count": len(nrm),
            "type": "VEC3",
        })

        mesh_idx = len(meshes)
        meshes.append({
            "name": name,
            "primitives": [{
                "attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm},
                "material": idx,
                "mode": 4,
            }],
        })
        nodes.append({"name": name, "mesh": mesh_idx})

    while len(bin_chunks) % 4 != 0:
        bin_chunks.append(0)

    gltf = {
        "asset": {"version": "2.0", "generator": "shifter-design build_colored_assembly.py"},
        "scene": 0,
        "scenes": [{"name": "Sequential_Shifter_v3_ArchA", "nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        "materials": materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_chunks)}],
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_chunks)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    json_hdr = struct.pack("<II", len(json_bytes), 0x4E4F534A)
    bin_hdr = struct.pack("<II", len(bin_chunks), 0x004E4942)

    out_glb.write_bytes(header + json_hdr + json_bytes + bin_hdr + bytes(bin_chunks))


def main() -> None:
    for d in (STL_DIR, OTS_DIR):
        if d.exists():
            for f in d.glob("*.stl"):
                f.unlink()

    for part_sel, is_printed in EXPORT_TARGETS:
        stl_path = (STL_DIR if is_printed else OTS_DIR) / f"{part_sel}.stl"
        export_stl(part_sel, stl_path)
        if is_printed:
            nt, bad = check_manifold(stl_path)
            print(f"Printed {stl_path.name:20s}: {nt:6d} tris | non-manifold edges: {bad}")
        else:
            print(f"OTS     {stl_path.name:24s}: exported")

    glb_asm = CAD_DIR / "sequential_shifter_colored.glb"
    glb_exp = CAD_DIR / "sequential_shifter_colored_exploded.glb"
    build_glb(glb_asm, exploded=False)
    build_glb(glb_exp, exploded=True)
    print(f"Wrote {glb_asm} ({glb_asm.stat().st_size // 1024} KB)")
    print(f"Wrote {glb_exp} ({glb_exp.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

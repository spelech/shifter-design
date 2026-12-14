#!/usr/bin/env python3
"""
Export individual OpenSCAD printed & OTS part STLs and pack them into
color-coded multi-part .glb assemblies for Sequential Shifter v6.0
(52 mm Enclosed Motorsport Case Sleeve + ±13.4° GT3/Rally Throw + 6 Printed Parts).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
import struct
import subprocess
from pathlib import Path
import numpy as np

from cad.openscad_cli import openscad_cmd

CAD_DIR = Path(__file__).resolve().parent
SCAD_FILE = CAD_DIR / "sequential_shifter.scad"
STL_DIR = CAD_DIR / "stl"
OTS_DIR = CAD_DIR / "ots_stl"

EXPORT_TARGETS = [
    # 11 Rigid Printable STL files (monolithic base_tray + 4-piece MK3.5S modular base + detent_insert, lever_core, case_sleeve/snap, 19mm/24mm knobs!)
    ("base_tray", True),
    ("base_core", True),
    ("base_core_rear", True),
    ("base_core_center", True),
    ("base_core_front", True),
    ("base_electronics", True),
    ("switch_cartridge_front", True),
    ("switch_cartridge_rear", True),
    ("detent_insert", True),
    ("lever_core", True),
    ("case_sleeve", True),
    ("case_sleeve_snap", True),
    ("case_rear", True),
    ("case_front", True),
    ("knob", True),
    ("knob_24mm_arcade", True),
    # 17 OTS Hardware & Wire Harness STLs for GLB assembly
    ("ots_simlab", False),
    ("ots_tnuts", False),
    ("ots_pillars", False),
    ("ots_detent_washers", False),
    ("ots_yoke", False),
    ("ots_ball_plunger", False),
    ("ots_couplings", False),
    ("ots_spring_pins", False),
    ("ots_stick", False),
    ("ots_top_button", False),
    ("ots_wire_harness", False),
    ("ots_sloop_wires", False),
    ("ots_base_wires", False),
    ("ots_bearings", False),
    ("ots_return_springs", False),
    ("ots_yoke_bolts", False),
    ("ots_stop_bolts", False),
    ("ots_bolts", False),
    ("ots_switches", False),
    ("ots_wagos", False),
    ("ots_pico", False),
    ("ots_pico_pigtails", False),
    ("ots_pico_screws", False),
    ("ots_usb_cable", False),
]

GLB_NODES = [
    # --- 3D-Printed Parts (5 Rigid Parts Total!) ---
    ("base_core_rear",         True,  "Printed_Modular_Base_Core_Rear",   "#2563EBFF", 0.05, 0.50, (0.0, -14.0,   0.0)),
    ("base_core_center",       True,  "Printed_Modular_Base_Core_Center", "#7C3AEDFF", 0.05, 0.50, (0.0,   0.0,   0.0)),
    ("base_core_front",        True,  "Printed_Modular_Base_Core_Front",  "#0891B2FF", 0.05, 0.50, (0.0,  14.0,   0.0)),
    ("base_electronics",       True,  "Printed_Modular_Base_Electronics", "#0D9488FF", 0.05, 0.50, (0.0,  34.0,   0.0)),
    ("switch_cartridge_front", True,  "Printed_Switch_Cartridge_Front",   "#D97706FF", 0.05, 0.50, (0.0,   0.0,  18.0)),
    ("switch_cartridge_rear",  True,  "Printed_Switch_Cartridge_Rear",    "#EA580CFF", 0.05, 0.50, (0.0,   0.0,  18.0)),
    ("detent_insert",    True,  "Printed_TopDrop_Detent_Insert",      "#F97316FF", 0.05, 0.45, (0.0,   0.0,  18.0)),
    ("lever_core",       True,  "Printed_Rocker_Bronze_Pinch_Collar", "#06B6D4FF", 0.05, 0.45, (0.0,   0.0,  32.0)),
    ("case_rear",        True,  "Printed_Clamshell_Rear_Half",        "#1E293BFF", 0.08, 0.42, (0.0, -34.0,  62.0)),
    ("case_front",       True,  "Printed_Clamshell_Front_Fastback",   "#1E3A5FFF", 0.08, 0.42, (0.0,  34.0,  62.0)),
    ("knob",             True,  "Printed_Clean_Barrel_Knob_NPT",      "#EF4444FF", 0.05, 0.40, (0.0,   0.0, 150.0)),

    # --- Off-The-Shelf (OTS) Hardware & 20-22 AWG Wire Harnesses ---
    ("ots_simlab",         False, "OTS_SimLab_40x80_Slot8_Arm",          "#33415566", 0.60, 0.40, (0.0,   0.0, -28.0)),
    ("ots_tnuts",          False, "OTS_Free_M8_DropIn_TNuts_6x",         "#D4AF37FF", 0.85, 0.25, (0.0,   0.0, -18.0)),
    ("ots_pillars",        False, "OTS_McMaster_5537T951_Pillars_2x",    "#E2E8F0EE", 0.90, 0.20, (0.0,   0.0,   0.0)),
    ("ots_detent_washers", False, "OTS_Grade8_10SAE_Washers_3x",         "#EAB308FF", 0.90, 0.20, (0.0,   0.0,  28.0)),
    ("ots_yoke",           False, "OTS_McMaster_47065T259_7in8x4_Spine",  "#94A3B8FF", 0.90, 0.20, (0.0,   0.0,  32.0)),
    ("ots_ball_plunger",   False, "OTS_McMaster_3408A87_5in8_Plunger",    "#CBD5E1FF", 0.92, 0.18, (0.0,   0.0,  32.0)),
    ("ots_couplings",      False, "OTS_McMaster_50785K92_Brass_Couplings","#D97706FF", 0.88, 0.22, (0.0,   0.0,  44.0)),
    ("ots_spring_pins",    False, "OTS_McMaster_91259A617_Shoulder_Pins", "#334155FF", 0.90, 0.25, (0.0,   0.0,   6.0)),
    ("ots_stick",          False, "OTS_McMaster_4830K138_1in4_NPTx6_304", "#F1F5F9EE", 0.92, 0.16, (0.0,   0.0,  58.0)),
    ("ots_top_button",     False, "OTS_19mm_Flush_Stainless_Button",     "#E2E8F0FF", 0.90, 0.18, (0.0,   0.0, 182.0)),
    ("ots_wire_harness",   False, "OTS_20AWG_Stick_Conduit_Pair",        "#EF4444FF", 0.10, 0.55, (0.0,   0.0,  58.0)),
    ("ots_sloop_wires",    False, "OTS_20AWG_Side_Corridor_Flex_Loop",   "#FB7185FF", 0.10, 0.55, (0.0,   0.0,  10.0)),
    ("ots_base_wires",     False, "OTS_20AWG_Raceway_Switch_Trunk",      "#38BDF8FF", 0.10, 0.55, (0.0,   0.0,   0.0)),
    ("ots_bearings",       False, "OTS_McMaster_6338K453_Bronze_Bushings","#C88A3BFF", 0.88, 0.24, (0.0,   0.0,  32.0)),
    ("ots_return_springs", False, "OTS_Vertical_Die_Springs_2x",         "#2563EBFF", 0.50, 0.35, (0.0,   0.0,   0.0)),
    ("ots_yoke_bolts",     False, "OTS_1in4_20_Spine_Bolts_2x",          "#334155FF", 0.85, 0.30, (0.0,   0.0,  22.0)),
    ("ots_stop_bolts",     False, "OTS_1in4_20_Steel_HardStop_Bolts_2x", "#F59E0BFF", 0.88, 0.25, (0.0,   0.0,  12.0)),
    ("ots_bolts",          False, "OTS_Free_M8_Rig_And_Pivot_Bolts",     "#334155FF", 0.85, 0.30, (0.0,   0.0,   0.0)),
    ("ots_switches",       False, "OTS_V156_Roller_Switches_2x",         "#18181BFF", 0.10, 0.65, (0.0,   0.0,   0.0)),
    ("ots_wagos",          False, "OTS_McMaster_7618K614_Euro_Strip_6P",  "#F1F5F9FF", 0.10, 0.45, (0.0,   0.0,   0.0)),
    ("ots_pico",           False, "OTS_Raspberry_Pi_Pico_OnEdge",         "#15803DFF", 0.15, 0.50, (0.0,   0.0,   0.0)),
    ("ots_pico_pigtails",  False, "OTS_22AWG_Pico_Pigtails_6x",           "#FACC15FF", 0.10, 0.55, (0.0,   0.0,   0.0)),
    ("ots_pico_screws",    False, "OTS_M2x5_Pico_Screws_4x",              "#334155FF", 0.85, 0.30, (0.0,   0.0,   0.0)),
    ("ots_usb_cable",      False, "OTS_Micro_USB_90deg_Cable",           "#18181BFF", 0.10, 0.60, (0.0,  18.0,   0.0)),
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
    cmd = openscad_cmd(
        "--export-format", "binstl",
        "-D", "$fn=48",
        "-o", str(out_path),
        "-D", f'part_select="{part_select}"',
        str(SCAD_FILE),
    )
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"OpenSCAD failed for {part_select}:\n{res.stderr}\n{res.stdout}")


def load_binary_stl(path: Path) -> tuple[np.ndarray, np.ndarray]:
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
    pos, _ = load_binary_stl(stl_path)
    _, inv = np.unique(pos, axis=0, return_inverse=True)
    tris = inv.reshape(-1, 3).astype(np.int64)
    n_verts = int(tris.max()) + 1 if len(tris) else 1
    u = np.concatenate([tris[:, 0], tris[:, 1], tris[:, 2]])
    v = np.concatenate([tris[:, 1], tris[:, 2], tris[:, 0]])
    fwd = u * n_verts + v
    rev = v * n_verts + u
    fwd_keys, fwd_cnt = np.unique(fwd, return_counts=True)
    rev_keys, rev_cnt = np.unique(rev, return_counts=True)
    rev_map = dict(zip(rev_keys.tolist(), rev_cnt.tolist(), strict=False))
    bad = sum(1 for k, c in zip(fwd_keys.tolist(), fwd_cnt.tolist(), strict=False) if rev_map.get(k, 0) != c)
    return len(tris), bad


def build_glb(out_glb: Path, exploded: bool = False) -> None:
    bin_chunks = bytearray()
    buffer_views = []
    accessors = []
    materials = []
    meshes = []
    nodes = []

    for idx, (stem, is_printed, name, hex_col, metallic, roughness, exp_vec) in enumerate(GLB_NODES):
        stl_path = (STL_DIR if is_printed else OTS_DIR) / f"{stem}.stl"
        pos_zup, nrm_zup = load_binary_stl(stl_path)
        if stem.startswith("switch_cartridge_"):
            pos_zup = pos_zup + np.array([0.0, 0.0, 6.02], dtype=np.float32)
        if exploded:
            pos_zup = pos_zup + np.array(exp_vec, dtype=np.float32)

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
        "asset": {"version": "2.0", "generator": "shifter-design build_colored_assembly.py (v6.0 Enclosed Case Sleeve)"},
        "scene": 0,
        "scenes": [{"name": "Sequential_Shifter_v6_0_Enclosed", "nodes": list(range(len(nodes)))}],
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


def _export_one(args: tuple[str, bool]) -> tuple[str, bool, int, int]:
    part_sel, is_printed = args
    stl_path = (STL_DIR if is_printed else OTS_DIR) / f"{part_sel}.stl"
    export_stl(part_sel, stl_path)
    if is_printed:
        nt, bad = check_manifold(stl_path)
        return (part_sel, True, nt, bad)
    return (part_sel, False, 0, 0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export OpenSCAD STLs in parallel and pack colored GLB assemblies.")
    parser.add_argument("--only", nargs="+", help="Rebuild only the specified part_select names (keeps other STLs).")
    parser.add_argument("--no-glb", action="store_true", help="Skip packing the 11 MB colored GLB assemblies.")
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4), help="Parallel OpenSCAD workers.")
    args = parser.parse_args()

    valid_names = {name for name, _ in EXPORT_TARGETS}
    if args.only:
        unknown = set(args.only) - valid_names
        if unknown:
            raise SystemExit(f"Unknown --only part(s): {sorted(unknown)}")
        targets = [(name, is_p) for name, is_p in EXPORT_TARGETS if name in set(args.only)]
    else:
        targets = list(EXPORT_TARGETS)
        for d in (STL_DIR, OTS_DIR):
            if d.exists():
                for f in d.glob("*.stl"):
                    if not f.name.startswith("tpu_"):
                        f.unlink()

    with ProcessPoolExecutor(max_workers=max(1, min(args.workers, len(targets)))) as pool:
        for part_sel, is_printed, nt, bad in pool.map(_export_one, targets):
            if is_printed:
                print(f"Printed {part_sel + '.stl':24s}: {nt:6d} tris | non-manifold edges: {bad}")
                if bad != 0:
                    raise RuntimeError(f"Non-manifold mesh in {part_sel}.stl ({bad} bad edges)")
            else:
                print(f"OTS     {part_sel + '.stl':24s}: exported")

    if not args.no_glb:
        glb_asm = CAD_DIR / "sequential_shifter_colored.glb"
        glb_exp = CAD_DIR / "sequential_shifter_colored_exploded.glb"
        build_glb(glb_asm, exploded=False)
        build_glb(glb_exp, exploded=True)
        print(f"Wrote {glb_asm} ({glb_asm.stat().st_size // 1024} KB)")
        print(f"Wrote {glb_exp} ({glb_exp.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

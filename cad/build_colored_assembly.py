#!/usr/bin/env python3
"""
Export all 15 v8.0 build123d printable STLs + OTS hardware STLs in parallel
and pack color-coded multi-part .glb assemblies (zero OpenSCAD dependency).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
import struct
from pathlib import Path

import numpy as np

from cad.b123d.registry import export_named_stl

CAD_DIR = Path(__file__).resolve().parent
STL_DIR = CAD_DIR / "stl"
OTS_DIR = CAD_DIR / "ots_stl"

EXPORT_TARGETS: list[tuple[str, bool]] = [
    # 13 Rigid CF-PLA + 2 Optional TPU Printable STLs
    ("base_core", True),
    ("base_core_rear", True),
    ("base_core_center", True),
    ("base_core_front", True),
    ("base_electronics", True),
    ("switch_cartridge_front", True),
    ("switch_cartridge_rear", True),
    ("detent_insert", True),
    ("lever_core", True),
    ("case_rear", True),
    ("case_front", True),
    ("knob", True),
    ("knob_24mm_arcade", True),
    ("tpu_stop_caps_95a", True),
    ("tpu_spring_shims_85a", True),
    # 24 OTS Hardware & Wire Harness STLs for GLB assembly / collision / sectioning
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
    ("base_core_rear",         True,  "Printed_Modular_Base_Core_Rear",   "#2563EBFF", 0.05, 0.50, (0.0, -14.0,   0.0)),
    ("base_core_center",       True,  "Printed_Modular_Base_Core_Center", "#7C3AEDFF", 0.05, 0.50, (0.0,   0.0,   0.0)),
    ("base_core_front",        True,  "Printed_Modular_Base_Core_Front",  "#0891B2FF", 0.05, 0.50, (0.0,  14.0,   0.0)),
    ("base_electronics",       True,  "Printed_Modular_Base_Electronics", "#0D9488FF", 0.05, 0.50, (0.0,  34.0,   0.0)),
    ("switch_cartridge_front", True,  "Printed_Switch_Cartridge_Front",   "#D97706FF", 0.05, 0.50, (0.0,   0.0,  18.0)),
    ("switch_cartridge_rear",  True,  "Printed_Switch_Cartridge_Rear",    "#EA580CFF", 0.05, 0.50, (0.0,   0.0,  18.0)),
    ("detent_insert",          True,  "Printed_TopDrop_Detent_Insert",    "#F97316FF", 0.05, 0.45, (0.0,   0.0,  18.0)),
    ("lever_core",             True,  "Printed_Rocker_Bronze_Pinch_Collar", "#06B6D4FF", 0.05, 0.45, (0.0, 0.0,  32.0)),
    ("case_rear",              True,  "Printed_Clamshell_Rear_Half",      "#1E293BFF", 0.08, 0.42, (0.0, -34.0,  62.0)),
    ("case_front",             True,  "Printed_Clamshell_Front_Fastback", "#1E3A5FFF", 0.08, 0.42, (0.0,  34.0,  62.0)),
    ("knob",                   True,  "Printed_Clean_Barrel_Knob_NPT",    "#EF4444FF", 0.05, 0.40, (0.0,   0.0, 150.0)),
    ("ots_simlab",         False, "OTS_SimLab_40x80_Slot8_Arm",          "#33415566", 0.60, 0.40, (0.0,   0.0, -28.0)),
    ("ots_tnuts",          False, "OTS_Free_M8_DropIn_TNuts_6x",         "#D4AF37FF", 0.85, 0.25, (0.0,   0.0, -18.0)),
    ("ots_pillars",        False, "OTS_McMaster_5537T951_Pillars_2x",    "#E2E8F0EE", 0.90, 0.20, (0.0,   0.0,   0.0)),
    ("ots_detent_washers", False, "OTS_Grade8_10SAE_Washers_3x",         "#EAB308FF", 0.90, 0.20, (0.0,   0.0,  28.0)),
    ("ots_yoke",           False, "OTS_McMaster_47065T259_7in8x4_Spine",  "#94A3B8FF", 0.90, 0.20, (0.0,   0.0,  32.0)),
    ("ots_ball_plunger",   False, "OTS_McMaster_3408A87_5in8_Plunger",    "#CBD5E1FF", 0.92, 0.18, (0.0,   0.0,  32.0)),
    ("ots_couplings",      False, "OTS_McMaster_50785K92_Brass_Couplings", "#D97706FF", 0.88, 0.22, (0.0, 0.0,  44.0)),
    ("ots_spring_pins",    False, "OTS_McMaster_91259A617_Shoulder_Pins", "#334155FF", 0.90, 0.25, (0.0,  0.0,   6.0)),
    ("ots_stick",          False, "OTS_McMaster_4830K138_1in4_NPTx6_304", "#F1F5F9EE", 0.92, 0.16, (0.0,  0.0,  58.0)),
    ("ots_top_button",     False, "OTS_19mm_Flush_Stainless_Button",     "#E2E8F0FF", 0.90, 0.18, (0.0,   0.0, 182.0)),
    ("ots_wire_harness",   False, "OTS_20AWG_Stick_Conduit_Pair",        "#EF4444FF", 0.10, 0.55, (0.0,   0.0,  58.0)),
    ("ots_sloop_wires",    False, "OTS_20AWG_Side_Corridor_Flex_Loop",   "#FB7185FF", 0.10, 0.55, (0.0,   0.0,  10.0)),
    ("ots_base_wires",     False, "OTS_20AWG_Raceway_Switch_Trunk",      "#38BDF8FF", 0.10, 0.55, (0.0,   0.0,   0.0)),
    ("ots_bearings",       False, "OTS_McMaster_6338K453_Bronze_Bushings", "#C88A3BFF", 0.88, 0.24, (0.0, 0.0,  32.0)),
    ("ots_return_springs", False, "OTS_Vertical_Die_Springs_2x",         "#2563EBFF", 0.50, 0.35, (0.0,   0.0,   0.0)),
    ("ots_yoke_bolts",     False, "OTS_1in4_20_Spine_Bolts_2x",          "#334155FF", 0.85, 0.30, (0.0,   0.0,  22.0)),
    ("ots_stop_bolts",     False, "OTS_1in4_20_Steel_HardStop_Bolts_2x", "#F59E0BFF", 0.88, 0.25, (0.0,   0.0,  12.0)),
    ("ots_bolts",          False, "OTS_Free_M8_Rig_And_Pivot_Bolts",     "#334155FF", 0.85, 0.30, (0.0,   0.0,   0.0)),
    ("ots_switches",       False, "OTS_V156_Roller_Switches_2x",         "#18181BFF", 0.10, 0.65, (0.0,   0.0,   0.0)),
    ("ots_wagos",          False, "OTS_McMaster_7618K614_Euro_Strip_6P", "#F1F5F9FF", 0.10, 0.45, (0.0,   0.0,   0.0)),
    ("ots_pico",           False, "OTS_Raspberry_Pi_Pico_OnEdge",        "#15803DFF", 0.15, 0.50, (0.0,   0.0,   0.0)),
    ("ots_pico_pigtails",  False, "OTS_22AWG_Pico_Pigtails_6x",          "#FACC15FF", 0.10, 0.55, (0.0,   0.0,   0.0)),
    ("ots_pico_screws",    False, "OTS_M3x8_Pico_Keeper_Screws_2x",      "#334155FF", 0.85, 0.30, (0.0,   0.0,   0.0)),
    ("ots_usb_cable",      False, "OTS_Micro_USB_Straight_Cable",        "#18181BFF", 0.10, 0.60, (0.0,  18.0,   0.0)),
]


def hex_to_rgba(h: str) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    a = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0
    return (r, g, b, a)


def load_binary_stl(path: Path) -> tuple[np.ndarray, np.ndarray]:
    data = path.read_bytes()
    ntris = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
    arr = np.frombuffer(data, dtype=dt, count=ntris, offset=84)
    tris = np.stack([arr["v0"], arr["v1"], arr["v2"]], axis=1)
    pos = tris.reshape(-1, 3).astype(np.float32)
    e1 = tris[:, 1] - tris[:, 0]
    e2 = tris[:, 2] - tris[:, 0]
    nrm = np.cross(e1, e2)
    lens = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = np.where(lens > 1e-12, nrm / np.maximum(lens, 1e-12), np.array([0.0, 0.0, 1.0], dtype=np.float32))
    nrms = np.repeat(nrm.astype(np.float32), 3, axis=0)
    return pos, nrms


def check_manifold(stl_path: Path) -> tuple[int, int]:
    """Return (triangle_count, unpaired_directed_half_edge_count) via vectorized NumPy."""
    data = stl_path.read_bytes()
    ntris = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
    arr = np.frombuffer(data, dtype=dt, count=ntris, offset=84)
    verts = np.round(np.stack([arr["v0"], arr["v1"], arr["v2"]], axis=1) * 10000.0).astype(np.int64)
    e01 = np.concatenate([verts[:, 0], verts[:, 1]], axis=1)
    e12 = np.concatenate([verts[:, 1], verts[:, 2]], axis=1)
    e20 = np.concatenate([verts[:, 2], verts[:, 0]], axis=1)
    directed = np.concatenate([e01, e12, e20], axis=0)
    lo = np.minimum(directed[:, :3], directed[:, 3:])
    hi = np.maximum(directed[:, :3], directed[:, 3:])
    undirected = np.ascontiguousarray(np.concatenate([lo, hi], axis=1))
    view = undirected.view(np.dtype((np.void, undirected.dtype.itemsize * 6))).ravel()
    _, counts = np.unique(view, return_counts=True)
    return ntris, int(np.sum(counts != 2))


def build_glb(out_glb: Path, exploded: bool = False) -> None:
    bin_chunks = bytearray()
    buffer_views: list[dict] = []
    accessors: list[dict] = []
    meshes: list[dict] = []
    nodes: list[dict] = []
    materials: list[dict] = []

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

        mat: dict = {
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
        accessors.append({"bufferView": bv_nrm, "componentType": 5126, "count": len(nrm), "type": "VEC3"})

        mesh_idx = len(meshes)
        meshes.append({
            "name": name,
            "primitives": [{"attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm}, "material": idx, "mode": 4}],
        })
        nodes.append({"name": name, "mesh": mesh_idx})

    while len(bin_chunks) % 4 != 0:
        bin_chunks.append(0)

    gltf = {
        "asset": {"version": "2.0", "generator": "shifter-design build_colored_assembly.py (v8.0 build123d)"},
        "scene": 0,
        "scenes": [{"name": "Sequential_Shifter_v8_0", "nodes": list(range(len(nodes)))}],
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
    export_named_stl(part_sel, stl_path, is_printed=is_printed)
    if is_printed:
        nt, bad = check_manifold(stl_path)
        return (part_sel, True, nt, bad)
    return (part_sel, False, 0, 0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export build123d STLs in parallel and pack colored GLB assemblies.")
    parser.add_argument("--only", nargs="+", help="Rebuild only the specified part names.")
    parser.add_argument("--no-glb", action="store_true", help="Skip packing the colored GLB assemblies.")
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4), help="Parallel worker count.")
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

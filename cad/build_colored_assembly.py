#!/usr/bin/env python3
"""Export all build123d printable STLs + OTS hardware STLs in parallel and pack color-coded .glb assemblies."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import struct
import time

import numpy as np

from cad.b123d.manifest import PART_TARGETS, PART_TARGETS_BY_NAME
from cad.b123d.registry import export_named_stl

CAD_DIR = Path(__file__).resolve().parent
STL_DIR = CAD_DIR / "stl"
OTS_DIR = CAD_DIR / "ots_stl"

EXPORT_TARGETS: list[tuple[str, bool]] = [(t.name, t.is_printed) for t in PART_TARGETS]

GLB_NODES: list[tuple[str, bool, str, str, float, float, tuple[float, float, float]]] = [
    (t.name, t.is_printed, t.glb_node_name, t.hex_rgba, t.metallic, t.roughness, t.explode_xyz)
    for t in PART_TARGETS
    if t.glb_node_name is not None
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
        z_off = PART_TARGETS_BY_NAME[stem].asm_z_offset
        if z_off != 0.0:
            pos_zup = pos_zup + np.array([0.0, 0.0, z_off], dtype=np.float32)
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

    t0 = time.perf_counter()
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

    if len(targets) == 1:
        results = [_export_one(targets[0])]
    else:
        with ProcessPoolExecutor(max_workers=max(1, min(args.workers, len(targets)))) as pool:
            results = list(pool.map(_export_one, targets))
    for part_sel, is_printed, nt, bad in results:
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
    print(f"Completed {len(targets)} target(s) in {time.perf_counter() - t0:.2f}s.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build the self-contained interactive 3D WebGL Motion Simulator directly from build123d.

Packs all 37 articulated mesh groups from cached `cad/stl/*.stl` and `cad/ots_stl/*.stl` in < 0.5s
(automatically exporting any missing STL or rebuilding fresh when `--rebuild-stl` is passed) and
injects `SIM_PARAMS` + `EXPLODE_VEC` straight from `cad.b123d.params` & `cad.b123d.manifest`.
"""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import struct
import time
import zlib

import numpy as np

from cad.b123d.manifest import (
    PART_TARGETS_BY_NAME,
    SIM_EXPLODE_VECTORS,
    SIM_MESH_SPECS,
    SimMeshSpec,
)
from cad.b123d.params import sim_kinematics_payload
from cad.b123d.registry import export_named_stl

CAD_DIR = Path(__file__).resolve().parent
STL_DIR = CAD_DIR / "stl"
OTS_DIR = CAD_DIR / "ots_stl"
OUT_HTML = CAD_DIR / "motion_simulator.html"
VIEWER_DIR = CAD_DIR / "sim_viewer"

MESH_SPECS = SIM_MESH_SPECS


def load_stl_tris(p: Path, z_offset: float = 0.0) -> np.ndarray:
    data = p.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
    arr = np.frombuffer(data, dtype=dt, count=n, offset=84)
    tris = np.stack([arr["v0"], arr["v1"], arr["v2"]], axis=1).astype(np.float32)
    if z_offset != 0.0:
        tris[:, :, 2] += np.float32(z_offset)
    return tris


def _pack_sim_mesh(task: tuple[SimMeshSpec, bool]) -> tuple[dict, bytes]:
    spec, rebuild_stl = task
    target = PART_TARGETS_BY_NAME[spec.target_name]
    stl_p = (STL_DIR if target.is_printed else OTS_DIR) / f"{target.name}.stl"
    if rebuild_stl or not stl_p.exists():
        export_named_stl(target.name, stl_p, is_printed=target.is_printed)
    tris = load_stl_tris(stl_p, z_offset=target.asm_z_offset)
    q = np.round(tris.reshape(-1, 3) * 50.0).astype(np.int16)
    uniq, inv = np.unique(q, axis=0, return_inverse=True)
    inv16 = inv.astype(np.uint16)
    chunk = struct.pack("<II", len(uniq), len(tris)) + uniq.tobytes() + inv16.tobytes()
    meta_item = {
        "id": spec.sim_id,
        "label": spec.label,
        "printed": target.is_printed,
        "color": spec.color,
        "alpha": spec.alpha,
        "alphaXray": spec.alpha_xray,
        "group": spec.group,
        "nv": int(len(uniq)),
        "nt": int(len(tris)),
    }
    return meta_item, chunk


def export_meshes(*, rebuild_stl: bool = False) -> tuple[list[dict], str]:
    blob = bytearray()
    meta: list[dict] = []
    tasks = [(spec, rebuild_stl) for spec in SIM_MESH_SPECS]
    need_pool = rebuild_stl or any(
        not ((STL_DIR if PART_TARGETS_BY_NAME[s.target_name].is_printed else OTS_DIR) / f"{s.target_name}.stl").exists()
        for s in SIM_MESH_SPECS
    )
    if need_pool:
        workers = min(8, os.cpu_count() or 4)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_pack_sim_mesh, tasks))
    else:
        results = [_pack_sim_mesh(t) for t in tasks]

    for meta_item, chunk in results:
        blob.extend(chunk)
        meta.append(meta_item)
        print(f"Packed {meta_item['id']:16s}: {meta_item['nt']:5d} tris, {meta_item['nv']:5d} verts")

    comp = zlib.compress(bytes(blob), level=9)
    b64 = base64.b64encode(comp).decode("ascii")
    print(f"Compressed geometry blob: {len(blob)//1024} KB -> {len(comp)//1024} KB zlib -> {len(b64)//1024} KB base64")
    return meta, b64


def render_simulator_html(meta: list[dict], geom_b64: str) -> str:
    tpl = (VIEWER_DIR / "template.html").read_text(encoding="utf-8")
    kin_js = (VIEWER_DIR / "sim_kinematics.js").read_text(encoding="utf-8")
    ctrl_js = (VIEWER_DIR / "sim_controls.js").read_text(encoding="utf-8")
    loop_js = (VIEWER_DIR / "sim_render_loop.js").read_text(encoding="utf-8")
    sim_params_json = json.dumps(sim_kinematics_payload(), separators=(",", ":"))
    explode_json = json.dumps(SIM_EXPLODE_VECTORS, separators=(",", ":"))
    return (
        tpl.replace("__META_JSON__", json.dumps(meta))
        .replace("__GEOM_B64__", geom_b64)
        .replace("__SIM_PARAMS_JSON__", sim_params_json)
        .replace("__EXPLODE_VEC_JSON__", explode_json)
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
    parser = argparse.ArgumentParser(description="Pack the interactive 3D WebGL Motion Simulator HTML.")
    parser.add_argument(
        "--rebuild-stl",
        action="store_true",
        help="Force fresh OpenCASCADE B-Rep -> STL tessellation instead of reading cached cad/{stl,ots_stl}/*.stl.",
    )
    args = parser.parse_args()

    t0 = time.perf_counter()
    meta, b64 = export_meshes(rebuild_stl=args.rebuild_stl)
    html = render_simulator_html(meta, b64)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")

    hub_dir = CAD_DIR / "motion_simulator_hub"
    hub_dir.mkdir(parents=True, exist_ok=True)
    hub_hdr = (
        '<div class="hub-hdr">'
        "<h1>Sequential Sim Shifter &mdash; Interactive 3D Kinematics &amp; Force Explorer</h1>"
        "<span>All-Metal Load Path &middot; Ball-Plunger Steel Detent &middot; Chrome-Silicon Die-Spring Centering</span>"
        "</div>"
    )
    hub_html = html.replace("</head>", HUB_CSS + "\n</head>").replace(
        '<div class="sim-root">', hub_hdr + '\n<div class="sim-root">', 1
    )
    hub_index = hub_dir / "index.html"
    hub_index.write_text(hub_html, encoding="utf-8")
    print(f"Wrote {hub_index} ({hub_index.stat().st_size // 1024} KB) in {time.perf_counter() - t0:.2f}s.")


if __name__ == "__main__":
    main()

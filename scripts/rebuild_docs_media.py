#!/usr/bin/env python3
"""Automated docs media pipeline driven 100% by build123d STLs & the WebGL Motion Simulator.

Regenerates:
1. Hero & X-ray renders (`cad/renders/v8_enclosed_iso.png`, `cad/renders/v8_xray_case.png`)
2. All 6 Assembly Manual step PNGs & 3 animated GIFs (`docs/assembly_assets/`)
3. All 5 Engineering 2D cross-section PNGs & 2 HLR vector SVGs (`docs/engineering_assets/`)
4. Provenance & freshness manifest (`docs/media_manifest.json`) verified by `tests/test_repo_guardrails.py`
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

from cad.b123d.drawings import export_part_or_assembly
from cad.b123d.manifest import PRINTED_STL_NAMES
from cad.build_motion_simulator import main as build_sim_main
from scripts.inspect_section import PRESETS, render_section

REPO_ROOT = Path(__file__).resolve().parent.parent
STL_DIR = REPO_ROOT / "cad" / "stl"
ENG_DIR = REPO_ROOT / "docs" / "engineering_assets"
ASM_DIR = REPO_ROOT / "docs" / "assembly_assets"
MANIFEST_PATH = REPO_ROOT / "docs" / "media_manifest.json"


def compute_stl_hashes() -> dict[str, str]:
    """Return deterministic SHA-256 hashes for all 15 printable STLs in cad/stl/."""
    hashes: dict[str, str] = {}
    for stl_name in sorted(PRINTED_STL_NAMES):
        stl_path = STL_DIR / stl_name
        hashes[stl_name] = hashlib.sha256(stl_path.read_bytes()).hexdigest()
    return hashes


def _encode_gif(frame_paths: list[Path], out_path: Path, duration_ms: int, size: tuple[int, int] = (640, 426)) -> None:
    frames: list[Image.Image] = []
    for fp in frame_paths:
        img = Image.open(fp).convert("RGB").resize(size, Image.Resampling.LANCZOS)
        frames.append(img.convert("P", palette=Image.Palette.ADAPTIVE, colors=192))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
    )
    print(f"Encoded {out_path.relative_to(REPO_ROOT)} ({out_path.stat().st_size // 1024} KB, {len(frames)} frames)")


def _run_webgl_renderer(gif_tmp: Path) -> None:
    env = os.environ.copy()
    env["SHIFTER_GIF_TMP"] = str(gif_tmp)
    created_symlink = False
    nm_link = REPO_ROOT / "node_modules"
    if not nm_link.exists():
        # Support git worktrees whose node_modules lives in the main checkout
        git_file = REPO_ROOT / ".git"
        if git_file.is_file():
            gitdir = git_file.read_text(encoding="utf-8").strip().removeprefix("gitdir:").strip()
            main_nm = Path(gitdir).resolve().parents[2] / "node_modules"
            if main_nm.exists():
                nm_link.symlink_to(main_nm)
                created_symlink = True
    try:
        subprocess.run(["node", str(REPO_ROOT / "scripts" / "render_webgl_media.mjs")], cwd=REPO_ROOT, env=env, check=True)
    finally:
        if created_symlink and nm_link.is_symlink():
            nm_link.unlink()


def compute_firmware_source_hash() -> str:
    """Return a single SHA-256 digest over firmware C/H/CMake sources."""
    h = hashlib.sha256()
    fw_dir = REPO_ROOT / "firmware"
    for p in sorted(fw_dir.glob("*")):
        if p.is_file() and p.suffix in {".c", ".h"} or p.name == "CMakeLists.txt":
            h.update(p.name.encode("utf-8"))
            h.update(p.read_bytes())
    return h.hexdigest()


def rebuild_all_docs_media() -> Path:
    """Regenerate every visual asset in cad/renders/, docs/assembly_assets/, and docs/engineering_assets/."""
    # 1. Ensure motion_simulator.html reflects the latest STLs & __SIM_API__
    build_sim_main()

    # 2. Render WebGL hero PNGs, 6 assembly step PNGs, and GIF frames
    with tempfile.TemporaryDirectory(prefix="shifter_gif_") as td:
        gif_tmp = Path(td)
        _run_webgl_renderer(gif_tmp)
        _encode_gif(sorted(gif_tmp.glob("gif01_*.png")), ASM_DIR / "gif_01_lever_core_build.gif", duration_ms=650)
        _encode_gif(sorted(gif_tmp.glob("gif02_*.png")), ASM_DIR / "gif_02_shift_action_xray.gif", duration_ms=140)
        _encode_gif(sorted(gif_tmp.glob("gif03_*.png")), ASM_DIR / "gif_03_case_and_cassette.gif", duration_ms=220)

    # 3. Regenerate 2D engineering cross-sections directly into docs/engineering_assets/
    ENG_DIR.mkdir(parents=True, exist_ok=True)
    for preset_name, (plane_spec, ang, zoom) in PRESETS.items():
        render_section(plane_spec, angle_deg=ang, out_path=ENG_DIR / f"{preset_name}.png", zoom=zoom)

    # 4. Regenerate HLR vector SVG sheets directly into docs/engineering_assets/
    for target in ("lever_core", "detent_insert"):
        export_part_or_assembly(target=target, out_dir=ENG_DIR, view="sheet", fmt="svg")

    # 5. Write deterministic freshness manifest
    manifest = {
        "schema_version": 1,
        "stl_sha256": compute_stl_hashes(),
        "firmware_source_sha256": compute_firmware_source_hash(),
        "outputs": [
            "cad/renders/v8_enclosed_iso.png",
            "cad/renders/v8_xray_case.png",
            *[f"docs/assembly_assets/{p.name}" for p in sorted(ASM_DIR.glob("*")) if p.is_file()],
            *[f"docs/engineering_assets/{p.name}" for p in sorted(ENG_DIR.glob("*")) if p.is_file()],
        ],
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {MANIFEST_PATH.relative_to(REPO_ROOT)} ({len(manifest['outputs'])} tracked media outputs).")
    return MANIFEST_PATH


if __name__ == "__main__":
    rebuild_all_docs_media()
    if shutil.which("python3"):
        subprocess.run(["python3", str(REPO_ROOT / "scripts" / "sync_site_assets.py")], cwd=REPO_ROOT, check=True)

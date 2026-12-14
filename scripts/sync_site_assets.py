#!/usr/bin/env python3
"""Sync single-source-of-truth root docs, CAD STLs/GLBs, renders, and WebGL simulator into VitePress."""
from __future__ import annotations

import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"
PUBLIC_DIR = DOCS_DIR / "public"


def copy_tree_clean(src_dir: Path, dst_dir: Path, pattern: str = "*") -> int:
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    dst_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    for item in sorted(src_dir.glob(pattern)):
        if item.is_file():
            shutil.copy2(item, dst_dir / item.name)
            count += 1
    return count


def rewrite_common_links(md: str) -> str:
    replacements = [
        ("(docs/assembly_assets/", "(/assembly_assets/"),
        ("(cad/stl/", "(/downloads/stl/"),
        ("[`cad/vendor/`](cad/vendor/)", "[`cad/vendor/`](https://github.com/spelech/shifter-design/tree/main/cad/vendor)"),
        ("(BOM.md)", "(./bom)"),
        ("(ASSEMBLY.md)", "(./assembly)"),
        ("(ARCHITECTURE.md)", "(https://github.com/spelech/shifter-design/blob/main/ARCHITECTURE.md)"),
        ("(cad/vendor/vendor_manifest.yaml)", "(https://github.com/spelech/shifter-design/blob/main/cad/vendor/vendor_manifest.yaml)"),
        ("(cad/tpu_addons.scad)", "(/downloads/cad/tpu_addons.scad)"),
        ("(cad/fit_tickets.scad)", "(/downloads/cad/fit_tickets.scad)"),
        ("(cad/fea_solver.py)", "(https://github.com/spelech/shifter-design/blob/main/cad/fea_solver.py)"),
        ("(cad/run_fea_studies.py)", "(https://github.com/spelech/shifter-design/blob/main/cad/run_fea_studies.py)"),
        ("(firmware/prebuilt/shifter_pico.uf2)", "(/downloads/firmware/shifter_pico.uf2)"),
        ("(cad/slicer/mk35s/README.md)", "(/downloads/slicer/mk35s/shifter_mk35s_bundle.ini)"),
    ]
    for old, new in replacements:
        md = md.replace(old, new)
    return md


def sync_markdown_pages() -> None:
    bom_raw = (REPO_ROOT / "BOM.md").read_text(encoding="utf-8")
    bom_md = rewrite_common_links(bom_raw)
    insert_marker = "---\n\n## 1."
    quick_widget = "---\n\n<McmasterQuickOrder />\n\n---\n\n## 1."
    if insert_marker in bom_md:
        bom_md = bom_md.replace(insert_marker, quick_widget, 1)
    (DOCS_DIR / "bom.md").write_text(bom_md, encoding="utf-8")

    asm_raw = (REPO_ROOT / "ASSEMBLY.md").read_text(encoding="utf-8")
    (DOCS_DIR / "assembly.md").write_text(rewrite_common_links(asm_raw), encoding="utf-8")

    chg_raw = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    (DOCS_DIR / "changelog.md").write_text(rewrite_common_links(chg_raw), encoding="utf-8")


def sync_public_assets() -> None:
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    icon_src = REPO_ROOT / "assets" / "icon.svg"
    if icon_src.exists():
        shutil.copy2(icon_src, PUBLIC_DIR / "icon.svg")

    n_stl = copy_tree_clean(REPO_ROOT / "cad" / "stl", PUBLIC_DIR / "downloads" / "stl", "*.stl")
    fit_dir = REPO_ROOT / "cad" / "stl" / "fit_tickets"
    if fit_dir.exists():
        copy_tree_clean(fit_dir, PUBLIC_DIR / "downloads" / "stl" / "fit_tickets", "*.stl")

    cad_dl = PUBLIC_DIR / "downloads" / "cad"
    if cad_dl.exists():
        shutil.rmtree(cad_dl)
    cad_dl.mkdir(parents=True, exist_ok=True)
    for fname in (
        "sequential_shifter.scad",
        "tpu_addons.scad",
        "fit_tickets.scad",
        "sequential_shifter_colored.glb",
        "sequential_shifter_colored_exploded.glb",
    ):
        src = REPO_ROOT / "cad" / fname
        if src.exists():
            shutil.copy2(src, cad_dl / fname)

    fw_dl = PUBLIC_DIR / "downloads" / "firmware"
    if fw_dl.exists():
        shutil.rmtree(fw_dl)
    fw_dl.mkdir(parents=True, exist_ok=True)
    uf2_src = REPO_ROOT / "firmware" / "prebuilt" / "shifter_pico.uf2"
    if uf2_src.exists():
        shutil.copy2(uf2_src, fw_dl / "shifter_pico.uf2")

    slicer_src = REPO_ROOT / "cad" / "slicer" / "mk35s"
    slicer_dl = PUBLIC_DIR / "downloads" / "slicer" / "mk35s"
    if slicer_dl.exists():
        shutil.rmtree(slicer_dl)
    if slicer_src.exists():
        shutil.copytree(slicer_src, slicer_dl)

    sim_dst = PUBLIC_DIR / "sim"
    if sim_dst.exists():
        shutil.rmtree(sim_dst)
    sim_dst.mkdir(parents=True, exist_ok=True)
    sim_hub = REPO_ROOT / "cad" / "motion_simulator_hub" / "index.html"
    sim_plain = REPO_ROOT / "cad" / "motion_simulator.html"
    shutil.copy2(sim_hub if sim_hub.exists() else sim_plain, sim_dst / "index.html")

    n_asm = copy_tree_clean(DOCS_DIR / "assembly_assets", PUBLIC_DIR / "assembly_assets")
    eng_src = DOCS_DIR / "engineering_assets"
    n_eng = copy_tree_clean(eng_src, PUBLIC_DIR / "engineering_assets") if eng_src.exists() else 0
    fea_src = REPO_ROOT / "cad" / "fea"
    if fea_src.exists():
        copy_tree_clean(fea_src, PUBLIC_DIR / "fea", "*.png")

    renders_dst = PUBLIC_DIR / "renders"
    if renders_dst.exists():
        shutil.rmtree(renders_dst)
    renders_dst.mkdir(parents=True, exist_ok=True)
    for rname in (
        "v6_enclosed_iso.png",
        "v6_xray_case.png",
        "v6_exploded.png",
        "v6_2_tpu_addons.png",
        "v5_cassette_closeup.png",
        "v5_pivot_conduit_closeup.png",
    ):
        rsrc = REPO_ROOT / "cad" / "renders" / rname
        if rsrc.exists():
            shutil.copy2(rsrc, renders_dst / rname)

    print(f"Synced VitePress assets: {n_stl} STLs, {n_asm} assembly media, {n_eng} engineering assets, simulator & renders.")


def main() -> None:
    sync_markdown_pages()
    sync_public_assets()


if __name__ == "__main__":
    main()

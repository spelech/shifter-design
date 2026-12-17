"""Toolbelt repository guardrails: <= 500 LOC file bounds & living documentation invariants."""
from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MAX_LOC = 500

CHECKED_DIRS = ("cad", "scripts", "tests", "docs/.vitepress")
CHECKED_SUFFIXES = {".py", ".ts", ".mts", ".vue", ".js", ".css"}
SKIP_PARTS = {"node_modules", "dist", "cache", "__pycache__", ".toolbelt", ".venv"}


def test_source_files_respect_500_loc_limit() -> None:
    offenders: list[str] = []
    for rel_dir in CHECKED_DIRS:
        base = REPO_ROOT / rel_dir
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix not in CHECKED_SUFFIXES:
                continue
            if any(part in SKIP_PARTS for part in path.parts):
                continue
            loc = len(path.read_text(encoding="utf-8").splitlines())
            if loc > MAX_LOC:
                offenders.append(f"{path.relative_to(REPO_ROOT)}: {loc} LOC (> {MAX_LOC})")
    assert not offenders, "Files exceeding 500 LOC limit:\n" + "\n".join(offenders)


def test_required_toolbelt_living_documents_exist() -> None:
    required = [
        "AGENTS.md",
        "GEMINI.md",
        "CLAUDE.md",
        "ARCHITECTURE.md",
        "CHANGELOG.md",
        "BOM.md",
        "ASSEMBLY.md",
        "README.md",
    ]
    missing = [name for name in required if not (REPO_ROOT / name).exists()]
    assert not missing, f"Missing required Toolbelt documents: {missing}"


def test_living_docs_have_no_unresolved_placeholders() -> None:
    for doc_name in ("AGENTS.md", "ARCHITECTURE.md", "CHANGELOG.md", "BOM.md", "ASSEMBLY.md"):
        content = (REPO_ROOT / doc_name).read_text(encoding="utf-8")
        for banned in ("{{PROJECT_NAME}}", "TODO:", "TBD:"):
            assert banned not in content, f"Unresolved placeholder {banned!r} in {doc_name}"


def test_no_private_or_discounted_pricing_leaks() -> None:
    import re

    banned_re = re.compile(
        r"(\$43\.21|\$46\.99|\$47\.31|~\$47|\$47\b|\$5\.81|\$6\.88|\$1\.70|\$1\.96|\$2\.52|\$3\.26|\$3\.04|\$1\.16|\$2\.69|\$0\.70|0\.70/ea|~\$1\.35|unit_paid_usd|Unit Paid|Picked up|employee pric|corporate discount)",
        re.I,
    )
    skip_exts = {".stl", ".glb", ".png", ".gif", ".step", ".pyc", ".svg", ".json", ".bgcode", ".3mf"}
    leaks: list[str] = []
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file() or path.suffix.lower() in skip_exts:
            continue
        if any(part in SKIP_PARTS or part == ".git" for part in path.parts):
            continue
        if path.name == "test_repo_guardrails.py":
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        m = banned_re.search(txt)
        if m:
            leaks.append(f"{path.relative_to(REPO_ROOT)}: matched {m.group(0)!r}")
    assert not leaks, "Private/discounted pricing leak detected:\n" + "\n".join(leaks)


def test_slicer_bundle_and_presets_pin_explicit_layer_heights() -> None:
    slicer_dir = REPO_ROOT / "cad" / "slicer" / "mk35s"
    print_inis = sorted((slicer_dir / "print").glob("*.ini"))
    for ini in print_inis:
        txt = ini.read_text(encoding="utf-8")
        assert "layer_height =" in txt and "first_layer_height =" in txt, (
            f"{ini.name} must explicitly pin layer_height and first_layer_height (not rely on inherits!)"
        )
    bundle = (slicer_dir / "shifter_mk35s_bundle.ini").read_text(encoding="utf-8")
    assert bundle.count("layer_height =") >= len(print_inis)
    assert bundle.count("first_layer_height =") >= len(print_inis)


def test_version_lockstep_between_pyproject_and_package_json() -> None:
    import json
    import tomllib

    pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    pkg_json = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
    assert pyproject["project"]["version"] == pkg_json["version"], (
        f"Version drift: pyproject.toml={pyproject['project']['version']} vs package.json={pkg_json['version']}"
    )


def test_mcmaster_quick_order_widget_matches_bom_skus() -> None:
    import re

    bom_skus = set(re.findall(r"\|\s*\*\*([0-9]{3,5}[A-Z][0-9]{1,4})\*\*\s*\|", (REPO_ROOT / "BOM.md").read_text(encoding="utf-8")))
    vue_txt = (REPO_ROOT / "docs" / ".vitepress" / "theme" / "components" / "McmasterQuickOrder.vue").read_text(encoding="utf-8")
    m = re.search(r"const FULL_KIT\s*=\s*\[(.*?)\]", vue_txt, re.S)
    assert m, "Could not locate FULL_KIT array in McmasterQuickOrder.vue"
    widget_skus = set(re.findall(r"'([0-9]{3,5}[A-Z][0-9]{1,4})\s+\d+'", m.group(1)))
    assert widget_skus == bom_skus, (
        f"McmasterQuickOrder.vue FULL_KIT drift vs BOM.md: missing={sorted(bom_skus - widget_skus)}, extra={sorted(widget_skus - bom_skus)}"
    )


def test_no_retired_openscad_or_legacy_part_drift() -> None:
    import re

    banned_re = re.compile(
        r"(sequential_shifter\.scad|tpu_addons\.scad|fit_tickets|base_tray|case_sleeve|8904T11|openscad_cli|build_vendor_meshes|OpenSCAD)",
    )
    checked_files = [
        REPO_ROOT / "AGENTS.md",
        REPO_ROOT / "GEMINI.md",
        REPO_ROOT / "CLAUDE.md",
        REPO_ROOT / "ARCHITECTURE.md",
        REPO_ROOT / "README.md",
        REPO_ROOT / "BOM.md",
        REPO_ROOT / "ASSEMBLY.md",
        REPO_ROOT / "docs" / "index.md",
        REPO_ROOT / "docs" / "downloads.md",
        REPO_ROOT / "docs" / "simulator.md",
        REPO_ROOT / "docs" / "engineering.md",
        REPO_ROOT / "firmware" / "README.md",
    ]
    for rel_dir in ("cad", "scripts", "docs/.vitepress", "firmware"):
        base = REPO_ROOT / rel_dir
        for p in sorted(base.rglob("*")):
            if not p.is_file() or any(part in SKIP_PARTS for part in p.parts):
                continue
            if p.suffix in {".py", ".js", ".ts", ".vue", ".md", ".ini", ".json", ".html"} and p.name not in {
                "motion_simulator.html",
                "index.html",
            }:
                checked_files.append(p)

    offenders: list[str] = []
    for path in dict.fromkeys(checked_files):
        txt = path.read_text(encoding="utf-8", errors="ignore")
        m = banned_re.search(txt)
        if m:
            offenders.append(f"{path.relative_to(REPO_ROOT)}: matched retired reference {m.group(0)!r}")
    assert not offenders, "Retired legacy CAD/SKU reference detected:\n" + "\n".join(offenders)


def test_vue_download_catalog_and_simulator_frame_match_live_metrics() -> None:
    import re

    from cad.b123d.manifest import SIM_MESH_SPECS
    from cad.build_colored_assembly import check_manifold

    dl_vue = (REPO_ROOT / "docs" / ".vitepress" / "theme" / "components" / "DownloadCatalog.vue").read_text(encoding="utf-8")
    drifted: list[str] = []
    for fname, listed_tris in re.findall(r"file:\s*'([^']+\.stl)'.*?tris:\s*'([0-9,]+)\s*tris'", dl_vue, flags=re.S):
        actual_tris, _ = check_manifold(REPO_ROOT / "cad" / "stl" / fname)
        listed_int = int(listed_tris.replace(",", ""))
        if listed_int != actual_tris:
            drifted.append(f"{fname}: DownloadCatalog.vue lists {listed_int:,} tris, actual STL has {actual_tris:,} tris")
    assert not drifted, "Stale STL triangle counts in DownloadCatalog.vue:\n" + "\n".join(drifted)

    for ini in sorted((REPO_ROOT / "cad" / "slicer" / "mk35s" / "filament").glob("*.ini")):
        assert ini.name in dl_vue, f"Filament preset {ini.name} missing download link in DownloadCatalog.vue"

    sim_vue = (REPO_ROOT / "docs" / ".vitepress" / "theme" / "components" / "SimulatorFrame.vue").read_text(encoding="utf-8")
    expected_badge = f"{len(SIM_MESH_SPECS)} Articulated Meshes"
    assert expected_badge in sim_vue, f"SimulatorFrame.vue must display {expected_badge!r}"


def test_no_orphaned_renders_and_docs_index_matches_v8_architecture() -> None:
    renders_dir = REPO_ROOT / "cad" / "renders"
    doc_texts = [
        (REPO_ROOT / "README.md").read_text(encoding="utf-8"),
        *[p.read_text(encoding="utf-8", errors="ignore") for p in (REPO_ROOT / "docs").glob("*.md")],
    ]
    combined_docs = "\n".join(doc_texts)
    orphaned = [p.name for p in sorted(renders_dir.glob("*.png")) if p.name not in combined_docs]
    assert not orphaned, f"Unreferenced PNGs in cad/renders/: {orphaned}"

    index_md = (REPO_ROOT / "docs" / "index.md").read_text(encoding="utf-8")
    assert "rear Raspberry Pi Pico" not in index_md, "docs/index.md still mentions retired rear Pico cradle"
    assert "concentric cam" not in index_md.lower(), "docs/index.md still mentions retired concentric cams"


def test_docs_media_manifest_matches_live_stls() -> None:
    import json

    from scripts.rebuild_docs_media import MANIFEST_PATH, compute_stl_hashes

    assert MANIFEST_PATH.exists(), "Missing docs/media_manifest.json — run `python -m scripts.rebuild_docs_media`"
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    live_hashes = compute_stl_hashes()
    recorded = manifest.get("stl_sha256", {})
    stale = [
        name for name, digest in live_hashes.items() if recorded.get(name) != digest
    ]
    assert not stale, (
        "Docs renders/assembly GIFs/cross-sections are stale relative to cad/stl/ "
        f"(run `python -m scripts.rebuild_docs_media`): {stale}"
    )
    missing = [rel for rel in manifest.get("outputs", []) if not (REPO_ROOT / rel).is_file() or (REPO_ROOT / rel).stat().st_size == 0]
    assert not missing, f"Missing or empty media outputs listed in docs/media_manifest.json: {missing}"


def test_engineering_md_fea_table_and_hashes_match_fea_results_json() -> None:
    import json

    from cad.run_fea_studies import fea_stl_hashes

    fea = json.loads((REPO_ROOT / "cad" / "fea" / "fea_results.json").read_text(encoding="utf-8"))
    live_fea_hashes = fea_stl_hashes()
    recorded = fea.get("stl_sha256", {})
    stale = [k for k, v in live_fea_hashes.items() if recorded.get(k) != v]
    assert not stale, f"cad/fea/fea_results.json is stale vs cad/stl/ (run `python -m cad.run_fea_studies`): {stale}"

    eng_md = (REPO_ROOT / "docs" / "engineering.md").read_text(encoding="utf-8")
    for study in (
        "side_plate_50lbf_slam",
        "side_plate_torsion_naked",
        "side_plate_torsion_braced",
        "rocker_spine_15lbf",
        "lever_core_15lbf",
        "base_core_front_50lbf_slam",
        "base_core_50lbf_slam",
        "detent_insert_50lbf",
        "case_clamshell_torsion",
    ):
        elems = f"`{fea[study]['elements']:,}`"
        assert elems in eng_md, f"docs/engineering.md FEA table missing element count {elems} for {study}"


def test_bom_md_matches_vendor_manifest_skus_and_prices() -> None:
    import re

    manifest_txt = (REPO_ROOT / "cad" / "vendor" / "vendor_manifest.yaml").read_text(encoding="utf-8")
    bom_txt = (REPO_ROOT / "BOM.md").read_text(encoding="utf-8")
    for m in re.finditer(r"^\s*-\s*sku:\s*(\S+)\s*\n(?:\s+\w+:\s*[^\n]+\n)*?\s+list_price_usd:\s*([0-9.]+)", manifest_txt, flags=re.M):
        sku, price = m.group(1), float(m.group(2))
        if sku == "SC0915":
            continue  # Raspberry Pi Pico is listed in Bench-Stock section without MSRP column
        assert f"**{sku}**" in bom_txt, f"vendor_manifest.yaml SKU {sku} missing from BOM.md"
        assert f"${price:.2f}" in bom_txt, f"vendor_manifest.yaml MSRP ${price:.2f} for {sku} missing from BOM.md"


def test_firmware_source_hash_matches_manifest() -> None:
    import json

    from scripts.rebuild_docs_media import MANIFEST_PATH, compute_firmware_source_hash

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest.get("firmware_source_sha256") == compute_firmware_source_hash(), (
        "firmware/*.{c,h} changed without rebuilding firmware/prebuilt/shifter_pico.uf2 and updating docs/media_manifest.json"
    )

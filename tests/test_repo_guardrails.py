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
    skip_exts = {".stl", ".glb", ".png", ".gif", ".step", ".pyc", ".svg", ".json"}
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
    for ini in sorted((slicer_dir / "print").glob("*.ini")):
        txt = ini.read_text(encoding="utf-8")
        assert "layer_height =" in txt and "first_layer_height =" in txt, (
            f"{ini.name} must explicitly pin layer_height and first_layer_height (not rely on inherits!)"
        )
    bundle = (slicer_dir / "shifter_mk35s_bundle.ini").read_text(encoding="utf-8")
    assert bundle.count("layer_height =") >= 4 and bundle.count("first_layer_height =") >= 4

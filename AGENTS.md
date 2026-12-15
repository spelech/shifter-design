# AGENTS.md — Sequential Sim Shifter (`shifter-design`)

Mandatory architectural guidelines, mechanical verification rules, and workflow discipline for AI coding assistants working in **`shifter-design`**. Always adhere to the foundational standards in [`.toolbelt/rules/AGENTS.md`](.toolbelt/rules/AGENTS.md).

---

## 1. Git Flow & Operational Guardrails

1. **Traditional Git Flow Discipline**:
   - **`main`**: Production tagged releases (`vX.Y`) and automatic GitHub Pages deployments (`https://spelech.github.io/shifter-design/`). Direct pushes are forbidden.
   - **`develop`**: Primary integration branch. Merge `feature/*` branches here via Pull Request after CI passes.
   - **`feature/*` & `release/*`**: Isolated development and release stabilization branches using atomic Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `ci:`).
2. **SOLID & File Size Limit (`≤ 500 LOC`)**:
   - All authored Python, TypeScript, Vue, JavaScript, and CSS source files under `cad/`, `scripts/`, `docs/.vitepress/`, and `tests/` must remain **≤ 500 lines of code** (`enforced by tests/test_repo_guardrails.py`).
   - Native OpenCASCADE B-Rep CAD definitions in [`cad/b123d/`](cad/b123d/) driven by [`cad/b123d/params.py`](cad/b123d/params.py) and [`cad/b123d/manifest.py`](cad/b123d/manifest.py) serve as the single source of truth for all geometry, assemblies, collisions, drawings, and WebGL simulation.
3. **Single Source of Truth Asset Sync (`DRY`)**:
   - Edit [`BOM.md`](BOM.md), [`ASSEMBLY.md`](ASSEMBLY.md), [`CHANGELOG.md`](CHANGELOG.md), [`REQUIREMENTS.md`](REQUIREMENTS.md), and [`cad/b123d/`](cad/b123d/) directly at the repository root.
   - Never manually edit staged copies in `docs/bom.md`, `docs/assembly.md`, `docs/changelog.md`, or `docs/public/{downloads,sim,assembly_assets,renders}/` — `scripts/sync_site_assets.py` generates them automatically before `vitepress dev` and `vitepress build`.

---

## 2. Anti-Test Theatre & Mechanical Verification

Every CAD or simulator change must pass real B-Rep geometry, manifold mesh, and browser verification (never mock CAD or WebGL payloads):
1. **Zero Non-Manifold Half-Edges**: All `15` printable `.stl` files in [`cad/stl/`](cad/stl/) (`13` rigid CF-PLA + `2` optional TPU) must exhibit **`0` unpaired directed half-edges**.
2. **Multi-Lot Vendor B-Rep Tolerance**: Hex sockets and counterbores must accommodate both catalog-nominal (`5/8" = 15.88 mm` AF) and measured `.STEP` (`16.51 mm` AF) vendor bar-stock tolerances using narrow sacrifice crush ribs.
3. **UI & Layout Verification**: Any VitePress or simulator UI Pull Request must build cleanly (`npm run docs:build`), pass automated Playwright layout checks (zero horizontal overflow, mobile fit), and include visual screenshots in the PR description.

---

## 3. Standard Verification & Fast Inner-Loop Commands

Use the project `.venv` (Python 3.12 + `build123d`, `cadquery-ocp`, `bd-warehouse`, `manifold3d`, `trimesh`, `gmsh`, `scikit-fem`). Native B-Rep Python models live in [`cad/b123d/*.py`](cad/b123d/) (exporting ISO-10303-21 `.STEP` to `cad/step/`, `.STL` to `cad/{stl,ots_stl}/`, `.SVG`/`.DXF` HLR sheets, `.GLB`, and `.3MF` build plates).

```bash
# 1. Fast Inner Loop (~1-2s): rebuild edited part(s), run targeted collision check, repack WebGL simulator & slice 2D sections
.venv/bin/python -m cad.build_colored_assembly --only lever_core --no-glb
.venv/bin/python -m cad.collision_check --only lever_core
.venv/bin/python -m cad.build_motion_simulator
.venv/bin/python -m scripts.inspect_section --presets
.venv/bin/python -m pytest -m "not slow"

# 2. Native build123d B-Rep STEP export (all 15 printed parts + mated kinematic --assembly)
.venv/bin/python -m cad.b123d.assembly --assembly

# 3. Full Lint & Deterministic Guardrail + B-Rep / TET4 FEA / Manifold Test Suite
.venv/bin/ruff check cad/ scripts/ tests/
.venv/bin/python -m pytest

# 4. Full Release Rebuild (parallel STLs, GLBs, FEA heatmaps, WebGL Simulator & automated docs media)
.venv/bin/python -m cad.build_colored_assembly
.venv/bin/python -m cad.build_motion_simulator
.venv/bin/python -m cad.run_fea_studies
.venv/bin/python -m scripts.rebuild_docs_media

# 5. Sync Root Assets & Build GitHub Pages VitePress Showcase
npm run docs:sync
npm run docs:build
npm run test:e2e
```

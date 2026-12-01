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
   - Parametric OpenSCAD geometry definitions (`cad/sequential_shifter.scad`) serve as declarative CAD models and are verified via deterministic CSG & manifold tests.
3. **Single Source of Truth Asset Sync (`DRY`)**:
   - Edit [`BOM.md`](BOM.md), [`ASSEMBLY.md`](ASSEMBLY.md), [`CHANGELOG.md`](CHANGELOG.md), and [`cad/`](cad/) directly at the repository root.
   - Never manually edit staged copies in `docs/bom.md`, `docs/assembly.md`, `docs/changelog.md`, or `docs/public/{downloads,sim,assembly_assets,renders}/` — `scripts/sync_site_assets.py` generates them automatically before `vitepress dev` and `vitepress build`.

---

## 2. Anti-Test Theatre & Mechanical Verification

Every CAD or simulator change must pass real geometry and browser verification (never mock OpenSCAD or Three.js payloads):
1. **Zero Non-Manifold Half-Edges**: All `8` printable `.stl` files in [`cad/stl/`](cad/stl/) (`6` rigid CF-PLA + `2` optional TPU) must exhibit **`0` unpaired directed half-edges**.
2. **Multi-Lot Vendor B-Rep Tolerance**: Hex sockets and counterbores must accommodate both catalog-nominal (`5/8" = 15.88 mm` AF) and measured `.STEP` (`16.51 mm` AF) vendor bar-stock tolerances using narrow sacrifice crush ribs.
3. **UI & Layout Verification**: Any VitePress or simulator UI Pull Request must build cleanly (`npm run docs:build`), pass automated Playwright layout checks (zero horizontal overflow, mobile fit), and include visual screenshots in the PR description.

---

## 3. Standard Verification Commands

```bash
# 1. Lint & Deterministic Guardrail + CAD Manifold/Bundle Tests
ruff check cad/ scripts/ tests/
pytest

# 2. Rebuild Parametric STLs, GLBs & Standalone WebGL Motion Simulator
python3 cad/build_colored_assembly.py
python3 cad/build_motion_simulator.py

# 3. Sync Root Assets & Build GitHub Pages VitePress Showcase
npm run docs:sync
npm run docs:build
```

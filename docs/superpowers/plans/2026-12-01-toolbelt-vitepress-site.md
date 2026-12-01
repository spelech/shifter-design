# Toolbelt Alignment & VitePress Showcase Implementation Plan

> **For agentic workers:** Steps use checkbox (`- [x]` / `- [ ]`) syntax for tracking.

**Goal:** Align `shifter-design` with `AgenticEngineeringToolbelt` and ship a public VitePress + WebGL 3D Simulator showcase on GitHub Pages.

**Architecture:** Modular `< 500 LOC` Python/JS CAD & simulator pipeline feeding a VitePress static site via `scripts/sync_site_assets.py`, verified by `pytest`, `ruff`, and Playwright layout checks in GitHub Actions.

**Tech Stack:** Python 3.12 (`pytest`, `ruff`, `numpy`), OpenSCAD, Node 22 (`vitepress`, `vitepress-plugin-mermaid`, `@playwright/test`), Three.js WebGL, GitHub Pages.

## Global Constraints
- Author files under `cad/`, `scripts/`, `docs/.vitepress/`, and `tests/` must be `≤ 500 LOC`.
- Zero committed duplication of binary `.stl`/`.glb` files or root `BOM.md` / `ASSEMBLY.md` / `CHANGELOG.md`.
- VitePress `base` must resolve to `/shifter-design/` when `GITHUB_ACTIONS` is set and `/` locally.

---

### Task 1: Toolbelt Foundation & Git Flow Setup
- [x] Create `develop` and `feature/toolbelt-vitepress-site`, add `.toolbelt` submodule, `.gitignore`, `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `ARCHITECTURE.md`, and `CHANGELOG.md`.

### Task 2: Split Simulator Builder (`≤ 500 LOC`) & Add `pytest` Suite
- [x] Extract `cad/sim_mesh_packer.py` and `cad/sim_viewer/{template.html,sim.css,sim_physics.js,sim_scene.js}` from `cad/build_motion_simulator.py`.
- [x] Create `pyproject.toml`, `tests/test_repo_guardrails.py`, and `tests/test_cad_harness.py`; verify `ruff` and `pytest` pass.

### Task 3: VitePress Site, Asset Sync & Custom Vue Widgets
- [x] Create `package.json`, `scripts/sync_site_assets.py`, `docs/.vitepress/config.mts`, custom theme & Vue components (`SimulatorFrame.vue`, `McmasterQuickOrder.vue`, `DownloadCatalog.vue`), and pages (`index.md`, `simulator.md`, `engineering.md`, `downloads.md`).
- [x] Run `npm install`, `npm run docs:sync`, and `npm run docs:build`.

### Task 4: CI/CD Workflows, Playwright Layout Audit & PR Screenshots
- [x] Add `.github/workflows/ci.yml`, `.github/workflows/deploy-docs.yml`, and `tests/e2e/site.spec.ts`.
- [x] Run Playwright layout audit, capture desktop/mobile UI screenshots for PR description, push branch, open PR via `pull_request_create`, and verify CI checks pass.

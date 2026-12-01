# Toolbelt Alignment & VitePress Public Showcase — Design Spec

## 1. Goal & Scope
Align `shifter-design` with [`AgenticEngineeringToolbelt`](https://github.com/spelech/AgenticEngineeringToolbelt) standards (Git Flow, `.toolbelt` submodule, `AGENTS.md`, `≤ 500 LOC` modularity, `pytest` anti-test-theatre verification, CI gates) and publish a zero-backend public showcase website on **GitHub Pages** (`https://spelech.github.io/shifter-design/`) powered by **VitePress**.

## 2. Architecture
1. **Single-Source-of-Truth Asset Staging (`scripts/sync_site_assets.py`)**:
   - Copies root `BOM.md`, `ASSEMBLY.md`, and `CHANGELOG.md` into VitePress routes (`docs/{bom,assembly,changelog}.md`), injecting interactive Vue helpers (`<McmasterQuickOrder />`) and rewriting relative image paths.
   - Stages tracked binary artifacts (`cad/stl/*.stl`, `cad/*.glb`, `cad/motion_simulator.html`, `cad/renders/*.png`, `docs/assembly_assets/*`) into gitignored `docs/public/` directories during build so zero binary duplication enters git history.
2. **Modular Simulator Pipeline (`≤ 500 LOC`)**:
   - Decomposes the `1,222`-LOC `cad/build_motion_simulator.py` into `cad/sim_mesh_packer.py` + `cad/sim_viewer/{template.html,sim.css,sim_physics.js,sim_scene.js}` + thin CLI `cad/build_motion_simulator.py`.
3. **VitePress Showcase Routes**:
   - `/` (Hero Landing + Renders + Quick-Launch Cards)
   - `/simulator` (Embedded WebGL 3D Motion & Stress Simulator with Theater Mode)
   - `/engineering` (`v1 → v6.4` All-Metal Load Path, Multi-Lot Crush-Rib Tolerance Design, Mermaid Diagrams & 23-Point Verification Matrix)
   - `/bom` (Priced Order #1 + Order #2 BOM + 1-Click McMaster `/orders` Bulk-Paste Copy Widget)
   - `/assembly` (Step-by-Step Illustrated & Animated-GIF Build Manual)
   - `/downloads` (Interactive STL/TPU/GLB/SCAD Print & CAD Download Cards)
   - `/changelog` (Release History `v1 → v6.4`)
4. **Verification & CI/CD**:
   - `.github/workflows/ci.yml`: Runs `ruff`, `pytest` (`≤ 500 LOC` guard, `0` non-manifold STL half-edges, GLB/STEP/Simulator payload checks), `npm run docs:build`, and Playwright desktop/mobile layout audit.
   - `.github/workflows/deploy-docs.yml`: Deploys `docs/.vitepress/dist` to GitHub Pages on `main`.

# Changelog

All notable design milestones and releases of the **Sequential Sim Shifter** are documented in this file.

## [v6.4] — 2026-12-01 — All-Metal Brass Couplings, Steel Spring Pins & Multi-Lot Crush Ribs
- **Added**: Integrated `2x` McMaster **`50785K92`** (`1/4" NPTF` Brass Hex Straight Couplings, `$2.17` MSRP ea) — `1x` pressed into `lever_core.stl` (wrench-accessible top) and `1x` inside `knob.stl` as a zero-wire-twist axial hex socket locked by a rear `M3` set screw.
- **Added**: Integrated `2x` McMaster **`91259A617`** (`3/8" x 3/8"` Black-Oxide `140 ksi` Alloy Steel Shoulder Screws) as top-drop hardened spring seats and coil guide posts in `base_tray.stl`.
- **Hardened**: Added `6`-flat sacrifice crush ribs inside `16.80–16.85 mm` AF hex pockets (`15.92–16.02 mm` AF rib span) plus a `45°` support-free hourglass axial-stop neck in `knob.stl` so both `5/8"` (`15.88 mm` AF) catalog lots and `16.51 mm` AF `.STEP` lots fit cleanly without filing or wall splitting.
- **Verified**: Passed all `19` manifold (`0` non-manifold edges across `8` STLs) and multi-lot CSG static/dynamic/sweep checks; structural safety factors verified (`6.93x` 304SS shaft, `25.7x` brass coupling, `20.4x` turret, `3.33x` spine at `15 lbf`).

## [v6.3] — 2026-12-01 — Swept Assembly Clearances & Illustrated Build Manual
- **Fixed**: Resolved `4` swept-insertion clearances inside `lever_core.stl` (`+X` `608-2RS` overhang, `4"` T-slot bar slide-through, bottom `1/4"-20` screw-head wells, and `+X` `5/8"-11` nut chute + top `Ø8.5 mm` screwdriver access).
- **Added**: Created step-by-step illustrated and animated-GIF build manual ([`ASSEMBLY.md`](ASSEMBLY.md) + `docs/assembly_assets/`).

## [v6.2] — 2026-11-30 — All-Metal Hard-Stop Pedestals, Uncrushable Dwell Cams & Optional TPU Pack
- **Added**: Dual adjustable `1/4"-20` steel hard-stop pedestals (`Y = ±46.20 mm`) using the `2x` spare flanged screws included free with `47065T259` so over-travel slams steel-on-aluminum at `±13.40°`.
- **Added**: Pivot-concentric `R = 61.65 mm` constant-dwell switch cams preventing Omron `7779K62` microswitch bottoming regardless of throw.
- **Added**: Optional drop-in TPU upgrade pack ([`cad/tpu_addons.scad`](cad/tpu_addons.scad): `95A` damped stop caps + `85A` NinjaFlex spring anti-ring shims).

## [v6.1] — 2026-11-30 — STEP-Verified 52 mm Enclosed Motorsport Case Sleeve
- **Added**: Audited every critical interface against official McMaster-Carr `.STEP` B-Rep files (`5537T951`, `47065T259`, `3408A87`, `4830K138`, `9573K32`, `9584K32`, `7779K62`) inside a `52 mm`-wide enclosed motorsport case sleeve (`6` rigid printed parts).

## [v5.4] — 2026-11-23 — Curved 3-Pocket Grade-8 Washer Cassette & Hollow Pipe Conduit
- **Added**: Symmetric `R = 56 mm` curved pull-out detent cassette holding `3x` `#10` SAE Grade-8 steel washers (`98023A114`) beneath a `5/8"-11` `440C` ball plunger (`3408A87`) and hollow `304SS` `1/4" NPT x 6"` stick (`4830K138`).

## [v3.1 – v4.0] — 2026-11-18 to 2026-11-20 — Vertical Die-Spring Centering Architecture
- **Changed**: Migrated from horizontal opposing springs to compact vertical `3/4"` Chrome-Silicon die springs (`9573K32` Blue / `9584K32` Red) straddling a central `608-2RS` bearing pivot.

# Changelog

All notable design milestones and releases of the **Sequential Sim Shifter** are documented in this file.

## [Unreleased] — 2026-12-05 — Structural DfAM Overhaul, Load-Aligned `lever_core`, Enclosed Wire Tunnel & Full ROM Verification
- **Hardened (`base_tray.stl`, `+30.8 cm³`, min wall `0.15 → 1.66 mm`):** Eliminated all fragile single-wall features by filling deep vertical T-slot canyons (`M3` case-lock nut walls `0.50 → 2.65 mm`, switch `M3` nut webs `0.15 → 2.05 mm`), enclosing bottom `detent_insert` `M3` hex nuts inside 6-sided diagonal corner bosses (`±10.20, ±16.80`) with a `0.20 mm` sacrificial bridge, adding a self-supporting `45°`-arch `+X` floor wire tunnel (`X = 14.75..18.25 mm, Z = 1.85..4.90 mm`), hollowing `8.70 mm` rear `8904T11` Wago cradles with side zip-tie windows, and replacing the `1.17 mm` spring-pin crescent web with a `283°` `≥ 2.81 mm` C-pocket jaw.
- **Hardened (`lever_core.stl`, `-X` cheek flat on bed `--rotate-y -90`, min wall `0.40 → 1.54 mm`):** Aligned FDM layer lines so continuous perimeter loops wrap the `5/8"-11` `94846A213` jam-nut chute (`2.15–3.60 mm` walls), raised lower face to `Z = 21.40 mm` for full-throw jam-nut clearance, added multi-lot `5/8"` brass hex flats with 6 axial crush ribs, and thickened the `M3` pinch-collar nut backing (`0.05 → >7.5 mm`) and `1/4"-20` spine nyloc floor (`0.65 → ≥ 3.15 mm`).
- **Updated (`detent_insert.stl` & `case_sleeve_snap.stl`):** Flushed diagonal `M3x8` bosses on `detent_insert.stl` to `Z = 8.30 mm` (`min wall 1.47 → 1.76 mm`) for lower jam-nut ROM clearance and reinforced `case_sleeve_snap.stl` Pi Pico cradle blocks (`+1.86 cm³`, `1.20 → 1.60 mm`).
- **Verified (Automated DfAM, Full-Assembly ROM & 3D Sliced G-Code Fit):** Added `test_dfam_structural_wall_thickness_guardrails`, `test_full_assembly_range_of_motion_sweep` (`-13.40° .. +13.40°` including `ots_base_wires()` and `ots_wagos()`), and `scripts/verify_sliced_gcode_fit.py` (`0.0 mm` hardware/tunnel/Wago intrusion on PrusaSlicer `2.9.2` extruded beads).

## [v7.2] — 2026-12-03 — Exposed Rear Micro-USB Pico Shelf, Wago Rear Dock & 1000 Hz TinyUSB Firmware
- **Fixed (Pi Pico Mounting & Micro-USB Clearance):** Replaced the low `base_tray` vertical Pico cradle (where `Z = 4.0 mm` bottom USB collided with the `40x80` rail and `Y = -69.5 mm` `M8` rig washer) with a dedicated **horizontal components-up roof pocket (`Y = -84.25..-33.25 mm`, `Z = 83.5–87.9 mm`) inside `case_sleeve.stl`**. Prints upside-down with `0` supports, exposes the Micro-USB port flush at the rear bezel (`Z = 85.8 mm`, works with any straight or `90°` cable with zero adapters), adds an anti-push front PCB stop shoulder, a rear zip-tie strain-relief bridge (`Z = 73.5–78.7 mm`), and a **`Ø3.5 mm` `BOOTSEL` top pinhole (`X = +3.50, Y = -72.25 mm`, verified against official `Pico-R3.step`)**.
- **Updated (`base_tray.stl` Rear `8904T11` Wago Dock):** Opened `X = ±9.5 mm` center `M8` rig-bolt counterbore (`Ø16.0 mm`) & hex-key alley and added twin stepped side cheeks (`Y = -84.2..-66.4 mm`) with zip-tie slots to anchor `8904T11` lever-lock disconnects for tool-less `case_sleeve` removal.
- **Added (`firmware/` 1000 Hz RP2040 TinyUSB HID Gamepad + `.uf2`):** Added C11 Pico SDK + TinyUSB firmware (`shifter_pico.uf2`) featuring `1000 Hz` HID polling, `3 ms` / `25 ms` asymmetric anti-snap-back debounce, `GP5` PWM shift-flash LED feedback, host C unit tests, and a `5.0 s` `Shift Up + Top Button` software `BOOTSEL` chord.

## [v7.1] — 2026-12-02 — STEP-Verified Bushing Fit, 7 mm NPT, 24 mm Arcade Knob & 3D HEX8 FEA
- **Verified (Vendor `.STEP` Archives):** Downloaded and verified `ISO-10303-21` B-Rep models for **`91259A591`**, **`6338K453`**, and **`7820K11`** in `cad/vendor/` (`vendor_manifest.yaml` & `tests/test_cad_harness.py`). Opened `lever_core.stl` bushing bores to **`Ø11.35 mm`** (`+0.174 mm` over `6338K453.step`'s `11.176 mm` press OD) and added `1.60 mm` chamfered `+X` relief pockets inside `case_sleeve.stl` at `Y = ±58.6 mm` to clear `7820K11` `90°` flag quick-disconnect boots.
- **Added (`knob_24mm_arcade.stl` & Modular `8904T11` Wiring):** Added a drop-in swappable knob variant with coarse `M24 × 2.0` threads (`26.0 mm` deep button + lug chamber) for standard `24 mm` illuminated/momentary arcade pushbuttons, alongside `7820K11` flag spades and `8904T11` 2-wire lever-lock prototyping connectors documented in [`ASSEMBLY.md`](ASSEMBLY.md) and [`BOM.md`](BOM.md).
- **Updated (`7.0 mm` NPT Engagement):** Adjusted `shaft_z0 = 84.85 mm`, `cpl_top_z0 = 230.25 mm`, and `knob_z0 = 177.00 mm` in `cad/sequential_shifter.scad` to match bench-measured `7.0 mm` tapered `1/4" NPT` engagement.
- **Verified (3D `HEX8` Finite Element Analysis):** Added [`cad/fea_solver.py`](cad/fea_solver.py) & [`cad/run_fea_studies.py`](cad/run_fea_studies.py) covering metal plates (`23.9x` slam SF, `14.8x` naked / `157x` case-braced yaw torsion), `47065T259` rocker spine (`2.72x` @ `15 lbf`), and all 4 CF-PLA housings (`lever_core` `5.53x`, `base_tray` `12.2x`, `detent_insert` `29.3x`, `case_sleeve` `27.7x`).

## [v7.0] — 2026-12-02 — Flanged Bronze Bushings, Ground Shoulder Pivot, Flat-Bed Base Tray & Slotted M3 Pinch Collar
- **Changed (Pivot Axle & Bushings):** Replaced `608-2RS` bearings, `91257A553` hex bolt, and `bearing_sleeve.stl` with **`1x` McMaster `91259A591`** (`5/16"` ground shoulder × `2"` L, `1/4"-20` thread) + **`2x` McMaster `6338K453`** SAE 841 oil-embedded sintered bronze flanged bushings (`5/16"` ID × `0.440"` OD × `3/8"` L, `9/16"` × `1/16"` flange) in bolt-drawn seats (zero mechanical press required, `+0.16 mm` running clearance per flange inside the `±17.90 mm` side-plate bosses).
- **Changed (Flat-Bed Base Tray & Top-Drop Detent Insert):** Eliminated the `91.5 mm` horizontal front cassette tunnel so `base_tray.stl` prints **100% flat on the bed (`Z = 0`, zero supports)** with solid `9.05 mm` compression pads under both die springs. Replaced `detent_cassette.stl` with a swappable `~7 g` top-drop bolt-in **`detent_insert.stl`** (`2x` flush `M3 × 8 mm` SHCS into bottom-entry captive `M3` hex nuts + bottom CA-glue relief grooves in each `#10` Grade-8 washer seat).
- **Changed (Press-Free Brass-Hex Pinch Collar):** Converted `lever_core.stl`'s lower hex turret into a slotted rear `M3` SHCS pinch collar (`16.85 mm` AF base + `1.80 mm` relief slit + captive `M3` hex nut) for zero-hammering assembly across all brass hex lots.
- **Hardened (`100%` Captive `M3` Hex Nuts):** Audited all `12` `M3` socket-head cap screws (`4x` case sleeve, `4x` microswitches, `2x` detent insert, `1x` hex pinch collar, `1x` knob lock) to use flush `Ø6.2 mm` SHCS counterbores and captive `M3` hex nuts—zero `M3` screws thread into plastic.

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

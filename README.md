<img src="assets/icon.svg" width="64" height="64" alt="">

# shifter-design (`v6.1` — STEP-Verified `52 mm` Enclosed Case Sleeve · `±13.4°` GT3 Throw · `0` Interference)

Parametric DIY **enclosed sequential sim racing shifter** (`52.0 mm` flush billet-cheek motorsport housing) audited directly against **official McMaster-Carr `ISO-10303-21` `.STEP` solids** ([`cad/vendor/`](file:///repos/shifter-design/cad/vendor/)) to bolt straight onto a **Sim-Lab GT1 `40×80`** shifter arm with **zero metal cutting**, **realistic `±13.40°` (`~70 mm`) GT3/Rally throw**, **curved `R = 56.0 mm` 3-pocket `#10` SAE Grade-8 washer `"CLACK!"` cassette**, **protected internal `20–22 AWG` wire routing**, and a **1-piece zero-support slip-over Motorsport Case Sleeve** (`only 6 printed parts total!`).

*(Previous milestones preserved at git tags **`v5.4`** and **`v6.0`**.)*

### Key `v6.1` STEP-Verified Engineering Fixes Over `v6.0`

1. **`5537T951.step` Exact `Ø9.00 mm` Bore & `2.10 mm` Backside `Slot-8` Boss Fitment:**
   * Upgraded [`bearing_sleeve.stl`](file:///repos/shifter-design/cad/stl/bearing_sleeve.stl) to a precision **`Ø8.88 mm × 8.00 mm` outer spigot** with an inboard **`Ø10.80 mm` inner-race thrust collar (`|X| = 17.45..17.90 mm`)** and centered the `608-2RS` bearings at `|X| = 13.95 mm` (`+0.45 mm` clear of `5537T951`'s `±17.90 mm` alignment boss), plus explicit `Z = +20 mm` boss reliefs in [`base_tray.stl`](file:///repos/shifter-design/cad/stl/base_tray.stl).
2. **`47065T259.step` Exact `7/8"` (`22.225 mm`) Spine Slot + Free `1/4"-20 × 1/2"` Clamp Screws:**
   * Narrowed [`lever_core.stl`](file:///repos/shifter-design/cad/stl/lever_core.stl)'s spine slot from `25.64 mm` to **`22.48 mm`** (`zero side play` on the `22.225 mm` `10-Series` bar) and moved the `2×` clamp bolts from `Y = ±38.10 mm` (where bolt heads touched the `Y = ±33 mm` die springs!) to the **inner `Y = ±12.70 mm` holes**—using `2×` of the **FREE `1/4"-20 × 1/2"` screws included with `47065T259`** and leaving the aluminum spring pads `100%` flat and bare.
3. **`7779K62.step` (`Omron V15G51C25` `0.5"` Short Roller Lever) Actuation & `.187"` QC Clearance:**
   * Raised the switch seat to `Z = 15.00 mm` (`Y = ±48.50 mm`), relocated the `4×` side `#4-40` case bosses to `Y = ±31.0 mm` so `7779K62`'s `+20.69 mm` `.187"` quick-disconnect tabs sit in open air, and added **coplanar `Z = 48.40 mm` `-X` striker wings (`X = -16.80..-11.24 mm`)** on `lever_core.stl` so both short-lever `7779K62` (`roller @ X = -13.51 mm`) and long-lever `V-156` (`roller @ X = +4.5 mm`) click crisply at **`±11.2°`** with **`+0.61 mm` safe overtravel margin** at the `±13.40°` hard stop.
4. **Live-Verified McMaster SKUs:** Swapped `$27.55` `8686A24` → **`3408A87` (`$9.96`, Without Threadlocker)** and `10"` `4830K141` → **`4830K138` (`$8.58`, `1/4" NPT × 6.00"` `304SS`)**.

## Project Files

* [`BOM.md`](file:///repos/shifter-design/BOM.md) — **Live-Verified `7`-Line McMaster Fast-Iteration Cart (`$86.30` list)** + loose fastener checklist.
* [`cad/vendor/`](file:///repos/shifter-design/cad/vendor/) & [`cad/vendor/vendor_manifest.yaml`](file:///repos/shifter-design/cad/vendor/vendor_manifest.yaml) — Official McMaster `.STEP` CAD files (`SHA-256` + B-Rep bounding-box manifest).
* [`docs/v6-enclosed-case-sleeve-design.md`](file:///repos/shifter-design/docs/v6-enclosed-case-sleeve-design.md) — `v6.1` STEP-verified architecture, 3D Boolean collision proof, and serviceability specification.
* [`cad/sequential_shifter.scad`](file:///repos/shifter-design/cad/sequential_shifter.scad) — Parametric OpenSCAD `v6.1` model (`6` printable STLs + `open_skeleton`, `xray_wires`, & `exploded` modes).
* [`cad/motion_simulator.html`](file:///repos/shifter-design/cad/motion_simulator.html) — Interactive WebGL simulator (`Case: Solid / Translucent / Hidden`, live `+X` Bezier wire loop, `3408A87` + `9573K32`/`9584K32` force curves).

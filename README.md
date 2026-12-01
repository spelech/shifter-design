<img src="assets/icon.svg" width="64" height="64" alt="">

# shifter-design (`v6.4` — Brass `1/4" NPTF` Shaft/Knob Couplings + `3/8"` Steel Spring Pins + All-Metal Hard Stops)

Parametric DIY **enclosed sequential sim racing shifter** (`52.0 mm` flush billet-cheek motorsport housing, **`$84.88` core specialty McMaster kit MSRP**) audited directly against **official McMaster-Carr `ISO-10303-21` `.STEP` solids** ([`cad/vendor/`](file:///repos/shifter-design/cad/vendor/)) with **`50785K92` machined brass `1/4" NPTF` shaft & zero-wire-twist knob couplings**, **`91259A617` `3/8"` ground alloy-steel spring guide pins**, **all-metal adjustable `1/4"-20` steel hard stops**, and **uncrushable `R = 61.65 mm` constant-dwell switch cams**.

*(Previous milestones preserved at git tags **`v5.4`**, **`v6.0`**, **`v6.1`**, **`v6.2`**, and **`v6.3`**.)*

### Key `v6.2` Upgrades Over `v6.1`

1. **All-Metal Adjustable Positive Hard-Stop Pedestals (`stop_y = ±46.20 mm` on [`base_tray.stl`](file:///repos/shifter-design/cad/stl/base_tray.stl)):**
   * Uses **`2x` of the spare `1/4"-20 x 1/2"` steel flanged button-head screws** (included FREE with `47065T259`) + **`2x` `95615A120` `1/4"-20` nylon-insert locknuts** seated in solid vertical compression pedestals right under the ends of the **`47065T259` `3/16"` anodized aluminum spine** (`zero` extra parts to buy!).
   * Works **100% identically WITH or WITHOUT [`case_sleeve.stl`](file:///repos/shifter-design/cad/stl/case_sleeve.stl) installed**, adjusts smoothly with an Allen key, and relieves `case_sleeve.stl`'s roof (`widened to ±14.15° clearance`) from slam-shift impacts!
2. **Uncrushable `R = 61.65 mm` Pivot-Concentric Constant-Dwell Switch Cams ([`lever_core.stl`](file:///repos/shifter-design/cad/stl/lever_core.stl)):**
   * Clicks both `7779K62` Omron microswitches (`sw_y = ±58.60 mm, sw_z_bot = 12.20 mm`) crisply at **`±11.4°`** (`1.5°` before the `±12.94°` `#10` Grade-8 washer pocket) and then holds a **dead-constant `2.06 mm` roller depression** across `±12.0° .. ±20.0°` (`+0.61 mm` safe overtravel margin before switch bottom-out—physically impossible to crush a switch even if the stop bolts were removed!).
3. **Preserves Full `v6.1` McMaster `.STEP` Audit:**
   * [`bearing_sleeve.stl`](file:///repos/shifter-design/cad/stl/bearing_sleeve.stl) `Ø8.88 mm` spigot + `Ø10.80 mm` thrust collar for `5537T951.step` (`Ø9.0 mm` bore + `2.1 mm` Slot-8 bosses), `22.48 mm` precision spine slot for `47065T259.step` (`22.225 mm`) using all `4x` free `1/4"-20 x 1/2"` screws (`2x` clamp @ `Y = ±12.7 mm` + `2x` hard stops @ `Y = ±46.2 mm`), and open `.187"` QC terminal clearance for `7779K62.step`.

## Project Files

* [`ASSEMBLY.md`](file:///repos/shifter-design/ASSEMBLY.md) — **Step-by-Step Illustrated & Animated-GIF Assembly Manual** (`v6.3` Assembly-Verified Edition).
* [`BOM.md`](file:///repos/shifter-design/BOM.md) — **Ordered `11`-Line STEP-Verified McMaster BOM** + home bench fastener checklist.
* [`cad/vendor/`](file:///repos/shifter-design/cad/vendor/) & [`cad/vendor/vendor_manifest.yaml`](file:///repos/shifter-design/cad/vendor/vendor_manifest.yaml) — Official McMaster `.STEP` CAD files (`SHA-256` + B-Rep bounding-box manifest).
* [`docs/v6-enclosed-case-sleeve-design.md`](file:///repos/shifter-design/docs/v6-enclosed-case-sleeve-design.md) — `v6.2` all-metal stop architecture, STEP audit, and 3D Boolean collision proof.
* [`cad/sequential_shifter.scad`](file:///repos/shifter-design/cad/sequential_shifter.scad) — Parametric OpenSCAD `v6.2` model (`6` printable STLs + `open_skeleton`, `xray_wires`, & `exploded` modes).
* [`cad/motion_simulator.html`](file:///repos/shifter-design/cad/motion_simulator.html) — Interactive WebGL simulator (`Case: Solid / Translucent / Hidden`, live `+X` Bezier wire loop, steel stop bolts, `3408A87` + `9573K32`/`9584K32` force curves).

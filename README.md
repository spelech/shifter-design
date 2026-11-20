<img src="assets/icon.svg" width="64" height="64" alt="">

# shifter-design (v3.1 — Architecture A: Dual Opposed Roller-Cam, Collar "Alt Mode" & Flick-Damped)

Parametric DIY **sequential sim racing shifter** engineered around **Architecture A (Symmetric Opposed Front `+Y` & Rear `-Y` Roller-Cam Die-Spring Units)** to bolt directly onto the top `40 mm` Slot-8 face of a **Sim-Lab GT1 `40×80`** shifter arm with **zero metal machining**, **Standard (SAE / Imperial) hardware outside the metric `M8` rig mount**, **Collar-Up "Alt Mode" Reverse & Neutral** (zero wires on the moving stick), and **integrated `Nyogel 767A` pivot shear-damping rings** for crisp, bounce-free open-palm flicks.

### Key `v3.1` Architecture Highlights

* **Single Opposed Spring Pair = Self-Centering + `"Kthunk"`:** Two symmetric high-ratio (`1.56×`) `2× R4-2Z` roller-rocker units (`+Y` Front for Push, `-Y` Rear for Pull) ride on dual two-stage cam lobes with **concentric dwell arcs** on the inactive side (`Ø7.50 mm` inner-race shims clear the `R4-2Z` shields 100%). With verified `McMaster 9584K32` Red `3/4" × 1.50"` die springs (`310 lbf/in = 54.3 N/mm`, operating right at their `20%` infinite-life deflection optimum), knob effort peaks at **`21.5 lbf` (`±1.4°`)** and **drops `-66%` to `7.3 lbf` (`±6.5°`)** right before the `7779K62` (`Omron V-156-1C25`) roller microswitches click (`±8.5°`, with `+1.27 mm < 1.60 mm` safe overtravel up to the `±10.25°` gate hard stops).
* **Collar-Up "Alt Mode" (`Reverse` + Bonus `Neutral`) with Zero Moving Wires:** Lifting the non-rotating keyed `collar` (`≥ +7.5 mm`) raises a pivot-concentric flat `+X` cam cheek into the stationary 3rd `7779K62` (`SW_ALT`) mounted on `part_gate` across the full `-10°..+10°` sweep — turning **Collar Up + Push (`+10°`)** into **`USB Button 3 (Reverse)`** and **Collar Up + Pull (`-10°`)** into **`USB Button 4 (Neutral)`**, with the exact same `±10°` Kthunk throw!
* **Flick-Damped Main Pivot (`Nyogel 767A` Labyrinth Shear Hub):** `part_base_spacer` integrates concentric `Ø24.6 mm` grease-retaining shear rings (`0.34 mm` shear gap against the `47065T278` yoke cheeks) that add `< 0.8 lbf` on outbound shifts while damping the `5 m/s` return spike so flick-releases snap dead to center in `~30 ms` without ringing.
* **10-Series Standard Aluminum Frame + Modeled Sim-Lab `M8` Drop-In T-Nuts:** Built around `4× McMaster 47065T278` (`80/20 #4140` / `Tnutz JP-010-J`, `3" × 3" × 3/16"` Tee Plates) over `McMaster 5537T951` (`156 × 36 × 6.0 mm`). Both inner (`M8 × 16` + washer @ `Y = ±20`) and outer (`M8 × 20` + washer @ `Y = ±60`) rig bolts reach **`Z = -8.40 mm`** (`5.10 mm` T-nut thread grab, `3.60 mm` clear of the `Z = -12.00 mm` extrusion floor).

## Project Files

* [`cad/sequential_shifter.scad`](cad/sequential_shifter.scad) — Complete parametric OpenSCAD `v3.1` model (`part_select` for `all`, `exploded`, all 11 printable STL targets, and 14 OTS hardware targets).
* [`cad/build_colored_assembly.py`](cad/build_colored_assembly.py) — Exports all 11 manifold-verified printed STLs (`cad/stl/*.stl`) + 14 OTS STLs (`cad/ots_stl/*.stl`) and builds [`cad/sequential_shifter_colored.glb`](cad/sequential_shifter_colored.glb) & [`cad/sequential_shifter_colored_exploded.glb`](cad/sequential_shifter_colored_exploded.glb).
* [`cad/build_motion_simulator.py`](cad/build_motion_simulator.py) — Generates the interactive 3D WebGL + real-time Lagrangian flick-ODE simulator ([`cad/motion_simulator.html`](cad/motion_simulator.html) & `cad/motion_simulator_hub/index.html`) with live **`⚡ Flick ±10°`** buttons and `Nyogel 767A` vs. bare-bearing damping comparison.
* [`BOM.md`](BOM.md) — Datasheet-verified 6-line McMaster-Carr cart (`$116.80` list / `~$58.40` @ 50% off), Home Depot `1/4"-20` & `3/8"-16` SKU table, and Sim-Lab `M8` T-nut depth table.

## Kinematics, Tactile Curve & USB HID Switch Map

| Action | Lever Throw | Collar State (`SW_ALT`) | Tactile Feel (`2× 9584K32` Red @ `4.0 mm` Preload) | USB HID Output (Pi Pico) |
| :--- | :---: | :---: | :--- | :--- |
| **Upshift** (Pull `-Y`) | `-10.0°` | Down (`Open`) | `21.5 lbf` break-over @ `-1.4°` → `-66%` Kthunk to `7.3 lbf` | **`BTN 1` (`Upshift`)** via Front `SW_UP` (`≤ -8.5°`) |
| **Center** | `0.0°` | Down (`Open`) | `±17 lbf` opposed preload cliff (`±0.15°` real play; `0` deadzone) | None |
| **Downshift** (Push `+Y`) | `+10.0°` | Down (`Open`) | `21.5 lbf` break-over @ `+1.4°` → `-66%` Kthunk to `7.3 lbf` | **`BTN 2` (`Downshift`)** via Rear `SW_DOWN` (`≥ +8.5°`) |
| **Reverse** (Alt + Push `+Y`) | `+10.0°` | **Lifted (`SW_ALT` Closed)** | Exact same `+10.0°` Kthunk & `8.1 mm` (`21%`) spring travel! | **`BTN 3` (`Reverse`)** (`SW_ALT && SW_DOWN`, suppresses `BTN 2`) |
| **Neutral** (Alt + Pull `-Y`) | `-10.0°` | **Lifted (`SW_ALT` Closed)** | Exact same `-10.0°` Kthunk & `8.1 mm` (`21%`) spring travel! | **`BTN 4` (`Neutral`)** (`SW_ALT && SW_UP`, suppresses `BTN 1`) |

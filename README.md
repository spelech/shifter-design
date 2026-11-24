<img src="assets/icon.svg" width="64" height="64" alt="">

# shifter-design (`v6.0` — Enclosed `52 mm` Motorsport Case Sleeve · `±13.4°` GT3 Throw · Lean `~$46` McMaster BOM)

Parametric DIY **enclosed sequential sim racing shifter** (`52.0 mm` flush billet-cheek motorsport housing) engineered to bolt directly onto the side & top `Slot-8` faces of a **Sim-Lab GT1 `40×80`** shifter arm with **zero metal cutting**, **realistic `±13.40°` (`~70 mm`) GT3/Rally throw**, **curved `R = 56.0 mm` 3-pocket `#10` SAE Grade-8 washer `"CLACK!"` cassette**, **protected internal `20–22 AWG` wire routing**, and a **1-piece zero-support slip-over Motorsport Case Sleeve** (`only 6 printed parts total!`).

*(Open-skeleton milestone preserved at git tag **`v5.4`**.)*

### Key `v6.0` Upgrades Over `v5.4`

* **1-Piece Zero-Support Motorsport Protective Case Sleeve ([`case_sleeve.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/case_sleeve.stl)):**
  * Wraps and seals the front/rear die springs, `SW_UP` & `SW_DOWN` microswitches, dynamic `X = +16.0 mm` wire loop, and rear `Raspberry Pi Pico` inside a sleek **`52.00 mm` wide (`3.2 mm` wall)** sculpted housing that sits **dead flush** with the exposed brushed silver `McMaster 5537T951` anodized aluminum side cheeks!
  * Integrates the **`8.50 mm` thick `±13.40°` V-flared shaft-stop gate roof (`Z = 85.0..93.5 mm`)** directly over the `5537T951` aluminum pillars so hard rally shift-stop impacts transfer straight into bolted `6.0 mm` aluminum—and flips `180°` onto its flat roof to print with **100% zero supports**!
  * **Full Tool-Light Serviceability:** Front cassette portal lets you loosen `1× M8` screw and slide the curved `#10` Grade-8 washer cassette straight out **without removing the case**; removing `4×` side `#4-40` screws lifts the entire sleeve straight off while the `Pi Pico` stays mounted on [`base_tray.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/base_tray.stl) (`only 6 printed parts total!`).
* **Lean 3-Store Budget BOM (`~$46` McMaster Specialty + `~$20` Amazon + `~$8` Home Depot/Ace):**
  * Reserves **McMaster-Carr strictly for `3` specialty lines** (`5537T951 2`, `47065T259 1`, `8686A24 1`), adds **universal `Ø20.6 mm` spring cups** that fit both `$7.49` Amazon `20×10×38mm` ISO mold die springs and McMaster `9573K32`/`9584K32`, and uses single loose SAE fasteners from Home Depot/Ace instead of bulk packs.

## Project Files

* [`BOM.md`](file:///home/steve/.t3/projects/shifter-design/BOM.md) — **Lean 3-Store Budget Guide:** `3`-line McMaster specialty copy-paste block (`~$46`) + Amazon Prime equivalents + Home Depot/Ace loose fastener piece list.
* [`docs/v6-enclosed-case-sleeve-design.md`](file:///home/steve/.t3/projects/shifter-design/docs/v6-enclosed-case-sleeve-design.md) — `v6.0` enclosed motorsport case sleeve, load-path, and serviceability specification.
* [`docs/v5-symmetric-3pocket-plunger-design.md`](file:///home/steve/.t3/projects/shifter-design/docs/v5-symmetric-3pocket-plunger-design.md) & [`docs/v4-vertical-spring-design.md`](file:///home/steve/.t3/projects/shifter-design/docs/v4-vertical-spring-design.md) — Archived `v5.4` open-skeleton spec & `v4` / **Approach 3 (`92 mm` Over/Under Stack)** references.
* [`cad/sequential_shifter.scad`](file:///home/steve/.t3/projects/shifter-design/cad/sequential_shifter.scad) — Parametric OpenSCAD `v6.0` model (`6` printable STLs + `open_skeleton`, `xray_wires`, & `exploded` modes).
* [`cad/build_colored_assembly.py`](file:///home/steve/.t3/projects/shifter-design/cad/build_colored_assembly.py) & [`cad/build_motion_simulator.py`](file:///home/steve/.t3/projects/shifter-design/cad/build_motion_simulator.py) — Manifold STL/GLB exporter & interactive WebGL simulator (`Solid` / `Translucent` / `Hidden` case modes in [`cad/motion_simulator.html`](file:///home/steve/.t3/projects/shifter-design/cad/motion_simulator.html)).

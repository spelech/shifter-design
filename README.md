<img src="assets/icon.svg" width="64" height="64" alt="">

# shifter-design (`v5.4` — `52 mm` Skeleton · `±13.4°` GT3 Throw · Zero-Collision `+X` Wire Loop · Exact McMaster Cart)

Parametric DIY **sequential sim racing shifter** (`52.0 mm` symmetric flush anodized aluminum skeleton) engineered to bolt directly onto the side & top `Slot-8` faces of a **Sim-Lab GT1 `40×80`** shifter arm with **zero metal cutting**, **realistic `±13.40°` (`~70 mm`) GT3/Rally throw**, **curved `R = 56.0 mm` 3-pocket `#10` SAE Grade-8 washer `"CLACK!"` cassette**, and a **zero-interference `X = +16.0 mm` side-corridor `20–22 AWG` wire loop** that never touches the moving lever across the entire shift stroke.

### Key `v5.4` Engineering Highlights

* **Zero-Collision `X = +16.0 mm` Side-Corridor `20–22 AWG` Wire Loop:**
  * Inside `part_lever_core`, a smooth diagonal conduit (`+1.85 mm` solid wall above the `1/4"-20` pivot axle) guides the `20–22 AWG` top-button pair out to a **`+X` pivot-height shoulder at `(X = +16.0, Y = -18.5, Z = 60.0 mm)`**—sitting **`+3.3 mm` outboard** of the moving `McMaster 47065T259` `1" × 4"` anodized aluminum spine (`X = ±12.7 mm`) and **`+8.0 mm` outboard** of `lever_core`'s rear beam (`X = ±8.0 mm`).
  * Across `±13.40°` shifts, the `46.5 mm` open-air span (`Y = -18.5 → -65.0 mm`) flexes vertically by only **`±4.2 mm` (`< 5°`)** in unobstructed air—**zero lever contact or wire pinching!**
* **`1× McMaster 47065T259` (`1" × 4" × 3/16"`) Full-Span Anodized Spine:** Replaces two side plates with a single uncut `4-hole` anodized `6105-T5` aluminum spine (`Z = 48.40..53.16 mm`, `Y = -50.8..+50.8 mm`) bearing directly on both `Y = ±33.0 mm` Chrome-Silicon die springs and both `Y = ±49.0 mm` `SW_UP` / `SW_DOWN` rollers (`zero plastic creep`).
* **Molded `1/4"-18 NPT` Hollow-Shaft Threads (`0` Specialty Pipe Locknuts):** Uncut **`McMaster 4830K141`** (`1/4" NPT × 6.00"` Seamless `304SS` Pipe, `Ø13.72 mm` OD × `Ø9.25 mm` ID) threads directly into helical `1/4"-18 NPT` sockets in `lever_core` (with `#4-40` anti-spin pinch clamp) and `knob` (clean, uninterrupted `Ø36.5 mm` barrel with internal `Ø23 → Ø8.8 mm` anti-chafe funnel).

## Project Files

* [`BOM.md`](file:///home/steve/.t3/projects/shifter-design/BOM.md) — **Copy-Paste McMaster `/orders` Bulk Blocks** (`Must-Have` + `Optional` exact 8/9-digit SKUs).
* [`docs/v5-symmetric-3pocket-plunger-design.md`](file:///home/steve/.t3/projects/shifter-design/docs/v5-symmetric-3pocket-plunger-design.md) — Full `v5.4` mechanical, curved-detent, and `+X` side-corridor `20–22 AWG` wire-routing spec.
* [`docs/v4-vertical-spring-design.md`](file:///home/steve/.t3/projects/shifter-design/docs/v4-vertical-spring-design.md) — Archived `v4` spec + preserved **Approach 3 (`92 mm` Over/Under Vertical Stack)** future concept.
* [`cad/sequential_shifter.scad`](file:///home/steve/.t3/projects/shifter-design/cad/sequential_shifter.scad) — Parametric OpenSCAD `v5.4` model (`7` printable STLs + `xray_wires` cutaway).
* [`cad/build_colored_assembly.py`](file:///home/steve/.t3/projects/shifter-design/cad/build_colored_assembly.py) & [`cad/build_motion_simulator.py`](file:///home/steve/.t3/projects/shifter-design/cad/build_motion_simulator.py) — Manifold STL/GLB builder & real-time Bezier-wire WebGL simulator ([`cad/motion_simulator.html`](file:///home/steve/.t3/projects/shifter-design/cad/motion_simulator.html)).

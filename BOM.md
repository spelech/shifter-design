# Zero-Machining Bill of Materials — Sequential Sim Shifter v3 (Architecture A: Opposed Dual Roller-Cam, 10-Series Standard Hardware)

Designed from the ground up around **Architecture A (Symmetric Opposed Front `+Y` & Rear `-Y` Roller-Cam Die-Spring Units)** to bolt **directly onto the top `40 mm` Slot-8 face of a Sim-Lab GT1 `40×80` shifter arm** with **zero metal machining**, **Standard (SAE / Imperial) hardware everywhere outside the Sim-Lab `M8` frame mount**, and **only ONE pair of opposed springs** providing **both** self-centering and a crisp mechanical `"Kthunk"` break-over/drop-off feel.

Switching from metric 25-Series + coaxial rod-end hardware to **10-Series (`1.000"` grid, `1/4"-20`) aluminum Tee brackets**, **`R4-2Z` (`1/4" × 5/8"`) inch ball bearings**, and **`3/4" × 1.50"` Chrome-Silicon die springs**:
1. Cuts the McMaster-Carr cart from **12 lines (`$166.15` list)** down to **6 lines (`$116.80` list / `~$58.40` @ 50% corporate)** — saving **`$49.35` list** while eliminating the spherical rod end, `M6 × 150 mm` stud, `5537T937` corner bracket, and coaxial base springs.
2. Uses **100% off-the-shelf Home Depot / Ace Hardware `1/4"-20` & `3/8"-16` fasteners** (and `4× 47065T278` already includes `20×` black flanged `1/4"-20 × 1/2"` screws & nuts in the box!).
3. Gives **100% independent Push (Downshift/Reverse) vs. Pull (Upshift) spring-rate and preload tuning** with zero inactive-side drag (`0.00 lbf` across concentric dwell arcs).

---

## 1. Streamlined McMaster-Carr Cart (6 Essential Lines — `$116.80` List / `~$58.40` @ 50% Corporate)

*(All 6 SKUs, specifications, and unit prices verified live on McMaster-Carr.)*

| Qty | McMaster SKU | Component | Verified Specification | Unit Price | List Subtotal | Role in Assembly |
| :---: | :---: | :--- | :--- | :---: | :---: | :--- |
| 1 | `5537T951` | **Sim-Lab M8 Base Spine** | `156 × 36 × 6.0 mm` Al joining plate (`4× Ø8.4 mm` M8 @ `40 mm` pitch; alt: `80/20 #14159`) | `$11.40` | `$11.40` | Centered at `Y = -78..+78 mm`; bolts to Sim-Lab `40×80` top slot at `Y = -60, -20, +20, +60 mm` via user `M8` bolts & drop-in T-nuts. |
| 4 | `47065T278` | **10-Series `3" × 3"` Tee Brackets** | `3.00" × 3.00" × 3/16"` (`76.2 × 76.2 × 4.78 mm`) 6105-T5 Al (`54 g` ea; alt: **`80/20 #4140`** / **`Tnutz JP-010-J`**), `5× Ø0.281"` @ `1.000"` pitch *(includes `20×` `1/4"-20 × 1/2"` screws & nuts!)* | `$13.31` | `$53.24` | `2×` upright Outer Fixed Towers (`X = ±17.50..±22.26 mm`, `44.5 mm` total frame width) + `2×` inverted Moving Lever Yoke Cheeks (`X = ±4.80..±9.56 mm`). |
| 1 | `99086A352` | **Shift Stick Shaft** | `3/8"-16 × 8.00"` (`203.2 mm`, `88.5 g`) ASTM Grade B7 alloy steel threaded rod (`125,000 psi`) | `$6.40` | `$6.40` | Uncut (`Z = 36..239.2 mm`); threads into `lever_core` (`+` `3/8"-16` jam nut) and `knob`. *(Optional: trim `1.25"` for `-30%` flick inertia.)* |
| 4 | `60355K246` | **`R4-2Z` Cam Roller Bearings** | `1/4"` (`6.35 mm`) ID × `5/8"` (`15.875 mm`) OD × `0.196"` (`4.98 mm`) W shielded (`0.300"` / `7.62 mm` max inner shoulder; `333 lb` dyn / `135 lb` static ea) | `$6.09` | `$24.36` | **`2×` side-by-side per rocker** (`9.96 mm` wide, `666 lb` dynamic / **`270 lb` static pair rating**, paired w/ `Ø7.50 mm` `roller_shim` so `2Z` shields never rub). |
| 2 | `9584K32` | **Opposed Die Springs (Default Red)** | Chrome-Silicon for `3/4"` Hole (`~18.5 mm` OD), `3/8"` Rod (`~9.5–10.2 mm` ID), `1.50"` (`38.10 mm`) Free Length, **`310 lbf/in` (`54.3 N/mm`)**, **`20%` (`7.6 mm`) optimal** / `30%` (`11.4 mm`) max defl | `$6.26` | `$12.52` | `1×` Front (`+Y` Push: `21.5 lbf` break-over @ `+1.4°` → `7.3 lbf` `-66%` Kthunk @ `+6.5°`, `8.09 mm` [`21%`] max comp @ `+10°`) + `1×` Rear (`-Y` Pull). |
| 3 | `7779K62` | **SPDT Roller Microswitches** | `27.8 × 15.9 × 10.3 mm` body (`22.2 × 10.3 mm` M3 holes, **`OP = 20.7 ± 1.2 mm`**, `OT = 1.6 mm`; alt: **Omron `V-156-1C25`**) | `$2.96` | `$8.88` | `1×` Front centered (`SW_UP` @ `-8.5°`), `1×` Rear centered (`SW_DOWN` @ `+8.5°`), `1×` stationary Top Gate (`SW_ALT` @ `Collar ≥ +7.5 mm`, `+1.20 mm` safe OT). |

### Optional Drop-In `3/4" × 1.50"` Spring & Flick-Damping Tuning

Because Front (`+Y`) and Rear (`-Y`) cradles are completely independent, you can mix-and-match springs (e.g., Medium Blue on Upshift Pull + Heavy Red on Downshift Push), and pack a pea-sized ring of **`Nyogel 767A`** synthetic damping grease (`~$14` tube on Amazon/Oveready) into `base_spacer`'s integrated `Ø24.6 mm` labyrinth shear rings (`0.34 mm` shear gap against the `47065T278` cheeks) for dead-solid, zero-wobble open-palm flicks:

| McMaster SKU | Color Duty | Verified Rate | Optimal / Max Deflection | Live Unit Price | Peak Break-Over (`4.0 mm` Preload) & Bearing Margin |
| :---: | :--- | :---: | :---: | :---: | :--- |
| `9573K32` | **Blue (Medium)** | `200 lbf/in` (`35.0 N/mm`) | `25%` (`9.5 mm`) / `32%` (`12.2 mm`) | `$6.41 ea` | **`13.9 lbf` → `4.7 lbf`** (`105 lbf` cam load `< 270 lbf` `R4-2Z` $C_{0r}$) |
| `9584K32` *(default)* | **Red (Heavy)** | `310 lbf/in` (`54.3 N/mm`) | **`20%` (`7.6 mm`)** / `30%` (`11.4 mm`) | `$6.26 ea` | **`21.5 lbf` → `7.3 lbf`** (`158 lbf` cam load `< 270 lbf` `R4-2Z` $C_{0r}$) |
| `9588K32` *(light preload only)* | **Gold (Extra-Heavy)** | `690 lbf/in` (`120.8 N/mm`) | `15%` (`5.7 mm`) / **`25%` (`9.5 mm`)** | `$6.47 ea` | Keep preload **`≤ 2.5 mm`** (`~33 lbf` peak) so cam load stays `< 270 lbf` `R4-2Z` static rating! |

---

## 2. Local Standard Fastener Shopping List — Home Depot / Ace Hardware (`1/4"-20` & `3/8"-16`)

Every non-rig fastener is common **Standard SAE (`1/4"-20` & `3/8"-16`)** stocked in single pieces or small Everbilt bags at any **Home Depot** or **Ace Hardware**:

| Qty | Standard Fastener | Verified Home Depot SKU (Elk Grove Village) | Role in Assembly | Notes |
| :---: | :--- | :--- | :--- | :--- |
| 1 *(buy 2)* | `1/4"-20 × 2-1/2"` (or `2-1/4"`) Hex Bolt / SHCS | Everbilt `800626` (`#204633263`, `$0.39 ea`) | **Main Pivot Axle** @ `(0, 80.5 mm)` | Spans `51.88 mm` (`gate` + `47065T278` towers + `608-2RS` sleeves) + `1/4"-20` locknut. |
| 4 | `1/4"-20 × 1"` (`25.4 mm`) Hex or Button-Head Bolts | Everbilt `800596` (`#204633241`, `$0.21 ea`) or SS Button-Head `866818` (`#323368946`, `$3.97/2-pk`) | **Moving Lever Yoke Clamp Bolts** | Clamps inverted `47065T278` cheeks + `lever_core` (`4.14 mm` hex head leaves `3.80 mm`/side clearance in `35.0 mm` bay). |
| 4 | `1/4"-20 × 5/8"` (`15.88 mm`) Machine Screws | Everbilt `828681` 5-Pack (`#317479064`, `$1.57`) | **Cradle-to-Tower Tie Screws** | Clamps Front & Rear `cam_cradle` outboard ears through `47065T278` into captive `1/4"-20` nuts in `base_spacer` at `(±25.4, 29.7)`. |
| 2 | `1/4"-20 × 1-1/2"` (`38.1 mm`) Hex Socket Cap Screw | Everbilt `805338` (`#204274331`, `$3.97 ea`, Aisle 12 Bay 003) | **Front & Rear Rocker Pivot Axles** | Cylindrical `Ø3/8"` SHCS head seats flush inside `Ø11.0 × 4.5 mm` counterbores at `(±54.0, 48.3 mm)`. |
| 2 | `1/4"-20 × 1"` (`25.4 mm`) Bolts / SHCS | Same Everbilt `800596` (`$0.21 ea`, grab `10×` total) | **Front & Rear `2× R4-2Z` Cam Roller Axles** | Clamps stationary `cam_rocker` fork cheeks + `roller_shim` across `2× R4-2Z` bearings (`1/4"` ID). |
| 2 | `1/4"-20 × 1"` (`25.4 mm`) Hex Bolts / SHCS | Same Everbilt `800596` (`$0.21 ea`, `7/16"` wrench) | **Front & Rear Die-Spring Preload Screws** | Threads through captive top-drop `1/4"-20` hex nuts at `Y = ±95.0, Z = 82.8 mm` against guided `spring_cap`. |
| 9 | `1/4"-20` Nylon-Insert Locknuts | Everbilt `843912` SS 15-Pack (`#328737880`, `$4.97`, Aisle 12 Bay 011) | Pivot & roller retention | `1×` main pivot, `4×` yoke bolts, `2×` rocker pivots, `2×` `R4-2Z` roller axles (`6` spares). |
| 6 *(buy 8)* | `1/4"-20` Standard Hex Nuts *(or reuse free `47065T278` nuts)* | Everbilt `801736` (`#204647886`, `$0.14 ea`) | Captive frame & preload nuts | `4×` captive in `base_spacer` tie-bolt traps + `2×` captive top-drop preload nuts in `cam_cradle`. |
| 2 *(buy 3)* | `3/8"-16` Standard Hex Nuts | Everbilt `801756` (`#204647890`, `$0.21 ea`) | Shift stick retention (`9/16"` wrench) | `1×` jammed into `lever_core` top boss (`Z = 95.2 mm`) + `1×` rear-entry captive inside `knob` (`Z = 164.0 mm`). |
| 4 | `M3-0.5 × 12 mm` Pan-Head Screws + `4× #4/M2 × 6 mm` | Everbilt `837761` 4-Pack (`#321071719`, `$1.95`) | Raspberry Pi Pico & Rear Pod mounting | `4× M3 × 12 mm` attach `pico_mount` to Rear Cradle endwall; `4× M2 × 6 mm` / `#4 × 1/4"` fasten Pi Pico PCB. |
| 1 | Spare Compression Spring *(for Reverse Collar)* | Everbilt `24470` 84-Pc Spring Kit (`#327599350`, `$5.97`) | `ID ≥ 10.0 mm`, `OD ≤ 14.0 mm`, `L_free ~ 30–42 mm` | Sits around `3/8"-16` stick between `collar` (`Z = 123.5`) and `knob` (`Z = 158.0`); skip if using spare spring on hand. |

---

## 3. User-Supplied Metric Rig Mount, Bearings & Electronics — Verified Sim-Lab `M8` T-Nut Engagement

The Sim-Lab GT1 `40×80` Slot-8 extrusion has a **`12.0 mm` total top T-slot depth** (`4.5 mm` lip + `7.5 mm` inner cavity; **hard aluminum slot floor at `Z = -12.00 mm`**). Standard Sim-Lab `M8` roll-in / drop-in spring-ball T-nuts sit at **`Z = -11.80..-3.30 mm`** (`8.5 mm` threaded engagement zone when pulled up against the `Z = -4.50 mm` slot lip). Both inner and outer `M8` bolt stacks are engineered so all 4 bolts reach **the exact same `Z = -8.40 mm` tip depth** inside the drop-in T-nut:

| Hole Position (`Y`) | User Bolt + Washer | Clamped Stack Above `Z = 0` | Bolt Tip Depth (`Z`) | Thread Engagement in `M8` T-Nut | Clearance Above `Z = -12.00 mm` Slot Floor |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **`Y = -20 mm` & `+20 mm`** *(Inner `2×`)* | `M8 × 16 mm` SHCS + `1.6 mm` M8 flat washer | `6.0 mm` (`5537T951` bare metal — `base_spacer` has open `Ø15.4 mm` access chimneys!) | **`-8.40 mm`** *(`-10.00 mm` w/o washer)* | **`5.10 mm`** (`~4.1` full `M8×1.25` threads; `6.70 mm` w/o washer) | **`3.60 mm` clear** *(`2.00 mm` w/o washer — never bottoms out!)* |
| **`Y = -60 mm` & `+60 mm`** *(Outer `2×`)* | `M8 × 20 mm` SHCS + `1.6 mm` M8 flat washer | `10.0 mm` (`6.0 mm` `5537T951` + `4.0 mm` solid `cam_cradle` floor w/ `Ø16.0 mm` wrench chimney!) | **`-8.40 mm`** *(`-10.00 mm` w/o washer)* | **`5.10 mm`** (`~4.1` full `M8×1.25` threads; `6.70 mm` w/o washer) | **`3.60 mm` clear** *(`2.00 mm` w/o washer — never bottoms out!)* |

Additional user-supplied items retained from prior inventory:
* **`2×` `608-2RS` Ball Bearings (`8 × 22 × 7 mm`):** Press into `base_spacer` at `(0, 80.5 mm)` with printed flanged `8 mm → 1/4"` (`6.35 mm`) `bearing_sleeve` adapters.
* **`2×` `M3 × 30 mm` + `2×` `M3 × 16 mm` Screws & `M3` Hex Nuts:** Mount the `3× 7779K62` roller microswitches (`4.0 mm` counterbores on `base_spacer` keep rear grip span at `27.0 mm`).
* **`1×` Raspberry Pi Pico (`RP2040`) + USB Cable:** Mounts upright inside bolt-on rear `pico_mount` (`Z = 8..65 mm`, leaving the Rear `1/4"-20` preload screw at `Z = 82.8 mm` 100% unobstructed!).

---

## 4. Recommended 3D Print Settings (11 STL Files = 13 Physical Parts)

Because `cam_cradle.stl` and `cam_rocker.stl` are **100% symmetric**, you print **`2×` of `cam_cradle.stl`** and **`2×` of `cam_rocker.stl`** (`1×` Front `+Y`, `1×` rotated `180°` for Rear `-Y`):

* **Material:** **PETG** or **ASA/ABS** (`60–100%` infill, `5` perimeters on `lever_core`, `cam_rocker`, `cam_cradle`, `bearing_sleeve`, `spring_cap`, and `roller_shim`; `40%` gyroid, `4` perimeters on `base_spacer`, `gate`, `collar`, `knob`, `pico_mount`).
* **Print Files & Orientation:**
  1. [`cad/stl/base_spacer.stl`](cad/stl/base_spacer.stl) (`1×`): Upright (`Z = 6` flat on bed); teardrop cross-holes need minimal support only under switch bridge/pocket roofs.
  2. [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) (`1×`): Flat on side (`X = ±4.90 mm` cam face on bed) for maximum circumferential filament strength around both two-stage cam lobes!
  3. [`cad/stl/cam_cradle.stl`](cad/stl/cam_cradle.stl) (**Print `2×`**): Upright (`Z = 6` floor flat on bed); teardrop `1/4"-20` & `M3` bores print cleanly.
  4. [`cad/stl/cam_rocker.stl`](cad/stl/cam_rocker.stl) (**Print `2×`**): Flat on outer fork cheek (`X = ±8.9 mm` on bed) — zero supports on bearing fork!
  5. [`cad/stl/gate.stl`](cad/stl/gate.stl) (`1×`): Upside-down (`Z = 115.3` top deck flat on bed) — zero supports!
  6. [`cad/stl/collar.stl`](cad/stl/collar.stl) (`1×`): Upside-down (`Z = 136.5` pull flange flat on bed) — zero supports!
  7. [`cad/stl/knob.stl`](cad/stl/knob.stl) (`1×`): Bottom neck (`Z = 150.0`) flat on bed — zero supports!
  8. [`cad/stl/pico_mount.stl`](cad/stl/pico_mount.stl) (`1×`): Rear face (`Y = -116.5`) flat on bed — zero supports!
  9. [`cad/stl/bearing_sleeve.stl`](cad/stl/bearing_sleeve.stl) (`1×` file = `2` sleeves): Split to objects in slicer, lay flange flat on bed — zero supports!
  10. [`cad/stl/spring_cap.stl`](cad/stl/spring_cap.stl) (`1×` file = `2` caps): Split to objects in slicer, lay rear flange flat on bed — zero supports!
  11. [`cad/stl/roller_shim.stl`](cad/stl/roller_shim.stl) (`1×` file = `4` shims): Split to objects in slicer, lay flat (`0.16 mm` or `0.14 mm` layer height).

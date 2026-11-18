# Zero-Machining Bill of Materials — Sequential Sim Shifter v3 (Sleek Open-Frame 25-Series)

Designed to bolt **directly on top of a 40 mm wide, 1-slot Sim-Lab GT1 `40×80` shifter arm** with **zero metal machining** and **zero structural plastic in the lever yoke**. All pivot, bending, and die-spring loads stay in stock **McMaster-Carr 25-Series (`25 mm` grid, `4 mm` thick, `M6`)** aluminum plates and a **40-Series `M8`** base/spring bracket — keeping the body **42.0 mm wide** (`1.0 mm`/side over the `40 mm` arm) and **89 mm tall**.

This BOM has been streamlined to **eliminate McMaster 25–100-piece fastener bloat**, keep **user-owned `608-2RS` bearings (`2×` on the main pivot)** while using **`2× McMaster 7804K113` (`6×13×5 mm`) bearings** for a compact `M6`-direct Option 2 V-Cam roller, check **spare springs on hand**, and replace non-load shims with **printed spacers/sleeves**.

---

## 1. Streamlined McMaster-Carr Cart (12 Essential Lines — `$166.15` List / `~$83.08` @ 50% Corporate)

*(Core 10 lines excluding optional `59935K52` & `91290A206` = `$142.86` list / `~$71.43` @ 50% off. All prices verified live on McMaster-Carr.)*

### Metal Structural Core (Zero Machining)

| Qty | McMaster SKU | Component | Verified Spec | List Subtotal | Role in Assembly |
| :---: | :---: | :--- | :--- | :---: | :--- |
| 1 | `5537T951` | **Base Spine** | `156 × 36 × 6.0 mm` Al joining plate (`4× Ø8.4 mm` @ `40 mm` pitch) | `$11.40` | Bolts directly onto Sim-Lab top slot at `Y = -40, 0, +40, +80` using user `M8` hardware. |
| 2 | `4844N125` | **Outer Side Towers** | `75 × 75 × 4.0 mm` 5-hole Flush Tee Plate (`Ø6.3 mm` @ `25 mm` pitch) | `$36.70` (`$18.35 ea`) | Outer fixed towers (`X = ±17..±21`, `34 mm` inner bay, `Z = 14..89`). |
| 2 | `4844N132` | **Moving Lever Yoke** | `75 × 75 × 4.0 mm` 5-hole 90° Angle Plate (`Ø6.3 mm` @ `25 mm` pitch) | `$34.00` (`$17.00 ea`) | Moving lever cheeks (`X = ±5..±9`, `10.0 mm` gap). `(0,76.5)` Pivot, `(+25,76.5)` & `(+50,76.5)` Ties, `(0,26.5)` Rod End. |
| 1 | `5537T937` | **Forward Spring Anchor** | `40 × 40 × 36.0 mm` 40-Series Corner Bracket (`Ø9.0 mm` `M8` holes, `18.82 mm` gusset gap) | `$7.06` | Sits directly on `5537T951` (`Y = +60..+100`, `Z = 6..46`). Uses printed `spring_bushing` to align `M6` rod @ `Z = 26.5` and saddles `cam_cradle`. |

### Rods, Bearings, Springs, Switches & Optional Single-Source Pivot Parts

| Qty | McMaster SKU | Component | Verified Spec | List Subtotal | Notes |
| :---: | :---: | :--- | :--- | :---: | :--- |
| 1 | `99055A322` | **Shift Stick Shaft** | `M10 × 200 mm` Class 8.8 steel threaded rod | `$10.73` | HD & Lowe's do not stock metric continuous rod in-store. Fits uncut inside `knob` (`Z = 146..235`). |
| 1 | `93675A520` | **Centering Stud** | `M6 × 150 mm` 18-8 stainless threaded rod | `$7.23` | HD & Lowe's do not stock `M6` continuous rod in-store. Passes through `5537T937` & `1804N119` springs. |
| 2 | `7804K113` | **V-Cam Roller Bearings** | `6 mm ID × 13 mm OD × 5 mm W` 440C SS shielded ABEC 5 (`240 lbs` dyn) | `$13.78` (`$6.89 ea`) | Straddles `9.8 mm` V-cam nose side-by-side (`10.0 mm` stack) directly on an `M6` axle bolt — eliminates `8→6 mm` cam sleeve & gives `+5.71 mm` yoke clearance. |
| 2 | `1804N119` | **Base Centering Die Springs** | ISO Green Heavy-Duty (`12.21 mm OD × 6 mm ID × 51 mm` free, `33.1 mm` min L) | `$9.18` (`$4.59 ea`) | Coaxial on `M6 × 150` stud (`48 mm` rear / `48.5 mm` front preload; `33.88 mm > 33.1 mm` @ `+17°`). |
| 1 | `1804N19` | **V-Cam "Kthunk" Die Spring** | ISO 10243 Red Heavy-Duty (`12.50 mm OD × 6.30 mm ID × 25.00 mm` free, `15.7 mm` min L, `42.1 N/mm`) | `$3.90` | Drives `2× 7804K113` V-cam rocker (`19.62 mm` @ `0°`, `18.00 mm` min @ `±5.25°`). Lighter options: `1804N159` Blue (`30.0 N/mm`, `$3.27`) or `1804N115` Green (`17.9 N/mm`, `$3.01`). |
| 3 | `7779K62` | **Roller Microswitches** | SPDT snap-action (`27.8 × 15.9 × 10.3 mm`, `22.2 × 10.3 mm` holes) | `$8.88` (`$2.96 ea`) | `2×` vertical in rear tower (`Downshift -X`, `Reverse +X`), `1×` horizontal in front bridge (`Upshift`). |
| 1 *(opt)* | `59935K52` | **Spherical Rod End** | `M6 × 1.0` female (**select `Right Hand`**), `9 mm` ball, `19 mm` OD | `$17.60` *(`~$8.80` @ 50%)* | **Keep or source `SI6T/K` / `PHSA6` elsewhere:** at 50% off (`~$8.80`), beats/matches Bearings Direct (`$7.49`), VXB (`$7.77`), or Walmart (`$8.49`) once separate shipping is added. |
| 1 pk *(opt)* | `91290A206` | **Main Pivot Axle Screw** | `M6 × 55 mm` black-oxide alloy steel SHCS (pack of 5) | `$5.69` *(`~$2.85` @ 50%)* | **Keep as backup:** spans `49.0 mm` (`gate` + `4844N125` + `base_spacer`) + `6 mm` locknut. Verified HD skips `55 mm` (`50`/`70 mm` only) and Ace stock varies (`M6 × 60` + washer also works). |

---

## 2. Eliminated via User Bearings, Spare Springs & 3D Printing (`-$59.72` List Saved)

| Dropped McMaster SKU | List Saved | Replacement |
| :--- | :---: | :--- |
| `6153K25` (`2× 626-2RS`) | `-$31.42` | **User's `2× 608-2RS` (`8 × 22 × 7 mm`)** main pivot bearings + printed `bearing_sleeve` (`8 → 6 mm`). |
| `98089A332` (`0.5 mm` bearing shims) | `-$8.40` | **Printed [`cad/stl/bearing_sleeve.stl`](cad/stl/bearing_sleeve.stl)** (`2×` flanged main pivot sleeves; `7804K113` mounts directly on `M6` with zero sleeve!). |
| `98089A247` (`0.2 mm` rod-end shims) | `-$6.44` | **`4×` Printed [`cad/stl/rod_spacer.stl`](cad/stl/rod_spacer.stl)** (`2×` `Ø11.5 × 0.46 mm` rod-end centering washers + `2×` `Ø8.5 × 0.28 mm` `7804K113` inner-race clamp shims). |
| `9657K691` (collar spring 12-pk) | `-$13.46` | **Check spare springs on hand:** pocket around `M10` rod accepts `ID ≥ 10.5 mm`, `OD ≤ 14.2 mm`, free length `~35–50 mm`, compressed length `≤ 27 mm` at `+13 mm` collar lift. |

---

## 3. Local Hardware Shopping List — Ace Hardware & Home Depot (`-$56.01` to `-$79.30` List Saved)

Verified via live store checks: **Home Depot** stocks small `Everbilt` 2–8 pc bags (`$1.50–$8`, e.g., `M6 × 25` SHCS, `M6 SS Lock Nut 4-pk` Model# `837191` `$2.97`, `59-pc Metric Nut & Washer Kit` Model# `803304` `$7.97`), **Ace Hardware** Hillman drawers sell single-piece metric `M6`/`M10`/`M2`, and **Lowe's** metric SHCS/rods are mostly `$66–$80` online-only marketplace packs.

| Qty | Fastener / Item | Replaced McMaster Pack | Where to Pick Up | Role in Assembly |
| :---: | :--- | :--- | :--- | :--- |
| 5 | `M6 × 25 mm` SHCS | `91274A138` (`$7.33`) + `91352A145` (`$6.86`) | **HD (Everbilt) / Ace** | `4×` clamping `4844N132` yoke (`(0,26.5)`, `(0,51.5)`, `(+25,76.5)`, `(+50,76.5)` V-cam nose tie — `bay_w=34.0` clears `M6×25` cleanly!) + `1×` `2× 7804K113` cam roller axle `(75.5,76.5)`. |
| 5 | `M6 × 20 mm` SHCS | `91290A667` (`$8.59`) | **Ace / HD** | `2×` rear tie-bolts `(-25,26.5)` (`pico_mount`), `2×` front tie-bolts `(+25,26.5)` (`cam_cradle`), `1×` `cam_cradle` preload adjuster screw. |
| 1 | `M6 × 40 mm` SHCS | — | **Ace / HD** | `cam_rocker` pivot axle at `(80.5, 53.0)` seated flush inside `cam_cradle`'s `4 mm` counterbores. |
| 8 | `M6 × 1.0` nylon-insert locknuts | `90576A814` (`$11.33`) | **HD (`837191` 4-pk × 2 `$5.94`) + Ace** | `1×` main pivot, `4×` yoke bolts, `1×` rod-end spring preload (`Y = +151.5`), `1×` rocker pivot, `1×` `7804K113` roller axle. |
| 7 | `M6 × 1.0` hex nuts | `90591A151` (`$3.42`) | **Ace / HD (`803304` kit `$7.97`)** | `4×` captive in `base_spacer` tie-bolt traps, `1×` rod-end jam nut (`Y = +38`), `1×` captive top-drop preload nut + `1×` jam nut in `cam_cradle`. |
| 3 | `M6` or `1/4" × 3/4"` (`~18 mm` OD) steel fender washers | `95211A160` (`$6.67`) | **Ace / HD** | Keep in metal (not plastic!) for `1804N119` die spring seats (`Y = +43`, `Y = +100`, `Y = +150`). |
| 1 | `M6` standard flat washer (`~12 mm` OD) | — | **Ace / HD** | Spring seat inside `cam_cradle`'s `Ø13.4 mm` pocket (`Y = 108.0`) ahead of `1804N19`. |
| 2 | `M10 × 1.5` hex nuts | `97700A170` (`$6.36`) | **Ace (Hillman drawer)** | `1×` jammed on `lever_core` (`Z = 91.6`) + `1×` captive inside `knob` (`Z = 160`). |
| 4 | `M2 × 6 mm` pan-head screws *(or `M2.5`)* | `92005A023` (`$5.45`) | **Ace (Hillman drawer)** | Fasten Raspberry Pi Pico onto `pico_mount` standoffs. |
| *(opt)* | `M6 × 1.0` female RH rod end (`SI6T/K` / `PHSA6`) | `59935K52` (`$17.60`) | **Ace (`#883848` store-dep.) / Bearings Direct (`$7.49`) / VXB (`$7.77`) / Amazon (`$4–8`)** | Note: Tractor Supply/Rural King usually stock imperial `1/4"`/`3/8"`; Grainger/Motion/Fastenal carry `$10–$25` industrial units. |
| *(opt)* | `M6 × 55 mm` (or `M6 × 60` + washer) SHCS | `91290A206` (`$5.69`) | **Ace (store-dependent)** | Main pivot axle (`49.0 mm` clamping span + `6 mm` locknut). |

---

## 4. User-Supplied Frame, Switch & Electronics Hardware

| Qty | Component | Spec | Notes |
| :---: | :--- | :--- | :--- |
| 2 | **608-2RS Ball Bearings** | `8 × 22 × 7 mm` standard | `2×` main pivot (`X = ±13.0`); V-cam roller uses `2× McMaster 7804K113` (`6 × 13 × 5 mm`). |
| 4 | **Sim-Lab Drop-In T-Nuts** | `M8` `4040`/`4080` drop-in T-nuts (`~19–20 mm` wingspan) | Required for Sim-Lab GT1 `40×80` `8 mm` T-slots. |
| 2 | **Frame Bolts (Direct)** | `M8 × 16 mm` SHCS | `Y = -40` (bare `5537T951`, head `Z = 6..14.0` clears `pico_mount` `Z_min = 15.0`) and `Y = 0` (`6 mm` stack). |
| 2 | **Frame Bolts (Spacer/Bracket)** | `M8 × 20 mm` SHCS (+ optional `M8` flat washers) | `Y = +40` (`9.5 mm` stack: `6 mm` spine + `3.5 mm` `base_spacer` floor, tightened through tray `Ø14.2` hole before switch snap-in) and `Y = +80` (`12.0 mm` stack thru `5537T937`). |
| 2 | **Rear Switch Screws + Nuts** | `M3 × 30 mm` screws + `M3` hex nuts | `3.5 mm` outer counterbores on `base_spacer` rear switch block (`X = ±17`) keep grip span at **`27.0 mm`**, fitting `M3 × 30` flush. |
| 2 | **Front Switch Screws + Nuts** | `M3 × 16 mm` screws + `M3` hex nuts | Fasten Front `Upshift` switch along `Y` (`14.2 mm` stack). |
| 1 | **Microcontroller** | Raspberry Pi Pico / RP2040 (`51 × 21 mm`) + USB cable | Mounts upright in `pico_mount` (`47 × 11.4 mm` M2 standoffs, top USB exit clears `5537T951`). |

---

## 5. Recommended 3D Print Settings (11 Non-Structural Printed Parts)

All primary lever, pivot, and centering-rod loads stay inside `4–6 mm` aluminum plates and `M6`/`M8`/`M10` steel hardware. The 11 printed parts locate the `608-2RS` & `7804K113` bearings, microswitches, V-cam & rocker arm, Reverse lockout, grip, Pi Pico, eccentric spring bushing, and non-load spacers:

* **Material:** **PETG** or **ASA/ABS** (`PLA+` is fine for `collar`, `knob`, and `pico_mount`; use PETG/ASA for `base_spacer`, `lever_core`, `gate`, `cam_cradle`, `cam_rocker`, `spring_bushing`, `bearing_sleeve`, and `rod_spacer`).
* **Walls / Layer Height:** `4–5` perimeters (`0.20 mm` layer height standard; `0.16 mm` or `0.20 mm` for `bearing_sleeve` & `rod_spacer` flanges).
* **Infill:** `40%` Gyroid (`60–100%` for `lever_core`, `gate`, `cam_cradle`, `cam_rocker`, `spring_bushing`, `bearing_sleeve`, `rod_spacer`).
* **Print Files & Orientation:**
  * [`cad/stl/base_spacer.stl`](cad/stl/base_spacer.stl): Upright (`Z = 6` flat on bed); light tree support only under `Z = 33.7` Upshift tray and `Z = 49` rear switch block.
  * [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl): Flat on side (`X = ±4.9`), minimal support under cam wings (V-cam nose spans cleanly between `4844N132` plates).
  * [`cad/stl/cam_cradle.stl`](cad/stl/cam_cradle.stl): Upright (`Z = 14` rail bottoms flat on bed), minimal support under `Y = 94..100` saddle lip overhang & rocker pivot boss.
  * [`cad/stl/cam_rocker.stl`](cad/stl/cam_rocker.stl): Flat on fork side (`X = ±8.8` down on bed) — zero supports! (`10.60 mm` clear fork pocket fits `2× 7804K113` + `2× 0.28 mm` inner-race shims).
  * [`cad/stl/gate.stl`](cad/stl/gate.stl): Upside-down (`Z = 108` top face flat on bed), zero/minimal supports.
  * [`cad/stl/collar.stl`](cad/stl/collar.stl): Upside-down (`Z = 132` flange flat on bed), zero supports.
  * [`cad/stl/knob.stl`](cad/stl/knob.stl): Bottom face (`Z = 146`) flat on bed, zero supports.
  * [`cad/stl/pico_mount.stl`](cad/stl/pico_mount.stl): Backplate (`Y = -59`) flat on bed, zero supports.
  * [`cad/stl/spring_bushing.stl`](cad/stl/spring_bushing.stl): Flange face (`Y = 92.5`) flat on bed, zero supports (`0.5 mm` eccentric `+Z` bore).
  * [`cad/stl/bearing_sleeve.stl`](cad/stl/bearing_sleeve.stl): Split to Objects in slicer and click "Lay flat on face" — contains `2×` main pivot `8→6 mm` sleeves (zero supports).
  * [`cad/stl/rod_spacer.stl`](cad/stl/rod_spacer.stl): Split to Objects in slicer and lay flat — contains `2×` `Ø11.5 × 0.46 mm` rod-end washers + `2×` `Ø8.5 × 0.28 mm` `7804K113` inner-race clamp shims (`4` distinct parts, zero supports).

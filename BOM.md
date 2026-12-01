# Ordered Bill of Materials — Sequential Sim Shifter v6.2 (All-Metal Hard Stops + STEP-Verified Edition)

Locked to the **exact 11-line McMaster-Carr order** placed for Prototype #1, audited directly against McMaster's official `ISO-10303-21` `.STEP` CAD models in [`cad/vendor/`](file:///repos/shifter-design/cad/vendor/).

---

## 1. Ordered McMaster-Carr Hardware (`11` Lines)

| Line | Qty | UOM | McMaster SKU | Exact Ordered Description | Where Used in `v6.2` |
| --- | --- | --- | --- | --- | --- |
| 1 | 2 | Each | **5537T951** | T-Slotted Framing, Silver Surface Bracket, 6-1/8" Long, 40mm Single Rail | Side cheeks (`includes 8x M8x16 screws + 8x drop-in M8 T-nuts FREE`) |
| 2 | 1 | Each | **47065T259** | T-Slotted Framing, Silver Surface Bracket, 4" Long For 1" High Single Rail | Moving spine (`uses ALL 4x included 1/4"-20 x 1/2" screws`: `2x` @ `Y = ±12.7 mm` spine clamp + **`2x` @ `Y = ±46.2 mm` Adjustable Steel Hard Stops!**) |
| 3 | 2 | Each | **9573K32** | Blue Chrome-Silicon Steel Die Spring For 3/4" Hole Diameter, 1.5" Long | Medium (`200 lbf/in`) GT3 centering springs (`Y = ±29.0 mm`) |
| 4 | 2 | Each | **9584K32** | Red Chrome-Silicon Steel Die Spring For 3/4" Hole Diameter, 1.5" Long | Heavy (`320 lbf/in`) Rally centering springs (`30-sec swap or 1-Blue/1-Red mix`) |
| 5 | 2 | Each | **7779K62** | Miniature Snap-Acting Switch, Roller Lever Actuator, Quick-Disconnect Terminals, 15A @250Vac | Omron `V15G51C25` `SW_UP` & `SW_DOWN` @ `Y = ±58.6 mm` (`uncrushable R = 61.65 mm constant-dwell cam!`) |
| 6 | 1 | Each | **3408A87** | Slotted 440C Stainless Steel Ball-Nose Spring Plunger With Steel Body, 5/8"-11 Size, 7-50 Lb. Force, Without Thread Lock | Adjustable heavy detent ball plunger (`Ø3/8"` 440C ball) |
| 7 | 1 | Each | **4830K138** | Standard-Wall 304/304L Stainless Steel Pipe Nipple, Threaded On Both Ends, 1/4 Npt, 6" Long | Hollow `Ø13.72 mm` OD / `Ø9.25 mm` ID stick shaft & button wire conduit |
| 8 | 1 | Pack of 10 | **94846A213** | Medium-Strength Steel Thin-Profile Hex Nut, Grade 5, 5/8"-11 Thread Size | Uses `2x`: `1x` captive in `lever_core.stl` + `1x` preload locknut underneath |
| 9 | 1 | Pack of 100 | **98023A114** | Zinc-Yellow-Chromate Plated SAE Grade 8 Steel Washer For Number 10 Screw Size, 0.220" Id, 0.500" Od | Uses `3x`: snap into curved `R = 56 mm` pockets in `detent_cassette.stl` |
| 10 | 1 | Pack of 100 | **95615A120** | Medium-Strength Steel Nylon-Insert Locknut, Grade 5, Zinc-Plated, 1/4"-20 Thread Size | Uses **`5x`**: `1x` Main Pivot + `2x` captive in `lever_core` + **`2x` captive in `base_tray` hard-stop pedestals!** |
| 11 | 1 | Pack of 25 | **91257A553** | Zinc Yellow-Chromate Plated Steel Hex Head Screw, Grade 8, 1/4"-20 Thread, 2-3/4" Long, Partially Threaded | Uses `1x`: continuous Main Pivot Axle (`smooth 2.00" unthreaded bearing shaft!`) |

---

## 2. Remaining Small Shop Items (`From Home / Bench Stock`)

- **`2x` `608-2RS` Bearings** (`8 x 22 x 7 mm`) → press into [`lever_core.stl`](file:///repos/shifter-design/cad/stl/lever_core.stl)
- **`2x` `1/4"` Flat Washers** → outside of `5537T951`'s `Ø9.0 mm` pivot holes under the `91257A553` bolt head & `95615A120` locknut
- **`6x` `M8` (or `5/16"`) Flat Washers** → under the `6x` free `M8x16` rig bolts included with `5537T951`
- **`9x` `M3` (or `#4-40`) Screws + Hex Nuts:**
  - `4x` `M3 x 12mm` (`or #4-40 x 1/2"`) → holds [`case_sleeve.stl`](file:///repos/shifter-design/cad/stl/case_sleeve.stl) at `Y = ±31 mm`
  - `4x` `M3 x 16mm` (`or #4-40 x 5/8"`) → mounts both `7779K62` switches
  - `1x` `M3 x 20mm` (`or #4-40 x 3/4"`) → pinches the `1/4" NPT` shaft collar
- **`1x` `Raspberry Pi Pico` + `20–22 AWG` Stranded Wire + `1x` Momentary Top Button** (`btn_mount_d = 19.0 / 16.0 / 12.0` on line `25` of [`sequential_shifter.scad`](file:///repos/shifter-design/cad/sequential_shifter.scad#L25))

---

## 3. Printable STL Files (`6` Parts — All `0` Non-Manifold Edges)

1. [`cad/stl/case_sleeve.stl`](file:///repos/shifter-design/cad/stl/case_sleeve.stl) (`1x`) — **Flip `180°` upside-down** on flat roof (**0 supports**, CF-PLA `4` walls, `35%` gyroid)
2. [`cad/stl/base_tray.stl`](file:///repos/shifter-design/cad/stl/base_tray.stl) (`1x`) — Upright (CF-PLA `4` walls, `40%` gyroid, snug build-plate support inside `7.35 mm` front cassette tunnel)
3. [`cad/stl/lever_core.stl`](file:///repos/shifter-design/cad/stl/lever_core.stl) (`1x`) — Upright (CF-PLA `5` walls, `80%` infill, build-plate support under cheeks & `-X` striker wings)
4. [`cad/stl/detent_cassette.stl`](file:///repos/shifter-design/cad/stl/detent_cassette.stl) (`1x`) — Upright (CF-PLA `5` walls, `80%` infill, build-plate support under bottom `Slot-8` key)
5. [`cad/stl/bearing_sleeve.stl`](file:///repos/shifter-design/cad/stl/bearing_sleeve.stl) (`1x` = `2` sleeves) — Split to objects, flat on bed (**0 supports**, `100%` concentric)
6. [`cad/stl/knob.stl`](file:///repos/shifter-design/cad/stl/knob.stl) (`1x`) — Upright (**0 supports**, `0.16–0.20 mm` layers; CF-PLA or weighted Copper HTPLA)

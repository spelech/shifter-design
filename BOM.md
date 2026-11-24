# Lean 3-Store Budget Bill of Materials — Sequential Sim Shifter v6.0 (Enclosed Motorsport Case Sleeve Edition)

Cuts out-of-pocket cost **roughly in half (`~$74–$84` total across all stores vs. `$165+` all-McMaster)** by reserving **McMaster-Carr strictly for the `3` precision industrial parts that Amazon & Home Depot do not carry**, moving standard electronics/pipe/springs to **Amazon Prime**, and buying single loose SAE fasteners from **Home Depot / Ace Hardware** specialty drawers instead of `$10–$15` bulk boxes of 100.

---

## 1. McMaster-Carr — ONLY Specialty Industrial Items (`3` Must-Have Lines: `~$42–$49`)

Paste into **`https://www.mcmaster.com/orders/`** → **`"Paste part numbers and quantities"`** → press **`Tab` then `Enter`**:

```text
5537T951 2
47065T259 1
8686A24 1
```

> [!TIP]
> **Save another `~$8` on the Ball Plunger:** After pasting `8686A24 1` (`316` Stainless `5/8"-11` `7–50 lb` Ball Plunger), if you want the cheaper **Black-Oxide Alloy Steel** version (`same 5/8"-11 thread, Ø3/8" 440C hardened ball, 7–50 lb heavy spring`), click `8686A24` to open its catalog family and select the **Steel (`Black-Oxide`) Heavy `7–50 lbs`** row right above Stainless!

| Qty | McMaster SKU | Specialty Component | Why McMaster Is Worth It Here | Est. Total |
| :---: | :---: | :--- | :--- | :---: |
| `2` | **`5537T951`** | `40 mm` Framing **4-Hole Anodized Wall** (`156 × 36 × 6.0 mm`) | Heavy `6.0 mm` anodized bars (Amazon `4040` plates are thin `4 mm × 120 mm`), **AND includes `8× M8×16` screws + `8×` drop-in `M8` T-nuts FREE** (`saves ~$12` on Amazon!). | `~$22.80` |
| `1` | **`47065T259`** | `10 Series` **4-Hole Anodized Spine** (`1" × 4" × 3/16"`) | Precision clear-anodized `6105-T5` striker & spring spine (**also includes `4×` `1/4"-20` button-head screws FREE** in the pack!). | `~$9.50` |
| `1` | **`8686A24`** *(or Steel equiv.)* | **`5/8"-11` Heavy `7–50 lbf` Ball Plunger** (`Ø3/8"` ball, `0.98"` L) | True industrial heavy detent plunger; neither Amazon nor Home Depot stocks `50 lbf` `5/8"-11` ball plungers. | `~$10–$17` |

*(Optional 4th McMaster line ONLY if you prefer US Chrome-Silicon springs over Amazon's `$7.99` 4-pack: **`9573K32 2`** [`$12.82`, Blue `200 lb/in`] or **`9584K32 2`** [`$12.52`, Red `310 lb/in`]. `v6.0`'s universal `Ø20.6 mm` spring cups fit BOTH Amazon and McMaster springs!)*

---

## 2. Amazon Prime (or Shop Stock) — Commodity Pipe, Springs & Switches (`~$20–$27` w/ Free Shipping)

*(Skip any item you already have in your shop—e.g., buttons, `Pi Pico`, or `20–22 AWG` wire!)*

| Qty | Amazon Search Term / Exact Spec | Est. Price | Notes & Fitment in `v6.0` |
| :---: | :--- | :---: | :--- |
| `1` | **`1/4" NPT x 6" 304 Stainless Steel Pipe Nipple Schedule 40`** *(or Home Depot plumbing aisle `1/4" × 6"` brass/stainless nipple)* | `~$5.99` | Exact `0.540"` (`13.72 mm`) OD × `0.364"` (`9.25 mm`) smooth ID; threads straight into `lever_core.stl` & `knob.stl` (`~40%` cheaper than McMaster + free Prime shipping). |
| `1 pk` | **`20mm OD x 10mm ID x 38mm (or 40mm) Blue Mold Die Spring`** *(ISO 10243 Medium Load; grab a Blue + Red assortment if tuning!)* | `~$7.49` *(4-pack)* | `base_tray.stl` now features **universal `Ø20.6 mm` × `Ø9.3 mm` mandrel cups** that accept both `20×10mm` Amazon ISO die springs AND `18.5×9.8mm` McMaster `9573K32`! |
| `1 pk` | **`Omron V-156-1C25 Micro Switch Roller Lever`** *(or `V-156-1C25` compatible SPDT roller microswitches)* | `~$6.99` *(6–10 pk)* | Uses `2×` (`SW_UP` & `SW_DOWN`) + leaves `4–8` spares (`vs. $15+ for 2 switches on McMaster`). |
| `1` | **`19mm Momentary Push Button Switch Waterproof Stainless`** *(or use your existing **`12mm / 16mm / 19mm`** shop button!)* | `$0` *(shop)* or `~$6.99` | **Verify "Momentary" (not Latching)!** Set `btn_mount_d = 19.0` (`12.0 / 16.0 / 19.0 / 22.0`) at line `28` of [`sequential_shifter.scad`](file:///home/steve/.t3/projects/shifter-design/cad/sequential_shifter.scad#L28). |

---

## 3. Home Depot / Ace Hardware — Loose Fastener Drawers (`~$7.50` Total — Buy Exact Pieces!)

*(Remember: **`8× M8×16` rig screws + `8×` `M8` T-nuts come FREE** with `5537T951`, and **`4×` `1/4"-20` button-head screws come FREE** with `47065T259`!)*

| Pieces Needed | Loose Hardware Drawer Item | Est. Cost | Where It Goes in `v6.0` |
| :---: | :--- | :---: | :--- |
| **`3` pcs** | **`#10` SAE Grade-8 Yellow-Zinc Thru-Hardened Flat Washers** *(verify **`1/2"` [`12.7 mm`] OD** × `7/32"` ID — NOT `#10 USS` `9/16"` OD!)* | `~$0.75` | Snap into the `3` curved `R = 56.0 mm` seats in [`detent_cassette.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/detent_cassette.stl) (`-12.94°, 0°, +12.94°`). |
| **`2` pcs** | **`5/8"-11` Grade-8 Hex Jam Nuts** *(or standard hex nuts, `15/16"` wrench)* | `~$1.30` | `1×` captive inside `lever_core.stl` + `1×` locks `8686A24` ball-plunger preload underneath. |
| **`1` pc + `3` nuts** | **`1/4"-20 × 2-1/2"` Socket-Head Cap Screw** + **`3×` `1/4"-20` Nylon Locknuts** | `~$2.25` | Continuous Main Pivot Axle (`1×` `2-1/2"` SHCS + `1×` locknut) + `2×` locknuts for the free `1/4"-20` spine screws from `47065T259`! |
| **`6` pcs** | **`5/16"` SAE (or `M8`) Flat Washers** (`~1.6 mm` thick) | `~$0.90` | Under the `6×` free `M8 × 16` Sim-Lab rig screws (`exact 8.4 mm slot depth`). |
| **`9` pcs + `9` nuts** | **`#4-40` (or `M3`) Screws**: `4× 1/2"` (`case_sleeve`), `4× 5/8"` (`SW_UP`/`SW_DOWN`), `1× 3/4"` (`shaft pinch`) + **`9×` Hex Nuts** | `~$2.50` | Merging `pico_mount` into `base_tray` & `gate` into `case_sleeve` cut `4` fasteners out of the build! |

---

## 4. Recommended 3D Print Settings (`v6.0` — Only `6` Printable STL Files!)

1. [`cad/stl/case_sleeve.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/case_sleeve.stl) (`1×` — **NEW Enclosed Motorsport Case & Gate Shroud**): **Flip `180°` upside-down** (`flat Z = 93.50 mm` top roof on build plate — **100% ZERO supports!** `35%` gyroid infill, `4` perimeters; recessed `-` / `+` shift chevrons print cleanly on the bed!).
2. [`cad/stl/base_tray.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/base_tray.stl) (`1×` — **Unified Base + Captive `20 AWG` Raceways + Integrated `Pi Pico` Cradle**): Upright (`Z = 0.04` flat on bed; minimal snug support inside `7.35 mm` front cassette tunnel; `40%` gyroid, `4` perimeters).
3. [`cad/stl/detent_cassette.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/detent_cassette.stl) (`1×`): Upright w/ build-plate support under the `3.8 mm` bottom `Slot-8` key (`80%` infill, `5` perimeters; slides straight out through the front portal of `case_sleeve.stl`!).
4. [`cad/stl/lever_core.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/lever_core.stl) (`1×`): Upright w/ build-plate support under side cheeks (`80%` infill, `5` perimeters).
5. [`cad/stl/knob.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/knob.stl) (`1×`): Upright (`Z = 156.0` bottom on bed, `0.16–0.20 mm` layer height for crisp helical `1/4"-18 NPT` & `M19×1.0` threads — **zero supports!**).
6. [`cad/stl/bearing_sleeve.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/bearing_sleeve.stl) (`1×` = `2` stepped sleeves): Split to objects, `Ø11.6 mm` flange flat on bed — **zero supports!**

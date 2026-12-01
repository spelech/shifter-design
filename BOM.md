# Bill of Materials — Sequential Sim Shifter v6.4 (Public McMaster-Carr MSRP)

Audited directly against McMaster-Carr's official `ISO-10303-21` `.STEP` CAD solids in [`cad/vendor/`](cad/vendor/) and verified across `23` 3D Boolean fit/insertion-sweep checks + structural safety-factor analysis. All prices listed below are **standard public McMaster-Carr catalog MSRP**.

> [!TIP]
> **Two Ways to Order (`$84.88` Core Specialty Kit vs. `$134.11` All-Bulk-Pack Kit):**
> - **Lean Specialty Kit (`$84.88` McMaster MSRP + `~$5` local hardware drawer):** Order the `8` specialty industrial SKUs (`Lines 1–3, 5–9`) from McMaster-Carr and grab the `11` individual standard SAE fasteners (`2x 5/8"-11` thin jam nuts, `3x #10` SAE Grade-8 washers, `5x 1/4"-20` nylocs, and `1x 1/4"-20 x 2-3/4"` bolt) from a local hardware store instead of buying bulk `25–100` packs.
> - **1-Box Complete McMaster Kit (`$134.11` MSRP):** Order all `13` lines below (includes both Blue `200 lbf/in` and Red `320 lbf/in` spring sets plus full `10–100 pc` fastener packs).

---

## 1. Core Specialty Industrial Hardware (`Lines 1–9`)

> [!IMPORTANT]
> **Exact Shoulder Screw Length Note (`91259A617`):**
> Order **`91259A617` (`3/8"` Shoulder Dia x `3/8"` Shoulder Length, `$3.38` MSRP ea)** rather than longer `1/2"` (`91259A619`) or `3/4"` (`91259A622`) shoulder screws. Because the front spring cup bridges over the `Z = 0..7.35 mm` pull-out detent cassette tunnel (`Z_head_bot = 9.05 mm`), `91259A617` (`28.58 mm` OAL) reaches `Z = 37.63 mm`—giving **`+2.70 mm` positive air clearance** below the tilting `47065T259` aluminum spine at full `±13.60°` slam throw.

| Line | Qty | UOM | McMaster SKU | STEP-Verified Description | Unit MSRP | Line MSRP | Where Used in `v6.4` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2 | Each | **5537T951** | T-Slotted Framing, Silver Surface Bracket, 6-1/8" Long, 40mm Single Rail | $11.40 | $22.80 | Side cheeks (`includes 8x M8x16 button-head screws + 8x drop-in M8 T-nuts FREE`) |
| 2 | 1 | Each | **47065T259** | T-Slotted Framing, Silver Surface Bracket, 4" Long For 1" High Single Rail | $13.70 | $13.70 | Moving spine (`uses ALL 4x included 1/4"-20 x 1/2" screws`: `2x` clamp + `2x` Steel Hard Stops) |
| 3 | 2 | Each | **9573K32** | Blue Chrome-Silicon Steel Die Spring For 3/4" Hole Diameter, 1.5" Long | $6.41 | $12.82 | Medium (`200 lbf/in`) GT3 centering springs (`Y = ±29.0 mm`) |
| 4 | 2 | Each | **9584K32** | Red Chrome-Silicon Steel Die Spring For 3/4" Hole Diameter, 1.5" Long *(Optional)* | $6.26 | $12.52 | Heavy (`320 lbf/in`) Rally tuning springs (`or 1-Blue / 1-Red mix`) |
| 5 | 2 | Each | **7779K62** | Miniature Snap-Acting Switch, Roller Lever Actuator, Quick-Disconnect, 15A | $2.96 | $5.92 | Omron `V15G51C25` `SW_UP` & `SW_DOWN` (`uncrushable R = 61.65 mm constant-dwell cam`) |
| 6 | 1 | Each | **3408A87** | Slotted 440C Stainless Ball-Nose Spring Plunger, Steel Body, 5/8"-11, 7–50 lb | $9.96 | $9.96 | Heavy adjustable detent plunger (`Ø3/8"` 440C ball, no threadlocker) |
| 7 | 1 | Each | **4830K138** | Standard-Wall 304/304L Stainless Pipe Nipple, Threaded Both Ends, 1/4 NPT, 6" | $8.58 | $8.58 | Hollow `Ø13.72 mm` OD / `Ø9.25 mm` ID stick & internal button wire conduit |
| 8 | 2 | Each | **50785K92** | High-Pressure Machined Brass Hex Straight Coupling, `1/4" NPTF` Female (`5/8"` [`15.88 mm`] catalog .. `16.51 mm` STEP AF x `22.35 mm` L) | $2.17 | $4.34 | `1x` pressed into `lever_core` + `1x` inside zero-twist axial `knob` socket *(crush ribs fit `15.88–16.55 mm` AF lots)* |
| 9 | 2 | Each | **91259A617** | Black-Oxide `140 ksi` Alloy Steel Shoulder Screw, **`3/8"` (`9.53 mm`) Shoulder x `3/8"` (`9.53 mm`) Long**, `5/16"-18` Tip (`28.58 mm` OAL) | $3.38 | $6.76 | Drops head-first into `base_tray` spring cups (`Ø14.85 mm` clearance seat); hardened steel spring seat & coil guide |
| | | | | **Specialty McMaster Subtotal (`8` Mandatory SKUs / `9` w/ Optional Red Springs)** | | **$84.88** | *(**$97.40** MSRP including optional Red spring set)* |

---

## 2. Standard SAE Grade-5 / Grade-8 Fasteners (`McMaster Bulk Packs or ~$5 Local Hardware Drawer`)

| Line | Qty | UOM | McMaster SKU | Description | Pack MSRP | Where Used in `v6.4` |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 1 | Pack of 10 | **94846A213** | Medium-Strength Steel Thin-Profile Hex Nut, Grade 5, 5/8"-11 | $4.67 | Uses `2x` on `3408A87`: `1x` captive load nut in `lever_core` + `1x` jam nut below (`8` spares) |
| 11 | 1 | Pack of 100 | **98023A114** | Zinc-Yellow SAE Grade 8 Steel Washer For #10 Screw (`0.220" ID, 0.500" OD`) | $11.26 | Uses `3x` in curved `R = 56 mm` `detent_cassette` pockets (`97` spares) |
| 12 | 1 | Pack of 100 | **95615A120** | Medium-Strength Steel Nylon-Insert Locknut, Grade 5, 1/4"-20 | $7.46 | Uses `5x`: `1x` Main Pivot + `2x` spine clamp + `2x` hard-stop pedestals (`95` spares) |
| 13 | 1 | Pack of 25 | **91257A553** | Zinc-Yellow Steel Hex Head Screw, Grade 8, 1/4"-20 x 2-3/4", Partially Threaded | $13.32 | Uses `1x`: Main Pivot Axle (`smooth 2.00" unthreaded bearing shaft`, `24` spares) |
| | | | | **Complete 13-Line All-McMaster Total (`Lines 1–13` MSRP)** | **$134.11** | *(All bulk fastener packs + both spring sets included)* |

---

## 3. Bench-Stock Small Items

- **`2x` `608-2RS` Bearings** (`8 x 22 x 7 mm`) → press into [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl)
- **`9x` `M3` (`or #4-40`) Screws + Hex Nuts:**
  - `4x` `M3 x 16 mm` → mounts both `7779K62` Omron switches
  - `4x` `M3 x 12 mm` → secures [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) at `Y = ±29.0 mm`
  - `1x` `M3 x 8–10 mm` → rear axial lock screw on [`cad/stl/knob.stl`](cad/stl/knob.stl) bearing onto a flat of the upper `50785K92` brass coupling
- **`1x` `Raspberry Pi Pico` + `20–22 AWG` Stranded Wire + `1x` Momentary Top Button**

---

## 4. Printable STL Files (`6` Rigid CF-PLA Parts + `2` Optional TPU Parts — All `0` Non-Manifold Edges)

1. [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) (`1x`) — Flip `180°` upside-down on flat roof (**`0` supports**, `20.8 mm` gate slot frames the exposed gold `50785K92` brass hex)
2. [`cad/stl/base_tray.stl`](cad/stl/base_tray.stl) (`1x`) — Upright (`Ø14.85 mm` drop-in steel shoulder-pin seats + `Ø20.80 mm` spring cups + `45°` gusseted cassette-tunnel ceiling)
3. [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) (`1x`) — Upright (`16.80 mm` AF hex pocket w/ `6x` `15.92 mm` AF crush ribs for `15.88–16.55 mm` brass lots + `R = 61.65 mm` switch cams)
4. [`cad/stl/detent_cassette.stl`](cad/stl/detent_cassette.stl) (`1x`) — Upright (`3x #10` Grade-8 washer pockets)
5. [`cad/stl/bearing_sleeve.stl`](cad/stl/bearing_sleeve.stl) (`1x` = `2` sleeves) — Flat on bed (**`0` supports**, `100%` concentric)
6. [`cad/stl/knob.stl`](cad/stl/knob.stl) (`1x`) — Upright (**`0` supports**, zero-wire-twist `16.85 mm` AF hex chimney w/ `6x` `16.02 mm` AF crush ribs + `M3` lock screw + `45°` hourglass stop-cone)
7. [`cad/stl/tpu_stop_caps_95a.stl`](cad/stl/tpu_stop_caps_95a.stl) *(Optional, Black `95A` TPU)* — Flat on bed (**`0` supports**)
8. [`cad/stl/tpu_spring_shims_85a.stl`](cad/stl/tpu_spring_shims_85a.stl) *(Optional, Clear `85A` NinjaFlex)* — Flat on bed (**`0` supports**, `Ø9.90 mm` ID slips freely over `91259A617` `3/8"` steel shoulder)

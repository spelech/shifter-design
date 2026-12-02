# Bill of Materials — Sequential Sim Shifter

Every critical load-bearing interface in this shifter uses standard off-the-shelf metal hardware verified against `ISO-10303-21` `.STEP` CAD models in [`cad/vendor/`](cad/vendor/). We list **McMaster-Carr** part numbers below for easy one-stop sourcing and CAD repeatability, though any equivalent standard hardware matching the listed dimensions works identically. All prices shown are **public McMaster-Carr catalog MSRP**.

> [!TIP]
> **Two Easy Ways to Source Hardware (`$84.88` Specialty Kit vs. `$134.11` 1-Box Kit):**
> - **Specialty Hardware Only (`$84.88` MSRP + `~$5` local fastener drawer):** Order the `8` specialty mechanical components (`Lines 1–3, 5–9`) from McMaster-Carr, and pick up the `11` individual standard SAE fasteners (`2x 5/8"-11` thin jam nuts, `3x #10` SAE Grade-8 washers, `5x 1/4"-20` nylon locknuts, and `1x 1/4"-20 x 2-3/4"` hex bolt) locally instead of buying bulk packs of `25–100`.
> - **1-Box Complete Order (`$134.11` MSRP):** Order all `13` lines together (includes both medium and heavy die-spring sets plus full fastener packs).

---

## 1. Core Mechanical & Electrical Hardware (`Lines 1–9`)

> [!IMPORTANT]
> **Spring Guide Shoulder Bolt Length (`3/8"` Diameter x `3/8"` Shoulder Length):**
> Be sure to select the **`3/8"` shoulder length (`28.58 mm` overall length)** rather than `1/2"` or `3/4"` shoulder bolts. Because the front spring cup bridges directly above the pull-out detent cassette tunnel, the `3/8" x 3/8"` bolt sits at `Z = 37.63 mm`—maintaining **`+2.70 mm` of air clearance** beneath the tilting aluminum rocker bar at full shift throw.

| Line | Component & Functional Role | Specification | Qty | UOM | McMaster Part # | Unit MSRP | Line MSRP |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Outer Side Frame Plates & Rig Mounts** *(includes 8x M8x16 screws & 8x M8 drop-in T-nuts)* | 40 mm T-Slotted Framing Silver Anodized Surface Bracket, `6-1/8"` L x `36 mm` W x `6 mm` T | 2 | Each | **5537T951** | $11.40 | $22.80 |
| 2 | **Moving Rocker Spine** *(uses 2x included 1/4"-20 screws for clamp + 2x as Steel Hard Stops)* | 1" Series T-Slotted Framing Silver Anodized Bracket, `4"` L x `7/8"` W x `3/16"` T | 1 | Each | **47065T259** | $13.70 | $13.70 |
| 3 | **Medium Centering Die Springs (GT3 Feel)** | Blue Chrome-Silicon Steel Compression Die Spring, `3/4"` Hole (`1.5"` L, `200 lbf/in`) | 2 | Each | **9573K32** | $6.41 | $12.82 |
| 4 | **Heavy Centering Die Springs (Rally Feel · Optional)** | Red Chrome-Silicon Steel Compression Die Spring, `3/4"` Hole (`1.5"` L, `320 lbf/in`) | 2 | Each | **9584K32** | $6.26 | $12.52 |
| 5 | **Upshift & Downshift Snap-Action Switches** | Miniature Roller-Lever Microswitch, `.187"` Quick-Disconnect Terminals, `15A` | 2 | Each | **7779K62** | $2.96 | $5.92 |
| 6 | **Adjustable Tactile Detent Ball Plunger** | Slotted `440C` Stainless Ball-Nose Spring Plunger, `5/8"-11` Thread, `7–50 lbf` (no threadlock) | 1 | Each | **3408A87** | $9.96 | $9.96 |
| 7 | **Hollow Shift Lever & Internal Wire Conduit** | Standard-Wall `304/304L` Stainless Pipe Nipple, `1/4" NPT` Both Ends x `6"` Long | 1 | Each | **4830K138** | $8.58 | $8.58 |
| 8 | **All-Metal Shaft & Zero-Twist Knob Couplings** | Machined Brass Hex Straight Coupling, `1/4" NPTF` Female (`5/8"` Hex, `7/8"` Long) | 2 | Each | **50785K92** | $2.17 | $4.34 |
| 9 | **Hardened Spring Seats & Internal Coil Guides** | Black-Oxide `140 ksi` Alloy-Steel Shoulder Screw, `3/8"` Dia x `3/8"` Shoulder (`5/16"-18` tip) | 2 | Each | **91259A617** | $3.38 | $6.76 |
| | **Specialty Hardware Subtotal** | *(`8` mandatory SKUs = **$84.88** · `9` SKUs w/ optional heavy springs = **$97.40**)* | | | | | **$84.88** |

---

## 2. Standard SAE Grade-5 / Grade-8 Fasteners (`Local Hardware Drawer or McMaster Packs`)

| Line | Component & Functional Role | Specification | Pieces Used | McMaster Pack | McMaster Part # | Pack MSRP |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | **Detent Plunger Load & Preload Jam Nuts** | Grade-5 Steel Thin Hex Jam Nut, `5/8"-11` (`3/8"` high) | `2` pcs | Pack of 10 | **94846A213** | $4.67 |
| 11 | **Curved Detent Cassette Pocket Inserts** | `#10` SAE Thru-Hardened Grade-8 Flat Washer (`0.220"` ID x `0.500"` OD) | `3` pcs | Pack of 100 | **98023A114** | $11.26 |
| 12 | **Pivot, Rocker Clamp & Hard-Stop Locknuts** | Grade-5 Zinc-Plated Nylon-Insert Locknut, `1/4"-20` | `5` pcs | Pack of 100 | **95615A120** | $7.46 |
| 13 | **Smooth-Shank Main Pivot Axle Bolt** | Grade-8 Partially Threaded Hex Bolt, `1/4"-20 x 2-3/4"` (`2.00"` smooth grip) | `1` pc | Pack of 25 | **91257A553** | $13.32 |
| | **Complete 13-Line All-McMaster Total** | *(All bulk packs + both spring sets included)* | | | | **$134.11** |

---

## 3. Bench-Stock Small Items

- **`2x` `608-2RS` Ball Bearings** (`8 x 22 x 7 mm` standard skate bearings) → main pivot bearings pressed into [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl)
- **`2x` `1/4"` Flat Washers + `6x` `M8` (`or 5/16"`) Flat Washers** → under main pivot bolt/nut and `40x80` rig mounting screws
- **`9x` `M3` (`or #4-40`) Screws + Hex Nuts:**
  - `4x` `M3 x 16 mm` → mounts both roller-lever microswitches
  - `4x` `M3 x 12 mm` → secures the outer [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) enclosure
  - `1x` `M3 x 8–10 mm` → rear lock screw securing [`cad/stl/knob.stl`](cad/stl/knob.stl) onto the upper brass hex coupling
- **`1x` `Raspberry Pi Pico` + `20–22 AWG` Stranded Wire + `1x` Momentary Pushbutton** (`19 mm` default, configurable for `12 / 16 / 19 / 22 mm` in OpenSCAD)

---

## 4. Printable STL Files (`6` Rigid CF-PLA Housings + `2` Optional TPU Dampers)

1. [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) (`1x`) — Flip `180°` upside-down on flat roof (**`0` supports**)
2. [`cad/stl/base_tray.stl`](cad/stl/base_tray.stl) (`1x`) — Upright (die-spring cups, hard-stop pedestals, switch mounts & rear Pi Pico cradle)
3. [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) (`1x`) — Upright (bearing hub, crush-rib brass coupling turret & constant-dwell switch cams)
4. [`cad/stl/detent_cassette.stl`](cad/stl/detent_cassette.stl) (`1x`) — Upright (front pull-out curved `R = 56 mm` 3-washer detent carrier)
5. [`cad/stl/bearing_sleeve.stl`](cad/stl/bearing_sleeve.stl) (`1x` = `2` sleeves) — Flat on bed (**`0` supports**, concentric inner-race pivot spacers)
6. [`cad/stl/knob.stl`](cad/stl/knob.stl) (`1x`) — Upright (**`0` supports**, zero-wire-twist axial hex chimney & top thumb-button bezel)
7. [`cad/stl/tpu_stop_caps_95a.stl`](cad/stl/tpu_stop_caps_95a.stl) *(Optional, Black `95A` TPU)* — Flat on bed (**`0` supports**, damped stop caps)
8. [`cad/stl/tpu_spring_shims_85a.stl`](cad/stl/tpu_spring_shims_85a.stl) *(Optional, Clear `85A` NinjaFlex)* — Flat on bed (**`0` supports**, anti-ring spring isolators)

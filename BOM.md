# Bill of Materials — Sequential Sim Shifter

Every critical load-bearing interface in this shifter uses standard off-the-shelf metal hardware verified against `ISO-10303-21` `.STEP` CAD models in [`cad/vendor/`](cad/vendor/). We list **McMaster-Carr** part numbers below for easy one-stop sourcing and CAD repeatability, though any equivalent standard hardware matching the listed dimensions works identically. All prices shown are **public McMaster-Carr catalog MSRP**.

> [!TIP]
> **Two Easy Ways to Source Hardware:**
> - **Core Specialty Hardware (`11` McMaster SKUs · `$100.89` MSRP + local fastener drawer):** Order the `11` specialty mechanical components (`Lines 1–3, 5–12`, including the `5/16" × 2"` shoulder pivot screw, `2x` flanged bronze bushings, and `2x` `3 × 24 mm` hardened `416` stainless detent dowel pins) from McMaster-Carr, and pick up `10` individual SAE fasteners locally.
> - **1-Box All Bulk Packs (`16` McMaster SKUs · `$140.84` MSRP):** Includes all `12` specialty SKUs (both medium and heavy die springs), `2` SAE bulk fastener packs, **`7820K11`** 90° flag spades, and **`7618K614`** bolt-down touch-safe Euro terminal strip (`0` magnets, `0` CA glue needed!).

---

## 1. Core Mechanical & Electrical Hardware (`Lines 1–12`)

> [!IMPORTANT]
> **Precision Pivot Hardware (`5/16"` Ground Shoulder Screw + Flanged Sintered Bronze Bushings):**
> The `5/16" × 2"` alloy-steel shoulder screw (`91259A591`) stops `1.20 mm` inside the `52.00 mm` outer aluminum side-plate span, so tightening the `1/4"-20` locknut clamps the axle rigidly between the side plates without ever pinching the moving rocker. The `2x` oil-embedded bronze flanged sleeve bearings (`6338K453`) seat cleanly into `lever_core.stl` by hand or bolt-draw—**no mechanical press required**.

| Line | Component & Functional Role | Specification | Qty | UOM | McMaster Part # | Unit MSRP | Line MSRP |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Outer Side Frame Plates & Rig Mounts** *(includes 8x M8x16 screws & 8x M8 drop-in T-nuts)* | 40 mm T-Slotted Framing Silver Anodized Surface Bracket, `6-1/8"` L x `36 mm` W x `6 mm` T | 2 | Each | **5537T951** | $11.40 | $22.80 |
| 2 | **Moving Rocker Spine** *(retained by `2x` outboard-offset `M3 x 16` SHCS + captive `M3` nuts at `Y=±39.75 mm` — `0` plastic threads)* | 1" Series T-Slotted Framing Silver Anodized Bracket, `4"` L x `7/8"` W x `3/16"` T | 1 | Each | **47065T259** | $13.70 | $13.70 |
| 3 | **Medium Centering Die Springs (GT3 Feel)** | Blue Chrome-Silicon Steel Compression Die Spring, `3/4"` Hole (`1.5"` L, `200 lbf/in`) | 2 | Each | **9573K32** | $6.41 | $12.82 |
| 4 | **Heavy Centering Die Springs (Rally Feel · Optional)** | Red Chrome-Silicon Steel Compression Die Spring, `3/4"` Hole (`1.5"` L, `320 lbf/in`) | 2 | Each | **9584K32** | $6.26 | $12.52 |
| 5 | **Upshift & Downshift Snap-Action Switches** | Miniature Roller-Lever Microswitch, `.187"` Quick-Disconnect Terminals, `15A` | 2 | Each | **7779K62** | $2.96 | $5.92 |
| 6 | **Adjustable Tactile Detent Ball Plunger** | Slotted `440C` Stainless Ball-Nose Spring Plunger, `5/8"-11` Thread, `7–50 lbf` (without threadlocker, option `3408A125`) | 1 | Each | **3408A87** | $9.96 | $9.96 |
| 7 | **Hollow Shift Lever & Internal Wire Conduit** | Standard-Wall `304/304L` Stainless Pipe Nipple, `1/4" NPT` Both Ends x `6"` Long | 1 | Each | **4830K138** | $8.58 | $8.58 |
| 8 | **All-Metal Captive Shaft & Knob Locknuts** *(1x captive in `lever_core` + 1x captive in `knob`, optional 3rd as knob clocking jam nut)* | High-Pressure Machined Brass Hex Pipe Locknut, `1/4" NPSL` Female (`7/8"` Hex, `1/4"` Thick) | 2 | Each | **50785K142** | $3.34 | $6.68 |
| 9 | **Hardened Internal-Spring Hard Stops & Coil Guides** | Black-Oxide `140 ksi` Alloy-Steel Shoulder Screw, `3/8"` Dia x `5/8"` Shoulder (`5/16"-18` tip, `1.375"` OAL) | 2 | Each | **91259A621** | $3.56 | $7.12 |
| 10 | **Precision Ground Main Pivot Axle** | Alloy-Steel Socket-Head Shoulder Screw, `5/16"` Dia x `2"` Shoulder (`1/4"-20` thread) | 1 | Each | **91259A591** | $3.59 | $3.59 |
| 11 | **Oil-Embedded Flanged Pivot Bushings** | SAE 841 Sintered Bronze Flanged Sleeve Bearing, `5/16"` ID x `7/16"` OD x `3/8"` L (`9/16"` x `1/16"` flange) | 2 | Each | **6338K453** | $1.66 | $3.32 |
| 12 | **Ground Stainless Detent Speed-Bump Pins** | Hardened `416` Stainless Steel Dowel Pin, `3 mm` Dia x `24 mm` L (`HRC 36`, smooth ground roll surface) | 2 | Each | **98380A133** | $3.20 | $6.40 |
| | **Specialty Hardware Subtotal** | *(`11` mandatory SKUs = **$100.89** · `12` SKUs w/ optional heavy springs = **$113.41**)* | | | | | **$100.89** |

---

## 2. Standard SAE Grade-5 Fasteners (`Local Hardware Drawer or McMaster Packs`)

| Line | Component & Functional Role | Specification | Pieces Used | McMaster Pack | McMaster Part # | Pack MSRP |
| --- | --- | --- | --- | --- | --- | --- |
| 13 | **Captive Detent Plunger Load Nut** | Grade-5 Steel Thin Hex Jam Nut, `5/8"-11` (`3/8"` high) — `1x` captive inside `lever_core` | `1` pc | Pack of 10 | **94846A213** | $4.67 |
| 14 | **Main Pivot Locknut** | Grade-5 Zinc-Plated Nylon-Insert Locknut, `1/4"-20` | `1` pc | Pack of 100 | **95615A120** | $7.46 |

---

## 2b. Optional Electrical & Prototyping Hardware (`Lines 15–16`)

| Line | Component & Functional Role | Specification | Qty | UOM | McMaster Part # | Unit MSRP | Line MSRP |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 15 | **Right-Angle Switch Disconnects (`7779K62`)** | Fully Insulated Nylon `90°` Flag Female Quick-Disconnect (`22–18 AWG`, `0.187" × 0.020"` tab) | 1 | Pack of 25 | **7820K11** | $12.64 | $12.64 |
| 16 | **Bolt-Down Touch-Safe Euro Terminal Strip** | Short-Resistant Screw-Clamp Terminal Block (`Molex M800-01-06-5-M1`, `6` Circuits, `8.0 mm` Pitch, `45.5 × 18.3 × 19.1 mm`, `22–12 AWG`, `M3` Wire-Protector Clamps) *(or cut `6` poles from `12`-circuit cut-to-length strip `7618K618`)* | 1 | Each | **7618K614** | $2.66 | $2.66 |
| | **Complete 16-Line 1-Box Order MSRP** | *(Mechanical kit `$125.54` + `2` optional electrical items `$15.30`)* | | | | | **$140.84** |

---

## 3. Bench-Stock Small Items (`100% Captive M3 Hex Nuts — Zero Self-Tapping, Zero Glue!`)

- **M3 Socket Head Cap Screws (`SHCS`) + Captive `M3` Hex Nuts (`23x` SHCS + `23x` Nuts total)** *(zero M2 hardware, zero magnets, zero CA glue, zero self-tapping into plastic, and zero zip-ties — every structural joint uses standard ISO 4762 M3 SHCS into an ISO 4032 captive hex nut)*:
  - `4x` `M3 x 14 mm` SHCS + `4x` `M3` hex nuts → mounts both Omron `7779K62` roller-lever microswitches into the flat-printed [`cad/stl/switch_mount_rear.stl`](cad/stl/switch_mount_rear.stl) & [`cad/stl/switch_mount_front.stl`](cad/stl/switch_mount_front.stl) cartridges (`0` overhangs, open-back hex recesses)
  - `4x` `M3 x 10 mm` SHCS + `4x` `M3` hex nuts *(Bolt-On Switch Cams)* → mounts [`cad/stl/switch_cam_rear.stl`](cad/stl/switch_cam_rear.stl) & [`cad/stl/switch_cam_front.stl`](cad/stl/switch_cam_front.stl) flush onto `lever_core.stl`'s `45°` V-ear seats (`flat` counterbore bearing shoulders, `-X` captive nuts in `lever_core`)
  - `2x` `M3 x 8 mm` SHCS + `2x` `M3` hex nuts → locks `switch_mount_rear.stl` and `switch_mount_front.stl` `17 mm` vertical dovetails into [`cad/stl/base_core.stl`](cad/stl/base_core.stl) (`0` inner-wall protrusion)
  - `2x` `M3 x 8 mm` SHCS + `2x` `M3` hex nuts *(2-Piece Modular Base)* → flush horizontal side-lock bolts securing [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl) into [`cad/stl/base_core.stl`](cad/stl/base_core.stl)'s front straight lap joint (recessed inside the slide-rail grooves)
  - `4x` `M3 x 10 mm` SHCS + `4x` `M3` hex nuts *(2-Piece Slide-In Bolted Clamshell)* → semi-flush horizontal rail-lock bolts securing [`cad/stl/case_rear.stl`](cad/stl/case_rear.stl) & [`cad/stl/case_front.stl`](cad/stl/case_front.stl) onto the `±X` horizontal slide rails (`0` hinges, `0` magnets!)
  - `1x` `M3 x 10 mm` SHCS + `1x` `M3` hex nut *(Non-Conductive Pi Pico Retention Bar)* → bolts [`cad/stl/pico_keeper.stl`](cad/stl/pico_keeper.stl) horizontally along `Y` into `base_electronics`'s raised back-wall tab & captive `M3` nut (`X = 0, Z = 36.5 mm`, `5.0 mm` above Pico, `98%` nut engagement, bottom tang seats in center blind floor slot!)
  - `2x` `M3 x 22 mm` SHCS + `2x` `M3` hex nuts → bolts the transverse **`7618K614`** touch-safe Euro terminal strip (`12.19 mm` inter-pole mounting saddles at `X = ±16.0 mm, Y = +102.5 mm`) directly onto [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl)'s `32.0 mm` (`4 × 8.0 mm`) mounting grid (**`0` zip-ties**!)
  - `2x` `M3 x 16 mm` SHCS + `2x` `M3` hex nuts *(Outboard Rocker Spine Keepers)* → retains the `47065T259` aluminum spine bar inside [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) at `Y = ±39.75 mm` (`~0.2 mm` axial float, `0` plastic threads)
  - `2x` `M3 x 8 mm` SHCS + `2x` `M3` hex nuts *(`knob_24mm_arcade.stl` Arcade Switch Clamps)* → clamps the `24 mm` illuminated arcade pushbutton barrel securely inside flat-printed [`cad/stl/knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl)
- **`1x` `1/4"` Flat Washer + `6x` `M8` (`or 5/16"`) Flat Washers** → under the main pivot locknut (`X = +26 mm`) and `40x80` rig mounting screws
- **`1x` `7618K614` (`Molex M800-01-06-5-M1`, STEP-verified `45.46 × 18.29 × 19.05 mm`, `Ø2.794 mm` internal brass clamp bores, `4.19 × 5.59 mm` insulation funnels) bolt-down touch-safe Euro terminal strip** → `6` circuits (`Pole 0 = Button LED+ GP16 / VBUS 5 V`, `Pole 1 = Button GND`, `Pole 2 = Button NO GP18`, `Pole 3 = Near-Bay Upshift GP21`, `Pole 4 = Switch GND`, `Pole 5 = Far-Side Downshift GP28`). Splitting the `4` harness grounds across **`2` dedicated `GND` poles** (`Button COM + LED-` in `Pole 1` ↔ Pico `Pin 23 GND`; `Near COM + Far COM` in `Pole 4` ↔ Pico `Pin 33 GND`) ensures **no clamp ever exceeds `2` matched `20 AWG` (`2 × Ø0.97 = 1.94 mm` in `Ø2.79 mm` bore) or `22 AWG` (`2 × Ø0.76 = 1.52 mm` in `Ø2.79 mm` bore) wires**, eliminating **all heat-shrink Y-splices** while keeping the 2-piece slide-in clamshell (`case_rear` / `case_front`) a `100%` passive zero-wire cover!
- **`1x` Straight Micro-USB cable** *(exits `case_front`'s `-X` side window toward your Skadis board when mounted with electronics on the upshift/seat side; unplug before sliding `case_front` straight off `+Y`)*; optional `2x` straight `.187"` female quick-disconnects (`McMaster 7243K128`) can also be used on the `2x` bottom `COM` tabs.
- **`1x` `Raspberry Pi Pico` + `20–22 AWG` Stranded Wire (`~2.0 m`) + `1x` Lighted Momentary Pushbutton (`4` lugs: `NO`, `COM`, `LED+`, `LED-`)** (`5 V` LED illuminated `24 mm` arcade pushbutton with `2.8 mm / .110"` spade lugs & `Ø27.4 mm` bezel via default flat-printed `knob_24mm_arcade.stl`, or `19 mm` M19×1.0 button via `knob.stl`) + **prebuilt [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2)** (`1000 Hz` 4-button USB HID Gamepad) + **light PTFE grease film** on the `3 × 24 mm` `98380A133` stainless detent dowel pins. **LED Power Options:** connect Euro Pole 0 (`LED+`) either to **`Pin 40 (VBUS 5 V)`** (wide open on the Pico's top edge) for full-brightness `5 V` always-on illumination on `5 V` internally-resisted arcade buttons, or to **`Pin 21 (GP16)`** (`3.3 V` `8 mA` PWM shift-flash; add a `220–330 Ω` `1/4 W` inline resistor if using a bare unresisted LED).

---

## 4. Printable STL Files (`13` Rigid STLs — 100% Support-Free Across Every Part!)

1. **Protective Enclosure — 2-Piece Symmetric `57.6 mm` Slide-In Bolted Fastback Clamshell *(slides straight off `±Y` without removing the shift knob; unplug side Micro-USB before sliding `case_front`!)*:**
   - **Both halves print with `0` supports (flip `180°` upside-down on flat `Z = 92 mm` roof):** [`cad/stl/case_rear.stl`](cad/stl/case_rear.stl) (`100%` solid closed `-` downshift nose hiding the internal rear `M8` rig bolt) & [`cad/stl/case_front.stl`](cad/stl/case_front.stl) (`+` upshift convex curved fastback with `-X` side Micro-USB window). Slides horizontally on self-supporting `45°` `±X` rails, clears the `5/16"` pivot head via split `45°` teardrops, and locks with `4x` semi-flush `M3 x 10 mm` SHCS + `4x` captive `M3` nuts (`0` hinges, `0` magnets).
2. **2-Piece Modular Base + Flat-Printed Switch Cartridges & Non-Conductive Pico Keeper:**
   - **2-Piece Modular Base (all `0` supports, flat on `Z = 0`, fits `250 × 210 mm` MK3.5S bed with `68.2 mm` spare):** [`cad/stl/base_core.stl`](cad/stl/base_core.stl) (`181.8 mm` unified mechanical core with internal rear `M8` well, `6.5°` coaxially canted spring/pin cups & `3.40 × 4.40 mm` flat-roofed `+X` wire tunnel `X = 14.70..18.10`, `0` gables) + symmetric [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl) (transverse on-edge side-USB Pico + transverse `7618K614` Euro strip).
   - **Flat-Printed Switch Cartridges (`0` supports, `--rotate-y +90`):** [`cad/stl/switch_mount_rear.stl`](cad/stl/switch_mount_rear.stl) & [`cad/stl/switch_mount_front.stl`](cad/stl/switch_mount_front.stl) (`17 mm`-tall vertical dovetail keys at `SW_Z_CTR = 45.00 mm` + `1× M3 × 8` lock screw each, `+X` face on bed so hex pockets open straight upward).
   - **Non-Conductive Pico Retention Bar (`0` supports, `--rotate-y -90`, print in neat insulating PLA or PETG):** [`cad/stl/pico_keeper.stl`](cad/stl/pico_keeper.stl) (`-X` face flat on bed, vertical bar dropping into `base_electronics`'s center blind floor slot + `1×` horizontal `M3 × 10` SHCS into back-wall tab captive `M3` nut).
3. [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) (`1x`) — **Prints upright on `Z = 0` (`0` supports, `0` brim, `0.15 mm` layers)**: `25.4 mm` wide boltless top-drop YZ-wedge seating `2x` horizontal `3 × 24 mm` `98380A133` hardened `416` stainless dowel pins across symmetric `4.70 mm` side walls at `±6.5°` (`0` glue).
4. [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) (`1x`) + [`cad/stl/switch_cam_rear.stl`](cad/stl/switch_cam_rear.stl) (`1x`) & [`cad/stl/switch_cam_front.stl`](cad/stl/switch_cam_front.stl) (`1x`) — **All three lay `-X` flat on bed (`--rotate-y -90`, `0` supports)**: `lever_core.stl` prints with its `-18.30 mm` hub/bushing/plunger/collar face flat on the PEI plate (`45°` V-ear cam pockets + reinforced brass-nut collar + `2× M3×16` outboard spine keepers), while `switch_cam_rear.stl` and `switch_cam_front.stl` print flat on `-X = -18.30 mm` with flat `M3 × 10` counterbore shoulders and bolt flush inside the `7779K62` roller E-clips.
5. [`cad/stl/knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) (`1x`, Default Rally Grip) — **Lay `+X` flat cheek on bed (`--rotate-y +90`, `0` supports, `0` brim, `0.15 mm` layers)** for `24 mm` illuminated arcade pushbuttons (`2× M3 × 8` barrel clamps + `-X` captive `50785K142` brass locknut after `180°` downshift-facing clocking).
6. [`cad/stl/knob.stl`](cad/stl/knob.stl) (`1x`, Alternate 19 mm Barrel Knob) — Upright (**`0` supports**, `0.15 mm` layers, `5 mm` outer brim, `19 mm` M19×1.0 flush stainless thumb button).

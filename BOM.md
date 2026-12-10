# Bill of Materials — Sequential Sim Shifter

Every critical load-bearing interface in this shifter uses standard off-the-shelf metal hardware verified against `ISO-10303-21` `.STEP` CAD models in [`cad/vendor/`](cad/vendor/). We list **McMaster-Carr** part numbers below for easy one-stop sourcing and CAD repeatability, though any equivalent standard hardware matching the listed dimensions works identically. All prices shown are **public McMaster-Carr catalog MSRP**.

> [!TIP]
> **Two Easy Ways to Source Hardware:**
> - **Core Specialty Hardware (`10` McMaster SKUs · `$91.79` MSRP + local fastener drawer):** Order the `10` specialty mechanical components (`Lines 1–3, 5–11`, including the `5/16" × 2"` shoulder pivot screw and `2x` flanged bronze bushings) from McMaster-Carr, and pick up `10` individual SAE fasteners locally.
> - **1-Box All Bulk Packs (`16` McMaster SKUs · `$146.58` MSRP):** Includes all `11` specialty SKUs (both medium and heavy die springs), `3` SAE bulk fastener packs, plus **`7820K11`** 90° flag spades & **`8904T11`** lever-lock connectors for plug-and-play wiring.

---

## 1. Core Mechanical & Electrical Hardware (`Lines 1–11`)

> [!IMPORTANT]
> **Precision Pivot Hardware (`5/16"` Ground Shoulder Screw + Flanged Sintered Bronze Bushings):**
> The `5/16" × 2"` alloy-steel shoulder screw (`91259A591`) stops `1.20 mm` inside the `52.00 mm` outer aluminum side-plate span, so tightening the `1/4"-20` locknut clamps the axle rigidly between the side plates without ever pinching the moving rocker. The `2x` oil-embedded bronze flanged sleeve bearings (`6338K453`) seat cleanly into `lever_core.stl` by hand or bolt-draw—**no mechanical press required**.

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
| 10 | **Precision Ground Main Pivot Axle** | Alloy-Steel Socket-Head Shoulder Screw, `5/16"` Dia x `2"` Shoulder (`1/4"-20` thread) | 1 | Each | **91259A591** | $3.59 | $3.59 |
| 11 | **Oil-Embedded Flanged Pivot Bushings** | SAE 841 Sintered Bronze Flanged Sleeve Bearing, `5/16"` ID x `7/16"` OD x `3/8"` L (`9/16"` x `1/16"` flange) | 2 | Each | **6338K453** | $1.66 | $3.32 |
| | **Specialty Hardware Subtotal** | *(`10` mandatory SKUs = **$91.79** · `11` SKUs w/ optional heavy springs = **$104.31**)* | | | | | **$91.79** |

---

## 2. Standard SAE Grade-5 / Grade-8 Fasteners (`Local Hardware Drawer or McMaster Packs`)

| Line | Component & Functional Role | Specification | Pieces Used | McMaster Pack | McMaster Part # | Pack MSRP |
| --- | --- | --- | --- | --- | --- | --- |
| 12 | **Detent Plunger Load & Preload Jam Nuts** | Grade-5 Steel Thin Hex Jam Nut, `5/8"-11` (`3/8"` high) | `2` pcs | Pack of 10 | **94846A213** | $4.67 |
| 13 | **Curved Detent Insert Washer Seats** | `#10` SAE Thru-Hardened Grade-8 Flat Washer (`0.220"` ID x `0.500"` OD) | `3` pcs | Pack of 100 | **98023A114** | $11.26 |
| 14 | **Pivot, Rocker Clamp & Hard-Stop Locknuts** | Grade-5 Zinc-Plated Nylon-Insert Locknut, `1/4"-20` | `5` pcs | Pack of 100 | **95615A120** | $7.46 |

---

## 2b. Optional Electrical & Prototyping Connectors (`Lines 15–16 · Solderless Bench Setup`)

| Line | Component & Functional Role | Specification | Qty | UOM | McMaster Part # | Unit MSRP | Line MSRP |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 15 | **Right-Angle Switch Disconnects (`7779K62`)** | Fully Insulated Nylon `90°` Flag Female Quick-Disconnect (`22–18 AWG`, `0.187" × 0.020"` tab) | 1 | Pack of 25 | **7820K11** | $12.64 | $12.64 |
| 16 | **Tool-Free Modular Wire Connectors** | 2-Wire Lever-Lock Clamp Connector (`Wago 221-412`, `18.3 × 13.1 × 8.1 mm`, `24–12 AWG`, clear/orange) | 1 | Pack of 10 | **8904T11** | $6.24 | $6.24 |
| | **Complete 16-Line 1-Box Order MSRP** | *(Mechanical kit `$127.70` + `2` optional electrical packs `$18.88`)* | | | | | **$146.58** |

---

## 3. Bench-Stock Small Items (`100% Captive M3 Hex Nuts`)

- **`12x` `M3` Socket Head Cap Screws (`SHCS`) + `12x` Captive `M3` Hex Nuts** *(zero M3 screws thread into bare plastic—every M3 joint clamps metal-on-metal into a captive hex nut with flush `Ø6.2 mm` SHCS counterbores)*:
  - `4x` `M3 x 16 mm` SHCS + `4x` `M3` hex nuts → mounts both roller-lever microswitches
  - `4x` `M3 x 10 mm` SHCS + `4x` `M3` hex nuts → secures the outer [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) enclosure flush on both sides
  - `2x` `M3 x 8 mm` SHCS + `2x` `M3` hex nuts → bolts the swappable [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) into [`cad/stl/base_tray.stl`](cad/stl/base_tray.stl)
  - `1x` `M3 x 12 mm` SHCS + `1x` `M3` hex nut → clamps the slotted brass-hex pinch collar on [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl)
  - `1x` `M3 x 10 mm` SHCS + `1x` `M3` hex nut → rear lock screw securing [`cad/stl/knob.stl`](cad/stl/knob.stl) onto the upper brass hex coupling
- **`1x` `1/4"` Flat Washer + `6x` `M8` (`or 5/16"`) Flat Washers** → under the main pivot locknut (`X = +26 mm`) and `40x80` rig mounting screws
- **`6x` `8904T11` (`Wago 221-412`, STEP-verified `18.6 × 13.1 × 8.3 mm`) lever-lock connectors (from the `16`-line pack of `10`)** → `2 × 3` back-to-back junction bank seated in `base_tray`'s front `+X` U-cradle (`Button GP4/GP5/GND` + `Switches GP2/GP3/GND`). **Zero chassis/switch wires or Wagos are routed in `case_sleeve`** — rear switch leads run along `base_tray`'s low `+X` trough (`R ≥ 5.9 mm` bend radius), and only the `6` short Pico pigtails drop down from the snap-in Pico into `base_tray`'s Wago bank.
- **`1x` `90°` down-angle Micro-USB cable + `2x` small (`2.5–3.6 mm`) zip-ties + `2x` `3.2 mm` heat-shrink** → USB strain relief through the front (`+Y`) bridge, `base_tray` front `+X` Wago U-cradle strap tunnel, and the button/switch `GND` Y-splices.
- **`4x` `M2 x 6 mm` (or `#2 x 1/4"`) Self-Tapping Screws *(Optional with `case_sleeve_snap.stl`)*:** mounts the Raspberry Pi Pico PCB inside [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl)'s upper-front roof shelf (with Micro-USB flush out the exposed front `+Y` bezel toward the wheelbase/PC). Prefer a screwless build? Print [`cad/stl/case_sleeve_snap.stl`](cad/stl/case_sleeve_snap.stl) instead for tool-free `47°` compliant snap-clip retention.
- **`1x` `Raspberry Pi Pico` + `22 AWG` Stranded Wire (`~1.5 m`) + `1x` Lighted Momentary Pushbutton (`4` lugs: `NO`, `COM`, `LED+`, `LED-`)** (`19 mm` M19×1.0 default via `knob.stl`, or `24 mm` M24×2.0 arcade button via `knob_24mm_arcade.stl`) + **prebuilt [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2)** (`1000 Hz` USB HID Gamepad)
- **Cyanoacrylate (CA) Superglue** → permanently bonds the `3x` `#10` Grade-8 steel washers into the relief-grooved seats of [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl)

---

## 4. Printable STL Files (`6` Rigid CF-PLA Housings Incl. Both Knob Variants + `2` Optional TPU Dampers)

1. [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) (`1x`) — Flip `180°` upside-down on flat roof (**`0` supports**, smooth-walled sealed asymmetric enclosure w/ driver-flush `-X` pivot slide cap, upper-front `+Y` Pi Pico tray, exposed front Micro-USB port & `Ø3.5 mm` `BOOTSEL` pinhole — `0` internal wire clips or Wago mounts; or print [`cad/stl/case_sleeve_snap.stl`](cad/stl/case_sleeve_snap.stl) for screwless Pico retention)
2. [`cad/stl/base_tray.stl`](cad/stl/base_tray.stl) (`1x`) — Flat on bed (**`0` supports**, solid spring foundations, hard-stop pedestals, stepped bottom `M3` detent bridges, switch mounts w/ deep `Z = 5.5 mm` `COM` flag pockets, low `+X` switch-wire raceway & front `+X` `2 × 3` Wago `221-412` U-cradle)
3. [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) (`1x`) — Upright (`0.15 mm` layers, swappable top-drop bolt-in curved `R = 56 mm` 3-washer detent puck with CA-glue relief grooves)
4. [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) (`1x`) — **Lay `-X` cheek flat on bed (`--rotate-y -90`, `organic` build-plate supports, `dont_support_bridges = 1`)** so the coplanar `-16.15 mm` cheek, plunger housing & flat striker pads sit flat on the PEI plate and continuous perimeter loops wrap the `5/8"-11` jam-nut chute & slotted `M3` brass-hex pinch collar
5. [`cad/stl/knob.stl`](cad/stl/knob.stl) (`1x`, Option A) — Upright (**`0` supports**, `19 mm` M19×1.0 flush stainless thumb button)
6. [`cad/stl/knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) (`1x`, Option B) — Upright (**`0` supports**, `24 mm` M24×2.0 coarse-thread arcade pushbutton, `26 mm` deep body + `Ø27.6 mm` bezel)
7. [`cad/stl/tpu_stop_caps_95a.stl`](cad/stl/tpu_stop_caps_95a.stl) *(Optional, Black `95A` TPU)* — Flat on bed (**`0` supports**, damped stop caps)
8. [`cad/stl/tpu_spring_shims_85a.stl`](cad/stl/tpu_spring_shims_85a.stl) *(Optional, Clear `85A` NinjaFlex)* — Flat on bed (**`0` supports**, anti-ring spring isolators)

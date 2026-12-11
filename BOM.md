# Bill of Materials — Sequential Sim Shifter

Every critical load-bearing interface in this shifter uses standard off-the-shelf metal hardware verified against `ISO-10303-21` `.STEP` CAD models in [`cad/vendor/`](cad/vendor/). We list **McMaster-Carr** part numbers below for easy one-stop sourcing and CAD repeatability, though any equivalent standard hardware matching the listed dimensions works identically. All prices shown are **public McMaster-Carr catalog MSRP**.

> [!TIP]
> **Two Easy Ways to Source Hardware:**
> - **Core Specialty Hardware (`10` McMaster SKUs · `$91.79` MSRP + local fastener drawer):** Order the `10` specialty mechanical components (`Lines 1–3, 5–11`, including the `5/16" × 2"` shoulder pivot screw and `2x` flanged bronze bushings) from McMaster-Carr, and pick up `10` individual SAE fasteners locally.
> - **1-Box All Bulk Packs (`16` McMaster SKUs · `$143.00` MSRP):** Includes all `11` specialty SKUs (both medium and heavy die springs), `3` SAE bulk fastener packs, plus **`7820K11`** 90° flag spades & **`7618K614`** bolt-down touch-safe Euro terminal strip for clean, zero-splice wiring.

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
| 16 | **Bolt-Down Touch-Safe Euro Terminal Strip** | Short-Resistant Screw-Clamp Terminal Block (`Molex M800-01-06-5-M1`, `6` Circuits, `8.0 mm` Pitch, `45.5 × 18.3 × 19.1 mm`, `22–12 AWG`, `M3` Wire-Protector Clamps) *(or cut `6` poles from `12`-circuit cut-to-length strip `7618K618`)* | 1 | Each | **7618K614** | $2.66 | $2.66 |
| | **Complete 16-Line 1-Box Order MSRP** | *(Mechanical kit `$127.70` + `2` optional electrical items `$15.30`)* | | | | | **$143.00** |

---

## 3. Bench-Stock Small Items (`100% Captive M3 Hex Nuts`)

- **`16x` `M3` Socket Head Cap Screws (`SHCS`) + `12x` Captive `M3` Hex Nuts** *(every structural clamp uses a captive M3 hex nut; the 4 clamshell hinge bolts thread into `Ø2.85 mm` CF-PLA base lugs as fixed stationary axles)*:
  - `4x` `M3 x 16 mm` SHCS + `4x` `M3` hex nuts → mounts both roller-lever microswitches *(and clamps both swappable switch cartridges on the 4-piece modular base with `0` extra fasteners!)*
  - `2x` `M3 x 16 mm` SHCS + `2x` `M3` hex nuts *(4-Piece Modular Base)* → flush `-X` / `+X` horizontal side-lock bolts securing [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl) into [`cad/stl/base_core.stl`](cad/stl/base_core.stl)'s dovetails
  - `4x` `M3 x 16 mm` SHCS *(2-Piece Hinged Clamshell — fixed-axle pivots, `0` nuts needed!)* → thread directly into the `Ø2.85 mm` self-tapping rear (`base_core`) & front (`base_electronics`) hinge lugs while `case_rear`/`case_front`'s `Ø3.60 mm` outer ears pivot freely around the stationary `M3` shank *(or `4x` `M3 x 10 mm` SHCS + `4x` `M3` hex nuts if using legacy 1-piece `case_sleeve.stl`)*
  - `8x` (`4` pairs) `Ø6 x 3 mm` Neodymium Disc Magnets *(2-Piece Hinged Clamshell)* → press-fit into the `Y = 0` split seam (`3` pairs flanking the upper gate roof + `1` pair on the `+X` mid-wall) for tool-free snap closure without removing the shift knob
  - `2x` `M3 x 20 mm` SHCS + `2x` `M3` hex nuts → bolts the transverse **`7618K614`** touch-safe Euro terminal strip (`12.19 mm` inter-pole mounting saddles) directly onto `base_electronics.stl` / `base_tray.stl`'s `32.0 mm` (`4 × 8.0 mm`) mounting grid (**`0` zip-ties** on the terminal strip!)
  - `2x` `M3 x 8 mm` SHCS + `2x` `M3` hex nuts → bolts the swappable [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) into `base_core.stl` / `base_tray.stl`
  - `1x` `M3 x 12 mm` SHCS + `1x` `M3` hex nut → clamps the slotted brass-hex pinch collar on [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl)
  - `1x` `M3 x 10 mm` SHCS + `1x` `M3` hex nut → rear lock screw securing [`cad/stl/knob.stl`](cad/stl/knob.stl) onto the upper brass hex coupling
- **`1x` `1/4"` Flat Washer + `6x` `M8` (`or 5/16"`) Flat Washers** → under the main pivot locknut (`X = +26 mm`) and `40x80` rig mounting screws
- **`1x` `7618K614` (`Molex M800-01-06-5-M1`, STEP-verified `45.46 × 18.29 × 19.05 mm`, `Ø2.794 mm` internal brass clamp bores, `4.19 × 5.59 mm` insulation funnels) bolt-down touch-safe Euro terminal strip** → `6` circuits (`Pole 0 = Button LED+ GP5`, `Pole 1 = Button GND`, `Pole 2 = Button NO GP4`, `Pole 3 = Front Downshift GP3`, `Pole 4 = Switch GND`, `Pole 5 = Rear Upshift GP2`). Splitting the `4` harness grounds across **`2` dedicated `GND` poles** (`Button COM + LED-` in `Pole 1` ↔ Pico `Pin 8 GND`; `Front COM + Rear COM` in `Pole 4` ↔ Pico `Pin 3 GND`) ensures **no clamp ever exceeds `2` matched `20 AWG` (`2 × Ø0.97 = 1.94 mm` in `Ø2.79 mm` bore) or `22 AWG` (`2 × Ø0.76 = 1.52 mm` in `Ø2.79 mm` bore) wires**, eliminating **all heat-shrink Y-splices** while keeping `case_sleeve` a `100%` passive zero-wire cover!
- **`1x` Straight Micro-USB cable** *(recommended for the 2-piece hinged clamshell — unplug before swinging `case_front` open `90°+`; a `90°` down-angle cable also works with the legacy 1-piece `case_sleeve.stl`)* + **`1x` small (`2.5–3.6 mm`) zip-tie** *(optional strain relief)*; optional `2x` straight `.187"` female quick-disconnects (`McMaster 7243K128`) can also be used on the `2x` bottom `COM` tabs.
- **`4x` `M2 x 5 mm` ISO 1207 Cheese-Head (`Ø3.2 mm` head) Screws *(Optional Backup — Top `45°` Snap-Hooks Built Into `base_tray`!)*:** `base_tray.stl` mounts the Raspberry Pi Pico **on-edge pointing forward (`+Y`)** in a vertical card-slot cradle (`X = -20.0 mm`, `Pins 3–8` accessible along the top edge at `Z = 29.9 mm`) with both `2x` top `45°` snap-hooks and `4x` horizontal `M2` pilot bores.
- **`1x` `Raspberry Pi Pico` + `20–22 AWG` Stranded Wire (`~1.5 m`) + `1x` Lighted Momentary Pushbutton (`4` lugs: `NO`, `COM`, `LED+`, `LED-`)** (`19 mm` M19×1.0 default via `knob.stl`, or `24 mm` M24×2.0 arcade button via `knob_24mm_arcade.stl`) + **prebuilt [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2)** (`1000 Hz` USB HID Gamepad)
- **Cyanoacrylate (CA) Superglue** → permanently bonds the `3x` `#10` Grade-8 steel washers into the relief-grooved seats of [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl)

---

## 4. Printable STL Files (`13` Rigid CF-PLA Housings Incl. Modular Base, Hinged Clamshell & Both Knobs + `2` Optional TPU Dampers)

1. **Protective Enclosure — Choose `2`-Piece Hinged Sculpted Fastback Clamshell *(Recommended — opens `90°+` without removing the shift knob, `~5h 18m` / `173 g` MK3.5S SPEED IS)* OR Legacy 1-Piece Lift-Off Sleeve:**
   - **2-Piece Hinged Fastback Clamshell (both `0` supports, flip `180°` upside-down on flat `Z = 89 mm` roof):** [`cad/stl/case_rear.stl`](cad/stl/case_rear.stl) (`67 g`, `2h 14m` SPEED, rounded rear `M8` swing arch) & [`cad/stl/case_front.stl`](cad/stl/case_front.stl) (`106 g`, `3h 04m` SPEED, 5-station `<= 45°` convex curved fastback nose + neat straight Micro-USB port arch). Pivots on `4x` `M3 x 16 mm` fixed-axle hinge bolts and snaps shut at `Y = 0` via `8x` `Ø6 x 3 mm` neodymium magnets + `2x` roof alignment cones.
   - **Legacy 1-Piece Option:** [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) (`1x`, `271 g`, flip `180°` upside-down, `0` supports; [`cad/stl/case_sleeve_snap.stl`](cad/stl/case_sleeve_snap.stl) is an identical alias)
2. **Base Chassis — Choose `4`-Piece Modular *(Recommended for `250 × 210 mm` MK3.5S beds & fast iteration)* OR Monolithic:**
   - **4-Piece Modular Base (all `0` supports, flat on `Z = 0`):** [`cad/stl/base_core.stl`](cad/stl/base_core.stl) (`177.9 mm` L monolithic `M8`/spring/stop/detent core), [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl) (`63.9 mm` L on-edge Pico + Micro-USB nose + bolt-down `7618K614` Euro strip pad, locked via `3x` full-depth dovetails + `2x` flush side `M3 x 16 mm` SHCS), [`cad/stl/switch_cartridge_front.stl`](cad/stl/switch_cartridge_front.stl) & [`cad/stl/switch_cartridge_rear.stl`](cad/stl/switch_cartridge_rear.stl) (`13.3 mm` L drop-in dovetail switch cartridges clamped by the `4x` switch `M3 x 16 mm` bolts).
   - **Monolithic Option (`300 mm+` / rotated beds):** [`cad/stl/base_tray.stl`](cad/stl/base_tray.stl) (`1x`, `224.3 mm` L, flat on bed, `0` supports)
3. [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) (`1x`) — Upright (`0.15 mm` layers, swappable top-drop bolt-in curved `R = 56 mm` 3-washer detent puck with CA-glue relief grooves)
4. [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) (`1x`) — **Lay `-X` cheek flat on bed (`--rotate-y -90`, `organic` build-plate supports, `dont_support_bridges = 1`)** so the coplanar `-16.15 mm` cheek, plunger housing & flat striker pads sit flat on the PEI plate and continuous perimeter loops wrap the `5/8"-11` jam-nut chute & slotted `M3` brass-hex pinch collar
5. [`cad/stl/knob.stl`](cad/stl/knob.stl) (`1x`, Option A) — Upright (**`0` supports**, `19 mm` M19×1.0 flush stainless thumb button)
6. [`cad/stl/knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) (`1x`, Option B) — Upright (**`0` supports**, `24 mm` M24×2.0 coarse-thread arcade pushbutton, `26 mm` deep body + `Ø27.6 mm` bezel)
7. [`cad/stl/tpu_stop_caps_95a.stl`](cad/stl/tpu_stop_caps_95a.stl) *(Optional, Black `95A` TPU)* — Flat on bed (**`0` supports**, damped stop caps)
8. [`cad/stl/tpu_spring_shims_85a.stl`](cad/stl/tpu_spring_shims_85a.stl) *(Optional, Clear `85A` NinjaFlex)* — Flat on bed (**`0` supports**, anti-ring spring isolators)

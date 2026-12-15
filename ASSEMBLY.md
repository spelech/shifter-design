# Sequential Sim Shifter (`v8.0`) — Step-by-Step Illustrated Assembly Manual

Complete bench-to-rig build guide for the **52 mm Enclosed All-Metal Sequential Sim Shifter** (see [`BOM.md`](BOM.md) for full hardware dimensions and sourcing).

![Live X-Ray Shift Kinematics — Ball-Plunger Detent, Flat Striker Pads & Steel Hard Stops](docs/assembly_assets/gif_02_shift_action_xray.gif)

---

## 1. Tools & Bench Supplies Required

| Tool | Size / Spec | Purpose During Assembly |
| --- | --- | --- |
| **Hex / Allen Keys** | **`5/32"`**, **`6 mm`**, **`5/32"` (shoulder screw)**, and **`2.5 mm`** | `1/4"-20` rocker-bar & hard-stop screws (`5/32"`), `5/16"` pivot shoulder screw (`5/32"`), `M8` rig bolts (`6 mm`), and all `18x` `M3` SHCS screws (`2.5 mm`) |
| **Open-End Wrenches** | **`7/16"`**, **`5/8"`** (`or 16.5 mm`), and **`15/16"`** | `1/4"-20` pivot locknut (`7/16"`), brass `1/4" NPTF` hex couplings (`5/8"` / adjustable), and `5/8"-11` plunger jam nut (`15/16"`) |
| **Adhesive & Grease** | **CA Superglue** + **PTFE Grease** (`Super Lube`) | Permanently bond the `3x` `#10` Grade-8 washers into `detent_insert.stl`, then apply a light film of PTFE grease to the washers and `Ø3/8"` ball |

---

## 2. 3D Printed Parts Checklist (`13` Rigid CF-PLA STLs Incl. Modular Base, Hinged Clamshell & Both Knobs + `2` Optional TPU Dampers)

> [!TIP]
> **Bare-Mechanism Open-Frame Test:** You only need the **modular base (`base_core_rear/center/front` or 1-piece `base_core` + `base_electronics` + `2x` `switch_cartridge_*`)**, `detent_insert`, and `lever_core` to bolt the complete shifting mechanism **and 100% of the Pico + Euro-strip electronics** onto your rig and drive immediately—the 2-piece hinged fastback clamshell (`case_rear` + `case_front`) is a `100%` passive zero-wire enclosure that swings open `90°+` anytime without removing the shift knob! Ready-to-import PrusaSlicer `0.4 mm` hardened nozzle print & filament profiles are included in [`cad/slicer/mk35s/`](cad/slicer/mk35s/README.md).

| Part File | Material | Orientation & Supports | Walls / Infill |
| --- | --- | --- | --- |
| [`cad/stl/base_core_rear.stl`](cad/stl/base_core_rear.stl), [`base_core_center.stl`](cad/stl/base_core_center.stl) & [`base_core_front.stl`](cad/stl/base_core_front.stl) *(MK3.5S 3-Split · Rec.)* | CF-PLA / PETG | Flat on bed (**`0` supports**, `3` dovetailed sections self-aligning on `40x80` extrusion; or print 1-piece [`cad/stl/base_core.stl`](cad/stl/base_core.stl) `187.5 mm` L) | `4` walls, `40%` gyroid |
| [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl) | CF-PLA / PETG | Flat on bed (**`0` supports**, on-edge Pico R3 cradle + straight Micro-USB nose + `7618K614` Euro pad; locks to `base_core` via `3x` dovetails + `2x` flush `M3 x 16 mm` side bolts) | `4` walls, `35%` gyroid |
| [`cad/stl/switch_cartridge_front.stl`](cad/stl/switch_cartridge_front.stl) & [`switch_cartridge_rear.stl`](cad/stl/switch_cartridge_rear.stl) | CF-PLA / PETG | Flat on bed (**`0` supports**, drop-in dovetail switch bays clamped with full head bearing by the `4x` switch `M3 x 16 mm` screws) | `4` walls, `40%` gyroid |
| [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) | CF-PLA / PA-CF | Upright (`build-plate support` under outer bolt ears only) | `5` walls, `80%` gyroid |
| [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) | CF-PLA / PA-CF | **Lay `-X` cheek flat on bed (`--rotate-y -90`, `organic` build-plate supports, `dont_support_bridges = 1`)** — seats the coplanar `-16.15 mm` cheek, plunger housing & striker pads flat on the PEI plate | `5` walls, `50–80%` cubic/gyroid |
| [`cad/stl/case_rear.stl`](cad/stl/case_rear.stl) & [`case_front.stl`](cad/stl/case_front.stl) *(2-Pc Hinged Clamshell)* | CF-PLA / Matte PLA | **Flip `180°` upside-down** on flat `Z = 89 mm` roof (**`0` supports**, `<= 45°` sculpted fastback; pivots `90°+` on `4x` `M3 x 16 mm` fixed-axle bolts + `8x` `Ø6 x 3 mm` magnets) | `4` walls, `35%` gyroid |
| [`cad/stl/knob.stl`](cad/stl/knob.stl) *(Option A · 19 mm)* | CF-PLA / Weighted PLA | Upright (**`0` supports**), `0.15–0.20 mm` layer height | `5` walls, `50%+` gyroid |
| [`cad/stl/knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) *(Option B · 24 mm Arcade)* | CF-PLA / Weighted PLA | Upright (**`0` supports**, coarse `M24 × 2.0` threads for `26 mm` deep arcade button) | `5` walls, `50%+` gyroid |
| [`cad/stl/tpu_stop_caps_95a.stl`](cad/stl/tpu_stop_caps_95a.stl) *(Optional)* | **Black `95A` TPU** | Flat impact face on bed (**`0` supports**) | `100%` concentric |
| [`cad/stl/tpu_spring_shims_85a.stl`](cad/stl/tpu_spring_shims_85a.stl) *(Optional)* | **Clear `85A` NinjaFlex** | Flat on bed (**`0` supports**) | `100%` concentric |

---

## 3. Step-by-Step Assembly Sequence

### Step 1 — Prepare Modular Base (`base_core` + `base_electronics` + Switch Cartridges)

![Step 1 — Base Core, Spring Guide Pins, Hard-Stop Bolts & Switch Cartridges](docs/assembly_assets/step_01_base_and_stops.png)

1. **Join the Modular Base Sections & Bottom Captive `M3` Hex Nuts:**
   - Slide `base_core_rear`, `base_core_center`, and `base_core_front` together along their flat-bed dovetails (or start with 1-piece `base_core.stl`), then engage `base_electronics.stl` onto the front `3x` dovetails and secure it with **`2x` horizontal `M3 x 16 mm` SHCS + `2x` captive `M3` hex nuts** (`-X` and `+X` side-lock pockets).
   - Press **`2x` `M3` hex nuts** into the bottom diagonal pockets under `base_core_center` (`(±10.20, ±16.80)`) and **`2x` `M3` hex nuts** into the bottom Euro-strip pockets under `base_electronics` (`X = -4.5, +27.5 mm, Y = +101.45 mm`) — once bolted to the `40x80` extrusion, all `4` nuts are permanently trapped.
2. **Install the Two Adjustable Steel Hard-Stop Pedestals (`X = -4.10, Y = ±50.92 mm`):**
   - Press **`2x` `1/4"-20` nylon-insert locknuts** (`nylon collar facing UP`) into the top hex wells at `Y = ±50.92 mm`.
   - Thread **`2x` `1/4"-20 x 1/2"` steel flanged button-head screws** (included with the `4"` aluminum rocker bracket) down through those locknuts using a **`5/32"` Allen key**:
     - **Bare steel stops:** set the screw head crown to `Z = 36.95 mm` (`~5.1 mm` above the pedestal deck).
     - **With `95A` TPU Cushion Caps (`tpu_stop_caps_95a.stl`):** snap the black `95A` caps over both screw heads and turn each screw **`1.0 full turn` deeper** (`5/32"` hex key passes straight through the `Ø4.8 mm` center hole).
3. **Drop in the `3/8"` Steel Spring Guide Pins & Clamp Both Drop-In Switch Cartridges (`Y = ±63.40 mm`):**
   - Drop **`2x` `3/8" x 3/8"` alloy-steel shoulder screws (`head facing DOWN`)** into the bottom seats of both `Y = ±33.80 mm` spring cups (plus optional `85A` NinjaFlex shims `tpu_spring_shims_85a.stl`).
   - Slide `switch_cartridge_front.stl` and `switch_cartridge_rear.stl` into their dovetail bays, drop `4x` `M3` hex nuts into the inner nut slots, attach `7820K11` `90°` flag leads onto both Omron `7779K62` roller microswitches, and clamp each switch + cartridge solidly with **`2x` `M3 x 16 mm` SHCS** (**both stainless rollers facing inward `-X`**). Route the rear switch leads forward along the `+X` covered raceway trough.

---

### Step 2 — Bolt Modular Base & Anodized Aluminum Side Plates to Your `40x80` Rig

![Step 2 — 40x80 T-Nuts and 6 mm Anodized Aluminum Side Plates](docs/assembly_assets/step_02_rig_and_cheeks.png)

1. Slide **`6x` drop-in `M8` T-nuts** (included with the `6-1/8"` aluminum side plates) into your `40x80` profile slots:
   - **`2x` in the TOP slot** (`1` rear at `Y = -86.3 mm`, `1` front at `Y = +79.3 mm`).
   - **`2x` in each SIDE slot** (`upper & lower` slots on left and right).
2. Set the assembled `base_core` + `base_electronics` chassis onto the top face of the `40x80` arm and loosely start **`2x` `M8 x 16 mm` screws** (+ flat washers) onto the solid `6.0 mm` mounting terraces.
3. Position both **`6-1/8"` silver anodized aluminum side plates (`5537T951`)** against the left and right faces of the `40x80` profile (their `Slot-8` alignment tabs index directly into the extrusion slots while `base_core_center` straddles both plates). Tighten all `6x` `M8` rig bolts snug.

---

### Step 3 — Assemble the `lever_core` Rocker & Shaft Unit on the Bench (Press-Free!)

![Animated Lever Core Build Sequence — 6 Steps](docs/assembly_assets/gif_01_lever_core_build.gif)

![Step 3 — Cutaway View of Assembled Lever Core](docs/assembly_assets/step_03_lever_core_cutaway.png)

> [!IMPORTANT]
> **Why Two Thin `5/8"-11` Jam Nuts Instead of a Nylon Locknut?**
> A standard `5/8"-11` nylon locknut is nearly **`20 mm` tall**, which would consume `80%` of the ball plunger's `24.9 mm` threaded body. Pairing **one captive `3/8"`-tall thin nut inside the housing** with **one external thin jam nut tightened upward against the underside of `lever_core`** creates a zero-backlash jam-nut lock while preserving full preload adjustment travel.

Follow this exact **6-step press-free bench order** on `lever_core.stl`:

1. **Seat Both Flanged Sintered Bronze Bushings (`±X` Cheeks):** Push one SAE 841 oil-embedded bronze flanged bushing (`5/16"` ID × `11.18 mm` OD × `3/8"` L) into each `Ø11.35 mm` side bore until its `1/16"` bronze thrust flange rests flush against the outer cheek (`X = ±16.15 mm`).
2. **Slide Captive `5/8"-11` Thin Nut #1 into the `+X` Chute:** Orient one **`5/8"-11` thin hex nut (`94846A213`)** with parallel flats facing front/rear (`±Y`) and push it fully into the lower `+X` side chute until coaxial with the bottom plunger bore.
3. **Thread in the `5/8"-11` Ball-Nose Spring Plunger + Jam Nut #2:** Spin the optional second `5/8"-11` thin jam nut onto the ball-plunger body (`ball pointing DOWN`) and thread the plunger up into captive Nut #1 until `~7–8 mm` protrudes below `lever_core`.
4. **Slide the `4"` Anodized Aluminum Rocker Bar (`47065T259`) Through the `Y` Window:** Push the `7/8" x 4" x 3/16"` bar horizontally through `lever_core` until its inner mounting holes (`Y = ±12.70 mm`) align with the vertical clamp bores.
5. **Clamp the Rocker Bar Metal-on-Metal with `2x` `1/4"-20 x 1/2"` Screws + Locknuts:** Slide `2x` `1/4"-20` nyloc nuts (`collar UP`) into the upper `+X` nut chutes and tighten `2x` `1/4"-20 x 1/2"` flanged screws upward from the bottom access wells (`5/32"` Allen key).
6. **Lock the Lower Brass `1/4" NPTF` Hex Coupling, Thread the `6"` Stainless Shaft & Route Button Wires:**
   - Seat **`1x` machined brass `1/4" NPTF` hex coupling (`50785K92`)** into the upper hex socket, drop `1x` captive `M3` hex nut into the `+X` chute, and snug the rear `-Y` `M3 x 12 mm` SHCS set screw.
   - Feed the `4x` `22 AWG` lighted-button wires (`NO`, `COM`, `LED+`, `LED-`) down the hollow `6"` stainless pipe shaft (`4830K138`), through the swept internal conduit, and out the `+X/+Y` hub exit (`Z = 60.8 mm`). Hold the brass hex flats with a `5/8"` wrench while threading the stainless pipe wrench-tight (`~7.0 mm` tapered NPT make-up).

---

### Step 4 — Bond & Bolt `detent_insert` + Install Die Springs & `5/16"` Shoulder-Screw Pivot

![Step 4 — Precision Ground 5/16" Shoulder Screw & Flanged Bronze Bushing Pivot](docs/assembly_assets/step_04_pivot_bolt_stackup.png)

![Step 5 — Top-Drop Bolt-In Curved 3-Washer Detent Insert & Preload Adjustment](docs/assembly_assets/step_05_cassette_and_preload.png)

1. **Bond & Bolt `detent_insert.stl`:** Bond **`3x` hardened `#10` SAE Grade-8 steel flat washers (`98023A114`)** into the relief-grooved `R = 56 mm` seats (`-12.94°`, `0°`, `+12.94°`) with CA superglue, apply a light film of PTFE grease, drop `detent_insert.stl` into `base_core_center`'s keyed pocket, and bolt down with **`2x` flush `M3 x 8 mm` SHCS**.
2. **Install Centering Die Springs & Rocker:** Set your `3/4"` Chrome-Silicon compression die springs (**Medium GT3 `2x Blue 9573K32`** or **Heavy Rally `2x Red 9584K32`**) over the `3/8"` steel guide pins and lower `lever_core` between the aluminum side plates.
3. **Install the `5/16" × 2"` Ground Shoulder Screw Pivot Axle (`91259A591`):** Slide the shoulder screw through `X = -26.0 mm`, both bronze bushings, and `X = +26.0 mm`; install `1x` `1/4"` flat washer + `1x` `1/4"-20` nyloc nut (`5/32"` hex + `7/16"` wrench). The `50.80 mm` shoulder clamps rigidly inside the `52.00 mm` plate span with `+0.16 mm` running clearance per bronze flange.
4. **Dial In Breakaway & Centering Feel (Open-Frame Test):** Slam-test shifts with the clamshell open (`lever_core`'s flat striker pads depress both `7779K62` rollers `2.00 mm` symmetrically at `±13.4°`), adjust the `5/8"-11` ball plunger preload, lock the external jam nut (`15/16"` wrench), and fine-tune both `1/4"-20` hard-stop bolts.

---

### Step 5 — Wire `7618K614` Euro Terminal Strip & On-Edge Pi Pico, Hinge Clamshell & Lock Knob

![Animated Serviceability — Detent Insert Drop-In & Enclosure Access](docs/assembly_assets/gif_03_case_and_cassette.gif)

![Step 6 — Completed Enclosed Sequential Shifter](docs/assembly_assets/step_06_case_and_knob.png)

#### Electrical Harness (`100%` Self-Contained on `base_electronics` + Zero-Wire Hinged Clamshell)

```mermaid
flowchart LR
    subgraph Knob["Knob (19 mm or 24 mm lighted button)"]
        Btn["Button NO / COM + LED+ / LED- (4x 22 AWG)"]
    end
    subgraph Shaft["Hollow 1/4 NPT Pipe + Lever Core"]
        Pipe["Ø9.25 mm pipe -> lever conduit -> +Y/+X hub exit"]
    end
    subgraph Base["Modular Base Core + Front Electronics Tray"]
        SwUp["Rear switch cartridge 7779K62 + 7820K11 flags (+X raceway)"]
        SwDn["Front switch cartridge 7779K62 + 7820K11 flags"]
        Euro["Bolt-Down 7618K614 6-Circuit Touch-Safe Euro Strip (2x M3x20)"]
        Pico["On-Edge Forward Pi Pico (-X Card Cradle, Top Pins 3..8)"]
    end
    subgraph Case["2-Pc Hinged Fastback Clamshell (0 Wires)"]
        Cover["Swings 90-deg+ open · Front straight Micro-USB arch"]
    end
    Btn --> Pipe -->|"Dynamic S-loop (R >= 12.6 mm, 0 splices)"| Euro
    SwUp -->|"R >= 5.9 mm raceway"| Euro
    SwDn -->|"R >= 5.9 mm sweep"| Euro
    Euro -->|"6x short top-edge jumpers (Pins 3..8)"| Pico
    Pico -->|"Straight Micro-USB"| PC["PC 1000 Hz HID"]
```

[Interactive Mermaid Studio](https://preview.wileyriley.com/m-shifter-v8-harness/) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNqNVF1P2zAU_StXeSoqKUko_UAa0pqWdSqFioBgWvbgOm7jkdiR45B2wH_ftVNpa5nQ8hLn-p7j03OP--JQmTDnHJxVJmuaEqXh6jYWgE9ZLdeKFCnMhFx-jx3zgpY_hDwHqSDomkXG16lmCSwrraU4ip0fDdg8Iy0QNrI7cH0DJxDezKENV5NxGz_w5UKru4EggM8PX_5gmUgOFEQpWWnkmsoMZYJ_0oXrxR0seMEMH3tmCkKp2N7xZhcxceV5yWDYCc6M3sJA3AvILIZKkVRcm0L720n7EdJqCWzD9QdaRqQ0tHOZVBlR9tOejUIulRQaJhmjGleclnCnyHZPVFTfF4i-ZQgta65pChRNVzxZM-j3-8NZL0Cm_iDwZr4Pq4ysS2ihMkUoq8n26IBtbCxuzv1fuj2GSaWkGZLMtDuWtYB-zx_Men4Xem7IFTXu3MmKpm5EVsy2Q4T8BbSCDcxPN4F3dOA6NYQ3wp0YDZdS1UQlWLY70HIfITSFUJEkY8dIXuCOKOG00xl8lIGw8T1wFxSmXKwxdJek1EtCnyDMSF6mLMug5cEDV6zcFxVKnDaCoxqBJQw9N2HrNsiCCTD5WPZ3syu1IibRMOdUSfc-GgFRNH0vC7MNLsbGRhAXr7Ez3gqScwqRm0n8Ua1buPgEftDpYe6OwYOyyDi1yl6tjw2RCcSOwALOOvaC7cZ92DsW_-gta8aK_U47p6azt4EylXivtSxcZmbys8oLpjBWf_v-aufToO2kGnT0zhDbGqKZixB8z_Ng-gumX8dokXMMTs5UTnhi_lFeYkenLMdLeQ6xkxD1FDtvpodUWkZbQbGuVYUZcKoiIZqNOcFR57vy22-TS2UN)

1. **Bolt Down the `7618K614` Touch-Safe Euro Terminal Strip & Seat the On-Edge Pi Pico on `base_electronics`:**
   - Bolt the **`7618K614`** `6`-circuit Euro terminal strip onto `base_electronics.stl` (`X = -4.5, +27.5 mm, Y = +101.45 mm`) with **`2x` `M3 x 20 mm` SHCS** (`0` zip-ties).
   - Flash [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) onto your Raspberry Pi Pico (`BOOTSEL` → drag onto `RPI-RP2`) and solder **`6x` short `22 AWG` jumpers** onto top-edge `Pins 3–8` (`Pin 7 = GP5 → Pole 0`, `Pin 8 = Button GND → Pole 1`, `Pin 6 = GP4 → Pole 2`, `Pin 5 = GP3 → Pole 3`, `Pin 3 = Switch GND → Pole 4`, `Pin 4 = GP2 → Pole 5`).
   - Slide the Pico **straight down on-edge (`X = -20.0 mm`, components facing `+X`, Micro-USB pointing `+Y` forward)** into `base_electronics.stl`'s card-slot cradle, lock it with **`2x` horizontal `M3 x 8 mm` SHCS keepers**, and clamp all `6` Pico jumpers (`+Y` side) and `8` harness leads (`-Y` side: `Pole 0 = LED+`, `Pole 1 = Button COM + LED-`, `Pole 2 = Button NO`, `Pole 3 = Front NO`, `Pole 4 = Front COM + Rear COM`, `Pole 5 = Rear NO`).
2. **Install Upper Brass Coupling & Zero-Twist Knob (`knob.stl` Option A or `knob_24mm_arcade.stl` Option B):**
   - Thread the **second brass `1/4" NPTF` hex coupling** wrench-tight onto the top `1/4" NPT` pipe threads, connect and thread in your `19 mm` (`M19 × 1.0`) or `24 mm` (`M24 × 2.0`) lighted pushbutton, drop `1x` captive `M3` hex nut into the knob's rear slot, slide the knob's crush-rib hex chimney **straight down without rotating (`zero wire twist`)**, and snug the flush rear **`M3 x 10 mm` SHCS**.
3. **Hinge Both Clamshell Halves (`case_rear.stl` + `case_front.stl`) Around the Installed Shaft:**
   - Press **`8x` (`4` pairs) `Ø6 x 3 mm` neodymium disc magnets** (matching attraction polarity across `Y = 0`) into the `4` seam pockets on both `case_rear.stl` and `case_front.stl`.
   - Pivot `case_rear.stl` onto `base_core`'s rear hinge lugs (`Y = -76.8, Z = 6.0`) and `case_front.stl` onto `base_electronics`'s front hinge lugs (`Y = +140.3, Z = 5.5`) using **`4x` `M3 x 16 mm` SHCS** (snug, then back off `1/4 turn` as stationary fixed axles). Snap both halves shut magnetically and plug in your **straight Micro-USB cable** through the front port arch!

---

## 4. Quick Trackside Adjustments (`Without Unbolting From Your Rig`)

- **Open Clamshell in `3 Seconds` (`Knob Stays On!`):** Unplug the straight Micro-USB cable and swing `case_front` and/or `case_rear` open `90°+` on their `M3` hinges for immediate access to Pico `BOOTSEL`, the `7618K614` Euro strip, hard-stop bolts, and microswitches.
- **Swap Knob Variants (`15 Seconds`):** Loosen the rear `M3 x 10 mm` SHCS knob screw, lift `knob.stl` (or `knob_24mm_arcade.stl`) straight off, loosen Poles `0–2` on the `7618K614` Euro strip, and drop on another knob without twisting a single wire.
- **Swap Detent Insert Profiles or Die Springs (`60 Seconds`):** Swing the clamshell halves open, pull the `5/16"` shoulder-screw pivot axle, lift `lever_core` out, and swap either the `2x` centering die springs or the `2x` `M3 x 8 mm` bolts on `detent_insert.stl`—without ever unbolting the modular base or side plates from your aluminum rig!

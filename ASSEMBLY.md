# Sequential Sim Shifter — Step-by-Step Illustrated Assembly Manual

Complete bench-to-rig build guide for the **52 mm Enclosed All-Metal Sequential Sim Shifter** (see [`BOM.md`](BOM.md) for full hardware dimensions and sourcing).

![Live X-Ray Shift Kinematics — Ball-Plunger Detent, Constant-Dwell Switch Cams & Steel Hard Stops](docs/assembly_assets/gif_02_shift_action_xray.gif)

---

## 1. Tools & Bench Supplies Required

| Tool | Size / Spec | Purpose During Assembly |
| --- | --- | --- |
| **Hex / Allen Keys** | **`5/32"`**, **`6 mm`**, **`5/32"` (shoulder screw)**, and **`2.5 mm`** | `1/4"-20` rocker-bar & hard-stop screws (`5/32"`), `5/16"` pivot shoulder screw (`5/32"`), `M8` rig bolts (`6 mm`), and all `12x` `M3` SHCS screws (`2.5 mm`) |
| **Open-End Wrenches** | **`7/16"`**, **`5/8"`** (`or 16.5 mm`), and **`15/16"`** | `1/4"-20` pivot locknut (`7/16"`), brass `1/4" NPTF` hex couplings (`5/8"` / adjustable), and `5/8"-11` plunger jam nut (`15/16"`) |
| **Adhesive & Grease** | **CA Superglue** + **PTFE Grease** (`Super Lube`) | Permanently bond the `3x` `#10` Grade-8 washers into `detent_insert.stl`, then apply a light film of PTFE grease to the washers and `Ø3/8"` ball |

---

## 2. 3D Printed Parts Checklist (`7` Rigid CF-PLA STLs Incl. Both Case & Knob Options + `2` Optional TPU Dampers)

> [!TIP]
> **Optional Pre-Flight Fit Tickets (`~18 g`, `< 40 min`) & Bare-Mechanism Test:** Want to verify your specific `90°` Micro-USB plug, `base_tray`'s on-edge Pico card-slot cradle & bolt-down **`7618K614`** Euro terminal strip pad, bronze-bushing / brass-hex pinch collar, `M24 × 2.0` arcade button threads, or the **4-piece modular base dovetail + `M3` side-lock fit (`ticket_e_base_dovetail_joint.stl`)** before running full plates? Print the quick cross-section coupons in [`cad/stl/fit_tickets/`](cad/fit_tickets.scad). For the main build, you only need the **base (`4`-piece modular or monolithic `base_tray`)**, `detent_insert`, and `lever_core` to bolt the complete shifting mechanism **and 100% of the Pico + Euro-strip electronics** onto your rig and drive immediately—`case_sleeve` is a pure passive zero-wire cover that drops straight on/off anytime! Ready-to-import PrusaSlicer `0.4 mm` hardened nozzle print & filament profiles are included in [`cad/slicer/mk35s/`](cad/slicer/mk35s/README.md).

| Part File | Material | Orientation & Supports | Walls / Infill |
| --- | --- | --- | --- |
| [`cad/stl/base_core.stl`](cad/stl/base_core.stl) *(4-Pc Modular · Rec.)* | CF-PLA / PETG | Flat on bed (**`0` supports**, `177.9 mm` L monolithic `M8`/spring/stop/detent core — fits MK3.5S bed in any orientation) | `4` walls, `40%` gyroid |
| [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl) *(4-Pc Modular · Rec.)* | CF-PLA / PETG | Flat on bed (**`0` supports**, `63.9 mm` L on-edge Pico + USB nose + `7618K614` Euro pad; locks to `base_core` via `3x` dovetails + `2x` flush `M3 x 16 mm` side bolts) | `4` walls, `30%` gyroid |
| [`cad/stl/switch_cartridge_front.stl`](cad/stl/switch_cartridge_front.stl) & [`switch_cartridge_rear.stl`](cad/stl/switch_cartridge_rear.stl) *(4-Pc Modular)* | CF-PLA / PETG | Flat on bed (**`0` supports**, `13.3 mm` L drop-in dovetail switch bays clamped by the `4x` switch `M3 x 16 mm` screws) | `4` walls, `40%` gyroid |
| [`cad/stl/base_tray.stl`](cad/stl/base_tray.stl) *(Monolithic Option)* | CF-PLA / PETG | Flat on bed (**`0` supports**, `224.3 mm` L single-piece chassis for large beds) | `4` walls, `40%` gyroid |
| [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) | CF-PLA / PA-CF | Upright (`build-plate support` under outer bolt ears only) | `5` walls, `80%` gyroid |
| [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) | CF-PLA / PA-CF | **Lay `-X` cheek flat on bed (`--rotate-y -90`, `organic` build-plate supports, `dont_support_bridges = 1`)** — seats the coplanar `-16.15 mm` cheek, plunger housing & striker pads flat on the PEI plate while aligning continuous XY carbon-fiber loops with plunger & shift loads | `5` walls, `50–80%` cubic/gyroid |
| [`cad/stl/case_rear.stl`](cad/stl/case_rear.stl) & [`case_front.stl`](cad/stl/case_front.stl) *(2-Pc Hinged Clamshell · Rec.)* | CF-PLA / Matte PLA | **Flip `180°` upside-down** on flat `Z = 89 mm` roof (**`0` supports**, `<= 45°` sculpted curves & convex fastback; `~5h 18m` / `173 g` MK3.5S SPEED IS; pivots on `4x` `M3 x 16 mm` fixed-axle bolts + `8x` `Ø6 x 3 mm` magnets) | `3` walls, `15%` gyroid |
| [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) *(Legacy 1-Pc Option)* | CF-PLA / Matte PLA | **Flip `180°` upside-down** on flat top roof (**`0` supports**, `100%` passive zero-wire lift-off cover; [`case_sleeve_snap.stl`](cad/stl/case_sleeve_snap.stl) alias) | `4` walls, `35%` gyroid |
| [`cad/stl/knob.stl`](cad/stl/knob.stl) *(Option A · 19 mm)* | CF-PLA / Weighted PLA | Upright (**`0` supports**), `0.16–0.20 mm` layer height | `5` walls, `50%+` gyroid |
| [`cad/stl/knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) *(Option B · 24 mm Arcade)* | CF-PLA / Weighted PLA | Upright (**`0` supports**, coarse `M24 × 2.0` threads for `26 mm` deep arcade button) | `5` walls, `50%+` gyroid |
| [`cad/stl/tpu_stop_caps_95a.stl`](cad/stl/tpu_stop_caps_95a.stl) *(Optional)* | **Black `95A` TPU** | Flat impact face on bed (**`0` supports**) | `100%` concentric |
| [`cad/stl/tpu_spring_shims_85a.stl`](cad/stl/tpu_spring_shims_85a.stl) *(Optional)* | **Clear `85A` NinjaFlex** | Flat on bed (**`0` supports**) | `100%` concentric |

---

## 3. Step-by-Step Assembly Sequence

### Step 1 — Prepare `base_tray`: Hard-Stop Pedestals, Spring Guide Pins, Switches & Pico

![Step 1 — Base Tray, Spring Guide Pins, Hard-Stop Bolts & Switches](docs/assembly_assets/step_01_base_and_stops.png)

1. **Install the Two Adjustable Steel Hard-Stop Pedestals (`X = -4.10, Y = ±46.12 mm`):**
   - Press **`2x` `1/4"-20` nylon-insert locknuts** (`nylon collar facing UP`) into the top hex wells at `Y = ±46.12 mm`.
   - Thread **`2x` `1/4"-20 x 1/2"` steel flanged button-head screws** (included with the `4"` aluminum rocker bracket) down through those locknuts using a **`5/32"` Allen key**:
     - **Bare steel stops:** set the screw head crown **`5.05 mm`** above the flat pedestal top (`Z = 36.88 mm`).
     - **With `95A` TPU Cushion Caps (`tpu_stop_caps_95a.stl`):** snap the black `95A` caps over both screw heads and turn each screw **`1.0 full turn` deeper** (your `5/32"` hex key passes straight through the `Ø4.8 mm` center hole in the cap).
2. **Drop in the `3/8"` Steel Spring Guide Pins + Optional TPU Isolator Shims:**
   - Drop **`2x` `3/8" x 3/8"` alloy-steel shoulder screws (`head facing DOWN`)** into the `283°` C-pocket counterbores at the bottom of both `Y = ±29.0 mm` spring cups. Their hardened `Ø14.3 mm` heads act as steel spring seats while the ground `3/8"` shoulders guide the spring coils.
   - If using the optional **`85A` NinjaFlex anti-ring shims** (`tpu_spring_shims_85a.stl`), slip one shim over each `3/8"` steel shoulder until seated against the bolt head.
3. **Mount Both Roller-Lever Microswitches (`Y = ±58.6 mm`) & Captive `M3` Hex Nuts (Zero Wires in `base_tray`!):**
   - Press **`2x` `M3` hex nuts** into the 6-sided bottom-entry diagonal hex bosses underneath `base_tray`'s center detent pocket (`(+10.20, +16.80)` and `(-10.20, -16.80)`) — once `base_tray` sits on the extrusion, those nuts are permanently trapped.
   - Drop `4x` `M3` hex nuts into the inner switch nut slots and fasten each Omron roller microswitch (`7779K62`) with `2x` `M3 x 16 mm` SHCS so **both stainless rollers face inward (`-X` side)** and each switch's bent bottom `NC` tab drops into its relief pocket. *(Leave the `.187"` tabs bare for now—the entire `7820K11` flag harness pre-builds cleanly on the open bench with `case_sleeve` in Step 5 so `base_tray` has zero trapped wires!)*
   - Drop `4x` `M3` hex nuts into the side case-retaining slots at `Y = ±29.0 mm`.

---

### Step 2 — Bolt `base_tray` & Anodized Aluminum Side Plates to Your `40x80` Rig

![Step 2 — 40x80 T-Nuts and 6 mm Anodized Aluminum Side Plates](docs/assembly_assets/step_02_rig_and_cheeks.png)

1. Slide **`6x` drop-in `M8` T-nuts** (included with the `6-1/8"` aluminum side plates) into your `40x80` profile slots:
   - **`2x` in the TOP slot** (`1` rear under `Y = -74.5 mm`, `1` front under `Y = +81.5 mm` for the solid front mounting ear of `base_tray`).
   - **`2x` in each SIDE slot** (`upper & lower` slots on left and right).
2. Set `base_tray` onto the top face of the `40x80` arm and loosely start `2x` `M8 x 16 mm` button-head screws (+ flat washers) in the rear (`Y = -69.5 mm`) and front (`Y = +81.5 mm`) mounting wells.
3. Position both **`6-1/8"` silver anodized aluminum side plates** against the left and right faces of the `40x80` profile (their rear `Slot-8` alignment tabs index directly into the extrusion slots, and `base_tray`'s `Y = ±18.08 mm` shoulders straddle both plates for automatic alignment). Tighten all `6x` `M8` rig bolts snug.

---

### Step 3 — Assemble the `lever_core` Rocker & Shaft Unit on the Bench (Press-Free!)

![Animated Lever Core Build Sequence — 6 Steps](docs/assembly_assets/gif_01_lever_core_build.gif)

![Step 3 — Cutaway View of Assembled Lever Core](docs/assembly_assets/step_03_lever_core_cutaway.png)

> [!IMPORTANT]
> **Why Two Thin `5/8"-11` Jam Nuts Instead of a Nylon Locknut?**
> A standard `5/8"-11` nylon locknut is nearly **`20 mm` tall**, which would consume `80%` of the ball plunger's `24.9 mm` threaded body. Pairing **one captive `3/8"`-tall thin nut inside the housing** with **one external thin jam nut tightened upward against the underside of `lever_core`** creates a zero-backlash jam-nut lock while preserving full preload adjustment travel.

Follow this exact **6-step press-free bench order** on `lever_core.stl`:

1. **Seat Both Flanged Sintered Bronze Bushings (`±X` Cheeks):** Push one SAE 841 oil-embedded bronze flanged bushing (`5/16"` ID × `0.440"`/`11.18 mm` OD × `3/8"` L) into each `Ø11.35 mm` side bore until its `1/16"` bronze thrust flange rests flush against the outer cheek (`X = ±16.15 mm`). *(Sized for a light thumb-start fit—if snug, gently draw both bushings home simultaneously using the `5/16"` shoulder screw + a washer; no press required.)*
2. **Slide Captive `5/8"-11` Thin Nut #1 into the `+X` Chute:** Orient one **`5/8"-11` thin hex nut** with parallel flats facing front/rear (`±Y`) and push it fully into the lower `+X` side chute until coaxial with the bottom plunger bore.
3. **Thread in the `5/8"-11` Ball-Nose Spring Plunger + Jam Nut #2 (Before Installing the Rocker Bar):**
   - Spin the **second `5/8"-11` thin jam nut** halfway onto the ball-plunger body (`ball pointing DOWN`).
   - Thread the plunger up from the bottom by hand into captive Nut #1 until roughly `7–8 mm` of body protrudes below `lever_core`.
4. **Slide the `4"` Anodized Aluminum Rocker Bar Through the `Y` Window:** Push the `7/8" x 4" x 3/16"` aluminum bar horizontally through `lever_core` until its inner mounting holes (`Y = ±12.70 mm`) align with the vertical clamp bores.
5. **Clamp the Rocker Bar Metal-on-Metal with `2x` `1/4"-20 x 1/2"` Screws + Locknuts:**
   - Slide **`2x` `1/4"-20` nylon-insert locknuts** (`nylon collar UP`) into the upper **`+X` side-entry nut chutes** so they rest directly on top of the aluminum bar.
   - Insert the remaining **`2x` `1/4"-20 x 1/2"` flanged button-head screws** upward through the bottom access wells at `Y = ±12.70 mm` and tighten snugly with a `5/32"` Allen key.
6. **Clamp the Lower Brass `1/4" NPTF` Hex Coupling, Thread the `6"` Stainless Shaft & Route Button Wires:**
   - Press **`1x` machined brass `1/4" NPTF` hex coupling** straight down into the slotted top pinch collar by hand (`6x` internal axial grip ribs hold `5/8"` couplings snug with zero slop while yielding cleanly for `16.51 mm` bar-stock lots).
   - Drop `1x` captive `M3` hex nut into the `+X` rear pinch ear pocket, insert `1x` `M3 x 12 mm` SHCS from the `-X` counterbore, and snug until the slotted collar locks the brass hex rock-solid.
   - Feed the `4x` `22 AWG` lighted-button wires (`NO`, `COM`, `LED+`, `LED-`) down the hollow `6"` stainless pipe shaft, through the brass coupling bore, and out the **`-Y` hub-face wire exit (`X = +13.5, Z = 60 mm`)**. Hold the exposed brass hex flats with a `5/8"` (`or 16.5 mm` / adjustable) wrench while threading the stainless pipe wrench-tight (`~7.0 mm` measured tapered NPT engagement)—transmitting zero wrench torque into the printed housing—and leave a `~25 mm` service loop between the `-Y` hub exit and the Wago gang so the harness flexes freely across the full `±13.4°` throw.

---

### Step 4 — Bond & Bolt the Top-Drop `detent_insert` + Install Die Springs & `5/16"` Shoulder-Screw Pivot

![Step 4 — Precision Ground 5/16" Shoulder Screw & Flanged Bronze Bushing Pivot](docs/assembly_assets/step_04_pivot_bolt_stackup.png)

![Step 5 — Top-Drop Bolt-In Curved 3-Washer Detent Insert & Preload Adjustment](docs/assembly_assets/step_05_cassette_and_preload.png)

1. **Bond & Bolt `detent_insert.stl` (Before Dropping in the Rocker):**
   - Apply a thin drop of **CA superglue** into the bottom relief cross-grooves of each `R = 56 mm` washer pocket (`-12.94°`, `0°`, `+12.94°`) in `detent_insert.stl` and press **`3x` hardened `#10` SAE Grade-8 steel flat washers** dead-flat into their seats. Let cure for `2` minutes and apply a light film of PTFE grease across the washers.
   - Press **`2x` captive `M3` hex nuts** into the bottom diagonal pockets of `base_tray.stl` (`(±10.2, ±16.8)`), drop `detent_insert.stl` straight down into `base_tray`'s keyed center pocket, and fasten it with **`2x` flush `M3 x 8 mm` SHCS** through the stepped bridge bores.
2. **Install Centering Die Springs & Rocker:**
   - Place your chosen `3/4"` Chrome-Silicon compression die springs over the `3/8"` steel guide pins in `base_tray` (**Medium GT3 `2x Blue`**, **Heavy Rally `2x Red`**, or **Blended `1 Blue + 1 Red`**).
   - Lower the `lever_core` assembly between the aluminum side plates so the ends of the `4"` aluminum rocker bar rest squarely on top of both die springs.
3. **Install the `5/16" × 2"` Ground Shoulder Screw Pivot Axle:**
   - Slide the **`5/16"` dia × `2"` long alloy-steel socket-head shoulder screw** straight through the left aluminum side plate (`X = -26.0 mm`), both oil-embedded bronze flanged bushings, and the right side plate (`X = +26.0 mm`).
   - Add **`1x` `1/4"` flat washer + `1x` `1/4"-20` nylon-insert locknut** on the right outer face and tighten snugly (`5/32"` hex key + `7/16"` wrench). Because the `2.000"` (`50.80 mm`) shoulder stops `1.20 mm` inside the `52.00 mm` plate span, tightening the nut clamps the axle rigidly between the side plates with **`+0.16 mm` smooth oil-film running clearance** per bronze flange!
4. **Dial In Breakaway & Centering Feel (Open-Frame Test):**
   - Because over-travel is arrested by the all-metal `1/4"-20` stop bolts and `lever_core`'s flat horizontal striker pads press straight down across the full `7779K62` roller face (`2.00 mm` vertical depression at `±13.4°`, `0.00 mm` axial side-load), you can safely slam-test full shifts with the outer sleeve off.
   - Turn the `5/8"-11` ball plunger UP or DOWN (`1/2 turn` at a time) until breakaway clack feels crisp and the die springs snap the lever decisively back to `0.0°`, then **tighten the external `5/8"-11` jam nut firmly upward against `lever_core`** with a `15/16"` wrench.
   - Fine-tune either `1/4"-20` stop screw (`5/32"` Allen key) to set your exact over-travel stop just past the `±12.94°` pocket clack.

---

### Step 5 — Mount On-Edge Pi Pico & Bolt-Down `7618K614` Euro Terminal Strip on `base_tray`, Drop Passive `case_sleeve` & Lock Knob

![Animated Serviceability — Detent Insert Drop-In & 1-Pc Case Drop-On](docs/assembly_assets/gif_03_case_and_cassette.gif)

![Step 6 — Completed Enclosed Sequential Shifter](docs/assembly_assets/step_06_case_and_knob.png)

#### Electrical Harness (`100%` Base-Tray On-Edge Pi Pico + Bolt-Down `7618K614` Touch-Safe Euro Strip + Zero-Wire Passive `case_sleeve`)

```mermaid
flowchart LR
    subgraph Knob["Knob (19 mm or 24 mm lighted button)"]
        Btn["Button NO / COM + LED+ / LED- (4x 22 AWG)"]
    end
    subgraph Shaft["Hollow 1/4 NPT Pipe + Lever Core"]
        Pipe["Ø9.25 mm pipe -> lever conduit -> +Y/+X hub exit"]
    end
    subgraph Base["Base Tray (100% Self-Contained Electronics Chassis)"]
        SwUp["Rear switch 7779K62 + 7820K11 flags (+X raceway)"]
        SwDn["Front switch 7779K62 + 7820K11 flags"]
        Euro["Bolt-Down 7618K614 6-Circuit Touch-Safe Euro Strip (2x M3x20)"]
        Pico["On-Edge Forward Pi Pico (-X Card Cradle, Top Pins 3..8)"]
    end
    subgraph Sleeve["Case Sleeve (100% Passive Zero-Wire Lift-Off Cover)"]
        Cover["Open-bottom front -X USB arch"]
    end
    Btn --> Pipe -->|"Dynamic S-loop (R >= 12.6 mm, 0 splices)"| Euro
    SwUp -->|"R >= 5.9 mm raceway"| Euro
    SwDn -->|"R >= 5.9 mm sweep"| Euro
    Euro -->|"6x short top-edge jumpers (Pins 3..8)"| Pico
    Pico -->|"90-deg Micro-USB"| PC["PC 1000 Hz HID"]
```

[Interactive Mermaid Studio](https://preview.wileyriley.com/m-shifter-harness/) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNqFVG1v2jAQ_iunSJOowDSklJdKqzQCXSfagppW3Qv7YJwL8ZbYkeMMWNv_vnOotMGmzl8cn-95fH6ecx49oWP0zrwk02uRcmPh6nahgEZZLVeGFylMlV5-WXhugkZnCHkO2kDQdR-ZXKUWY1hW1mp1tPC-7sBujKwi2KjegZsZHEM4u4YmXE3GTVrQxKDR3UAQwLuH97-xqOKDCqKUJ5a4LnVGZULnuAs38zuYywIdH_5AA6E2uHe82yXMovL9eDBsB6eu3sJB2DlkNUZoFVfSukDz03HzI6TVEnAj7Su1jHjpaN0Ed4ZvSRLffwMRZgkLtbJcKtJjkqGwRispSghTXpay3BcnWt8XRHOL3EC5llak0O_3h9NeQDfqDwJ_2ulAkvFVCQ0qzHCBa7495Bg7hS_oHPsfkj3cpDLaXUFnlo31WkG_1xlMe50u9FgojXCS3OlKpCziCdbpEFkjC2gEG7g-2QT-0YHUwhHOFJvEK4QLbdbcxBSud6DBPkLoAqHhcYYtIi9oR5Vw0m4PXjU-QzKKqEMn9271IvjciUqrz2g0e5AG4Uomls2ShFqBzN2vsA65EgtUbKmpJXNIat2otvtoBNyI9O9CqIWBUXfUnUYfTwtvvFU8lwIilmm6RuMWzt9CJ2j3qL1a4ENZZFKgc_upVm5H5Ox-IagBp-36Hb3Yepg7Vv_ILdeIxX5m7cwus7eBMtX0fK0uGDoXvlV5gYba50-ln2pHdujamx166LMYV3AtBYlJctSJIek1D4HU9uHyJ1x-GJNAXsvL0eRcxt7Zo2dTzN3fI-bmu_fc8nhldbRVwjuzpsKWVxUxtziWnOzMd8HnX2OrVyc)

1. **Bolt Down the `7618K614` Touch-Safe Euro Terminal Strip & Snap the On-Edge Pi Pico Onto `base_tray` (`0` Wires in `case_sleeve`!):**
   - Press `2x` `M3` hex nuts into the bottom hex pockets at `(X = -4.5 mm, +27.5 mm, Y = +96.65 mm)` before bolting `base_tray` down, set the **`7618K614`** `6`-circuit touch-safe Euro terminal strip (`or 6 poles cut from 12-circuit 7618K618`) against the `-X` alignment ear, and bolt its `12.19 mm` inter-pole mounting saddles solidly to `base_tray` with **`2x` `M3 x 20 mm` SHCS** (**`0` zip-ties**!).
   - Download [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2), hold `BOOTSEL` while plugging in Micro-USB, and drag the `.uf2` onto `RPI-RP2`.
   - Solder **`6x` short (`~35–60 mm`) `22 AWG` jumpers** onto the Pico's top-edge `Pins 3–8` (`Pin 7 = GP5 → Pole 0`, `Pin 8 = Button GND → Pole 1`, `Pin 6 = GP4 → Pole 2`, `Pin 5 = GP3 → Pole 3`, `Pin 3 = Switch GND → Pole 4`, `Pin 4 = GP2 → Pole 5`).
   - Slide the Pico **straight down on-edge (`X = -20.0 mm`, components facing `+X`, Micro-USB pointing `+Y` forward, `Pins 3–8` along the top `Z = 29.9 mm` edge)** into `base_tray`'s `-X` card-slot cradle until the `2x` top `45°` hooks click over the PCB edge (optionally adding `4x` horizontal `M2 x 5 mm` backup screws), clamp the `6` Pico jumpers into the `+Y` terminal screws, plug in your **`90°` down-angle Micro-USB cable**, and cinch `1x` small zip-tie through the lower front `-X` strain-relief bridge.
   - Clamp all `8` harness leads (`20` or `22 AWG`) directly into the `-Y` terminal screws (**`0` heat-shrink Y-splices**: `Pole 0 = Button LED+`, `Pole 1 = Button COM + LED-` paired inside the `Ø2.79 mm` brass wire-protector clamp, `Pole 2 = Button NO`, `Pole 3 = Front Switch NO`, `Pole 4 = Front COM + Rear COM` paired inside the `Ø2.79 mm` clamp, `Pole 5 = Rear Switch NO`).
2. **Attach the 2-Piece Hinged Fastback Clamshell (`case_rear.stl` + `case_front.stl`) — Knob Stays Installed!:**
   - Press **`8x` (`4` pairs) `Ø6 x 3 mm` neodymium disc magnets** (verify matching attraction polarity across `Y = 0`!) into the `4` flush seam pockets on both `case_rear.stl` and `case_front.stl` (`3` upper roof bosses + `1` mid `+X` wall boss).
   - Align `case_rear.stl`'s outer `Ø3.60 mm` hinge ears over `base_core.stl`'s rear `Ø2.85 mm` hinge lugs (`Y = -72.0, Z = 6.0`) and drive **`2x` `M3 x 16 mm` SHCS** straight into the CF-PLA base lugs until the screw heads just kiss the ears, then back off `1/4 turn` so the screws stay stationary as fixed axles while the lid pivots smoothly (`0` nylocs needed).
   - Repeat for `case_front.stl` on `base_electronics.stl`'s front hinge lugs (`Y = +135.5, Z = 5.5`) with **`2x` `M3 x 16 mm` SHCS**. Snap both halves shut magnetically around the installed shift shaft, then plug in your **straight Micro-USB cable** through the front port arch. *(To service springs, switches, Pico `BOOTSEL`, or the `7618K614` Euro strip anytime: unplug USB and swing either half open `90°+` without removing the shift knob! If using the legacy 1-piece `case_sleeve.stl`, slide it straight down over the shaft and secure with `4x` `M3 x 10 mm` SHCS at `Y = ±29.0 mm`.)*
3. **Install Upper Brass Coupling & Zero-Twist Knob (`knob.stl` Option A or `knob_24mm_arcade.stl` Option B):**
   - Thread the **second brass `1/4" NPTF` hex coupling** wrench-tight (`~7.0 mm` measured tapered NPT engagement) onto the top `1/4" NPT` threads of the stainless shaft *before* attaching your button leads.
   - **Solder (`22 AWG`) & leave `~45 mm` service loop inside the upper chamber** so you can pull the button slightly upward if needed—join your upper button leads cleanly *after* feeding them through the brass coupling or make the splice right inside the knob cavity before seating the button:
     - **Option A (`knob.stl` · `19 mm` `M19 × 1.0` switch):** Thread button into the printed `M19 × 1.0` bore flush into the top dish.
     - **Option B (`knob_24mm_arcade.stl` · `24 mm` `M24 × 2.0` `26 mm`-deep arcade button):** Thread directly into the coarse `M24 × 2.0` printed threads (`5.5` turns; omit the knurled nut—the `Ø27.6 mm` bezel seats flush in the top bevel).
   - Drop `1x` captive `M3` hex nut into the rear nut slot of the knob, slide the knob's internal hex chimney **straight down over the upper brass hex without rotating (`zero wire twist`)**, and snug the flush rear **`M3 x 10 mm` SHCS** against the brass flat.

---

## 4. Quick Trackside Adjustments (`Without Unbolting From Your Rig`)

- **Swap Knob Variants (`15 seconds`):** Loosen the rear `M3 x 10 mm` SHCS knob screw, lift `knob.stl` (or `knob_24mm_arcade.stl`) straight off, loosen Poles `0–2` on the **`7618K614`** Euro terminal strip, and drop on another knob (`19 mm`, `24 mm` arcade, or future trigger knob) without twisting a single wire!
- **Swap Detent Insert Profiles or Die Springs (`60 seconds`):** Remove the `4x` side `M3 x 10 mm` case screws, lift `case_sleeve.stl`, pull the `5/16"` shoulder-screw pivot axle, lift `lever_core` out, and swap either the `2x` centering die springs or the `2x` `M3 x 8 mm` bolts on `detent_insert.stl`—without ever unbolting `base_tray` or the side plates from your aluminum rig!

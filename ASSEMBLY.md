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
> **Test the Bare Mechanism First & Use Pre-Tuned Prusa MK3.5S Profiles:** You only need the **first `3` rigid parts** (`base_tray`, `detent_insert`, `lever_core`) to bolt the complete shifting mechanism onto your rig and dial in your detent feel—`case_sleeve` (or `case_sleeve_snap`) and your chosen knob (`knob.stl` **or** `knob_24mm_arcade.stl`) drop right on afterward. Ready-to-import PrusaSlicer `0.4 mm` hardened nozzle print & filament profiles are included in [`cad/slicer/mk35s/`](cad/slicer/mk35s/README.md).

| Part File | Material | Orientation & Supports | Walls / Infill |
| --- | --- | --- | --- |
| [`cad/stl/base_tray.stl`](cad/stl/base_tray.stl) | CF-PLA / PETG | Flat on bed (**`0` supports** — solid bottom under both spring cups) | `4` walls, `40%` gyroid |
| [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) | CF-PLA / PA-CF | Upright (`build-plate support` under outer bolt ears only) | `5` walls, `80%` gyroid |
| [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) | CF-PLA / PA-CF | **Lay `-X` cheek flat on bed (`--rotate-y -90`)** — aligns continuous XY carbon-fiber loops with plunger & shift loads and opens all `+X` nut chutes straight UP | `5` walls, `50–80%` cubic/gyroid |
| [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) *(Option A · Screws)* | CF-PLA / Matte PLA | **Flip `180°` upside-down** on flat top roof (**`0` supports**, `M2 / #2` Pico standoffs + `+X` flag pockets) | `4` walls, `35%` gyroid |
| [`cad/stl/case_sleeve_snap.stl`](cad/stl/case_sleeve_snap.stl) *(Option B · Screwless)* | CF-PLA / PETG | **Flip `180°` upside-down** on flat top roof (**`0` supports**, `4x` tool-free `47°` snap-clips for Pi Pico) | `4` walls, `35%` gyroid |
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
3. **Mount & Pre-Wire Both Roller-Lever Microswitches (`Y = ±58.6 mm`) & Captive `M3` Hex Nuts:**
   - Press **`2x` `M3` hex nuts** into the 6-sided bottom-entry diagonal hex bosses underneath `base_tray`'s center detent pocket (`(+10.20, +16.80)` and `(-10.20, -16.80)`) and punch through the `0.20 mm` sacrificial 1-layer print bridge from above with an `M3` screw or pick — once `base_tray` sits on the extrusion, those nuts are permanently trapped.
   - Crimp **`4x` `90°` flag `.187"` female quick-disconnects (`7820K11`)** onto `22 AWG` stranded leads (`COM` + `NO` per switch) and push them sideways onto both switches' `.187"` tabs *(or solder leads directly onto the tabs + heat-shrink)*. Feed the **front switch's** `22 AWG` pair straight down the front `+X` funnel (`Y = +53..+57.5 mm`) through the **enclosed `+X` floor tunnel** (`Z = 1.85..4.90 mm`, completely below the moving lever and side pillars) and up the rear riser into the **`8.7 mm` rear `8904T11` Wago cradles** (`Y = -82.2..-64.0 mm`). Note that `case_sleeve.stl` has dedicated `+X` internal relief pockets at `Y = ±58.6 mm` to clear the nylon `90°` flag boots cleanly.
   - Drop `4x` `M3` hex nuts into the inner switch nut slots and fasten each switch with `2x` `M3 x 16 mm` SHCS so **both stainless rollers face inward (`-X` side)**.
   - Drop `4x` `M3` hex nuts into the side case-retaining slots at `Y = ±29.0 mm`, and zip-tie the `8904T11` Wago inline connectors into the twin rear cradles through the horizontal outer zip-tie windows (keeping the center `X = ±9.5 mm` `M8` rig-bolt alley completely open).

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
   - Feed your twisted `20–22 AWG` thumb-button wire pair down the hollow `6"` stainless pipe shaft, through the brass coupling bore, and out the **`+X` pivot-height wire exit (`Z = 60 mm`)**. Hold the exposed brass hex flats with a `5/8"` (`or 16.5 mm` / adjustable) wrench while threading the stainless pipe wrench-tight (`~7.0 mm` measured tapered NPT engagement)—transmitting zero wrench torque into the printed housing—then secure the wire loop to the `+X` strain-relief eyelet with a mini zip-tie.

---

### Step 4 — Bond & Bolt the Top-Drop `detent_insert` + Install Die Springs & `5/16"` Shoulder-Screw Pivot

![Step 4 — Precision Ground 5/16" Shoulder Screw & Flanged Bronze Bushing Pivot](docs/assembly_assets/step_04_pivot_bolt_stackup.png)

![Step 5 — Top-Drop Bolt-In Curved 3-Washer Detent Insert & Preload Adjustment](docs/assembly_assets/step_05_cassette_and_preload.png)

1. **Bond & Bolt `detent_insert.stl` (Before Dropping in the Rocker):**
   - Apply a thin drop of **CA superglue** into the bottom relief cross-grooves of each `R = 56 mm` washer pocket (`-12.94°`, `0°`, `+12.94°`) in `detent_insert.stl` and press **`3x` hardened `#10` SAE Grade-8 steel flat washers** dead-flat into their seats. Let cure for `2` minutes and apply a light film of PTFE grease across the washers.
   - Press **`2x` captive `M3` hex nuts** into the bottom diagonal pockets of `base_tray.stl` (`(±10.2, ±16.8)`), drop `detent_insert.stl` straight down into `base_tray`'s keyed center pocket, and fasten it with **`2x` flush `M3 x 8 mm` SHCS** (poking cleanly through the `0.20 mm` 1-layer sacrificial flat-bridge diaphragms above the nuts).
2. **Install Centering Die Springs & Rocker:**
   - Place your chosen `3/4"` Chrome-Silicon compression die springs over the `3/8"` steel guide pins in `base_tray` (**Medium GT3 `2x Blue`**, **Heavy Rally `2x Red`**, or **Blended `1 Blue + 1 Red`**).
   - Lower the `lever_core` assembly between the aluminum side plates so the ends of the `4"` aluminum rocker bar rest squarely on top of both die springs.
3. **Install the `5/16" × 2"` Ground Shoulder Screw Pivot Axle:**
   - Slide the **`5/16"` dia × `2"` long alloy-steel socket-head shoulder screw** straight through the left aluminum side plate (`X = -26.0 mm`), both oil-embedded bronze flanged bushings, and the right side plate (`X = +26.0 mm`).
   - Add **`1x` `1/4"` flat washer + `1x` `1/4"-20` nylon-insert locknut** on the right outer face and tighten snugly (`5/32"` hex key + `7/16"` wrench). Because the `2.000"` (`50.80 mm`) shoulder stops `1.20 mm` inside the `52.00 mm` plate span, tightening the nut clamps the axle rigidly between the side plates with **`+0.16 mm` smooth oil-film running clearance** per bronze flange!
4. **Dial In Breakaway & Centering Feel (Open-Frame Test):**
   - Because over-travel is arrested by the all-metal `1/4"-20` stop bolts and the microswitches ride on concentric constant-dwell cams, you can safely slam-test full shifts with the outer sleeve off.
   - Turn the `5/8"-11` ball plunger UP or DOWN (`1/2 turn` at a time) until breakaway clack feels crisp and the die springs snap the lever decisively back to `0.0°`, then **tighten the external `5/8"-11` jam nut firmly upward against `lever_core`** with a `15/16"` wrench.
   - Fine-tune either `1/4"-20` stop screw (`5/32"` Allen key) to set your exact over-travel stop just past the `±12.94°` pocket clack.

---

### Step 5 — Flash & Mount Pi Pico in `case_sleeve`, Wire `8904T11` Harness & Lock Zero-Twist Knob

![Animated Serviceability — Detent Insert Drop-In & 1-Pc Case Drop-On](docs/assembly_assets/gif_03_case_and_cassette.gif)

![Step 6 — Completed Enclosed Sequential Shifter](docs/assembly_assets/step_06_case_and_knob.png)

#### Modular Electrical & Prototyping Harness (`7820K11` Flags + `8904T11` Lever-Locks + `1000 Hz` RP2040 Firmware)

```mermaid
flowchart LR
    subgraph Knob["Detachable Knob (Option A 19mm or Option B 24mm Arcade)"]
        Btn["Momentary Switch (22 AWG) + LED+ / LED-"]
    end
    subgraph Shaft["Hollow 1/4 NPT Pipe + Lever Core"]
        Pipe["Ø9.25 mm Conduit -> +X Flex Loop (Z=60)"]
    end
    subgraph Base["Base Tray Raceways + Rear Wago Dock"]
        SwUp["Rear Switch (7779K62) + 7820K11 90° Flag"]
        SwDn["Front Switch (7779K62) + 7820K11 90° Flag"]
        Lever["8904T11 2-Wire Lever Connectors (Flanking M8 Well)"]
    end
    subgraph Pico["Pi Pico in Case Sleeve Roof (Z=83.5mm)"]
        GP2["GP2 Pin 4 Upshift + GND Pin 3"]
        GP3["GP3 Pin 5 Downshift + GND Pin 3"]
        GP4["GP4 Pin 6 TopBtn + GP5 Pin 7 LED PWM"]
        USB["Exposed Rear Micro-USB + Zip-Tie Relief -> PC 1000Hz HID"]
    end
    Btn --> Pipe --> Lever --> GP4
    SwUp --> Lever --> GP2
    SwDn --> Lever --> GP3
    GP2 & GP3 & GP4 --> USB
```

[Short Diagram Link](https://da.gd/ocKRWT) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNqdU11v2kAQ_CsrP1QgSmKM-YrUSoATEgGpxYeoUvpw2Ac-Yd9Z56OERvnv3T2aSICUSvWDfd7ZmZsbr1-cSMXcuXHWqdpHCdMGRpOlBLyK3WqjWZ7AUKrVj6UTcMOwY5VyW4HSt9wIJaELtU6WgdLwt9ADz8dCV0cs5uWl8_OoR1fPSFQaq4xLw_QBpnthogRKngfdxaAMFRjdBhW4pkf1ncllfGZpmrC1QaV7laJvqF378BjOIBQ5Jw3-i2voK81PNicUOcud68btzpXXAHTZVzLeCQPVr1D5Dncpf4aRUjmUnr403fIHFnqsIDV6wEyzA0xYxPfsUKCBCWcaFmyjIFDR9sTEdD_PkWY73k7farU6w6ZHx2-1PXdYq0HHJZsrFx2xzZlAQBneaSXN_ynYeFCi3XH9GXZ61YXQ_D01KXlklC6ghEy5FXID4zYseJp-FEcoIoWaobArEBL6lMw05SgLE6XWFGm7ftXIstOZGIQeEvGOTAk-zPMiEWuDRxk8BrZWP-uv2_66xRoY8V7-i-Fbhm-xJsxUjoNI7WHDllo0bxAuxie0-bSHtNvnXBU8Pn7TsYi0qiKA5CeRV2cCz8ZTwdc0QGEfaq7r3v-G-4fgMivas0ptNKW0OCZOK_R27KHxuMC8NyyQF1j9iFF8n-jV3n0Lok3ns5NxnTEROzcvjkl4Rv96zPTWeX39AydnI2Y=)

1. **Flash `shifter_pico.uf2` & Mount Pi Pico in `case_sleeve.stl` (Option A: Screws) or `case_sleeve_snap.stl` (Option B: Tool-Free Snap Clips):**
   - Download [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) *(custom `1000 Hz` TinyUSB HID Gamepad with `3 ms` press / `25 ms` release debounce)*, hold `BOOTSEL` while plugging in Micro-USB, and drag the `.uf2` onto `RPI-RP2`.
   - Direct-solder short (`~90 mm`) `22 AWG` color-coded pigtail leads onto the **`+X` edge GPIO pads (Pins `3–8`)**: `GND` (Pin `3`/`8`), `GP2` (Pin `4`, Shift Up), `GP3` (Pin `5`, Shift Down), `GP4` (Pin `6`, Top Button), and optional `GP5` (Pin `7`, Top LED PWM — use a resistor in series if your switch LED is raw/un-resisted).
   - Drop the Pico **components-up (`Z = 83.5–84.5 mm`)** into the upper-rear roof pocket (`Y = -84.25..-33.25 mm`, seated against the front stop shoulder so USB insertion pushes into plastic, not screw shear):
     - **Option A (`case_sleeve.stl`):** Fasten **`4x` `M2 x 6 mm` (or `#2 x 1/4"`) self-tapping screws**.
     - **Option B (`case_sleeve_snap.stl`):** Press the Pico straight down past the **`4x` compliant `45°` side snap-clips** until they click cleanly over the PCB edges (`0` screws required).
   - **Exposed Micro-USB & Strain Relief:** The Pico's Micro-USB jack aligns flush inside the rear upper bezel (`Z = 85.8 mm`, fitting **any standard straight or `90°` Micro-USB cable** with zero adapter dongles and clearing the `40x80` rail completely). Pass a small `2.5–3.6 mm` zip-tie through the **rear strain-relief bridge** (`Z = 73.5–78.7 mm`) right under the port to anchor your USB cable to `case_sleeve`.
2. **Connect All Inputs via `8904T11` 2-Wire Lever Connectors (Rear Bay):**
   - Route both microswitch leads (via `7820K11` `90°` flag spades) and the `22 AWG` shaft conduit wires into `base_tray`'s side rear harness docks, and join each conductor to the Pico's pigtail tails using **`8904T11` clamp-on lever connectors** (`24–12 AWG`). Flipping a lever open lets you remove `case_sleeve`, detach switches, or swap knobs in seconds without cutting or resoldering:
     - **Upshift Switch** (rear `-Y`, lever pulled back): `NO -> GP2 (Pin 4)`, `COM -> GND (Pin 3)`
     - **Downshift Switch** (front `+Y`, lever pushed forward): `NO -> GP3 (Pin 5)`, `COM -> GND (Pin 3)`
     - **Top Button / Alt Mode** (`+X` flex loop): `NO -> GP4 (Pin 6)`, `COM -> GND (Pin 8)` *(if using an illuminated `19 mm` / `24 mm` button: `LED- -> GND`, `LED+ -> GP5 (Pin 7)` for `20%` idle glow + `80 ms` shift flash)*
   - Secure the `8904T11` blocks to `base_tray`'s rear cheeks via the twin zip-tie slots (`Y = -79 mm`).
3. **Install `case_sleeve.stl`:** Slide the one-piece enclosure straight down over the stainless shaft so its side windows frame the silver anodized aluminum side plates flush (`52.0 mm` overall width) and its internal `+X` relief pockets clear the `7820K11` flag boots, then secure it with **`4x` flush `M3 x 10 mm` SHCS** into the captive `M3` hex nuts at `Y = ±29.0 mm`. *(Future firmware updates: hold **`Shift Up + Top Button` for `5.0 s`** until the LED strobes to enter USB `RPI-RP2` bootloader without removing the cover, or poke a `1.5 mm` hex key through the `Ø3.5 mm` top `BOOTSEL` pinhole at `X = +3.5 mm, Y = -72.25 mm`!)*
4. **Install Upper Brass Coupling & Zero-Twist Knob (`knob.stl` Option A or `knob_24mm_arcade.stl` Option B):**
   - Thread the **second brass `1/4" NPTF` hex coupling** wrench-tight (`~7.0 mm` measured tapered NPT engagement) onto the top `1/4" NPT` threads of the stainless shaft *before* attaching your button leads.
   - **Solder (`22 AWG`) & leave `~45 mm` service loop inside the upper chamber** so you can pull the button slightly upward if needed—join your upper button leads cleanly *after* feeding them through the brass coupling or make the splice right inside the knob cavity before seating the button:
     - **Option A (`knob.stl` · `19 mm` `M19 × 1.0` switch):** Thread button into the printed `M19 × 1.0` bore flush into the top dish.
     - **Option B (`knob_24mm_arcade.stl` · `24 mm` `M24 × 2.0` `26 mm`-deep arcade button):** Thread directly into the coarse `M24 × 2.0` printed threads (`5.5` turns; omit the knurled nut—the `Ø27.6 mm` bezel seats flush in the top bevel).
   - Drop `1x` captive `M3` hex nut into the rear nut slot of the knob, slide the knob's internal hex chimney **straight down over the upper brass hex without rotating (`zero wire twist`)**, and snug the flush rear **`M3 x 10 mm` SHCS** against the brass flat.

---

## 4. Quick Trackside Adjustments (`Without Unbolting From Your Rig`)

- **Swap Knob Variants (`15 seconds`):** Loosen the rear `M3 x 10 mm` SHCS knob screw, lift `knob.stl` (or `knob_24mm_arcade.stl`) straight off, flip open the `8904T11` lever connectors (or keep each knob's Pico pigtail ready), and drop on another knob (`19 mm`, `24 mm` arcade, or future trigger knob) without twisting a single wire!
- **Swap Detent Insert Profiles or Die Springs (`60 seconds`):** Remove the `4x` side `M3 x 10 mm` case screws, lift `case_sleeve.stl`, pull the `5/16"` shoulder-screw pivot axle, lift `lever_core` out, and swap either the `2x` centering die springs or the `2x` `M3 x 8 mm` bolts on `detent_insert.stl`—without ever unbolting `base_tray` or the side plates from your aluminum rig!

# Sequential Sim Shifter — Step-by-Step Illustrated Assembly Manual

Complete bench-to-rig build guide for the **52 mm Enclosed All-Metal Sequential Sim Shifter** (see [`BOM.md`](BOM.md) for full hardware dimensions and sourcing).

![Live X-Ray Shift Kinematics — Ball-Plunger Detent, Constant-Dwell Switch Cams & Steel Hard Stops](docs/assembly_assets/gif_02_shift_action_xray.gif)

---

## 1. Tools & Bench Supplies Required

| Tool | Size / Spec | Purpose During Assembly |
| --- | --- | --- |
| **Hex / Allen Keys** | **`5/32"`**, **`6 mm`**, and **`2.5 mm`** | `1/4"-20` rocker-bar & hard-stop screws (`5/32"`), `M8` rig bolts (`6 mm`), and `M3` switch/case/knob screws (`2.5 mm`) |
| **Open-End Wrenches** | **`7/16"`**, **`5/8"`** (`or 16.5 mm`), and **`15/16"`** | `1/4"-20` pivot bolt/locknut (`7/16"`), brass `1/4" NPTF` hex couplings (`5/8"` / adjustable), and `5/8"-11` plunger jam nut (`15/16"`) |
| **Flathead Screwdriver** | Medium (`5–7 mm` tip) | Turning the rear slot of the `5/8"-11` ball-nose spring plunger during initial setup |
| **Synthetic Grease** | PTFE (`Super Lube`) or white lithium grease | Light film on the three hardened `#10` Grade-8 detent washers and `Ø3/8"` stainless plunger ball |

---

## 2. 3D Printed Parts Checklist (`6` Rigid CF-PLA Housings + `2` Optional TPU Dampers)

> [!TIP]
> **Test the Bare Mechanism First:** You only need the **first `4` rigid parts** (`bearing_sleeve`, `base_tray`, `lever_core`, `detent_cassette`) to bolt the complete shifting mechanism onto your rig and dial in your detent feel—`case_sleeve` and `knob` drop right on afterward.

| Part File | Material | Orientation & Supports | Walls / Infill |
| --- | --- | --- | --- |
| [`cad/stl/bearing_sleeve.stl`](cad/stl/bearing_sleeve.stl) | CF-PLA / PETG | Split to `2` objects, collar face flat on bed (**`0` supports**) | `100%` concentric |
| [`cad/stl/base_tray.stl`](cad/stl/base_tray.stl) | CF-PLA / PETG | Upright on flat bottom (`build-plate support` inside `7.35 mm` front tunnel only) | `4` walls, `40%` gyroid |
| [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) | CF-PLA / PA-CF | Upright (`build-plate support` under bearing cheeks & `-X` switch cams) | `5` walls, `80%` gyroid |
| [`cad/stl/detent_cassette.stl`](cad/stl/detent_cassette.stl) | CF-PLA / PA-CF | Upright (`build-plate support` under bottom `Slot-8` alignment key) | `5` walls, `80%` gyroid |
| [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) | CF-PLA / Matte PLA | **Flip `180°` upside-down** on flat top roof (**`0` supports**) | `4` walls, `35%` gyroid |
| [`cad/stl/knob.stl`](cad/stl/knob.stl) | CF-PLA / Weighted PLA | Upright (**`0` supports**), `0.16–0.20 mm` layer height | `5` walls, `50%+` gyroid |
| [`cad/stl/tpu_stop_caps_95a.stl`](cad/stl/tpu_stop_caps_95a.stl) *(Optional)* | **Black `95A` TPU** | Flat impact face on bed (**`0` supports**) | `100%` concentric |
| [`cad/stl/tpu_spring_shims_85a.stl`](cad/stl/tpu_spring_shims_85a.stl) *(Optional)* | **Clear `85A` NinjaFlex** | Flat on bed (**`0` supports**) | `100%` concentric |

---

## 3. Step-by-Step Assembly Sequence

### Step 1 — Prepare `base_tray`: Hard-Stop Pedestals, Spring Guide Pins, Switches & Pico

![Step 1 — Base Tray, Spring Guide Pins, Hard-Stop Bolts & Switches](docs/assembly_assets/step_01_base_and_stops.png)

1. **Install the Two Adjustable Steel Hard-Stop Pedestals (`Y = ±46.2 mm`):**
   - Press **`2x` `1/4"-20` nylon-insert locknuts** (`nylon collar facing UP`) into the top hex wells at `Y = ±46.2 mm`.
   - Thread **`2x` `1/4"-20 x 1/2"` steel flanged button-head screws** (included with the `4"` aluminum rocker bracket) down through those locknuts using a **`5/32"` Allen key**:
     - **Bare steel stops:** set the screw head crown **`5.05 mm`** above the flat pedestal top (`Z = 36.85 mm`).
     - **With `95A` TPU Cushion Caps (`tpu_stop_caps_95a.stl`):** snap the black `95A` caps over both screw heads and turn each screw **`1.0 full turn` deeper** (your `5/32"` hex key passes straight through the `Ø4.8 mm` center hole in the cap).
2. **Drop in the `3/8"` Steel Spring Guide Pins + Optional TPU Isolator Shims:**
   - Drop **`2x` `3/8" x 3/8"` alloy-steel shoulder screws (`head facing DOWN`)** into the counterbores at the bottom of both `Y = ±29.0 mm` spring cups. Their hardened `Ø14.3 mm` heads act as steel spring seats while the ground `3/8"` shoulders guide the spring coils.
   - If using the optional **`85A` NinjaFlex anti-ring shims** (`tpu_spring_shims_85a.stl`), slip one shim over each `3/8"` steel shoulder until seated against the bolt head.
3. **Mount & Pre-Wire Both Roller-Lever Microswitches (`Y = ±58.6 mm`):**
   - Connect `20–22 AWG` leads to the `.187"` quick-disconnect terminals (`COM` + `NO`) and lay the wires along the `+X` floor raceway toward the rear electronics bay.
   - Drop `2x` `M3` (`or #4-40`) hex nuts into the inner nut slots and fasten each switch with `2x` `M3 x 16 mm` screws so **both stainless rollers face inward (`-X` side)**.
   - Drop `4x` `M3` (`or #4-40`) nuts into the side case-retaining slots at `Y = ±29.0 mm`, then mount the **Raspberry Pi Pico** onto the rear standoffs with its USB port facing straight down.

---

### Step 2 — Bolt `base_tray` & Anodized Aluminum Side Plates to Your `40x80` Rig

![Step 2 — 40x80 T-Nuts and 6 mm Anodized Aluminum Side Plates](docs/assembly_assets/step_02_rig_and_cheeks.png)

1. Slide **`6x` drop-in `M8` T-nuts** (included with the `6-1/8"` aluminum side plates) into your `40x80` profile slots:
   - **`2x` in the TOP slot** (`1` rear under `Y = -69.5 mm`, `1` front at `Y = +76.0 mm` for locking the pull-out detent cassette).
   - **`2x` in each SIDE slot** (`upper & lower` slots on left and right).
2. Set `base_tray` onto the top face of the `40x80` arm and loosely start `1x` `M8 x 16 mm` button-head screw (+ flat washer) in the rear `Y = -69.5 mm` well.
3. Position both **`6-1/8"` silver anodized aluminum side plates** against the left and right faces of the `40x80` profile (their rear `Slot-8` alignment tabs index directly into the extrusion slots) and start `2x` `M8 x 16 mm` screws per side—leave one side plate `1` turn loose until Step 4 so the pivot sleeves slide in effortlessly.

---

### Step 3 — Assemble the `lever_core` Rocker & Shaft Unit on the Bench

![Animated Lever Core Build Sequence — 6 Steps](docs/assembly_assets/gif_01_lever_core_build.gif)

![Step 3 — Cutaway View of Assembled Lever Core](docs/assembly_assets/step_03_lever_core_cutaway.png)

> [!IMPORTANT]
> **Why Two Thin `5/8"-11` Jam Nuts Instead of a Nylon Locknut?**
> A standard `5/8"-11` nylon locknut is nearly **`20 mm` tall**, which would consume `80%` of the ball plunger's `24.9 mm` threaded body. Pairing **one captive `3/8"`-tall thin nut inside the housing** with **one external thin jam nut tightened upward against the underside of `lever_core`** creates a zero-backlash jam-nut lock while preserving full preload adjustment travel.

Follow this exact **6-step bench order** on `lever_core.stl`:

1. **Press in Both `608-2RS` Pivot Bearings (`±X` Cheeks):** Seat one `608-2RS` (`8 x 22 x 7 mm`) ball bearing flush against each internal bearing shoulder.
2. **Slide Captive `5/8"-11` Thin Nut #1 into the `+X` Chute:** Orient one **`5/8"-11` thin hex nut** with parallel flats facing front/rear (`±Y`) and push it fully into the lower `+X` side chute until coaxial with the bottom plunger bore.
3. **Thread in the `5/8"-11` Ball-Nose Spring Plunger + Jam Nut #2 (Before Installing the Rocker Bar):**
   - Spin the **second `5/8"-11` thin jam nut** halfway onto the ball-plunger body (`ball pointing DOWN`).
   - Thread the plunger up from the bottom into captive Nut #1 until roughly `7–8 mm` of body protrudes below `lever_core`. *(With the rocker bar still out, a flathead screwdriver also reaches straight down the `Ø8.5 mm` top access hole into the plunger's rear slot.)*
4. **Slide the `4"` Anodized Aluminum Rocker Bar Through the `Y` Window:** Push the `7/8" x 4" x 3/16"` aluminum bar horizontally through `lever_core` until its inner mounting holes (`Y = ±12.70 mm`) align with the vertical clamp bores.
5. **Clamp the Rocker Bar with `2x` `1/4"-20 x 1/2"` Screws + Locknuts:**
   - Slide **`2x` `1/4"-20` nylon-insert locknuts** (`nylon collar UP`) into the upper `-X` diagonal nut slots.
   - Insert the remaining **`2x` `1/4"-20 x 1/2"` flanged button-head screws** upward through the bottom access wells at `Y = ±12.70 mm` and tighten snugly with a `5/32"` Allen key.
6. **Press in the Lower Brass `1/4" NPTF` Hex Coupling, Thread the `6"` Stainless Shaft & Route Button Wires:**
   - Press **`1x` machined brass `1/4" NPTF` hex coupling** straight down into the top crush-rib hex turret until seated on the internal shelf (`40%` of the brass hex stays exposed above the turret for a wrench).
   - Feed your twisted `20–22 AWG` thumb-button wire pair down the hollow `6"` stainless pipe shaft, through the brass coupling bore, and out the **`+X` pivot-height wire exit (`Z = 60 mm`)**. Hold the exposed brass hex flats with a `5/8"` (`or 16.5 mm` / adjustable) wrench while threading the stainless pipe tight—transmitting zero wrench torque into the printed housing—then secure the wire loop to the `+X` strain-relief eyelet with a mini zip-tie.

---

### Step 4 — Install Centering Die Springs & Main `1/4"-20` Pivot Axle

![Step 4 — Main Pivot Stack-Up & Stepped Bearing Sleeves](docs/assembly_assets/step_04_pivot_bolt_stackup.png)

1. Place your chosen `3/4"` Chrome-Silicon compression die springs over the `3/8"` steel guide pins in `base_tray`:
   - **Medium GT3 (`2x Blue`, `200 lbf/in`)**, **Heavy Rally (`2x Red`, `320 lbf/in`)**, or **Blended (`1 Blue + 1 Red` = `260 lbf/in`)**.
2. Lower the `lever_core` assembly between the aluminum side plates so the ends of the `4"` aluminum rocker bar rest squarely on top of both die springs.
3. Insert the **`2x` stepped `bearing_sleeve.stl` spacers** from the *outside* through the upper `Ø9.0 mm` holes in both aluminum side plates—their `Ø8.00 mm` noses support the `608-2RS` inner races while their stepped shoulders space the bearings cleanly away from the plates.
4. Slide the **`1/4"-20 x 2-3/4"` partially threaded Grade-8 hex bolt** + `1/4"` flat washer all the way through (its smooth `2.00"` unthreaded shank spans both bearings), add an outer `1/4"` flat washer + **`1/4"-20` nylon locknut**, and tighten both the `M8` side-plate bolts and `1/4"-20` pivot nut snug. *(Because the stepped sleeves clamp only the bearing inner races, tightening the axle nut introduces zero pivot drag.)*

---

### Step 5 — Slide In the Curved Detent Cassette & Tune Shift Feel

![Step 5 — Curved 3-Pocket Washer Cassette & Preload Adjustment](docs/assembly_assets/step_05_cassette_and_preload.png)

1. Press **`3x` hardened `#10` SAE Grade-8 steel flat washers** into the curved `R = 56 mm` pockets (`-12.94°`, `0°`, `+12.94°`) of `detent_cassette.stl` and apply a light dab of PTFE grease across the washers.
2. Slide `detent_cassette.stl` straight into the front tunnel of `base_tray` until the `Ø3/8"` plunger ball clicks dead-center into the middle washer (`0.0°`), then snug the front **`M8 x 16 mm`** rig bolt at `Y = +76 mm`.
3. **Dial In Breakaway & Centering Feel (Open-Frame Test):**
   - Because over-travel is arrested by the all-metal `1/4"-20` stop bolts and the microswitches ride on concentric constant-dwell cams, you can safely slam-test full shifts with the outer sleeve off.
   - Turn the `5/8"-11` ball plunger UP or DOWN (`1/2 turn` at a time) until breakaway clack feels crisp and the die springs snap the lever decisively back to `0.0°`, then **tighten the external `5/8"-11` jam nut firmly upward against `lever_core`** with a `15/16"` wrench.
   - Fine-tune either `1/4"-20` stop screw (`5/32"` Allen key) to set your exact over-travel stop just past the `±12.94°` pocket clack.

---

### Step 6 — Connect Pi Pico, Drop On Outer Case Sleeve & Lock Zero-Twist Knob

![Animated Serviceability — Cassette Slide-In & 1-Pc Case Drop-On](docs/assembly_assets/gif_03_case_and_cassette.gif)

![Step 6 — Completed Enclosed Sequential Shifter](docs/assembly_assets/step_06_case_and_knob.png)

1. **Wire the Three Switch Inputs to the Raspberry Pi Pico:**
   - **Upshift Switch** (rear `-Y`, lever pulled back): `NO -> GP2`, `COM -> GND`
   - **Downshift Switch** (front `+Y`, lever pushed forward): `NO -> GP3`, `COM -> GND`
   - **Top Thumb Button** (`+X` flex loop): `Pin 1 -> GP4`, `Pin 2 -> GND`
2. **Install `case_sleeve.stl`:** Slide the one-piece enclosure straight down over the stainless shaft so its side windows frame the silver anodized aluminum side plates flush (`52.0 mm` overall width), and secure it with `4x` `M3 x 12 mm` (`or #4-40 x 1/2"`) side screws at `Y = ±29.0 mm`.
3. **Install Upper Brass Coupling & Zero-Twist `knob.stl`:**
   - Thread the **second brass `1/4" NPTF` hex coupling** wrench-tight onto the top `1/4" NPT` threads of the stainless shaft *before* attaching the button leads.
   - Connect and thread your momentary thumb button into the top of `knob.stl`, slide the knob's internal hex chimney **straight down over the upper brass hex without rotating (`zero wire twist`)**, and snug the recessed rear `M3 x 8 mm` set screw against the brass flat.

---

## 4. Quick Trackside Adjustments (`Without Unbolting From Your Rig`)

- **Swap Detent Cassette Profiles (`15 seconds`):** Loosen the exposed front `M8` rig bolt (`Y = +76 mm`) by `1` turn and slide `detent_cassette.stl` straight out the front portal—no need to remove `case_sleeve.stl` or the knob.
- **Swap Medium (`200 lbf/in`) ↔ Heavy (`320 lbf/in`) Die Springs (`60 seconds`):** Remove the `4x` side `M3` case screws, lift `case_sleeve.stl`, pull the `1/4"-20` pivot axle bolt, swap springs, and re-insert the axle.

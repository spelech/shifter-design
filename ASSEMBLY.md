# Sequential Sim Shifter (`v6.4`) — Step-by-Step Illustrated Assembly Manual

Complete bench-to-rig build guide for the **52 mm Enclosed Motorsport Sequential Sim Shifter** (`v6.4` Brass-Coupled Shaft + `3/8"` Steel Spring-Pin Edition, built on the STEP-verified McMaster-Carr hardware kit in [`BOM.md`](BOM.md)).

![Live X-Ray Shift Kinematics — Detent Clack, Constant-Dwell Switch Cams & Steel Hard Stops](docs/assembly_assets/gif_02_shift_action_xray.gif)

---

## 1. Tools & Bench Supplies Required

| Tool | Size / Spec | Where It Is Used |
| --- | --- | --- |
| **Hex / Allen Keys** | **`5/32"`** (`included screws`), **`6 mm`** (`M8` rig bolts), **`2.5 mm`** (`M3` screws), **`7/16"` & `5/8"` (`or 16.5 mm`) wrenches** | `47065T259` clamp & hard-stop screws, `50785K92` brass stick/knob couplings, switches & case |
| **Open-End Wrench** | **`15/16"`** (`or adjustable crescent wrench`) | Snugging the external **`5/8"-11` thin jam nut (`94846A213`)** on the `3408A87` ball plunger |
| **Flathead Screwdriver** | Medium (`5–7 mm` tip) | Turning the back slot of `3408A87` during detent preload tuning |
| **Synthetic Grease** | Super Lube PTFE (`or white lithium grease`) | `1` dab on the `3x` `#10` Grade-8 detent washers & `Ø3/8"` 440C plunger ball |

---

## 2. 3D Printed Parts Checklist (`6` Rigid CF-PLA Parts + `2` Optional TPU Upgrades)

> [!TIP]
> **Testing the Bare Mechanism First:** You only need the **first `4` rigid parts** (`bearing_sleeve`, `base_tray`, `lever_core`, `detent_cassette`) to bolt up and test the complete shifting mechanism on your rig—`case_sleeve` and `knob` can be added anytime afterward!

| Part File | Material | Orientation & Supports | Infill / Walls |
| --- | --- | --- | --- |
| [`cad/stl/bearing_sleeve.stl`](cad/stl/bearing_sleeve.stl) | CF-PLA / PETG | Split to `2` objects, collar face flat on bed (**`0` supports**) | `100%` concentric |
| [`cad/stl/base_tray.stl`](cad/stl/base_tray.stl) | CF-PLA / PETG | Upright on flat bottom (`build-plate support` inside `7.35 mm` front tunnel only) | `4` walls, `40%` gyroid |
| [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) | CF-PLA / PA-CF | Upright (`build-plate support` under bearing cheeks & `-X` striker cams) | `5` walls, `80%` gyroid |
| [`cad/stl/detent_cassette.stl`](cad/stl/detent_cassette.stl) | CF-PLA / PA-CF | Upright (`build-plate support` under bottom `Slot-8` alignment key) | `5` walls, `80%` gyroid |
| [`cad/stl/case_sleeve.stl`](cad/stl/case_sleeve.stl) | CF-PLA / Matte PLA | **Flip `180°` upside-down** on flat top roof (**`0` supports!**) | `4` walls, `35%` gyroid |
| [`cad/stl/knob.stl`](cad/stl/knob.stl) | CF-PLA / Weighted PLA | Upright (**`0` supports**), `0.16–0.20 mm` layer height for crisp `1/4" NPT` threads | `5` walls, `50%+` gyroid |
| [`cad/stl/tpu_stop_caps_95a.stl`](cad/stl/tpu_stop_caps_95a.stl) *(Optional)* | **Black `95A` TPU** | As-exported (flat impact face on bed, **`0` supports**) | `100%` concentric |
| [`cad/stl/tpu_spring_shims_85a.stl`](cad/stl/tpu_spring_shims_85a.stl) *(Optional)* | **Clear `85A` NinjaFlex** | Flat on bed (**`0` supports**) | `100%` concentric |

---

## 3. Step-by-Step Assembly Sequence

### Step 1 — Prep `base_tray`: Hard-Stop Pedestals, TPU Shims, Microswitches & Pico

![Step 1 — Base Tray, TPU Shims, Hard-Stop Bolts & Switches](docs/assembly_assets/step_01_base_and_stops.png)

1. **Install the `2x` All-Metal Hard-Stop Pedestals (`Y = ±46.2 mm`):**
   - Drop **`2x` `95615A120` (`1/4"-20` nylon-insert locknuts, nylon collar facing UP)** straight into the top hex wells at `Y = ±46.2 mm`.
   - Thread **`2x` of the free `1/4"-20 x 1/2"` steel flanged button-head screws** (from the `47065T259` hardware bag) down through those locknuts using a **`5/32"` Allen key**:
     - **Bare steel stops:** set screw head crown **`5.05 mm`** above the flat pedestal top (`Z = 36.85 mm`).
     - **With `95A` TPU Damped Caps (`tpu_stop_caps_95a.stl`):** snap the black `95A` caps over both screw heads and turn each screw **`1.0 full turn` deeper** (`5/32"` hex key fits right through the `Ø4.8 mm` center hole in the cap!).
2. **Drop in `3/8"` Steel Spring Pins (`91259A617`) + TPU Anti-Ring Shims:** Drop **`2x` `91259A617` (`3/8" x 3/8"` alloy steel shoulder screws, head DOWN)** into the `Ø14.58 mm` counterbores inside both `Y = ±29.0 mm` spring cups—their hardened `Ø14.29 mm` heads form solid steel spring seats, and the `2x` **`85A` NinjaFlex shims** (`tpu_spring_shims_85a.stl`) slip right over the ground `3/8"` steel shoulders.
3. **Mount & Pre-Wire Both `7779K62` Omron Roller Microswitches (`Y = ±58.6 mm`):**
   - Crimp/solder `20–22 AWG` wires to the `.187"` quick-disconnect tabs (`COM` + `NO` — the `+X` corridor leaves the tabs in open air) and route the wires down the `+X` floor raceway back to the rear Pico cradle.
   - Drop `2x` `M3` (`or #4-40`) nuts into the inner side slots and secure each switch with `2x` `M3 x 16 mm` screws so **both stainless rollers face inward (`-X` side)**.
   - Drop `4x` `M3` (`or #4-40`) nuts into the top-entry side cheek slots at `Y = ±29.0 mm` (for holding `case_sleeve.stl` later) and screw the **Raspberry Pi Pico** onto the rear standoffs (`USB port facing straight down` into the bottom plug recess).

---

### Step 2 — Mount `base_tray` & `5537T951` Side Cheeks to Your `40x80` Rig Arm

![Step 2 — 40x80 T-Nuts and 5537T951 Anodized Cheeks](docs/assembly_assets/step_02_rig_and_cheeks.png)

1. Slide **`6x` of the free drop-in `M8` T-nuts** (included with `5537T951`) into your `40x80` profile slots:
   - **`2x` in the TOP slot** (`1` rear under `Y = -69.5 mm`, `1` front at `Y = +76.0 mm` for the pull-out cassette).
   - **`2x` in each SIDE slot** (`upper & lower` slots on left and right).
2. Set `base_tray` onto the top of the `40x80` arm and loosely start `1x` free `M8 x 16 mm` screw (+ M8 washer) in the rear `Y = -69.5 mm` access well.
3. Place both **`5537T951` `6-1/8"` silver anodized side brackets** against the left and right faces of the `40x80` profile (`their backside 2.1 mm Slot-8 alignment bosses snap directly into the profile slots and base_tray's relief pockets`) and bolt each cheek down with `2x` free `M8 x 16 mm` screws—leave one cheek slightly loose by `1` turn until Step 4 so the pivot spigots slip right in.

---

### Step 3 — Build the `lever_core` Sub-Assembly on the Bench (`Animated Sequence`)

![Animated Lever Core Build Sequence — 6 Steps](docs/assembly_assets/gif_01_lever_core_build.gif)

![Step 3 — Cutaway View of Assembled Lever Core](docs/assembly_assets/step_03_lever_core_cutaway.png)

> [!IMPORTANT]
> **Why `2x` Thin Jam Nuts (`94846A213`) Instead of a `5/8"-11` Nyloc?**
> A `5/8"-11` nylon-insert locknut is nearly **`20 mm` (`25/32"`) tall**—which would swallow `80%` of `3408A87`'s `24.9 mm` (`0.98"`) body! Using **one captive `3/8"` (`9.5 mm`) steel nut inside the pocket** + **one external `3/8"` jam nut tightened upward against the bottom of `lever_core`** creates a zero-backlash **jam-nut lock** (`>500 lbf` axial thread preload) in half the height while leaving full travel to tune detent force.

Follow this exact **6-step bench order** on `lever_core.stl`:

1. **Press in Both `608-2RS` Bearings (`±X` Cheeks):** Push one `608-2RS` (`8 x 22 x 7 mm`) bearing straight into the left cheek and one straight into the right cheek until seated flush against the internal shoulders.
2. **Slide Captive `5/8"-11` Nut #1 into the `+X` Pocket:** Take `1x` **`94846A213` (`5/8"-11` thin hex nut)** with two parallel flats facing front/rear (`±Y`) and push it all the way into the `+X` lower side slot until coaxial with the bottom bore.
3. **Thread in `3408A87` Ball Plunger + Jam Nut #2 (Before Sliding in the `4"` Bar!):**
   - Spin a **second `94846A213` (`5/8"-11` jam nut)** halfway onto the `3408A87` plunger body (`ball pointing DOWN`).
   - Thread `3408A87` up from the bottom into captive Nut #1 until roughly `7–8 mm` of body protrudes below `lever_core`. *(Because the `4"` bar isn't installed yet, you can also reach a flathead screwdriver straight down the `Ø8.5 mm` top access bore into `3408A87`'s rear slot!)*
4. **Slide the `47065T259` `4"` Aluminum Spine Through the `Y` Slot:** Slide the `7/8" x 4" x 3/16"` anodized bar straight through `lever_core` from front or back until its inner pair of holes (`Y = ±12.70 mm`) lines up with the vertical clamp bores.
5. **Lock the Spine with `2x` Free `1/4"-20 x 1/2"` Screws + `2x` `95615A120` Nylocs:**
   - Slide **`2x` `95615A120` `1/4"-20` locknuts** (`nylon ring UP`) into the diagonal `-X` upper slots.
   - Insert the **`2x` remaining free `1/4"-20 x 1/2"` flanged button-head screws** straight UP through the bottom `Ø14.4 mm` access wells at `Y = ±12.70 mm` and tighten snugly with your `5/32"` Allen key.
6. **Press in Lower `50785K92` Brass Hex Coupling, Thread `4830K138` Stick & Feed Wire:**
   - Press **`1x` `50785K92` (`1/4" NPTF` machined brass hex coupling)** straight down into the top hex socket of `lever_core` until seated on the `Z = 69.5 mm` internal shelf (`40%` of the brass hex remains exposed above the turret!).
   - Feed your twisted `20–22 AWG` button wire pair down the center of the `6"` `304SS` pipe (`4830K138`), through the `Ø13.02 mm` brass bore, and out the **`+X` pivot-height wire exit (`Z = 60 mm`)**, then hold the exposed brass hex with a `5/8"` / `16.5 mm` wrench while tightening the pipe (`zero wrench torque on the plastic!`). Secure the wire loop to the `+X` strain-relief eye with a mini zip-tie.

---

### Step 4 — Drop Onto Die Springs & Bolt Through the `91257A553` Main Pivot Axle

![Step 4 — Main Pivot Stack-Up & Stepped Bearing Sleeves](docs/assembly_assets/step_04_pivot_bolt_stackup.png)

1. Drop your chosen centering springs into `base_tray`'s `Y = ±29.0 mm` cups:
   - **Medium GT3 (`2x Blue 9573K32`, `200 lbf/in`)**, **Heavy Rally (`2x Red 9584K32`, `320 lbf/in`)**, or **Asymmetric (`1 Blue + 1 Red` = `260 lbf/in`)**.
2. Lower the `lever_core` assembly between the `5537T951` cheeks so the bare ends of the `47065T259` aluminum spine sit squarely on the two die springs.
3. Push the **`2x` stepped `bearing_sleeve.stl` spigots** from the *outside* through the upper `Ø9.0 mm` holes in both `5537T951` cheeks—their `Ø8.00 mm` nose enters the `608-2RS` inner races while their `Ø10.80 mm` inner step spaces the bearings cleanly off the cheeks.
4. Slide **`1x` `91257A553` (`1/4"-20 x 2-3/4"` Grade-8 partially threaded hex bolt)** + `1/4"` flat washer all the way through (`its smooth 2.00" unthreaded steel shank supports both bearing sleeves!`), add a `1/4"` washer + **`1x` `95615A120` `1/4"-20` locknut** on the outside, and torque both the `M8` cheek bolts and `1/4"-20` pivot nut snug. *(Because `bearing_sleeve` clamps only the `608` inner races, tightening the pivot nut produces zero bearing drag!)*

---

### Step 5 — Slide In the Curved `#10` Grade-8 Washer Cassette & Tune Detent Clack

![Step 5 — Curved 3-Pocket Washer Cassette & Preload Adjustment](docs/assembly_assets/step_05_cassette_and_preload.png)

1. Press **`3x` `98023A114` (`#10` SAE Grade-8 yellow-chromate hardened steel washers)** into the curved `R = 56 mm` pockets (`-12.94°`, `0°`, `+12.94°`) in `detent_cassette.stl` and apply a thin film of PTFE grease across the `3` washers.
2. Slide `detent_cassette.stl` straight into the front tunnel of `base_tray` until the `Ø3/8"` plunger ball clicks dead-center into the middle washer (`0.0°`), then snug the single front **`M8 x 16 mm`** rig bolt at `Y = +76 mm`.
3. **Dial In Your Exact Shift Feel (Open-Skeleton Test!):**
   - Because `v6.2`/`v6.3` uses **all-metal `1/4"-20` hard stops** and **uncrushable `R = 61.65 mm` constant-dwell switch cams**, it is **`100%` safe to slam-test full shifts right now with the case off!**
   - Turn `3408A87` UP or DOWN by hand (`1/2 turn` at a time) until breakaway clack feels crisp and the die springs snap the stick decisively back to `0.0°`, then **lock the external `5/8"-11` jam nut (`94846A213`) firmly upward against the bottom of `lever_core`** with your `15/16"` wrench.
   - Fine-tune either `1/4"-20` hard-stop screw (`5/32"` Allen key) if you want the stop tighter or closer to the `±12.94°` pocket clack.

---

### Step 6 — Pico Wiring, `1-Pc` Motorsport Case Sleeve & Knob

![Animated Serviceability — Cassette Slide-In & 1-Pc Case Drop-On](docs/assembly_assets/gif_03_case_and_cassette.gif)

![Step 6 — Completed Enclosed Motorsport Sequential Shifter](docs/assembly_assets/step_06_case_and_knob.png)

1. **Connect `3` Switch Pairs to the Raspberry Pi Pico:**
   - `SW_UP` (`7779K62` Rear `-Y`, pulled back): `NO -> GP2`, `COM -> GND`
   - `SW_DOWN` (`7779K62` Front `+Y`, pushed forward): `NO -> GP3`, `COM -> GND`
   - `SW_ALT` (`Top Knob Button` via `+X` flex loop): `Pin 1 -> GP4`, `Pin 2 -> GND`
2. **Drop On `case_sleeve.stl`:** Slide `case_sleeve.stl` straight down over the `6"` stainless stick so its side cutouts frame the silver `5537T951` aluminum cheeks flush (`52.0 mm` total width) and lock it with `4x` `M3 x 12 mm` (`or #4-40 x 1/2"`) side screws at `Y = ±29.0 mm`.
3. **Thread On Upper `50785K92` Brass Coupling & Slide On Zero-Twist `knob.stl`:**
   - Thread the **`2nd` `50785K92` brass hex coupling** wrench-tight onto the top `1/4" NPT` threads of `4830K138` *before* connecting the top button.
   - Connect/snap your top thumb button into `knob.stl`, slide `knob.stl`'s internal hex chimney **straight down onto the `50785K92` brass hex without rotating (`zero wire twist!`)**, and snug the flush rear `M3 x 8 mm` set screw against the brass hex flat.

---

## 4. Quick-Swap Trackside Maintenance (`Without Removing the Shifter`)

- **Swap `3`-Pocket ↔ `2`-Pocket ↔ `1`-Pocket Detent Feel (`15 seconds`):** Loosen the exposed front `M8` screw (`Y = +76 mm`) by `1` turn and slide `detent_cassette.stl` straight out the front—**no need to remove `case_sleeve.stl` or the knob!**
- **Swap Blue (`200 lbf/in`) ↔ Red (`320 lbf/in`) Die Springs (`60 seconds`):** Remove the `4x` side `M3` case screws, lift `case_sleeve.stl`, pull the `1/4"-20` pivot bolt, swap springs, and drop back together.

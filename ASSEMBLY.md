# Illustrated Assembly Manual — Sequential Sim Shifter (`v8.9`)

Step-by-step **10-stage Lego-style build guide** for the **57.6 mm Enclosed All-Metal Sequential Sim Shifter** (`±13.4°` throw). Every step lists its exact [BOM](BOM.md) Line #, McMaster SKU, printed `.stl` file(s), and fastener count—verified automatically by `pytest` so zero parts are left unaccounted for.

> [!TIP]
> **Press-Free, Glue-Free & Zero-Tap Design:** Every bronze pivot bushing, hex nut, steel detent pin, and brass coupling installs by hand or bolt-draw—**no arbor press, no CA glue, no heat-set inserts, no zip-ties, and zero M2 screws**. Ready-to-slice Prusa MK3.5S profiles live in [`cad/slicer/mk35s/README.md`](cad/slicer/mk35s/README.md).

---

## 1. Tools & Bench Supplies Required

- **Hex Keys:** `2.5 mm` (`M3` SHCS), `5/32"` (`5/16"` shoulder pivot), `5 mm` or `6 mm` (`M8` rig bolts)
- **Wrenches:** `7/16"` (`1/4"-20` pivot locknut), `7/8"` (`50785K142` `1/4" NPSL` brass locknuts), `5/8"-11` ball-plunger wrench (or wide flathead)
- **Flathead Screwdriver & Wiring Tools:** Small (`3 mm` blade for `7618K614` Euro strip clamps), `22 AWG` wire stripper/crimper, soldering iron (Pico header pads)
- **Consumables:** Light PTFE grease film (on `3 × 24 mm` `98380A133` stainless detent dowel pins) + drop of blue threadlocker (lower `1/4" NPT` pipe)

---

## 2. 3D Printed Parts Checklist (`13` Rigid STLs — `100%` Support-Free)

| STL File | Material | Bed Orientation & Supports | Recommended Print Settings |
| --- | --- | --- | --- |
| [`cad/stl/base_core.stl`](cad/stl/base_core.stl) *(181.8 mm Unified Mechanical Core)* | CF-PLA / PETG | Flat on `Z = 0` (**`0` supports**, flat-roofed `+X` wire tunnel, `0` gables) | `4` walls, `30%` cubic |
| [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl) *(Transverse Side-USB Electronics Tray)* | CF-PLA / PETG | Flat on `Z = 0` (**`0` supports**) | `4` walls, `30%` cubic |
| [`cad/stl/switch_mount_rear.stl`](cad/stl/switch_mount_rear.stl) & [`switch_mount_front.stl`](cad/stl/switch_mount_front.stl) *(17 mm YZ Switch Cartridges)* | CF-PLA / PETG | **`+X` inner face flat on bed (`--rotate-y +90`, `0` supports)** | `4` walls, `30%` cubic |
| [`cad/stl/switch_cam_rear.stl`](cad/stl/switch_cam_rear.stl) & [`switch_cam_front.stl`](cad/stl/switch_cam_front.stl) *(Bolt-On YZ Dwell Cams)* | CF-PLA / PA-CF | **`-X` outer face flat on bed (`--rotate-y -90`, `0` supports)** | `5` walls, `50%` cubic |
| [`cad/stl/pico_keeper.stl`](cad/stl/pico_keeper.stl) *(Non-Conductive Pico Retention Bar)* | **Neat PLA / PETG** | **`-X` face flat on bed (`--rotate-y -90`, `0` supports)** | `4` walls, `30%` cubic |
| [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) *(25.4 mm Glue-Free Boltless Wedge)* | CF-PLA / PA-CF | **Upright on `Z = 0` (`0` supports, `0` brim)** | `0.15 mm` layers, `5` walls, `50%` cubic |
| [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) *(Rocker Core w/ 45° Cam Ears & Reinforced Collar)* | CF-PLA / PA-CF | **Lay `-X` cheek flat on bed (`--rotate-y -90`, `0` supports)** | `5` walls, `50%` cubic |
| [`cad/stl/case_rear.stl`](cad/stl/case_rear.stl) & [`case_front.stl`](cad/stl/case_front.stl) *(2-Pc Slide-In Clamshell w/ `-`/`+` Roof Icons & Side USB)* | CF-PLA / Matte PLA | **Flip `180°` upside-down** on flat `Z = 92 mm` roof (**`0` supports**) | `4` walls, `35%` gyroid |
| [`cad/stl/knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) *(24 mm Default Rally Grip)* | CF-PLA / PLA | **Lay `+X` flat cheek on bed (`--rotate-y +90`, `0` supports, `0` brim)** | `0.15 mm` layers, `5` walls, `50%` cubic |
| [`cad/stl/knob.stl`](cad/stl/knob.stl) *(19 mm Barrel Knob Variant)* | CF-PLA / PLA | Upright (**`0` supports**, `5 mm` outer brim) | `0.15 mm` layers, `5` walls, `50%` cubic |

---

## 3. 10-Step Lego-Style Assembly Sequence

### Step 1 — Join the 2-Piece Modular Base Chassis & Pre-Mount `7618K614` Euro Strip on the Bench

![Step 1 — 2-Piece Modular Base Core & Front Electronics Tray](docs/assembly_assets/step_01_modular_base.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | [`base_core.stl`](cad/stl/base_core.stl) *(181.8 mm unified mechanical core)* | Printed |
| `1×` | [`base_electronics.stl`](cad/stl/base_electronics.stl) | Printed |
| `2×` | `M3 × 8 mm` SHCS + `2×` `M3` hex nuts *(straight lap-joint locks)* | [BOM Sec. 3](BOM.md) |
| `1×` | `6`-circuit touch-safe screw-clamp Euro terminal strip | [BOM Line 15 · `7618K614`](BOM.md) |
| `2×` | `M3 × 22 mm` SHCS + `2×` `M3` hex nuts *(bench-mounted Euro strip)* | [BOM Sec. 3](BOM.md) |

1. Mate `base_electronics.stl` onto `base_core.stl`'s symmetric straight rectangular lap joint (`0` angled dovetails), drop **`2×` `M3` hex nuts** into the symmetric lap-ear pockets (`X = ±15.5, Y = +78.5 mm`), and snug **`2×` `M3 × 8 mm` SHCS** (recessed cleanly inside the `±X` slide-rail grooves; tighten over a bench edge or once mounted on the `40×80` arm, which overhangs the `40 mm` rail cleanly).
2. **Pre-mount `7618K614` on the bench BEFORE bolting the base to your rig (Intentional Sequence):** Drop **`2×` `M3 × 22 mm` SHCS** down through the transversely mounted `7618K614` Euro strip into `base_electronics.stl` (`X = ±16.00 mm, Y = +102.50 mm`), flip the base over on the bench, push **`2×` `M3` hex nuts** up into the bottom hex traps to engage the bolts, and snug tight. Once mounted onto the `40×80` rig in Step 4, the nuts stay permanently captured and pre-tensioned.

---

### Step 2 — Drop In `3/8" × 5/8"` Internal-Spring Hard-Stop Shoulder Pins

![Step 2 — Hardened 3/8"×5/8" Internal-Spring Hard-Stop Shoulder Pins](docs/assembly_assets/step_02_stops_and_pins.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `2×` | `3/8" × 5/8"` alloy-steel shoulder screws *(internal-spring hard-stop & coil-guide pins)* | [BOM Line 9 · `91259A621`](BOM.md) |

1. Drop **`2×` `3/8" × 5/8"` hardened shoulder screws (`91259A621`, head DOWN)** straight along the `±6.5°` coaxially canted unbroken 360° `Ø14.45 mm` bottom sockets (`PIN_Z_BOT = 3.66 mm`) inside both `Y = ±36.50 mm` spring cups.
2. Each `34.925 mm` OAL pin sits on a solid CF-PLA floor bridging across the `8 mm` Slot-8 T-slot onto both `40×80` extrusion flanges; the `±6.5°` inward cant aligns the hardened tip squarely with the tilted `47065T259` aluminum spine bar at exact `±13.40°` (`<= 0.01 mm` contact, zero separate stop pedestals or locknuts required).

---

### Step 3 — Mount Omron `7779K62` Roller Switches in Integrated Base Bays

![Step 3 — Integrated Switch Bays & Omron V-15G5 Roller Switches](docs/assembly_assets/step_03_switch_cartridges.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` ea | [`switch_mount_rear.stl`](cad/stl/switch_mount_rear.stl), [`switch_mount_front.stl`](cad/stl/switch_mount_front.stl) | Printed |
| `2×` | Omron V-15G5 short roller-lever microswitches | [BOM Line 5 · `7779K62`](BOM.md) |
| `4×` | `90°` insulated flag `.187"` quick-disconnects *(both `NO` & `COM` tabs, pointing `+X`)* | [BOM Line 14 · `7820K11`](BOM.md) |
| `4×` | `M3 × 14 mm` SHCS + `4×` `M3` hex nuts *(switch mounting)* | [BOM Sec. 3](BOM.md) |
| `2×` | `M3 × 8 mm` SHCS + `2×` `M3` hex nuts *(switch cartridge dovetail lock)* | [BOM Sec. 3](BOM.md) |

1. Crimp pre-cut `22 AWG` switch leads (see **Step 9 Wire Cut-Length Table**) onto **`4×` `7820K11` `90°` flag spades** and push fully onto both `NO` and L-bent `COM` `.187"` blades of both **`7779K62`** switches with crimp barrels pointing straight `+X`.
2. Seat **`4×` `M3` hex nuts** into the open-back hex recesses on the `-X` face of flat-printed **`switch_mount_rear.stl`** and **`switch_mount_front.stl`**, mount both pre-wired **`7779K62`** switches (**tabs UP `+Z` at `SW_Z_CTR = 45.00 mm`, stainless rollers trailing DOWN facing inward `∓Y`**) with **`4×` `M3 × 14 mm` SHCS** *(no washers under bolt heads)*, then drop each cartridge straight down into `base_core`'s `17.0 mm` vertical dovetail receivers (`Z = 11.80..28.80 mm`) and lock from `-X` at `Z = 20.30 mm` with **`2×` `M3 × 8 mm` SHCS** + captive `M3` nuts.
3. Feed the `2×` far-side switch leads (`Downshift COM` lower at `Z ≈ 6.65 mm`, `Downshift NO` upper at `Z ≈ 8.55 mm`) forward through `base_core`'s **enclosed `3.40 × 4.40 mm` flat-roofed `+X` wire tunnel** (`X = +14.70..+18.10 mm, Z = 5.40..9.80 mm`, `0` gables, `1.85 mm` solid side walls), clearing the front M8 well (`Y = +79.30 mm`) before sweeping smoothly into transverse Euro Poles `4–5` (`-Y` side), while the near-bay upshift leads sweep directly into Poles `3–4`.

---

### Step 4 — Bolt Modular Base & `5537T951` Aluminum Side Plates to Your `40×80` Rig

![Step 4 — 40x80 T-Nuts and 6 mm Anodized Aluminum Side Plates](docs/assembly_assets/step_04_rig_and_cheeks.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `2×` | `6-1/8"` anodized aluminum side plates *(incl. `6× M8×16` screws & `6× M8` T-nuts)* | [BOM Line 1 · `5537T951`](BOM.md) |
| `6×` | `M8` (or `5/16"`) flat washers | [BOM Sec. 3](BOM.md) |

1. Drop **`6×` `M8` T-nuts** into your `40×80` extrusion slots: `2×` in the top slot (`Y = -65.00 mm` hidden internal rear well & `Y = +79.30 mm` front well) and `2×` in each side slot.
2. Set the assembled base onto the `40×80` top face and loosely start **`2×` `M8 × 16 mm` screws + washers** (both wells are `Ø18.6 mm` with equalized `6.00 mm` seat floors and hidden completely inside the slide-in clamshell; snug to **`~2–3 N·m`** in plastic wells—do not crank to full metal-bracket torque).
3. Index both **`5537T951` side plates** onto the side slots (straddling `base_core`) and tighten all **`6×` `M8` rig bolts** snug.

---

### Step 5 — Bench-Assemble `lever_core`: Bolt-On Switch Cams, Bronze Bushings, `94846A213` Nut & `3408A87` Plunger

![Animated Lever Core Build Sequence — 6 Stages](docs/assembly_assets/gif_01_lever_core_build.gif)

![Step 5 — Lever Core Cutaway: Bushings, Lowered Nut & Bare Recess Bore](docs/assembly_assets/step_05_lever_plunger_bushings.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | [`lever_core.stl`](cad/stl/lever_core.stl) | Printed |
| `1×` ea | [`switch_cam_rear.stl`](cad/stl/switch_cam_rear.stl), [`switch_cam_front.stl`](cad/stl/switch_cam_front.stl) | Printed |
| `4×` | `M3 × 10 mm` SHCS + `4×` `M3` hex nuts *(bolt-on switch cams)* | [BOM Sec. 3](BOM.md) |
| `2×` | SAE 841 oil-embedded flanged bronze sleeve bearings | [BOM Line 11 · `6338K453`](BOM.md) |
| `1×` | `5/8"-11` thin hex jam nut *(captive inside lowered `Z=17..27 mm` chute)* | [BOM Line 12 · `94846A213`](BOM.md) |
| `1×` | `5/8"-11` `440C` ball-nose spring plunger (`3408A125`) | [BOM Line 6 · `3408A87`](BOM.md) |

1. **Bolt On Both Lathe-Style Switch Cams (`switch_cam_rear.stl` & `switch_cam_front.stl`):** Drop **`4×` `M3` hex nuts** straight down from `+Z` into `lever_core`'s top nut slots (`X = -10.30 mm, Y = ±25.60 / ±38.80 mm`), seat `switch_cam_rear.stl` and `switch_cam_front.stl` into the self-centering `45°` V-ear pockets flush on `-X = -18.30 mm`, and snug **`4×` `M3 × 10 mm` SHCS** onto their flat counterbore bearing shoulders.
2. **Seat Both Flanged Bronze Bushings (`6338K453`):** Push one bushing into each `Ø11.24 mm` cheek bore by hand or bolt-draw until its `1/16"` flange rests flush against `X = ±18.30 mm` (`0.09 mm/side` free-running clearance inside `5537T951`'s `±20.00 mm` side plates).
3. **Slide Captive `94846A213` Nut into Lowered `+X` Chute:** Orient parallel hex flats front/rear (`±Y`) and push the `9.83 mm`-tall nut fully into the lowered `Z = 16.94..26.89 mm` chute (`23.99 × 9.95 mm`, `2.16 mm` full-perimeter side walls).
4. **Thread in `3408A87` Ball Plunger (Shim-Disc Dead-Stop Preload):** Thread the plunger (`ball DOWN`) up through the bottom `Ø15.98 mm` guide bore and captive nut using a `5/8"-11` ball-nose plunger wrench until it bottoms solidly against the **`Z = 30.50 mm` flat dead-stop ceiling** (`0 mm` shim = lightest zero-rattle snap; drop an optional `0.5 / 0.75 / 1.0 mm` printed `Ø15 mm` shim disc above the plunger for medium-to-heavy rally preload with zero thread creep).

---

### Step 6 — Lock `47065T259` Spine Bar (`2× M3×16`), Lower Brass Coupling & `6"` Stainless Shaft

![Step 6 — Assembled Lever Core, 4" Aluminum Spine Bar & 6" Stainless Shaft](docs/assembly_assets/step_06_lever_spine_and_shaft.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | `4"` silver anodized aluminum spine bar | [BOM Line 2 · `47065T259`](BOM.md) |
| `2×` | `M3 × 16 mm` SHCS + `2×` `M3` hex nuts *(outboard spine keepers at `Y = ±39.75 mm`)* | [BOM Sec. 3](BOM.md) |
| `1×` | Machined brass `1/4" NPSL` hex locknut *(lower, captive in `lever_core`)* | [BOM Line 8 · `50785K142`](BOM.md) |
| `1×` | `1/4" NPT × 6"` hollow `304SS` pipe shaft | [BOM Line 7 · `4830K138`](BOM.md) |
| `4×` | `22 AWG` lighted-button conduit leads (`360 mm` cut length) | [BOM Sec. 3](BOM.md) |

1. Slide **`2×` `M3` hex nuts** from `+X` into `lever_core`'s above-bar hex chutes (`Z = 56.00 mm, Y = ±39.75 mm`), slide the **`47065T259` aluminum spine bar** horizontally through the center hub tunnel until its outer holes align with `Y = ±39.75 mm`, and snug **`2×` `M3 × 16 mm` SHCS** down from the top (`2.5 mm` hex key — `0` plastic threads, `~0.2 mm` axial float, tips stop well above the die-spring faces).
2. Slide **`1×` `50785K142` brass hex locknut** into `lever_core`'s `+X` captive hex chute (`Z = 75.50..82.10 mm`, finger-retain while starting), apply a drop of blue threadlocker to the lower `4830K138` `1/4" NPT` pipe threads, and thread the pipe down through the `Ø14.0 mm` guide collar into the brass locknut until snug (`~10 mm` ASME `L2` engagement; the raised locknut + open `Ø14.0 mm` bore down to `Z = 69.5 mm` lets the tapered NPT pipe tighten freely in the brass nut while giving generous room underneath for the 4 button wires to escape into the conduit).
3. Feed **`4×` `22 AWG` button leads** (`NO, COM, LED+, LED-`, `360 mm` each) down the hollow **`4830K138` stainless pipe**, through `lever_core`'s `Ø8.4 → Ø13.8 mm` entry funnel & `Ø6.80 mm` swept teardrop conduit, and out the `+X/+Y` hub exit (`Z = 67.2 mm`).

---

### Step 7 — Insert `2× 3 × 24 mm` Stainless Dowel Pins (`98380A133`) into Glue-Free `detent_insert` & Drop In

![Step 7 — Boltless Top-Drop Curved R=56 mm Detent Insert](docs/assembly_assets/step_07_detent_insert_dropin.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | [`detent_insert.stl`](cad/stl/detent_insert.stl) *(upright `25.4 mm` glue-free boltless YZ-wedge)* | Printed |
| `2×` | `3 mm × 24 mm` hardened `416` stainless steel dowel pins *(smooth ground `±6.5°` speed-bump detent pins)* | [BOM Line 12 · `98380A133`](BOM.md) |
| — | Light PTFE grease film | [BOM Sec. 3](BOM.md) |

1. Push **`2×` `3 × 24 mm` `98380A133` ground stainless dowel pins** horizontally into the `±6.5°` pin bores of upright `25.4 mm` `detent_insert.stl` so each `24 mm` pin sits centered (`0.70 mm` recessed per side) across both symmetric `4.70 mm` solid side walls and the central ball track (**zero glue and zero nuts required**), then wipe a light PTFE grease film across the two ground pins.
2. Drop `detent_insert.stl` straight down into `base_core`'s `16°` self-centering YZ-wedge pocket—downward plunger preload self-locks both the wedge and the horizontal dowel pins inside the `X = ±12.85 mm` pocket walls.

---

### Step 8 — Install Centering Die Springs, `5/16"` Pivot Axle & Tune Feel

![Step 8 — Die Springs & Ground 5/16" Shoulder-Screw Pivot Axle](docs/assembly_assets/step_08_springs_and_pivot.png)

![Animated X-Ray Shift Action — ±13.4° Throw & Detent Snap](docs/assembly_assets/gif_02_shift_action_xray.gif)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `2×` | Blue medium die springs (`200 lbf/in`, GT3) **or** Red heavy (`320 lbf/in`, Rally) | [BOM Line 3 · `9573K32`](BOM.md) / [Line 4 · `9584K32`](BOM.md) |
| `1×` | `5/16" × 2"` ground alloy-steel shoulder screw *(main pivot axle)* | [BOM Line 10 · `91259A591`](BOM.md) |
| `1×` | `1/4"-20` nylon-insert locknut + `1×` `1/4"` flat washer | [BOM Line 13 · `95615A120`](BOM.md) |

1. Set **`2×` die springs (`9573K32` Blue or `9584K32` Red)** over the `3/8"` steel guide pins and lower the assembled `lever_core` between the `5537T951` side plates.
2. Slide the **`91259A591` `5/16" × 2"` shoulder screw** from `-X` through both bronze bushings to `+X`; install `1×` `1/4"` flat washer (optional `0.5 mm` shim wrap in the `Ø9.0 mm` cheek holes if you want zero radial play) + **`1×` `95615A120` locknut** (`5/32"` hex + `7/16"` wrench/socket — cleared by the enlarged `Ø20.5 mm` clamshell cutout). Snug the nylon-insert locknut to zero axial play **without over-torquing** (intentional stackup: the `50.80 mm` shoulder ends `1.20 mm` inside the `+X` outer plate face, so cranking the nut tight would bow the cantilevered `+X` plate inward).
3. Slam-test shifts open-frame: verify both `7779K62` rollers roll smoothly up the `YZ` cam ramp, click cleanly at `±9.5°`, and dwell at constant `~1.88 mm` plunger-axis travel (`2.35 mm` radial cam depth, `0.48 mm` spare overtravel margin) all the way to the `±12.9°` detent snap and `±13.4°` steel stops. To change plunger preload, pull the pivot axle, lift `lever_core` out on the bench, and swap the calibrated shim disc behind `3408A87`.

---

### Step 9 — Wire `7618K614` Euro Strip, Seat On-Edge Pi Pico & Install Zero-Twist Knob

![Step 9 — Bolt-Down Euro Terminal Strip, On-Edge Pi Pico & Zero-Twist Knob](docs/assembly_assets/step_09_electronics_and_knob.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | Raspberry Pi Pico (`RP2040`, prebuilt [`shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2)) + `6×` `22 AWG` jumpers | [BOM Sec. 3](BOM.md) |
| `1×` | [`pico_keeper.stl`](cad/stl/pico_keeper.stl) *(neat PLA/PETG retention bar)* + `1×` `M3 × 10 mm` SHCS + `1×` `M3` hex nut *(top tab)* | Printed / [BOM Sec. 3](BOM.md) |
| `1×` | Machined brass `1/4" NPSL` hex locknut *(upper, captive in `knob`)* | [BOM Line 8 · `50785K142`](BOM.md) |
| `1×` | [`knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) *(24 mm default + `2× M3×8` + `2× M3` nuts)* or [`knob.stl`](cad/stl/knob.stl) *(19 mm)* + lighted pushbutton | Printed / [BOM Sec. 3](BOM.md) |

#### Electrical Harness (`100%` Self-Contained on `base_electronics` + Zero-Wire Slide-In Clamshell)

```mermaid
flowchart LR
    subgraph Knob["Knob (19 mm or 24 mm lighted button)"]
        Btn["Button NO / COM + LED+ / LED- (4x 22 AWG)"]
    end
    subgraph Shaft["Hollow 1/4 NPT Pipe + Lever Core"]
        Pipe["Ø9.25 mm pipe -> lever conduit -> +Y/+X hub exit"]
    end
    subgraph Base["Modular Base Core + Transverse Electronics Tray (Upshift Side)"]
        SwUp["Near-bay switch 7779K62 + 7820K11 flags (Upshift +)"]
        SwDn["Far-side switch 7779K62 + 7820K11 flags (+X wire tunnel, Downshift -)"]
        Euro["Transverse 7618K614 6-Circuit Touch-Safe Euro Strip (2x M3x22, Poles 0..5)"]
        Pico["Transverse On-Edge Pi Pico + pico_keeper (Top Pins 21..40, -X Side USB)"]
    end
    subgraph Case["2-Pc Slide-In Bolted Fastback Clamshell (0 Wires, 0 Magnets)"]
        Cover["Solid closed - nose · + fastback w/ -X side Micro-USB window"]
    end
    Btn --> Pipe -->|"Dynamic S-loop (R >= 12.6 mm, Poles 0..2)"| Euro
    SwUp -->|"R >= 6.95 mm sweep (Poles 3..4)"| Euro
    SwDn -->|"R >= 6.95 mm +X tunnel (Poles 4..5)"| Euro
    Euro -->|"6x monotonic top-edge jumpers (Pins 21,23,24,27,33,34 / Pin 40 5V)"| Pico
    Pico -->|"Straight -X Side Micro-USB"| PC["PC 1000 Hz HID"]
```

[Interactive Mermaid Studio](https://preview.wileyriley.com/m-shifter-v89-harness/) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNqFVG1vmzAY_CuP-EQVSIDQpKm0SgtJ1ypNG5V07bRMkwNOYDU2wmaka_vf9xj6lnTq-GKwueO4O_veiERMjUNjxUQVJaRQcHa54ICXLJfrguQJTLhYfl8YegDTHUCWgSjA8_UNS9eJojEsS6UE31sYPxqwvoaKI2xYr8D5BXQguJhCC87GoxY-4GCD6W_A8-Dz9ZdXLOXxjoIwISuFXCeCoUxwOz6cz-YwS3Oq-ehvWkAgCrr1eb2KmEXpOPHBoO3ta725hthHwGpMJHhcpkpPtL51WjeQlEugm1R9oGVIpKadirhkpKgf62-jkHlBuERenBkzGqlC8DSSevoOzKtcJulKQZjGdNunsLrKkfGcksJe4quySlWUQL_fH0x6HvL2Dzxn4rqwYmQtX5lauzQj7fcxskj8xn9p8HerFHWrknPKLBiJijfE9jbxuCwEEr_5u37PPZj0XB96dpAWkbZwLsoosUOyovX7EKoizcH0NjDtbjzPgplgVILTbu_v7cQU7bBfcHscrymu1IuoPMfh5y2lOWZmzkWO81yC57bbvmOBfVObClfh8KMSBU1wnj2LIGQIsE85DAXT9T0mUi1JdAsBI5lMKGNgOnCN9kgLHJiSNadKbgsPBMpFwlAgGURMSCSygeMIunTLPipfPRNXHa2zDmaaRoWwUS36z2NRvdeMOwdsLGVdcLx5WBijO06yFJXbTKAB5iUcfQLXa_ew1W_M9VDjQ51Aw6S79cRQI3rtQb0PZIVugtnguujjO9yI_wuHpWn68oz1m0DfYuv8G2xvA5ngQumNAErkNtXB_iozTBIr-BSj5XUtz7e8vtXtWl0fzwZcAN-B_a81tW5BQ133oaHGghF9-LzE_2JrDQkwmVkAruM4cPIHTk5HaLNhGRktMpLGxuG9oRKa6aMvpitSMmU8Pv4FnaSD2Q)

1. Confirm **`7618K614`** is already pre-mounted onto `base_electronics.stl` from Step 1 (`2× M3 × 22 mm` SHCS).
2. **Pre-Cut & Strip All `14` `22 AWG` Stranded Leads (`Wire Cut-Length Table`):** Strip `6 mm` (`1/4"`) on Euro-strip clamp ends and `4 mm` on Pico solder / `.187"` flag / `.110"` spade ends:

| Harness Group | Lead / Signal | Source Terminal | `7618K614` Euro Pole & Side | CAD Routed Arc | Recommended Cut Length |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Pico Jumpers (`6×`)** | `LED+` (`3.3 V` PWM **or** `5 V` VBUS) | Pico `Pin 21 (GP16)` *(or `Pin 40 VBUS` on top!)* | **Pole `0`** (`+Y` Pico side, `X = +20 mm`) | `22 mm` *(`56 mm` Pin 40)* | **`45 mm`** *(`75 mm` for `Pin 40`)* |
| **Pico Jumpers** | `Button Common GND` | Pico `Pin 23 (GND)` | **Pole `1`** (`+Y` Pico side, `X = +12 mm`) | `23 mm` | **`45 mm`** |
| **Pico Jumpers** | `Top Button NO` *(Neutral / Rev)* | Pico `Pin 24 (GP18)` | **Pole `2`** (`+Y` Pico side, `X = +4 mm`) | `26 mm` | **`45 mm`** |
| **Pico Jumpers** | `Shift Up NO` *(near-bay switch)* | Pico `Pin 27 (GP21)` | **Pole `3`** (`+Y` Pico side, `X = -4 mm`) | `27 mm` | **`45 mm`** |
| **Pico Jumpers** | `Switch Common GND` | Pico `Pin 33 (GND)` | **Pole `4`** (`+Y` Pico side, `X = -12 mm`) | `22 mm` | **`45 mm`** |
| **Pico Jumpers** | `Shift Down NO` *(far-side switch)* | Pico `Pin 34 (GP28)` | **Pole `5`** (`+Y` Pico side, `X = -20 mm`) | `25 mm` | **`45 mm`** |
| **Switch Leads (`4×`)** | `Near-Bay Switch NO` *(Upshift)* | Near `7779K62` `NO` (`7820K11`) | **Pole `3`** (`-Y` harness side, `X = -4 mm`) | `81 mm` | **`105 mm`** |
| **Switch Leads** | `Near-Bay Switch COM` *(Upshift)* | Near `7779K62` `COM` (`7820K11`) | **Pole `4`** (`-Y` harness side, `X = -12 mm`) | `59 mm` | **`80 mm`** |
| **Switch Leads** | `Far-Side Switch COM` *(Downshift)* | Far `7779K62` `COM` (`7820K11`) | **Pole `4`** (wire tunnel `Z = 6.65` → `-Y`) | `266 mm` | **`295 mm`** |
| **Switch Leads** | `Far-Side Switch NO` *(Downshift)* | Far `7779K62` `NO` (`7820K11`) | **Pole `5`** (wire tunnel `Z = 8.55` → `-Y`) | `269 mm` | **`295 mm`** |
| **Shaft + Flex Loop (`4×`)** | `Top Button LED+` | Button `LED+` lug → pipe & flex loop | **Pole `0`** (`-Y` harness side, `X = +20 mm`) | `298 mm` | **`360 mm`** *(incl. knob & dynamic slack)* |
| **Shaft + Flex Loop** | `Top Button LED-` | Button `LED-` lug → pipe & flex loop | **Pole `1`** (`-Y` harness side, `X = +12 mm`) | `298 mm` | **`360 mm`** *(incl. knob & dynamic slack)* |
| **Shaft + Flex Loop** | `Top Button COM` | Button `COM` lug → pipe & flex loop | **Pole `1`** (`-Y` harness side, `X = +12 mm`) | `300 mm` | **`360 mm`** *(incl. knob & dynamic slack)* |
| **Shaft + Flex Loop** | `Top Button NO` | Button `NO` lug → pipe & flex loop | **Pole `2`** (`-Y` harness side, `X = +4 mm`) | `301 mm` | **`360 mm`** *(incl. knob & dynamic slack)* |

3. Flash [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) onto the Pico, solder the **`6×` top-edge Pico jumpers** above (`Pins 21, 23, 24, 27, 33, 34` — strictly monotonic, zero crossings! For full-brightness `5 V` internally-resisted arcade LEDs, solder Pole `0` to **`Pin 40 (VBUS 5 V)`**, which is also wide-open on the top edge), slide the Pico transversely into its on-edge slot (`Y = 126.5 mm`, USB exiting the side port toward your Skadis board when mounted with electronics on the upshift/seat side), seat **`1×` `M3` hex nut** into the back-wall tab recess (`X = 0, Z = 36.5 mm`), drop [`pico_keeper.stl`](cad/stl/pico_keeper.stl) into its center floor slot, and lock horizontally with **`1×` `M3 × 10 mm` SHCS** (`5.0 mm` above the Pico, `0` metal near GPIO pads — tighten **finger-snug `~0.15–0.25 N·m`**).
4. **Install knob & wire lighted pushbutton FIRST (prevents wire twist!):** Slide the **second `50785K142` brass locknut** into the `+X` captive hex chute of flat-printed [`knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) *(or `-Y` chute of [`knob.stl`](cad/stl/knob.stl))*, thread the knob onto the top `1/4" NPT` pipe threads, connect the `4× 22 AWG` shaft leads onto the `24 mm` illuminated arcade pushbutton (`NO, COM, LED+, LED-`) while the lower ends are still **unclamped**, seat the pushbutton barrel into the knob, and clamp with **`2×` `M3 × 8 mm` SHCS + `2×` captive `M3` nuts** (clocking the grip forward toward the wheelbase with the lower `M3 × 8` set screw).
5. **Clamp all leads into `7618K614` LAST:** Form a smooth gentle S-loop (`R >= 14 mm`) and clamp all `6` Pico jumpers (`+Y` side) and `8` harness leads (`-Y` side: `Pole 0 = LED+`, `Pole 1 = Button COM + LED-`, `Pole 2 = Button NO`, `Pole 3 = Near-Bay Upshift NO`, `Pole 4 = Shared Switch COM`, `Pole 5 = Far-Side Downshift NO`).

---

### Step 10 — Slide & Bolt 2-Piece Symmetric `57.6 mm` Fastback Clamshell

![Step 10 — Slide-In Bolted 2-Piece Fastback Clamshell](docs/assembly_assets/step_10_magnets_and_clamshell.png)

![Animated Serviceability — Slide-In Clamshell & Boltless Detent Access](docs/assembly_assets/gif_03_case_and_cassette.gif)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` ea | [`case_rear.stl`](cad/stl/case_rear.stl), [`case_front.stl`](cad/stl/case_front.stl) | Printed |
| `4×` | `M3 × 10 mm` SHCS + `4×` `M3` hex nuts *(semi-flush horizontal slide-rail locks)* | [BOM Sec. 3](BOM.md) |
| `1×` | Straight Micro-USB cable | [BOM Sec. 3](BOM.md) |

1. Drop **`4×` `M3` hex nuts** into the horizontal slide-rail nut pockets in `base_core` (`Y = -65.8 mm`) and `base_electronics` (`Y = +120.0 mm`).
2. Slide `case_rear.stl` (100% solid closed `-` downshift nose, zero rear cutout!) and `case_front.stl` (`+` upshift fastback with side Micro-USB window) onto the `45°` self-supporting horizontal `±X` rails until their roof alignment cones mate cleanly at `Y = 0` (`0` hinges, `0` magnets).
3. Lock both halves with **`4×` `M3 × 10 mm` SHCS** and plug your **straight Micro-USB cable** into the side port window (exiting outward toward the Skadis board when mounted with electronics on the upshift/seat side; unplug the cable before sliding `case_front` off)!

---

## 4. Quick Trackside Adjustments (`Without Unbolting From Your Rig`)

- **Open Clamshell in `10 Seconds` (`Knob Stays On!`):** Unplug the side Micro-USB cable, loosen `2×` `M3 × 10` rail-lock bolts, and slide `case_front` straight off `+Y` (or `case_rear` off `-Y`) for immediate access to Pico `BOOTSEL`, the `7618K614` Euro strip, hard-stop pins, and microswitches.
- **Swap Knob Variants (`30 Seconds`):** Loosen Poles `0–2` on the `7618K614` Euro strip, unthread `knob.stl` (or `knob_24mm_arcade.stl`) off the `1/4" NPT` pipe (`50785K142` stays captive in the knob), and thread on the alternate knob.
- **Swap Detent Insert Profiles or Die Springs (`60 Seconds`):** Slide both clamshell halves off `±Y`, pull the `5/16"` shoulder-screw pivot axle, lift `lever_core` out, and swap either the `2×` centering die springs or lift out the boltless `detent_insert.stl`—without ever unbolting the modular base or side plates from your aluminum rig!

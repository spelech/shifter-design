# Illustrated Assembly Manual — Sequential Sim Shifter (`v8.5`)

Step-by-step **10-stage Lego-style build guide** for the **52 mm Enclosed All-Metal Sequential Sim Shifter** (`±13.4°` throw). Every step lists its exact [BOM](BOM.md) Line #, McMaster SKU, printed `.stl` file(s), and fastener count—verified automatically by `pytest` so zero parts are left unaccounted for.

> [!TIP]
> **Press-Free & Zero-Tap Design:** Every bronze pivot bushing, hex nut, and brass coupling installs by hand or bolt-draw—**no arbor press, no heat-set inserts, no zip-ties, and zero M2 screws**. Ready-to-slice Prusa MK3.5S profiles live in [`cad/slicer/mk35s/README.md`](cad/slicer/mk35s/README.md).

---

## 1. Tools & Bench Supplies Required

- **Hex Keys:** `2.5 mm` (`M3` SHCS), `5/32"` (`1/4"-20` flanged screws & `5/16"` shoulder pivot), `5 mm` or `6 mm` (`M8` rig bolts)
- **Wrenches:** `7/16"` (`1/4"-20` locknuts), `7/8"` (`50785K142` `1/4" NPSL` brass locknuts)
- **Flathead Screwdriver:** Small (`3 mm` blade for `7618K614` Euro strip clamps) & wide (`5/8"-11` ball plunger slot)
- **Consumables:** Cyanoacrylate (CA) superglue (`3× #10` washers & optional magnet seating) + light PTFE grease film

---

## 2. 3D Printed Parts Checklist (`11` Rigid CF-PLA STLs)

| STL File | Material | Bed Orientation & Supports | Recommended Print Settings |
| --- | --- | --- | --- |
| [`cad/stl/base_core_rear.stl`](cad/stl/base_core_rear.stl), [`base_core_center.stl`](cad/stl/base_core_center.stl), [`base_core_front.stl`](cad/stl/base_core_front.stl) *(or 1-pc [`base_core.stl`](cad/stl/base_core.stl))* | CF-PLA / PETG | Flat on `Z = 0` (**`0` supports**) | `4–5` walls, `40%` gyroid |
| [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl) *(Front Electronics Tray)* | CF-PLA / PETG | Flat on `Z = 0` (**`0` supports**) | `4` walls, `35%` gyroid |
| [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) *(Boltless YZ-Wedge)* | CF-PLA / PA-CF | **Lay `-X` cheek flat on bed (`--rotate-y -90`, `0` supports)** | `0.15 mm` layers, `5` walls, `80%` gyroid |
| [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) *(Rocker Core)* | CF-PLA / PA-CF | **Lay coplanar `-X` cheek flat on bed (`--rotate-y -90`, organic build-plate supports)** | `5` walls, `50–80%` cubic/gyroid |
| [`cad/stl/case_rear.stl`](cad/stl/case_rear.stl) & [`case_front.stl`](cad/stl/case_front.stl) *(2-Pc Hinged Clamshell)* | CF-PLA / Matte PLA | **Flip `180°` upside-down** on flat `Z = 89 mm` roof (**`0` supports**) | `4` walls, `35%` gyroid |
| [`cad/stl/knob.stl`](cad/stl/knob.stl) *(19 mm)* or [`knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) *(24 mm)* | CF-PLA / PLA | Upright (**`0` supports**) | `5` walls, `50%+` gyroid |

---

## 3. 10-Step Lego-Style Assembly Sequence

### Step 1 — Join the Modular Base Chassis & Trap Bottom M3 Nuts

![Step 1 — Modular Base Core & Front Electronics Tray](docs/assembly_assets/step_01_modular_base.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` ea | [`base_core_rear.stl`](cad/stl/base_core_rear.stl), [`base_core_center.stl`](cad/stl/base_core_center.stl), [`base_core_front.stl`](cad/stl/base_core_front.stl) *(or 1-pc [`base_core.stl`](cad/stl/base_core.stl))* | Printed |
| `1×` | [`base_electronics.stl`](cad/stl/base_electronics.stl) | Printed |
| `4×` | `2× M3 × 8 mm` (`-X`) + `2× M3 × 10 mm` (`+X`) SHCS + `4×` `M3` hex nuts *(center dovetail locks)* | [BOM Sec. 3](BOM.md) |
| `2×` | `1× M3 × 8 mm` (`-X`) + `1× M3 × 12 mm` (`+X`) SHCS + `2×` `M3` hex nuts *(electronics dovetail locks)* | [BOM Sec. 3](BOM.md) |
| `2×` | `M3` hex nuts *(bottom Euro-strip captive traps)* | [BOM Sec. 3](BOM.md) |

1. **Pre-load the `-X` top-drop `M3` hex nuts** into `base_core_center`'s `-X` dovetail tenons first (before mating, since `base_core_rear`/`base_core_front` cap the top of those slots), then slide `base_core_rear`, `base_core_center`, and `base_core_front` together along their flat-bed dovetails (or start with 1-piece `base_core.stl`). Press **`2×` `M3` hex nuts** up into the bottom-entry `+X` pockets under `base_core_center` (`Y = ±27.5 mm`) and lock all four dovetails with **`2×` `M3 × 8 mm` (`-X`)** and **`2×` `M3 × 10 mm` (`+X`)** SHCS.
2. Engage `base_electronics.stl` onto the front `3×` dovetails, drop **`2×` `M3` hex nuts** into the top-drop side-lock pockets, and snug **`1×` `M3 × 8 mm` (`-X`)** + **`1×` `M3 × 12 mm` (`+X`)** SHCS.
3. Press **`2×` `M3` hex nuts** into the bottom Euro-strip hex pockets under `base_electronics.stl` (`X = -4.5, +27.5 mm, Y = +101.45 mm`)—once bolted to your `40×80` arm, all bottom-entry nuts are permanently trapped.

---

### Step 2 — Drop In `3/8" × 5/8"` Internal-Spring Hard-Stop Shoulder Pins

![Step 2 — Hardened 3/8"×5/8" Internal-Spring Hard-Stop Shoulder Pins](docs/assembly_assets/step_02_stops_and_pins.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `2×` | `3/8" × 5/8"` alloy-steel shoulder screws *(internal-spring hard-stop & coil-guide pins)* | [BOM Line 9 · `91259A621`](BOM.md) |

1. Drop **`2×` `3/8" × 5/8"` hardened shoulder screws (`91259A621`, head DOWN)** straight into the unbroken 360° `Ø14.45 mm` circular bottom sockets (`Z = 3.60..12.15 mm`) inside both `Y = ±36.50 mm` spring cups.
2. Each `34.925 mm` OAL pin sits on a `3.60 mm` solid CF-PLA floor bridging across the `8 mm` Slot-8 T-slot onto both `40×80` extrusion flanges, placing its hardened chamfered tip at `Z = 38.53 mm` (`13.40°` positive hard stop, `5.5 mm` inside the `47065T259` bar tip — zero separate stop pedestals or locknuts required).

---

### Step 3 — Mount Omron `7779K62` Roller Switches in Integrated Base Bays

![Step 3 — Integrated Switch Bays & Omron V-15G5 Roller Switches](docs/assembly_assets/step_03_switch_cartridges.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `2×` | Omron V-15G5 short roller-lever microswitches | [BOM Line 5 · `7779K62`](BOM.md) |
| `4×` | `90°` insulated flag `.187"` quick-disconnects *(both `NO` & `COM` tabs, pointing `+X`)* | [BOM Line 15 · `7820K11`](BOM.md) |
| `4×` | `M3 × 16 mm` SHCS + `4×` `M3` hex nuts | [BOM Sec. 3](BOM.md) |

1. Crimp `22 AWG` leads onto **`4×` `7820K11` `90°` flag spades** (both `NO` and `COM` tabs of both **`7779K62`** switches, blade-aligned with crimp barrels pointing straight `+X` toward the wire raceway).
2. Drop **`4×` `M3` hex nuts** into the captive top-drop chutes in the `-X` switch tower walls (`X = -23.02 mm`, `Y = ±55.35 / ±65.65 mm`), drop both pre-wired **`7779K62`** switches into the open-`+X` `YZ` switch bays (**tabs UP `+Z`, stainless rollers trailing DOWN facing inward `∓Y`**, roller axle parallel to `X`), and clamp each switch from the open `+X` side with **`2×` `M3 × 16 mm` SHCS**.
3. Route all `4` switch leads straight `+X` from the `7820K11` flags and smoothly down into the `+X` covered raceway toward `base_electronics`.

---

### Step 4 — Bolt Modular Base & `5537T951` Aluminum Side Plates to Your `40×80` Rig

![Step 4 — 40x80 T-Nuts and 6 mm Anodized Aluminum Side Plates](docs/assembly_assets/step_04_rig_and_cheeks.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `2×` | `6-1/8"` anodized aluminum side plates *(incl. `6× M8×16` screws & `6× M8` T-nuts)* | [BOM Line 1 · `5537T951`](BOM.md) |
| `6×` | `M8` (or `5/16"`) flat washers | [BOM Sec. 3](BOM.md) |

1. Drop **`6×` `M8` T-nuts** into your `40×80` extrusion slots: `2×` in the top slot (`Y = -86.3 mm` & `+79.3 mm`) and `2×` in each side slot.
2. Set the assembled base onto the `40×80` top face and loosely start **`2×` `M8 × 16 mm` screws + washers** on the solid `6.0 mm` mounting terraces.
3. Index both **`5537T951` side plates** onto the side slots (straddling `base_core_center`) and tighten all **`6×` `M8` rig bolts** snug.

---

### Step 5 — Bench-Assemble `lever_core`: Bronze Bushings, Lowered `94846A213` Nut & `3408A87` Plunger

![Animated Lever Core Build Sequence — 6 Stages](docs/assembly_assets/gif_01_lever_core_build.gif)

![Step 5 — Lever Core Cutaway: Bushings, Lowered Nut & Bare Recess Bore](docs/assembly_assets/step_05_lever_plunger_bushings.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | [`lever_core.stl`](cad/stl/lever_core.stl) | Printed |
| `2×` | SAE 841 oil-embedded flanged bronze sleeve bearings | [BOM Line 11 · `6338K453`](BOM.md) |
| `1×` | `5/8"-11` thin hex jam nut *(captive inside lowered `Z=17..27 mm` chute)* | [BOM Line 12 · `94846A213`](BOM.md) |
| `1×` | `5/8"-11` `440C` ball-nose spring plunger (`3408A125`) | [BOM Line 6 · `3408A87`](BOM.md) |

1. **Seat Both Flanged Bronze Bushings (`6338K453`):** Push one bushing into each `Ø11.24 mm` cheek bore by hand or bolt-draw until its `1/16"` flange rests flush against `X = ±18.30 mm` (`0.09 mm/side` free-running clearance inside `5537T951`'s `±20.00 mm` side plates).
2. **Slide Captive `94846A213` Nut into Lowered `+X` Chute:** Orient parallel hex flats front/rear (`±Y`) and push the `9.83 mm`-tall nut fully into the lowered `Z = 16.94..26.89 mm` chute (`23.99 × 9.95 mm`, `2.16 mm` full-perimeter side walls).
3. **Thread in `3408A87` Ball Plunger:** Thread the plunger (`ball DOWN`) through the bottom `Ø15.98 mm` coaxial guide bore and all `100%` (`9.83 mm`) of the captive nut so its slotted neck recesses cleanly into the stepped `Ø11.80 mm` upper bore (`+2.2 mm` upward preload travel under `10.55 mm` of solid hub plastic, `~9.7 mm` protruding below `lever_core` at neutral).

---

### Step 6 — Lock `47065T259` Spine Bar, Lower Brass Coupling & `6"` Stainless Shaft

![Step 6 — Assembled Lever Core, 4" Aluminum Spine Bar & 6" Stainless Shaft](docs/assembly_assets/step_06_lever_spine_and_shaft.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | `4"` silver anodized aluminum spine bar *(incl. `2× 1/4"-20 × 1/2"` self-tapping keeper screws)* | [BOM Line 2 · `47065T259`](BOM.md) |
| `1×` | Machined brass `1/4" NPSL` hex locknut *(lower, captive in `lever_core`)* | [BOM Line 8 · `50785K142`](BOM.md) |
| `1×` | `1/4" NPT × 6"` hollow `304SS` pipe shaft | [BOM Line 7 · `4830K138`](BOM.md) |
| `3–4×` | `22 AWG` lighted-button conduit leads | [BOM Sec. 3](BOM.md) |

1. Slide the **`47065T259` aluminum spine bar** horizontally through `lever_core`'s `37 mm` enclosed center hub tunnel until its outer `Ø6.53 mm` holes align with `Y = ±38.10 mm`, then thread **`2×` included `1/4"-20 × 1/2"` screws** down from the top (`5/32"` hex key, self-tapping into the `Ø5.55 mm` CF-PLA pilots — `0` nuts needed) until recessed flush at `Z = 62.0 mm` (`±0.09 mm` zero-slop dowel lock, tips stop `0.90 mm` above the die-spring face).
2. Slide **`1×` `50785K142` brass hex locknut** into `lever_core`'s `+X` captive hex chute (`Z = 70.60..77.20 mm`), then thread the `4830K138` `1/4" NPT` stainless pipe down through the `Ø14.0 mm` guide collar into the locknut until wrench-tight (`~6.7 mm` full engagement).
3. Feed **`3–4×` `22 AWG` button leads** down the hollow **`4830K138` stainless pipe**, through `lever_core`'s `Ø8.4 → Ø13.8 mm` entry funnel & `Ø6.80 mm` swept conduit, and out the `+X/+Y` hub exit (`Z = 61.0 mm`).

---

### Step 7 — Bond `#10` Grade-8 Washers into Boltless `detent_insert` & Drop In

![Step 7 — Boltless Top-Drop Curved R=56 mm Detent Insert](docs/assembly_assets/step_07_detent_insert_dropin.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | [`detent_insert.stl`](cad/stl/detent_insert.stl) *(side-printed boltless YZ-wedge)* | Printed |
| `3×` | `#10` SAE thru-hardened Grade-8 flat washers | [BOM Line 13 · `98023A114`](BOM.md) |
| — | CA superglue + light PTFE grease film | [BOM Sec. 3](BOM.md) |

1. Bond **`3×` `#10` Grade-8 washers (`98023A114`)** into the `R = 56 mm` curved relief-grooved seats (`-12.94°`, `0°`, `+12.94°`) with CA superglue and wipe a light PTFE grease film across the steel faces.
2. Drop `detent_insert.stl` straight down into `base_core_center`'s `16°` self-centering YZ-wedge pocket—**zero bolts or nuts needed** (downward plunger preload self-locks the wedge).

---

### Step 8 — Install Centering Die Springs, `5/16"` Pivot Axle & Tune Feel

![Step 8 — Die Springs & Ground 5/16" Shoulder-Screw Pivot Axle](docs/assembly_assets/step_08_springs_and_pivot.png)

![Animated X-Ray Shift Action — ±13.4° Throw & Detent Snap](docs/assembly_assets/gif_02_shift_action_xray.gif)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `2×` | Blue medium die springs (`200 lbf/in`, GT3) **or** Red heavy (`320 lbf/in`, Rally) | [BOM Line 3 · `9573K32`](BOM.md) / [Line 4 · `9584K32`](BOM.md) |
| `1×` | `5/16" × 2"` ground alloy-steel shoulder screw *(main pivot axle)* | [BOM Line 10 · `91259A591`](BOM.md) |
| `1×` | `1/4"-20` nylon-insert locknut + `1×` `1/4"` flat washer | [BOM Line 14 · `95615A120`](BOM.md) |

1. Set **`2×` die springs (`9573K32` Blue or `9584K32` Red)** over the `3/8"` steel guide pins and lower the assembled `lever_core` between the `5537T951` side plates.
2. Slide the **`91259A591` `5/16" × 2"` shoulder screw** from `-X` through both bronze bushings to `+X`; install `1×` `1/4"` flat washer + **`1×` `95615A120` locknut** (`5/32"` hex + `7/16"` wrench). Snug the nylon-insert locknut to zero axial play **without over-torquing** (the `50.80 mm` shoulder ends `1.20 mm` inside the `+X` outer plate face, so cranking the nut tight will bow the cantilevered `+X` plate inward).
3. Slam-test shifts open-frame: verify both `7779K62` rollers roll smoothly up the `YZ` cam ramp, click cleanly at `±9.5°`, and dwell at constant `~1.88 mm` plunger-axis travel (`2.35 mm` radial cam depth, `0.48 mm` spare overtravel margin) all the way to the `±12.9°` detent snap and `±13.4°` steel stops; fine-tune plunger preload.

---

### Step 9 — Wire `7618K614` Euro Strip, Seat On-Edge Pi Pico & Install Zero-Twist Knob

![Step 9 — Bolt-Down Euro Terminal Strip, On-Edge Pi Pico & Zero-Twist Knob](docs/assembly_assets/step_09_electronics_and_knob.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | `6`-circuit touch-safe screw-clamp Euro terminal strip | [BOM Line 16 · `7618K614`](BOM.md) |
| `2×` | `M3 × 20 mm` SHCS *(bolts Euro strip into Step 1 trapped nuts)* | [BOM Sec. 3](BOM.md) |
| `1×` | Raspberry Pi Pico (`RP2040`, prebuilt [`shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2)) + `6×` `22 AWG` jumpers | [BOM Sec. 3](BOM.md) |
| `2×` | `M3 × 5 mm` SHCS *(horizontal Pico keepers — stops `0.48 mm` clear of PCB)* | [BOM Sec. 3](BOM.md) |
| `1×` | Machined brass `1/4" NPSL` hex locknut *(upper, captive in `knob`)* | [BOM Line 8 · `50785K142`](BOM.md) |
| `1×` | [`knob.stl`](cad/stl/knob.stl) *(19 mm)* or [`knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) *(24 mm)* + lighted pushbutton | Printed / [BOM Sec. 3](BOM.md) |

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

1. Bolt **`7618K614`** onto `base_electronics.stl` with **`2×` `M3 × 20 mm` SHCS**.
2. Flash [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) onto the Pico, solder **`6×` short `22 AWG` jumpers** onto top-edge `Pins 3–8` (`Pin 7 = GP5 → Pole 0`, `Pin 8 = Button GND → Pole 1`, `Pin 6 = GP4 → Pole 2`, `Pin 5 = GP3 → Pole 3`, `Pin 3 = Switch GND → Pole 4`, `Pin 4 = GP2 → Pole 5`), slide the Pico straight down on-edge (`X = -20.0 mm`, USB `+Y`), and lock with **`2×` `M3 × 5 mm` SHCS**.
3. Clamp all `6` Pico jumpers (`+Y` side) and `8` harness leads (`-Y` side: `Pole 0 = LED+`, `Pole 1 = Button COM + LED-`, `Pole 2 = Button NO`, `Pole 3 = Front NO`, `Pole 4 = Front COM + Rear COM`, `Pole 5 = Rear NO`).
4. Slide the **second `50785K142` brass locknut** into the `-Y` captive hex chute of [`knob.stl`](cad/stl/knob.stl) *(or [`knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl))*, thread the knob onto the top `1/4" NPT` pipe threads (optionally with a `3rd` `50785K142` underneath as a clocking jam nut), then pull the `3–4× 22 AWG` wires through the `Ø6.80 mm` conduit & `Ø9.25 mm` pipe bore and wire/thread in the lighted pushbutton.

---

### Step 10 — Press-Fit `8× 5862K103` Seam Magnets & Hinge 2-Piece Fastback Clamshell

![Step 10 — 8x 5862K103 Seam Magnets & Hinged 2-Piece Clamshell](docs/assembly_assets/step_10_magnets_and_clamshell.png)

![Animated Serviceability — Hinged Clamshell & Boltless Detent Access](docs/assembly_assets/gif_03_case_and_cassette.gif)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` ea | [`case_rear.stl`](cad/stl/case_rear.stl), [`case_front.stl`](cad/stl/case_front.stl) | Printed |
| `8×` | `1/4" × 1/8"` (`6.35 × 3.175 mm`) N52 neodymium disc magnets *(or budget `Ø6 × 3 mm` w/ CA glue)* | [BOM Line 17 · `5862K103`](BOM.md) |
| `4×` | `M3 × 10 mm` SHCS *(fixed-axle hinge pivots, `0` nuts needed)* | [BOM Sec. 3](BOM.md) |
| `1×` | Straight Micro-USB cable | [BOM Sec. 3](BOM.md) |

1. Press **`8×` (`4` pairs) `5862K103` N52 disc magnets** (verify **attraction polarity across `Y = 0`** before seating!) into the `4` flush seam pockets on both `case_rear.stl` and `case_front.stl` (`3` pairs flanking the roof gate + `1` pair on the `+X` mid-wall).
2. Pivot `case_rear.stl` onto `base_core`'s rear hinge lugs (`Y = -76.8, Z = 6.0`) and `case_front.stl` onto `base_electronics`'s front hinge lugs (`Y = +140.3, Z = 5.5`) using **`4×` `M3 × 10 mm` SHCS** (snug, then back off `1/4 turn` as stationary fixed axles).
3. Snap both halves shut magnetically around the installed shaft and plug your **straight Micro-USB cable** through the front port arch!

---

## 4. Quick Trackside Adjustments (`Without Unbolting From Your Rig`)

- **Open Clamshell in `3 Seconds` (`Knob Stays On!`):** Unplug the straight Micro-USB cable and swing `case_front` and/or `case_rear` open `90°+` on their `M3` hinges for immediate access to Pico `BOOTSEL`, the `7618K614` Euro strip, hard-stop bolts, and microswitches.
- **Swap Knob Variants (`30 Seconds`):** Loosen Poles `0–2` on the `7618K614` Euro strip, unthread `knob.stl` (or `knob_24mm_arcade.stl`) off the `1/4" NPT` pipe (`50785K142` stays captive in the knob), and thread on the alternate knob.
- **Swap Detent Insert Profiles or Die Springs (`60 Seconds`):** Swing the clamshell halves open, pull the `5/16"` shoulder-screw pivot axle, lift `lever_core` out, and swap either the `2×` centering die springs or lift out the boltless `detent_insert.stl`—without ever unbolting the modular base or side plates from your aluminum rig!

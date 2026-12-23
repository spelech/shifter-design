# Illustrated Assembly Manual — Sequential Sim Shifter (`v8.6`)

Step-by-step **10-stage Lego-style build guide** for the **57.6 mm Enclosed All-Metal Sequential Sim Shifter** (`±13.4°` throw). Every step lists its exact [BOM](BOM.md) Line #, McMaster SKU, printed `.stl` file(s), and fastener count—verified automatically by `pytest` so zero parts are left unaccounted for.

> [!TIP]
> **Press-Free & Zero-Tap Design:** Every bronze pivot bushing, hex nut, and brass coupling installs by hand or bolt-draw—**no arbor press, no heat-set inserts, no zip-ties, and zero M2 screws**. Ready-to-slice Prusa MK3.5S profiles live in [`cad/slicer/mk35s/README.md`](cad/slicer/mk35s/README.md).

---

## 1. Tools & Bench Supplies Required

- **Hex Keys:** `2.5 mm` (`M3` SHCS), `5/32"` (`1/4"-20` flanged screws & `5/16"` shoulder pivot), `5 mm` or `6 mm` (`M8` rig bolts)
- **Wrenches:** `7/16"` (`1/4"-20` locknuts), `7/8"` (`50785K142` `1/4" NPSL` brass locknuts)
- **Flathead Screwdriver:** Small (`3 mm` blade for `7618K614` Euro strip clamps) & wide (`5/8"-11` ball plunger slot)
- **Consumables:** Cyanoacrylate (CA) superglue (`3× #10` washers) + light PTFE grease film

---

## 2. 3D Printed Parts Checklist (`11` Rigid STLs)

| STL File | Material | Bed Orientation & Supports | Recommended Print Settings |
| --- | --- | --- | --- |
| [`cad/stl/base_core.stl`](cad/stl/base_core.stl) *(181.8 mm Unified Mechanical Core)* | CF-PLA / PETG | Flat on `Z = 0` (**`0` supports**) | `4` walls, `30%` cubic |
| [`cad/stl/base_electronics.stl`](cad/stl/base_electronics.stl) *(Symmetric Front Electronics Tray)* | CF-PLA / PETG | Flat on `Z = 0` (**`0` supports**) | `4` walls, `30%` cubic |
| [`cad/stl/switch_mount_rear.stl`](cad/stl/switch_mount_rear.stl) & [`switch_mount_front.stl`](cad/stl/switch_mount_front.stl) *(YZ Switch Cartridges)* | CF-PLA / PETG | **`+X` inner face flat on bed (`--rotate-y +90`, `0` supports)** | `4` walls, `30%` cubic |
| [`cad/stl/pico_keeper.stl`](cad/stl/pico_keeper.stl) *(Non-Conductive Pico Retention Bar)* | **Neat PLA / PETG** | **`-Y` side flat on bed (`--rotate-x +90`, `0` supports)** | `4` walls, `30%` cubic |
| [`cad/stl/detent_insert.stl`](cad/stl/detent_insert.stl) *(Boltless YZ-Wedge)* | CF-PLA / PA-CF | **Lay `-X` cheek flat on bed (`--rotate-y -90`, `4 mm` outer brim, `0` supports)** | `0.15 mm` layers, `5` walls, `50%` cubic |
| [`cad/stl/lever_core.stl`](cad/stl/lever_core.stl) *(Rocker Core)* | CF-PLA / PA-CF | **Lay coplanar `-X` cheek flat on bed (`--rotate-y -90`, `0` supports)** | `5` walls, `50%` cubic |
| [`cad/stl/case_rear.stl`](cad/stl/case_rear.stl) & [`case_front.stl`](cad/stl/case_front.stl) *(2-Pc Slide-In Clamshell)* | CF-PLA / Matte PLA | **Flip `180°` upside-down** on flat `Z = 92 mm` roof (**`0` supports**) | `4` walls, `35%` gyroid |
| [`cad/stl/knob.stl`](cad/stl/knob.stl) *(19 mm)* or [`knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) *(24 mm)* | CF-PLA / PLA | Upright (**`0` supports**, `5 mm` outer brim) | `0.15 mm` layers, `5` walls, `50%` cubic |

---

## 3. 10-Step Lego-Style Assembly Sequence

### Step 1 — Join the 2-Piece Modular Base Chassis & Pre-Mount `7618K614` Euro Strip on the Bench

![Step 1 — 2-Piece Modular Base Core & Front Electronics Tray](docs/assembly_assets/step_01_modular_base.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | [`base_core.stl`](cad/stl/base_core.stl) *(181.8 mm unified mechanical core)* | Printed |
| `1×` | [`base_electronics.stl`](cad/stl/base_electronics.stl) | Printed |
| `2×` | `M3 × 8 mm` SHCS + `2×` `M3` hex nuts *(straight lap-joint locks)* | [BOM Sec. 3](BOM.md) |
| `1×` | `6`-circuit touch-safe screw-clamp Euro terminal strip | [BOM Line 16 · `7618K614`](BOM.md) |
| `2×` | `M3 × 22 mm` SHCS + `2×` `M3` hex nuts *(bench-mounted Euro strip)* | [BOM Sec. 3](BOM.md) |

1. Mate `base_electronics.stl` onto `base_core.stl`'s symmetric straight rectangular lap joint (`0` angled dovetails), drop **`2×` `M3` hex nuts** into the symmetric lap-ear pockets (`X = ±15.5, Y = +78.5 mm`), and snug **`2×` `M3 × 8 mm` SHCS** (recessed cleanly inside the `±X` slide-rail grooves; tighten over a bench edge or once mounted on the `40×80` arm, which overhangs the `40 mm` rail cleanly).
2. **Pre-mount `7618K614` on the bench BEFORE bolting the base to your rig (Intentional Sequence):** Drop **`2×` `M3 × 22 mm` SHCS** down through the longitudinally rotated `7618K614` Euro strip into `base_electronics.stl` (`X = +12.5 mm, Y = +99.6 / +131.6 mm`), flip the base over on the bench, push **`2×` `M3` hex nuts** up into the bottom hex traps to engage the bolts, and snug tight. Once mounted onto the `40×80` rig in Step 4, the nuts stay permanently captured and pre-tensioned.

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
| `1×` ea | [`switch_mount_rear.stl`](cad/stl/switch_mount_rear.stl), [`switch_mount_front.stl`](cad/stl/switch_mount_front.stl) | Printed |
| `2×` | Omron V-15G5 short roller-lever microswitches | [BOM Line 5 · `7779K62`](BOM.md) |
| `4×` | `90°` insulated flag `.187"` quick-disconnects *(both `NO` & `COM` tabs, pointing `+X`)* | [BOM Line 15 · `7820K11`](BOM.md) |
| `4×` | `M3 × 14 mm` SHCS + `4×` `M3` hex nuts *(switch mounting)* | [BOM Sec. 3](BOM.md) |
| `2×` | `M3 × 8 mm` SHCS + `2×` `M3` hex nuts *(switch cartridge dovetail lock)* | [BOM Sec. 3](BOM.md) |

1. Crimp `22 AWG` leads onto **`4×` `7820K11` `90°` flag spades** (both `NO` and `COM` tabs of both **`7779K62`** switches, blade-aligned with crimp barrels pointing straight `+X` toward the open wire corridor).
2. Seat **`4×` `M3` hex nuts** into the open-back hex recesses on the `-X` face of flat-printed **`switch_mount_rear.stl`** and **`switch_mount_front.stl`**, mount both pre-wired **`7779K62`** switches (**tabs UP `+Z`, stainless rollers trailing DOWN facing inward `∓Y`**) with **`4×` `M3 × 14 mm` SHCS** *(do not add washers under the switch bolt heads — the `47065T259` spine clears bare SHCS heads by `0.46 mm`)*, then drop each cartridge straight down into `base_core`'s `20 mm` vertical dovetail receivers and lock from `-X` with **`2×` `M3 × 8 mm` SHCS** + captive `M3` nuts.
3. Lay the `2×` rear switch leads straight down into `base_core`'s **open-top `+X` floor wire groove** (`X = +14.8..+19.95 mm, Z = 7.0..11.8 mm` — `3.88 mm` wire-surface clearance below `lever_core` across the entire `±13.4°` throw!) and route the `2×` front switch leads openly along the `+X` deck into `base_electronics`.

---

### Step 4 — Bolt Modular Base & `5537T951` Aluminum Side Plates to Your `40×80` Rig

![Step 4 — 40x80 T-Nuts and 6 mm Anodized Aluminum Side Plates](docs/assembly_assets/step_04_rig_and_cheeks.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `2×` | `6-1/8"` anodized aluminum side plates *(incl. `6× M8×16` screws & `6× M8` T-nuts)* | [BOM Line 1 · `5537T951`](BOM.md) |
| `6×` | `M8` (or `5/16"`) flat washers | [BOM Sec. 3](BOM.md) |

1. Drop **`6×` `M8` T-nuts** into your `40×80` extrusion slots: `2×` in the top slot (`Y = -86.3 mm` & `+79.3 mm`) and `2×` in each side slot.
2. Set the assembled base onto the `40×80` top face and loosely start **`2×` `M8 × 16 mm` screws + washers** (the front well is widened to `Ø18.6 mm` with a `4.5 mm` seat floor so standard M8 or `5/16"` washers fit cleanly with `~5.4 mm` T-nut thread engagement; snug to **`~2–3 N·m`** in plastic wells—do not crank to full metal-bracket torque).
3. Index both **`5537T951` side plates** onto the side slots (straddling `base_core`) and tighten all **`6×` `M8` rig bolts** snug.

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
3. **Thread in `3408A87` Ball Plunger (Shim-Disc Dead-Stop Preload):** Thread the plunger (`ball DOWN`) up through the bottom `Ø15.98 mm` guide bore and captive nut using a `5/8"-11` ball-nose plunger wrench (e.g., Carr Lane `CL-16-SPW` / Te-Co `53008`) until it bottoms solidly against the **`Z = 30.50 mm` flat dead-stop ceiling** (`0 mm` shim = lightest zero-rattle snap; drop an optional `0.5 / 0.75 / 1.0 mm` printed `Ø15 mm` shim disc above the plunger for medium-to-heavy rally preload with zero thread creep).

---

### Step 6 — Lock `47065T259` Spine Bar, Lower Brass Coupling & `6"` Stainless Shaft

![Step 6 — Assembled Lever Core, 4" Aluminum Spine Bar & 6" Stainless Shaft](docs/assembly_assets/step_06_lever_spine_and_shaft.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | `4"` silver anodized aluminum spine bar *(incl. `2× 1/4"-20 × 1/2"` self-tapping keeper screws)* | [BOM Line 2 · `47065T259`](BOM.md) |
| `1×` | Machined brass `1/4" NPSL` hex locknut *(lower, captive in `lever_core`)* | [BOM Line 8 · `50785K142`](BOM.md) |
| `1×` | `1/4" NPT × 6"` hollow `304SS` pipe shaft | [BOM Line 7 · `4830K138`](BOM.md) |
| `3–4×` | `22 AWG` lighted-button conduit leads | [BOM Sec. 3](BOM.md) |

1. Slide the **`47065T259` aluminum spine bar** horizontally through `lever_core`'s `37 mm` enclosed center hub tunnel until its outer `Ø6.53 mm` holes align with `Y = ±38.10 mm`, then thread **`2×` included `1/4"-20 × 1/2"` screws** down from the top (`5/32"` hex key, gently self-tapping into the chamfered `Ø5.85 mm` relieved CF-PLA pilots — `0` nuts needed) until recessed flush at `Z = 62.0 mm` (tips stop `0.90 mm` above the die-spring face).
2. Slide **`1×` `50785K142` brass hex locknut** into `lever_core`'s `+X` captive hex chute (`Z = 70.60..77.20 mm`, finger-retain while starting), apply a drop of blue threadlocker to the lower `4830K138` `1/4" NPT` pipe threads (so future knob swaps don't unthread the lower joint), and thread the pipe down through the `Ø14.0 mm` guide collar into the locknut until snug with a rubber strap wrench or soft-jaw pliers (`10.20 mm` ASME `L2` engagement).
3. Feed **`4×` `22 AWG` button leads** (`NO, COM, LED+, LED-`) down the hollow **`4830K138` stainless pipe**, through `lever_core`'s `Ø8.4 → Ø13.8 mm` entry funnel & `Ø6.80 mm` swept conduit, and out the `+X/+Y` hub exit (`Z = 61.0 mm`).

---

### Step 7 — Bond `#10` Grade-8 Washers into Boltless `detent_insert` & Drop In

![Step 7 — Boltless Top-Drop Curved R=56 mm Detent Insert](docs/assembly_assets/step_07_detent_insert_dropin.png)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` | [`detent_insert.stl`](cad/stl/detent_insert.stl) *(side-printed boltless YZ-wedge)* | Printed |
| `3×` | `#10` SAE thru-hardened Grade-8 flat washers | [BOM Line 13 · `98023A114`](BOM.md) |
| — | CA superglue + light PTFE grease film | [BOM Sec. 3](BOM.md) |

1. Bond **`3×` `#10` Grade-8 washers (`98023A114`)** into the `R = 56 mm` curved relief-grooved seats (`-12.94°`, `0°`, `+12.94°`) with CA superglue and wipe a light PTFE grease film across the steel faces.
2. Drop `detent_insert.stl` straight down into `base_core`'s `16°` self-centering YZ-wedge pocket—**zero bolts or nuts needed** (downward plunger preload self-locks the wedge).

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
| `1×` | [`knob.stl`](cad/stl/knob.stl) *(19 mm)* or [`knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl) *(24 mm)* + lighted pushbutton | Printed / [BOM Sec. 3](BOM.md) |

#### Electrical Harness (`100%` Self-Contained on `base_electronics` + Zero-Wire Slide-In Clamshell)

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
        Euro["Bolt-Down 7618K614 6-Circuit Touch-Safe Euro Strip (2x M3x22)"]
        Pico["On-Edge Forward Pi Pico (-X Card Cradle + pico_keeper, Top Pins 3..8)"]
    end
    subgraph Case["2-Pc Slide-In Bolted Fastback Clamshell (0 Wires, 0 Magnets)"]
        Cover["Slides linearly ±Y · Front straight Micro-USB arch"]
    end
    Btn --> Pipe -->|"Dynamic S-loop (R >= 12.6 mm, 0 splices)"| Euro
    SwUp -->|"R >= 5.9 mm raceway"| Euro
    SwDn -->|"R >= 5.9 mm sweep"| Euro
    Euro -->|"6x short top-edge jumpers (Pins 3..8)"| Pico
    Pico -->|"Straight Micro-USB"| PC["PC 1000 Hz HID"]
```

[Interactive Mermaid Studio](https://preview.wileyriley.com/m-shifter-v8-harness/) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNqNVGFP2zAU_CtP-RRUUpJQ2oI0pDUtA5VCRUGAlmlyHbfJcOzIdtZ2wH_fs4O0tUxo-WLHfne-vDvn2aMyY96Jt-ByRXOiDFzepALw0fV8qUiVw1jI-dfUswP40TGUJUgFccdOeLHMDctgXhsjxV7qfWvA9hkYgbCB24GraziA5HoCLbgcDVv4gkMAfmcNcQyf77_8wTKR7SiY5WRhkOtccpQJ0UEHrqa3MC0qZvnYT6YgkYptHW93EZPWYZj1j9vxkdVbWUhwCtxhqBRZXRi70Ho8aD1AXs-BrQvzgZYB0ZZ2IrOaE-Ve3dko5ExJYWDEGTU4K6iGW0U2W6Jmq7sK0TcMoXpVGJoDxaarIlsy6PV6x-NujEy9fhyOowgWnCw1-KhMEcpWZLO3wza0LW7O_V-6LYZRraQ1SXITDOVKQK8b9cfdqAPdICkUtd25lTXNgxlZMFcOM-SvwI_XMDlcx_HeTtepJbwWwchqOJNqRVSGy24H_OABEruQKJJx27QKl78_MVYxtY9HVVgnNBy22_2PEpE0LsTBlMKMFxkLLgTYr8AsnhFt5oQ-QcJJqXPGOfgh3BeK6X0IYUKWghm9LTuRmAckdFwaYy3QIb4Bm5559NiMvTeHtVHE5h4mBVUyuJsNgCiav5eLNwACDJcLKk5eUm-4EaQsUHTAJX6sfwOnnyCK211Mp1WnK15QZtW9uG43RDY2bwQOcNR21_AtFLu1Q_GPWr3CHm9XOjebyu4adC7x9htZBcw696Mu0RIM399-vDgXG7Tzs0HP3jXElSbY0GkCURiGcP4Lzi-G2CJv3yuZKkmR4V_nOfVMzkq8uCeQehlbkJrj5Xv1Xn8DNbllLw)

1. Confirm **`7618K614`** is already pre-mounted onto `base_electronics.stl` from Step 1 (`2× M3 × 22 mm` SHCS).
2. Flash [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) onto the Pico, solder **`6×` short `22 AWG` jumpers** onto the Pico (`Pin 7 = GP5 → Pole 0` for `3.3 V` PWM shift-flash—add a `220–330 Ω` inline resistor for bare unresisted LEDs—**or** use the front **`Pin 40 (VBUS 5 V)`** relief notch → Pole 0 for full-brightness `5 V` always-on illumination on `5 V` internally-resisted arcade buttons; `Pin 8 = Button GND → Pole 1`, `Pin 6 = GP4 → Pole 2`, `Pin 5 = GP3 → Pole 3`, `Pin 3 = Switch GND → Pole 4`, `Pin 4 = GP2 → Pole 5`), slide the Pico straight down on-edge (`X = -20.0 mm`, USB `+Y`), seat **`1×` `M3` hex nut** into the `-X` recess on `base_electronics`'s raised top tab (`Z = 36.5 mm`), drop [`pico_keeper.stl`](cad/stl/pico_keeper.stl) straight into its blind floor slot in front of the Pico, and lock horizontally from `+X` with **`1×` `M3 × 10 mm` SHCS** (`5.0 mm` above the Pico, `0` metal near GPIO pads — tighten **finger-snug `~0.15–0.25 N·m`** so the PETG keeper clamps gently without flexing the upright tab!).
3. **Install knob & thread in lighted pushbutton FIRST (prevents wire twist!):** Slide the **second `50785K142` brass locknut** into the `-Y` captive hex chute of [`knob.stl`](cad/stl/knob.stl) *(or [`knob_24mm_arcade.stl`](cad/stl/knob_24mm_arcade.stl))*, thread the knob onto the top `1/4" NPT` pipe threads, wire the `4× 22 AWG` leads onto the lighted pushbutton (`NO, COM, LED+, LED-`) while the lower ends are still **unclamped**, and thread the pushbutton fully into the knob so the loose leads spin freely down the hollow shaft with zero twist.
4. **Clamp all leads into `7618K614` LAST:** Clamp all `6` Pico jumpers (`-X` side) and `8` harness leads (`+X` side: `Pole 0 = LED+`, `Pole 1 = Button COM + LED-`, `Pole 2 = Button NO`, `Pole 3 = Front NO`, `Pole 4 = Front COM + Rear COM`, `Pole 5 = Rear NO`).

---

### Step 10 — Slide & Bolt 2-Piece Symmetric `57.6 mm` Fastback Clamshell

![Step 10 — Slide-In Bolted 2-Piece Fastback Clamshell](docs/assembly_assets/step_10_magnets_and_clamshell.png)

![Animated Serviceability — Slide-In Clamshell & Boltless Detent Access](docs/assembly_assets/gif_03_case_and_cassette.gif)

| Qty | Part / Hardware | Source |
| --- | --- | --- |
| `1×` ea | [`case_rear.stl`](cad/stl/case_rear.stl), [`case_front.stl`](cad/stl/case_front.stl) | Printed |
| `4×` | `M3 × 10 mm` SHCS + `4×` `M3` hex nuts *(semi-flush horizontal slide-rail locks)* | [BOM Sec. 3](BOM.md) |
| `1×` | Straight Micro-USB cable | [BOM Sec. 3](BOM.md) |

1. Drop **`4×` `M3` hex nuts** into the horizontal slide-rail nut pockets in `base_core` (`Y = -65.8 mm`, `2.90 mm` solid rear wall) and `base_electronics` (`Y = +132.3 mm`).
2. Slide `case_rear.stl` forward from `-Y` and `case_front.stl` rearward from `+Y` onto the `45°` self-supporting horizontal `±X` rails until their roof alignment cones mate cleanly at `Y = 0` (`0` hinges, `0` magnets, clears the `5/16"` pivot bolt head and even a plugged-in Micro-USB cable!).
3. Lock both halves with **`4×` `M3 × 10 mm` SHCS** and plug your **straight Micro-USB cable** through the open-bottom front port arch!

---

## 4. Quick Trackside Adjustments (`Without Unbolting From Your Rig`)

- **Open Clamshell in `10 Seconds` (`Knob & USB Stay On!`):** Loosen `2×` `M3 × 10` rail-lock bolts and slide `case_front` straight off `+Y` (or `case_rear` off `-Y`) for immediate access to Pico `BOOTSEL`, the `7618K614` Euro strip, hard-stop pins, and microswitches.
- **Swap Knob Variants (`30 Seconds`):** Loosen Poles `0–2` on the `7618K614` Euro strip, unthread `knob.stl` (or `knob_24mm_arcade.stl`) off the `1/4" NPT` pipe (`50785K142` stays captive in the knob), and thread on the alternate knob.
- **Swap Detent Insert Profiles or Die Springs (`60 Seconds`):** Slide both clamshell halves off `±Y`, pull the `5/16"` shoulder-screw pivot axle, lift `lever_core` out, and swap either the `2×` centering die springs or lift out the boltless `detent_insert.stl`—without ever unbolting the modular base or side plates from your aluminum rig!

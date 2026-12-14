# Mechanical Design & Structural Verification

Most DIY 3D-printed sequential shifters fail in the same three places: **printed threads strip** under repeated 20–50 lbf slam shifts, **plastic detent ramps wear smooth** within weeks, and **microswitch levers get crushed** when forced to act as mechanical end stops.

This design eliminates all three failure modes by putting **standard off-the-shelf metal hardware** in every high-stress, wear, and thread-engagement role, while using **5 compact CF-PLA housings** strictly in compression and multi-flat capture—fastened throughout with **`12x` flush `M3` socket-head cap screws into captive `M3` hex nuts** (zero `M3` threads in bare plastic).

---

## 1. All-Metal Load Path & Signal Architecture

```mermaid
flowchart TD
    Hand["Driver Shift Input (15-50 lbf)<br/>±13.4° Throw at Grip"] --> Knob["Barrel Knob + Upper Brass Hex Coupling<br/>Zero-Wire-Twist Socket + Flush M3 SHCS"]
    Knob --> Shaft["Hollow 1/4 NPT Stainless Pipe Shaft (6 in)<br/>Rigid Lever + Internal Button Wire Conduit"]
    Shaft --> BotCpl["Lower Brass 1/4 NPTF Hex Coupling<br/>Slotted M3 SHCS Pinch Collar (Press-Free)"]
    BotCpl --> Spine["3/16 in Anodized Aluminum Rocker Bar<br/>Flanged Bronze Bushings on 5/16 in Shoulder Screw"]
    Spine --> Plunger["5/8-11 Stainless Ball-Nose Spring Plunger<br/>Adjustable 7-50 lbf Tactile Snap"]
    Spine --> Springs["Dual 3/4 in Chrome-Silicon Die Springs<br/>Solid Flat-Bed Pads + 3/8 in Steel Guide Pins"]
    Spine --> Stops["Dual 1/4-20 Steel Hard-Stop Pedestals<br/>Metal-on-Aluminum Over-Travel Limit @ ±13.4°"]
    Spine --> Cams["Concentric R = 61.65 mm Dwell Cams<br/>Roller Microswitches -> Raspberry Pi Pico USB"]
    Plunger --> Insert["Top-Drop Bolt-In Curved R = 56 mm Insert<br/>Three CA-Bonded #10 Grade-8 Steel Washers"]
```

[Short Diagram Link](https://da.gd/XWiN) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNptlNtO20AQhl9l5N6A6JK4ISmqWtQ4UQgq0CgOQmrTi409ibesd63ZXVJAvHvHdkirligX9h7-b_45-CnKbI7RB4jW2m6zQpKHxXhpgH9TafLvy2hM6h4J0kKtPVyYKng4iPui3wW9Wh9-XFHnbBm63VUc945PmqcuLAqyW5AezklVy-gHCHEGX4xdsV4iiVA3b3AEN1XF4glJ52CKv2BkQ6WV2TS635CsuFWEYrFVzkNqszv0fGuigyvgqgfpdJSyfhtwI1mT0kKuPaOmVrMriDsncD1bQOqlMhqZNFMVtqfgYADKtDbmaqNyuMTa7hFb9UhGakiC99ZAHQeHZ_Kg_B7ZatTMxPpRpRl6abd7Rzvy5H9rqbbeY_7igSMyWcFHtJYEBzPiKMWEEA_3qBbQ-quUQUb1OnEdPQyNzdUjqw11KJUJJczrTHEUkhraREuz4f2ErHlEduQKDsQB2-rvNNLCBp3Xhc4It38M1qgGOtOBNYix_c6piOO_0plIrcW1dZzTilj45WzDHuY_g_NypRHe77oGFjLzihdSI6tXUK2Kq5svcAF6nEWOcMRNVaJIlVYZBz5WLzjXZtRqrh479SJhqzOZO65ir3PauPPIPXceVI51qt1rUG-rPZILJ951d9emknJRb8MMc2QvuiVeIT8Ka8Q-7V-5dcSC5D3fulSl8vAZ_h2OV9AjWdZkbq4MjSeVwRw-wSA-HvShLGG8Ra2bQ22bcpNwna5URtZtlc8KdMAqc-mqFRI9sEP-ZxZu0mRP25Wk4V0Yh1QPyMJWYkxsLLHaiwvOcaB7Tl6N7w9qdnu04fJQI0_AUCQ8BHzoTdzl-ZY5itNdom6lK5Dq5EZvISqRSqly_rg8Rb7AsvnM5JLuomfelcHb9MFkvOgpIK-EKpcex0puSJa75effXfR9Mw==)

### Core Subsystem Roles

- **Precision Bronze Bushing Pivot:** A ground `5/16" × 2"` alloy-steel socket-head shoulder screw rides inside `2x` SAE 841 oil-embedded sintered bronze flanged sleeve bearings (`5/16"` ID × `7/16"` OD × `3/8"` L). Because the `50.80 mm` shoulder stops `1.20 mm` inside the `52.00 mm` aluminum side-plate span, tightening the `1/4"-20` locknut clamps the axle rigidly without ever pinching the moving rocker (`+0.16 mm` oil-film clearance per bronze flange).
- **Press-Free Slotted Hex Collar & Zero-Twist Knob Couplings:** Rather than threading steel pipe into plastic or hammering couplings into blind sockets, both ends of the hollow `1/4" NPT x 6"` stainless steel shaft thread `~7.0 mm` wrench-tight into machined brass `1/4" NPTF` hex couplings. At the base, `lever_core.stl` clamps any `5/8"` (`15.88 mm`) to `16.51 mm` brass lot by hand via a slotted rear `M3` SHCS pinch collar + captive `M3` hex nut. At the top, `knob.stl` slides straight down over the upper brass hex without spinning—preventing the internal thumb-button wires from twisting—and locks with a flush rear `M3` SHCS into a captive `M3` hex nut.
- **Flat-Bed Base Tray & Top-Drop Bolt-In Detent Insert:** Eliminating the horizontal cassette tunnel allows `base_tray.stl` to print **100% flat on the bed (`Z = 0`, zero supports)** with solid `9.05 mm` compression pads directly beneath both `3/4"` Chrome-Silicon die springs. The swappable `~7 g` curved `R = 56 mm` `detent_insert.stl` drops into a precision-keyed pocket, holds `3x` CA-bonded `#10` Grade-8 steel washers over bottom glue-relief grooves, and bolts down with `2x` diagonal flush `M3 × 8 mm` SHCS into bottom-entry captive `M3` hex nuts.
- **Metal-on-Metal Hard Stops & Constant-Dwell Cams:** At `±13.40°`, the underside of the `3/16"` aluminum rocker bar lands directly on two adjustable `1/4"-20` steel flanged button-head screws seated over captive locknuts. Meanwhile, the roller microswitches are actuated at `±11.4°` by pivot-concentric `R = 61.65 mm` cam arcs that hold a constant `2.06 mm` plunger depression across the rest of the stroke—making switch over-compression physically impossible.

---

## 2. Multi-Lot Hardware Tolerance & Fastening Discipline

Standard brass `1/4" NPTF` hex couplings vary across bar-stock suppliers: nominal `5/8"` hex stock measures **`15.88 mm`** across flats, whereas heavy-hex lots measure up to **`16.51 mm` (`0.650"`)** across flats—a **`0.63 mm`** spread before accounting for FDM seam tolerances.

- **Slotted Pinch Collar (`lever_core.stl`):** Uses an open `16.85 mm` AF hex bore with a `1.80 mm` rear relief slit so *any* brass hex lot drops in freely by hand and clamps solid with `1x` flush `M3 × 12 mm` SHCS + captive `M3` hex nut (zero press or hammering required).
- **Multi-Lot Crush-Rib Chimney (`knob.stl`):** Uses a `16.85 mm` AF chimney with `6` tapered sacrifice crush ribs (`16.02 mm` AF) and a support-free `45°` hourglass axial-stop neck (`19.50 → Ø14.20 → Ø23.0 mm`) so both `15.88 mm` and `16.51 mm` lots seat solidly and lock with a flush rear `M3 × 10 mm` SHCS + captive `M3` hex nut.
- **100% Captive `M3` Hex Nuts (`Zero` M3 Threads in Plastic):** Every structural `M3` joint (`4x` case sleeve, `4x` microswitches, `2x` detent insert, `1x` hex pinch collar, `1x` knob lock) uses flush `Ø6.2 mm` SHCS counterbores clamping into captive `M3` hex nuts (`5.5 mm` AF). Only the four low-load Raspberry Pi Pico PCB standoffs self-tap `M2` screws.

---

## 3. Structural Stress & Safety-Factor Audit

Evaluated at both **crisp race shifting (`15 lbf` / `66.7 N` at the knob)** and **full `50 lbf` (`222.4 N`) panic slam**:

| Component | Critical Section | Peak Stress @ `15 lbf` | Safety Factor (`15 lbf`) | Safety Factor (`50 lbf` Slam) |
| --- | --- | --- | --- | --- |
| **Hollow `304SS` `1/4" NPT` Pipe Shaft** | Thread root above lower brass coupling (`M = 9.8 N·m`) | `31.0 MPa` (`vs 215 MPa yield`) | **`6.93x`** | **`2.08x`** *(elastic)* |
| **Machined Brass `1/4" NPTF` Hex Coupling** | `3.1 mm` brass wall across hex flats (`M = 9.8 N·m`) | `10.1 MPa` (`vs 260 MPa yield`) | **`25.7x`** | **`7.7x`** |
| **`lever_core.stl` CF-PLA Hex Turret** | `26.5 mm` OD collar around `15 mm`-deep hex socket | `2.45 MPa` bearing (`vs 50 MPa`) | **`20.4x`** | **`6.1x`** |
| **Anodized `6063-T6` Aluminum Rocker Bar** | `Y = ±12.7 mm` bolt net section against `Y = ±46.2 mm` steel stop | `43.5 MPa` (`vs 145 MPa yield`) | **`3.33x`** | **`1.00x`** *(right at yield @ 50 lbf)* |
| **Ground `3/8"` Alloy-Steel Shoulder Pin** | `9.53 mm` (`140 ksi`) spring guide post | `< 5 MPa` lateral guide load | **`> 100x`** | **`> 38x`** |

---

## 3b. 3D Finite Element Analysis (`HEX8` Linear-Elastic FEA)

To validate real 3D stress concentrations around the `Ø9.0 mm` side-plate holes, `Ø6.53 mm` rocker-spine clamp holes, and the slotted CF-PLA hex pinch collar—including **yaw torsion on the inline side-plate holes**—we solved each exported `.stl` solid directly using an 8-node isoparametric hexahedral (`HEX8`) linear-elastic FEA solver ([`cad/fea_solver.py`](https://github.com/spelech/shifter-design/blob/main/cad/fea_solver.py) & [`cad/run_fea_studies.py`](https://github.com/spelech/shifter-design/blob/main/cad/run_fea_studies.py), relative CG residual `< 1e-6`):

| FEA Study | Material (`Sy`) | `HEX8` Elements | `99th-Pct / Peak` von Mises | Max Deflection | Safety Factor | Key Takeaway |
| --- | --- | --- | --- | --- | --- | --- |
| **1A · Side Plate (`50 lbf` Panic Slam)** | `6063-T6` (`145 MPa`) | `4,032` | `6.1 / 8.0 MPa` | `0.010 mm` | **`23.9x`** | Negligible deflection (`10 µm`) under full `50 lbf` slam |
| **1B · Side Plate Yaw Torsion (Naked Frame)** | `6063-T6` (`145 MPa`) | `4,032` | `9.8 / 12.5 MPa` | `0.122 mm` | **`14.8x`** | Stress concentrates around `Z=+20 mm` hole; still `14.8x` below yield |
| **1B · Side Plate Yaw Torsion (Case-Braced)** | `6063-T6` (`145 MPa`) | `4,032` | `0.9 / 1.5 MPa` | `0.0008 mm` | **`157x`** | `case_sleeve.stl` closes the torsion box (`150x` stiffer!) |
| **2 · Rocker Spine (`15 lbf` Hard-Stop)** | `6063-T6` (`145 MPa`) | `3,308` | `53.4 / 59.3 MPa` | `0.189 mm` | **`2.72x`** | Real `1.23x` hole `Kt` captured; mechanical fuse sits near `~40 lbf` |
| **3 · `lever_core.stl` Hex Collar (`15 lbf`)** | CF-PLA (`50 MPa`) | `4,726` | `9.0 / 15.0 MPa` | `0.085 mm` | **`5.53x`** | Slotted `M3` pinch collar carries `9.8 N·m` cleanly (`1.66x` @ `50 lbf`) |
| **4 · `base_tray.stl` Flat-Bed Chassis (`50 lbf`)** | CF-PLA (`50 MPa`) | `4,825` | `4.1 / 12.6 MPa` | `0.045 mm` | **`12.2x`** | Solid flat-bed floor carries `915 N` stop + `320 N` spring in compression |
| **5 · `detent_insert.stl` Puck (`50 lbf` Plunger)** | CF-PLA (`50 MPa`) | `1,551` | `1.7 / 4.3 MPa` | `0.007 mm` | **`29.3x`** | Extrusion-backed center keel keeps deflection to `7 µm` at max preload |
| **6 · `case_sleeve.stl` Torsion Box (`2.5 N·m`)** | CF-PLA (`50 MPa`) | `4,249` | `1.8 / 4.9 MPa` | `0.261 mm` | **`27.7x`** | Roof + side saddles brace both aluminum plates cleanly with `27.7x` margin |

![FEA Study 1A — Aluminum Side Plate 50 lbf Panic Slam](/fea/fea_01_side_plate_slam.png)

![FEA Study 1B — Aluminum Side Plate Lateral + Yaw Torsion (Naked vs Case-Braced)](/fea/fea_02_side_plate_torsion.png)

![FEA Study 2 — Aluminum Rocker Spine Hard-Stop Impact](/fea/fea_03_rocker_spine_stop.png)

![FEA Study 3 — CF-PLA Lever Core Slotted Hex Collar](/fea/fea_04_lever_core_collar.png)

![FEA Study 4 — CF-PLA Flat-Bed Base Tray 50 lbf Panic Slam](/fea/fea_05_base_tray_slam.png)

![FEA Study 5 — CF-PLA Top-Drop Detent Insert 50 lbf Plunger Load](/fea/fea_06_detent_insert_snap.png)

![FEA Study 6 — CF-PLA Case Sleeve Torsion Box Bracing](/fea/fea_07_case_sleeve_torsion.png)

---

## 3c. Native `build123d` B-Rep Verification, Body-Fitted TET4 FEA & HLR Drawings

All `14` printable housings are now authored as native OpenCASCADE B-Rep solids under [`cad/b123d/`](https://github.com/spelech/shifter-design/tree/main/cad/b123d) (verified to **`≤ 0.05 mm`** bounding-box parity against the OpenSCAD Manifold STLs), mated with real `RigidJoint` / `RevoluteJoint` constraints and checked directly against all `17` genuine vendor `.STEP` files via `BRepExtrema_DistShapeShape` clearance floors and an all-pairs swept `manifold3d` collision matrix (`-13.4°` to `+13.4°`).

### Body-Fitted 3D Tetrahedral FEA (`gmsh` + `scikit-fem`)

In addition to the voxel `HEX8` studies above, [`cad/b123d/fea_tet.py`](https://github.com/spelech/shifter-design/blob/main/cad/b123d/fea_tet.py) meshes native `.STEP` B-Rep solids directly into body-fitted 3D `TET4` meshes and solves linear elasticity in CI:

| Study | Mesh (`Nodes / TET4`) | Peak / `99th-Pct` von Mises | Max Deflection | Safety Factor / Validation |
| --- | --- | --- | --- | --- |
| **Euler-Bernoulli Cantilever Benchmark** (`80 × 12 × 12 mm`, `100 N`) | `3,931 / 16,951` | — | `0.1370 mm` *(vs `0.1431 mm` exact)* | **`4.27%`** relative error (`residual 6.8e-11`) |
| **`lever_core.step` 60 N Shift-Slam** (`CF-PLA`, `E = 5.5 GPa`, `Sy = 50 MPa`) | `5,832 / 20,322` | `1.73 / 0.48 MPa` | `0.0039 mm` | **`28.93×`** (`residual 1.2e-11`) |

### Automated 2D Millimeter Cross-Sections (`scripts/inspect_section.py`)

![Centerline X=0 Cross-Section at Neutral (0 deg)](/engineering_assets/centerline_x0_neutral.png)

![Centerline X=0 Cross-Section at Full Throw (+13.4 deg)](/engineering_assets/centerline_x0_throw13.png)

![Pivot Plane Z=60 mm Cross-Section](/engineering_assets/pivot_z60.png)

![Pico Micro-USB Access Plane X=-20 mm](/engineering_assets/pico_usb_x_m20.png)

![Front Microswitch Plane Y=+63 mm](/engineering_assets/switch_front_y63.png)

### Native OpenCASCADE HLR Orthographic Vector Sheets (`cad/b123d/drawings.py`)

Exact hidden-line-removal (visible + dashed hidden edges) vector `.SVG` / `.DXF` sheets projected directly from the native B-Rep solids:

- [`lever_core_sheet.svg`](/engineering_assets/lever_core_sheet.svg) — 4-view orthographic + isometric sheet of `lever_core`
- [`detent_insert_sheet.svg`](/engineering_assets/detent_insert_sheet.svg) — 4-view orthographic + isometric sheet of `detent_insert`

---

## 4. Automated CAD-to-GitHub-Pages Verification Pipeline

```mermaid
flowchart LR
    subgraph Source["Single Source of Truth"]
        SCAD["cad/sequential_shifter.scad<br/>cad/tpu_addons.scad"]
        STEP["cad/vendor/*.step<br/>Reference STEP B-Reps"]
        DOCS["BOM.md · ASSEMBLY.md<br/>CHANGELOG.md"]
    end
    subgraph Build["Deterministic Generators (<=500 LOC)"]
        EXP["build_colored_assembly.py<br/>8 STLs + 2 GLBs"]
        SIM["build_motion_simulator.py<br/>Three.js WebGL Bundle"]
        FEA["run_fea_studies.py<br/>3D HEX8 FEA Heatmaps"]
        SYNC["scripts/sync_site_assets.py<br/>Zero-Dup Asset Stage"]
    end
    subgraph Gate["Pytest + CI Gates"]
        MAN["0 Non-Manifold Half-Edges<br/>HEX8 FEA & CSG Fit Suite"]
        PLAY["Playwright Layout Audit<br/>Desktop + Mobile Fit"]
    end
    subgraph Pub["GitHub Pages (VitePress)"]
        SITE["spelech.github.io/shifter-design/<br/>3D Sim · BOM · Build Guide · STLs"]
    end
    SCAD & STEP --> EXP & SIM
    EXP --> FEA
    EXP & SIM & FEA & DOCS --> SYNC --> SITE
    EXP & SIM & FEA --> MAN
    SITE --> PLAY
```

[Short Diagram Link](https://da.gd/CqiTeP) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNp9VGtvlEAU_SsTPhir7iMaY2OqCQuUbcI-Ujba6hoyMBcYCzM4D5tN0__uHfZhqKZ8IMy59577mHN58ArJwPtIvLKR90VNlSHJ9VYQfLTNK0W7mqTSqgK-b72Ui6qBw5nIkmyUNfXW-7EPcE8a-CF6FpRNNPyyIAynTaZrXhpQY434Ra4mn53ddDajjEmhe3xIs4nWB5rfIJhUk1djbaDrg6-hBAUCS3BuZDa6hk4PwsNVkGL4bLUYt4xs7XSafyB-mkaLWXKLUE8TzP1lHCWrGIFTNCZ70v3M8oYhWQjYQcsF14YXJAYBihqpNHl58en9dEqSVXA2KCK6cS3kLjwrZCMVsIxqDW3e7Mbdrq_hHFtINHlN3pI4mQ2bSK8Wp_hWGi5FpnlrG5f1GL-pFcD4pyZfIY8TrFWwBgYsl5GPLMqKrASaaWMZB30MfxeSeXRz7pzIHKhp6ZNBprfLAMN1oXhn9ETvRIFFGOgbMSeeb6DkKLQd8R1MUkMreGakMTVOTuudAW2w-eCqh4apF_4SfaZkKcVoQQUvZcPInDblKGIV6D7vqfgXJEhjcskxt8XyBkTrxL912Rq6u1e8qlHhdCetIT7OwvQ8Ieg7IzssZSFzjhJHpmfqX9scCWNu5jYna-wVRfAF064VaH325BI3kRtgBw0U9bjiprb5mMvJYSVGDDSvxOR4HSlvj3pF9Z4-nQhIbDmDI-R082-Jbv1wGP1ejEafnQbd8WqxN7ujg3Fkf4Heju_9HN3q9D7u6vcf2ML_vZ0Vr-mQGt16xM3be0O8FteFcoY_lwfP1ND2vxlG1Z33iFZqjUxRTggaZQER2zEUQcgpDrk9wI9_AFYXbAY=)

Every commit runs `pytest` (`tests/test_cad_harness.py`, `tests/test_fea_solver.py`, & `tests/test_repo_guardrails.py`) verifying:
- **`0` non-manifold directed half-edges** across all `8` `.stl` meshes (`6` rigid incl. `19 mm` & `24 mm` knob variants + `2` optional TPU)
- Valid `glTF 2.0` binary headers & node graphs on both `.glb` assemblies
- Valid `ISO-10303-21` B-Rep solids across all `13` archived reference `.step` models (including `91259A591`, `6338K453`, `7820K11`, & official `Pico-R3`)
- Zlib decompression integrity across all `25` articulated simulator mesh groups
- 3D `HEX8` FEA analytical cantilever convergence and structural safety factor bounds across all `6` metal + plastic studies
- OpenSCAD Boolean clearances (`0` button-barrel clash on `knob.stl` & `knob_24mm_arcade.stl`, `0` shoulder-pin clash, `0` detent-insert vs. base-tray clash, `0` bronze-bushing clash, `0` Pi Pico / Micro-USB / `BOOTSEL` / rear `M8` rig-bolt clash, and positive axial stop on both `15.88 mm` and `16.51 mm` brass hex lots)
- Compiled RP2040 TinyUSB HID `.uf2` validation (`firmware/prebuilt/shifter_pico.uf2`) + host C unit tests (`shifter_logic.c`)

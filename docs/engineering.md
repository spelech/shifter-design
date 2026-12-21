# Mechanical Design & Structural Verification (`v8.5`)

Most DIY 3D-printed sequential shifters fail in the same three places: **printed threads strip** under repeated 20–50 lbf slam shifts, **plastic detent ramps wear smooth** within weeks, and **microswitch levers get crushed** when forced to act as mechanical end stops.

This design eliminates all three failure modes by putting **standard off-the-shelf metal hardware** in every high-stress, wear, and thread-engagement role, while authoring all **`11` printable rigid CF-PLA housings** natively as OpenCASCADE B-Rep solids in [`cad/b123d/`](https://github.com/spelech/shifter-design/tree/main/cad/b123d) driven by a single declarative parameter and manifest source of truth ([`params.py`](https://github.com/spelech/shifter-design/blob/main/cad/b123d/params.py) + [`manifest.py`](https://github.com/spelech/shifter-design/blob/main/cad/b123d/manifest.py)).

---

## 1. All-Metal Load Path & Signal Architecture

```mermaid
flowchart TD
    Hand["Driver Shift Input (15-50 lbf)<br/>±13.4° Throw at Grip"] --> Knob["Barrel Knob + Upper Brass Hex Coupling<br/>Zero-Wire-Twist Socket + Flush M3 SHCS"]
    Knob --> Shaft["Hollow 1/4 NPT Stainless Pipe Shaft (6 in)<br/>Rigid Lever + Internal Button Wire Conduit"]
    Shaft --> BotCpl["Lower Brass 1/4 NPTF Hex Coupling<br/>Hex Socket + Rear M3 Set Screw"]
    BotCpl --> Spine["3/16 in Anodized Aluminum Rocker Bar<br/>Flanged Bronze Bushings on 5/16 in Shoulder Screw"]
    Spine --> Plunger["5/8-11 Stainless Ball-Nose Spring Plunger<br/>Adjustable 7-50 lbf Tactile Snap"]
    Spine --> Springs["Dual 3/4 in Chrome-Silicon Die Springs<br/>Solid Flat-Bed Pads + 3/8 in Steel Guide Pins"]
    Spine --> Stops["Dual 1/4-20 Steel Hard-Stop Pedestals<br/>Metal-on-Aluminum Over-Travel Limit @ ±13.4°"]
    Spine --> Cams["YZ Rolling Dwell Cam (~1.88 mm Y Travel)<br/>Omron Roller Microswitches -> 7618K614 -> Pi Pico USB"]
    Plunger --> Insert["Top-Drop Bolt-In Curved R = 56 mm Insert<br/>Three CA-Bonded #10 Grade-8 Steel Washers"]
```

[Short Diagram Link](https://da.gd/XWiN) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNptlNtO20AQhl9l5N6A6JK4ISmqWtQ4UQgq0CgOQmrTi409ibesd63ZXVJAvHvHdkirligX9h7-b_45-CnKbI7RB4jW2m6zQpKHxXhpgH9TafLvy2hM6h4J0kKtPVyYKng4iPui3wW9Wh9-XFHnbBm63VUc945PmqcuLAqyW5AezklVy-gHCHEGX4xdsV4iiVA3b3AEN1XF4glJ52CKv2BkQ6WV2TS635CsuFWEYrFVzkNqszv0fGuigyvgqgfpdJSyfhtwI1mT0kKuPaOmVrMriDsncD1bQOqlMhqZNFMVtqfgYADKtDbmaqNyuMTa7hFb9UhGakiC99ZAHQeHZ_Kg_B7ZatTMxPpRpRl6abd7Rzvy5H9rqbbeY_7igSMyWcFHtJYEBzPiKMWEEA_3qBbQ-quUQUb1OnEdPQyNzdUjqw11KJUJJczrTHEUkhraREuz4f2ErHlEduQKDsQB2-rvNNLCBp3Xhc4It38M1qgGOtOBNYix_c6piOO_0plIrcW1dZzTilj45WzDHuY_g_NypRHe77oGFjLzihdSI6tXUK2Kq5svcAF6nEWOcMRNVaJIlVYZBz5WLzjXZtRqrh479SJhqzOZO65ir3PauPPIPXceVI51qt1rUG-rPZILJ951d9emknJRb8MMc2QvuiVeIT8Ka8Q-7V-5dcSC5D3fulSl8vAZ_h2OV9AjWdZkbq4MjSeVwRw-wSA-HvShLGG8Ra2bQ22bcpNwna5URtZtlc8KdMAqc-mqFRI9sEP-ZxZu0mRP25Wk4V0Yh1QPyMJWYkxsLLHaiwvOcaB7Tl6N7w9qdnu04fJQI0_AUCQ8BHzoTdzl-ZY5itNdom6lK5Dq5EZvISqRSqly_rg8Rb7AsvnM5JLuomfelcHb9MFkvOgpIK-EKpcex0puSJa75effXfR9Mw==)

### Core Subsystem Roles

- **Precision Bronze Bushing Pivot:** A ground `5/16" × 2"` alloy-steel socket-head shoulder screw (`91259A591`) rides inside `2x` SAE 841 oil-embedded sintered bronze flanged sleeve bearings (`6338K453`, `5/16"` ID × `7/16"` OD × `3/8"` L). Because the `50.80 mm` shoulder stops `1.20 mm` inside the `52.00 mm` aluminum side-plate span, tightening the `1/4"-20` locknut clamps the axle rigidly without ever pinching the moving rocker (`0.0925 mm/side` axial thrust clearance per bronze flange).
- **Captive `1/4" NPSL` Brass Locknuts & Internal Wire Conduit:** Both ends of the hollow `1/4" NPT x 6"` stainless steel shaft (`4830K138`, `Ø9.25 mm` ID) thread `~6.7 mm` wrench-tight into captive machined brass `1/4" NPSL` hex locknuts (`50785K142`, `22.10 mm` AF × `6.35 mm` H) trapped inside flat-roofed side-entry chutes in `lever_core` (`+X` entry under a tapered `Ø14.0 mm` guide collar) and `knob.stl` / `knob_24mm_arcade.stl` (`-Y` entry). Below the lower locknut, a `Ø8.4 → Ø13.8 mm` entry funnel transitions into a `Ø6.80 mm` swept wire conduit routing `3–4× 22 AWG` button leads cleanly out the `+X/+Y` hub exit with zero M3 set screws.
- **Flat-Bed Modular Base, Unbroken 360° Spring/Stop Cups & Boltless Detent Insert:** `base_core` (`187.5 mm` 1-piece or 3 MK3.5S dovetailed sections `rear`/`center`/`front` locked with `4x` horizontal M3 bolts & `2x` top-drop `-X` / `2x` bottom-entry `+X` captive M3 nuts) and `base_electronics` all print **100% flat on `Z = 0` with zero supports**. Shifting `SPR_Y` to `±36.50 mm` clears `lever_core`'s `±13.4°` plunger sweep while keeping `+1.0 mm` bar overhang past the outer spring coil and eliminating separate hard-stop pedestals/locknuts, creating unbroken 360° circular spring cups (`Ø19.80 mm`) and top-drop `Ø14.45 mm` sockets for **`2× 91259A621`** (`3/8" × 5/8"` shoulder, genuine `.STEP`) internal-spring hard-stop pins (`Z_tip = 38.53 mm`, `5.5 mm` inside the `47065T259` bar tip). The swappable boltless curved `R = 56 mm` `detent_insert.stl` seats `3x` CA-bonded `#10` Grade-8 steel washers (`0.000 mm³` base overlap).
- **2-Piece Hinged Fastback Clamshell:** `case_rear.stl` and `case_front.stl` pivot `90°+` open on `4x` `M3 × 10 mm` fixed-axle hinge bolts (`Y = -76.8` & `+140.3 mm`, self-tapping `Ø2.85 mm` lugs) and snap shut magnetically via `8x` `1/4" × 1/8"` (`5862K103`) neodymium disc magnets without ever removing the shift knob.

---

## 2. Captive Hardware Retention, 3D DFA & Fastener Bearing Discipline

Every primary mechanical nut and M3 fastener is verified directly in 3D CAD (`tests/test_fastener_bearing_and_reqs.py`):

- **Captive Side-Entry Locknut Chutes (`50785K142`, `94846A213`, `95615A120`):** Verified for `100%` thread/nylon-collar engagement, per-side closed wall thickness, flat bridgeable roofs, and `0.0000 mm³` 3D `manifold3d` insertion-path sweeps.
- **Verified Fastener Head Bearing & 3D DFA (`tests/test_fastener_bearing_and_reqs.py`):** Every structural bolt (`4x` switch `M3 × 16` SHCS, `6x` modular dovetail `M3 × 8 / M3 × 12` SHCS, `2x` top `M8` rig bolts, `2x` Euro-strip `M3 × 20` SHCS) is verified via annular B-Rep probe rings to clamp onto a solid bearing shoulder (`0` pass-through counterbores), and all `4x` center dovetail M3 nuts (`-X` top-drop, `+X` bottom-entry) plus both `50785K142` shaft locknuts pass real 3D insertion sweeps alongside zero-interference `3× 22 AWG` wire routing.

---

## 3. Structural Stress & 3D Finite Element Analysis (`HEX8` + Body-Fitted `TET4`)

### Voxel `HEX8` Linear-Elastic FEA (`cad/fea_solver.py` & `cad/run_fea_studies.py`)

Solved directly on the exported `.stl` solids (`relative CG residual < 1e-6`):

| FEA Study | Material (`Sy`) | `HEX8` Elements | `99th-Pct / Peak` von Mises | Max Deflection | Safety Factor | Key Takeaway |
| --- | --- | --- | --- | --- | --- | --- |
| **1A · Side Plate (`50 lbf` Panic Slam)** | `6063-T6` (`145 MPa`) | `4,028` | `6.1 / 8.0 MPa` | `0.010 mm` | **`23.7x`** | Negligible deflection (`10 µm`) under full `50 lbf` slam |
| **1B · Side Plate Yaw Torsion (Naked Frame)** | `6063-T6` (`145 MPa`) | `4,028` | `9.8 / 12.5 MPa` | `0.122 mm` | **`14.7x`** | Stress concentrates around `Z=+20 mm` hole; `14.7x` below yield |
| **1B · Side Plate Yaw Torsion (Case-Braced)** | `6063-T6` (`145 MPa`) | `4,028` | `0.9 / 1.5 MPa` | `0.0008 mm` | **`157.5x`** | Clamshell + base saddle bracing cuts yaw deflection `150x` |
| **2 · Rocker Spine (`15 lbf` Hard-Stop)** | `6063-T6` (`145 MPa`) | `3,312` | `53.4 / 59.3 MPa` | `0.189 mm` | **`2.72x`** | Real hole `Kt` captured; mechanical fuse sits near `~40 lbf` |
| **3 · `lever_core.stl` Hex Collar (`15 lbf`)** | CF-PLA (`50 MPa`) | `7,942` | `8.5 / 13.0 MPa` | `0.102 mm` | **`5.91x`** | Widened `X = ±18.30 mm` cheeks (`0.0925 mm/side` bronze thrust clearance inside `5537T951`), captive `50785K142` locknut collar (`X = [-14.40..+12.40]`, `Y = ±16.50 / ±13.00`, `Z = 84.40 mm` with `>= 1.00 mm` clamshell hard-stop clearance), `37 mm` solid spine tunnel + `2× 1/4"-20` keepers, unbroken `360°` `Ø11.24 mm` bushing seats, `4.40 mm` `YZ` trailing-link pivot-concentric dwell cam (`~1.88 mm` plunger-axis `Y` travel across `10.5°..14.5°`, `0.48 mm` OT margin), stepped plunger neck bore & `Ø6.8 mm` wire conduit |
| **4 · `base_core_front.stl` Split Section (`50 lbf`)** | CF-PLA (`50 MPa`) | `5,320` | `3.4 / 7.1 MPa` | `0.009 mm` | **`14.94x`** | MK3.5S front split (`SPR_Y=36.50 mm`, `SPR_SEAT_Z=11.40 mm` unbroken `360°` circular spring + `91259A621` hard-stop cup bridging `8 mm` Slot-8 T-slot, open-`+X` `YZ` `VERT_TABS_UP` switch bay at `SW_Z_CTR=49.00 mm` with `-X` captive M3 nuts & `+X` `M3×16` bolts, full-depth `45°` gabled dovetails) |
| **5 · `detent_insert.stl` Puck (`50 lbf` Plunger)** | CF-PLA (`50 MPa`) | `1,010` | `1.8 / 2.6 MPa` | `0.006 mm` | **`27.2x`** | Boltless support-free side-printed (`-X` cheek) keyed wedge holds `6 µm` max deflection at `50 lbf` |
| **6 · `case_front.stl` Fastback Clamshell Brace** | CF-PLA (`50 MPa`) | `4,466` | `0.5 / 0.9 MPa` | `0.015 mm` | **`110.2x`** | `<=46°` self-supporting fastback slope, widened upper magnet boss clearance (`-21.0 / +20.0 mm`) & flush `44.4°` `+X` mid-wall magnet boss gusset (`0` mid-air cantilevers) + hinge ears & magnetic seam |
| **7 · `base_core.stl` Unified Core (`50 lbf`)** | CF-PLA (`50 MPa`) | `8,220` | `2.1 / 8.8 MPa` | `0.015 mm` | **`23.66x`** | Full dovetailed core with unbroken `360°` circular `91259A621` internal-spring hard-stop cups (honest `8 mm` T-slot BC) carries `50 lbf` slam with `23.7x` margin |

![FEA Study 1A — Aluminum Side Plate 50 lbf Panic Slam](/fea/fea_01_side_plate_slam.png)

![FEA Study 1B — Aluminum Side Plate Lateral + Yaw Torsion (Naked vs Case-Braced)](/fea/fea_02_side_plate_torsion.png)

![FEA Study 2 — Aluminum Rocker Spine Hard-Stop Impact](/fea/fea_03_rocker_spine_stop.png)

![FEA Study 3 — CF-PLA Lever Core Hex Collar](/fea/fea_04_lever_core_collar.png)

![FEA Study 4 — CF-PLA Modular Base Core Front Split 50 lbf Panic Slam](/fea/fea_05_base_core_front_slam.png)

![FEA Study 5 — CF-PLA Top-Drop Detent Insert 50 lbf Plunger Load](/fea/fea_06_detent_insert_snap.png)

![FEA Study 6 — CF-PLA Fastback Clamshell Yaw Bracing](/fea/fea_07_case_clamshell_torsion.png)

![FEA Study 7 — CF-PLA Unified Modular Base Core 50 lbf Panic Slam](/fea/fea_08_base_core_slam.png)

---

## 3b. Native `build123d` B-Rep Verification, Body-Fitted `TET4` FEA & HLR Drawings

All `11` printable housings are authored directly as native OpenCASCADE B-Rep solids under [`cad/b123d/`](https://github.com/spelech/shifter-design/tree/main/cad/b123d), mated with real `RigidJoint` / `RevoluteJoint` kinematic constraints, and verified directly against all `17` genuine vendor `.STEP` files via `BRepExtrema_DistShapeShape` clearance floors and an all-pairs swept `manifold3d` collision matrix (`-13.4°` to `+13.4°`).

### Body-Fitted 3D Tetrahedral FEA (`gmsh` + `scikit-fem`)

[`cad/b123d/fea_tet.py`](https://github.com/spelech/shifter-design/blob/main/cad/b123d/fea_tet.py) meshes native `.STEP` B-Rep solids directly into body-fitted 3D `TET4` meshes and solves linear elasticity in CI:

| Study | Mesh (`Nodes / TET4`) | Peak / `99th-Pct` von Mises | Max Deflection | Safety Factor / Validation |
| --- | --- | --- | --- | --- |
| **Euler-Bernoulli Cantilever Benchmark** (`80 × 12 × 12 mm`, `100 N`) | `3,931 / 16,951` | — | `0.1370 mm` *(vs `0.1431 mm` exact)* | **`4.27%`** relative error (`residual 6.8e-11`) |
| **`lever_core.step` 60 N Shift-Slam** (`CF-PLA`, `E = 5.5 GPa`, `Sy = 50 MPa`) | `5,832 / 20,322` | `1.73 / 0.48 MPa` | `0.0039 mm` | **`28.93×`** (`residual 1.2e-11`) |

### Automated 2D Millimeter Cross-Sections (`scripts/inspect_section.py`)

![Centerline X=0 Cross-Section at Neutral (0 deg)](/engineering_assets/centerline_x0_neutral.png)

![Centerline X=0 Cross-Section at Full Throw (+13.4 deg)](/engineering_assets/centerline_x0_throw13.png)

![Pivot Plane Z=60 mm Cross-Section](/engineering_assets/pivot_z60.png)

![Pico Micro-USB Access Plane X=-20 mm](/engineering_assets/pico_usb_x_m20.png)

![Front Microswitch Plane Y=+63.4 mm](/engineering_assets/switch_front_y63.png)

### Native OpenCASCADE HLR Orthographic Vector Sheets (`cad/b123d/drawings.py`)

Exact hidden-line-removal (visible + dashed hidden edges) vector `.SVG` / `.DXF` sheets projected directly from the native B-Rep solids:

- [`lever_core_sheet.svg`](/engineering_assets/lever_core_sheet.svg) — 4-view orthographic + isometric sheet of `lever_core`
- [`detent_insert_sheet.svg`](/engineering_assets/detent_insert_sheet.svg) — 4-view orthographic + isometric sheet of `detent_insert`

---

## 4. Automated `build123d`-to-GitHub-Pages Verification Pipeline

```mermaid
flowchart LR
    subgraph Source["Single Source of Truth (build123d)"]
        B123D["cad/b123d/params.py + manifest.py<br/>Native OpenCASCADE B-Rep Parts & Joints"]
        STEP["cad/vendor/*.step<br/>17 Verified STEP B-Reps"]
        DOCS["BOM.md · ASSEMBLY.md<br/>REQUIREMENTS.md · CHANGELOG.md"]
    end
    subgraph Build["Deterministic Generators (<=500 LOC)"]
        EXP["build_colored_assembly.py<br/>11 Printed + 35 OTS STLs & 2 GLBs"]
        SIM["build_motion_simulator.py<br/>40-Group WebGL Bundle (0.4s Cached)"]
        FEA["run_fea_studies.py + fea_tet.py<br/>3D HEX8 & Gmsh TET4 FEA"]
        SYNC["scripts/sync_site_assets.py<br/>Zero-Dup VitePress Stage"]
    end
    subgraph Gate["Pytest + CI Gates"]
        MAN["0 Non-Manifold Half-Edges<br/>Swept Collision Matrix & REQ-* Suite"]
        PLAY["Playwright Layout Audit<br/>Desktop + Mobile Fit"]
    end
    subgraph Pub["GitHub Pages (VitePress)"]
        SITE["spelech.github.io/shifter-design/<br/>3D Sim · BOM · Build Guide · STLs/SVGs"]
    end
    B123D & STEP --> EXP --> SIM & FEA
    EXP & SIM & FEA & DOCS --> SYNC --> SITE
    EXP & SIM & FEA --> MAN
    SITE --> PLAY
```

[Interactive Mermaid Studio](https://preview.wileyriley.com/m-shifter-v8-arch/) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNp9VGlv2kAQ_Ssjf6hy1EAupYrSSGAcJxVXY5omLRVaewe8iu219kiKovz3zppDhVbxB8BvZ9--ffOGVy-VHL0L8Ga5fEkzpgz07iYl0KNtMlesyiCWVqX4c-LFopznuHoHOYOxsiaDvcSKnB8dn_D9ifdrudk9HYK6tC1lvJm45WbFFCt0o1rAIRSsFDPUht4uE9W8GjAjnhGGFZZBOw7a3RA6_h1WMCJRGj7AFylKo7dOiMfhaHXAM5ZcquZBQxusasKjc7hHJWYCeV24pNsm6A6DmAg6w36j4DCxrVZyDu04Dvud3iNBNdFd-PXb7V3YDwfj-K-y4KY9iMLeMCJsQ0oqdtzrOHPojC4aVIUohTYihQhLVMxIpWHv8vNZqwW9YbBtX_jg7lZ7O01lLhXyKdMaiyRfrE07OoORIlvoiodw0oLhOKa79pxdxxD1Ojt23fY3jIU0QpZTLQqbOx1rxpNzP1LSVvAdk6hH6ktOLd9rNU41BCzNcKfJ12GbOJUtpzNkU20sF7jqsAMMbhp80oWb8OETSYsKncE4HJ-63dsKHwcB0elUicropl6UKUk0WF_c6DXVD1TS75LIe1obKdQaYsPm-E4bImZchEcLQ5kjccFtDW0b1G8PqKYFA1n6fZdPmXO4YfnMD_kcdX12_IKVgUDmudDkIPSZUeI33Ypi4h9AbEnSFumo1350J-ds8aLEPKMJYwtpDbTJK1NzdlE_GVmRrL5MBPl9Lcw7dxnZhAgjYW5sQuNBymBv48T-TsvHoTO0whzTrDEXJrNJQ8imzsSMAulz1GJeNtcdikWxzjcNxeaniwxEVnBcQy5lzfg-0v_qrOeeDKmHzvevXJLrb8ofwa7n5SrgrmoN0qcbx2Ul5WC1ZRz-v9qtUr-Wi66sRpzZ3kfwCpo1Jrj7Z3udeCbDgppyAROPM_U08d5cDbNGxpQwwo2ySIitOGWiKxj5XKzgtz8Y3ZFU)

Every commit runs `pytest` (`tests/test_*.py`) and Playwright (`tests/e2e/site.spec.ts`) verifying:
- **`0` non-manifold directed half-edges** across all `11` printable rigid CF-PLA `.stl` meshes
- Valid `glTF 2.0` binary headers & node graphs on both `.glb` assemblies (`35` nodes)
- SHA-256 checksum & `ISO-10303-21` B-Rep product identity across all `18` archived vendor `.step` models (`17/17` McMaster BOM SKUs + `Pico-R3`)
- Zlib decompression integrity & Python-to-WebGL `SIM_PARAMS` parity across all `37` articulated simulator mesh groups
- All-pairs static, moving & swept (`-13.4°..+13.4°`) `manifold3d` 3D collision matrix (`0` unexpected collisions), plus `0.0000 mm³` 3D insertion sweeps for captive dovetail M3 & `50785K142` shaft locknuts and `3× 22 AWG` routed wire clearance
- Exact OpenCASCADE B-Rep clearances (`0.000 mm³` Pico R3 & `#10` washer overlap, `BRepExtrema` running clearance floors, and annular fastener head bearing shoulders)
- 3D `HEX8` voxel FEA + Gmsh/scikit-fem body-fitted `TET4` STEP FEA analytical cantilever convergence and structural safety factor bounds
- Compiled RP2040 TinyUSB HID `.uf2` validation (`firmware/prebuilt/shifter_pico.uf2`) + host C unit tests (`shifter_logic.c`)

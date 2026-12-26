# Mechanical Design & Structural Verification (`v8.9`)

Most DIY 3D-printed sequential shifters fail in the same three places: **printed threads strip** under repeated 20–50 lbf slam shifts, **plastic detent ramps wear smooth** within weeks, and **microswitch levers get crushed** when forced to act as mechanical end stops.

This design eliminates all three failure modes by putting **standard off-the-shelf metal hardware** in every high-stress, wear, and thread-engagement role, while authoring all **`13` printable rigid housings** natively as OpenCASCADE B-Rep solids in [`cad/b123d/`](https://github.com/spelech/shifter-design/tree/main/cad/b123d) driven by a single declarative parameter and manifest source of truth ([`params.py`](https://github.com/spelech/shifter-design/blob/main/cad/b123d/params.py) + [`manifest.py`](https://github.com/spelech/shifter-design/blob/main/cad/b123d/manifest.py)).

---

## 1. All-Metal Load Path & Signal Architecture

```mermaid
flowchart TD
    Hand["Driver Shift Input (15-50 lbf)<br/>±13.4° Throw at Grip"] --> Knob["Rally Grip / Barrel Knob + Captive 50785K142 Brass Locknut<br/>Zero-Wire-Twist Socket"]
    Knob --> Shaft["Hollow 1/4 NPT Stainless Pipe Shaft (6 in)<br/>Rigid Lever + Internal Button Wire Conduit"]
    Shaft --> BotCpl["Lower Captive 50785K142 1/4 NPSL Brass Locknut<br/>Reinforced +X Hex Collar in lever_core (Open Bore)"]
    BotCpl --> Spine["3/16 in Anodized Aluminum Rocker Bar<br/>Flanged Bronze Bushings on 5/16 in Shoulder Screw"]
    Spine --> Plunger["5/8-11 Stainless Ball-Nose Spring Plunger<br/>Adjustable 7-50 lbf Tactile Snap"]
    Spine --> Springs["Dual 3/4 in Chrome-Silicon Die Springs<br/>6.5-deg Canted Unbroken 360-deg Cups"]
    Spine --> Stops["Dual 3/8x5/8 Canted Internal-Spring Steel Shoulder Pins<br/>Metal-on-Aluminum Over-Travel Limit @ ±13.4°"]
    Spine --> Cams["Bolt-On YZ Rolling Dwell Cams (~1.88 mm Y Travel)<br/>Omron Roller Microswitches -> 7618K614 -> Pi Pico USB"]
    Plunger --> Insert["Boltless Top-Drop 25.4 mm Upright Insert<br/>Two 3x24 mm 98380A133 Ground Stainless Dowel Pins"]
```

[Interactive Mermaid Studio](https://preview.wileyriley.com/m-shifter-v89-load/) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNptlG9vmzAQxr_KiVepWpJQkpRVU7WQaOvUtIkC1daOaXLACV6NjYxd-kfdZ99hkrTainiBfMf9nufu4NlJZUadU2fNZZ3mRGmIp4kAvM6JyH4kzlSxe6ogytlaw1dRGg0db-gO-8BX64OPK9U7S0y_v_I8vzuwT32IcyVrIBq-KFYmzk9w3TO4EHKF9ZaE80cbgB6ERCnKbQgOYUJKjTAY9k-C4YU3OIZQkaqCmUzvhNGWdUuVdL8xRd24ZpWGCGNUI6MVbSs1tCgna424c8nRGXi9AVwtYog0YYJTLLpgJW2zoDMCJlorS7ZhGcxoY_kQ7WqqBOEQGq2lgIYLEykyw16RbY2GGUo9KTlCZ7LG9_-306qIZu_4WlIm1lKlNIPD73BOH5DDOVGoDHgj51cqEd6Zl1QgSNGDvYAW27oumaAowO95jScYC5mxJ6w55qZgwhSwbPqlmsZb7GdOxAbjoZLiiaLPKmdiUwGaHW5rRLk0PGtWIFW0frXdoCx0wQ3WUIgd9gLX8940OcRhu1eywk6XCgvvci17nP02lSYrTuFku08Qk1QzPIgEKd9BtVWqZi0NjsXHfqLCCa5bQd2IcZai8Cnb4SrLGXWHbkY3OA8cZwbXYqXkHXbRH_Xbc1NW77G0LN-Qggd0t6uxWwx3ayvSFNd436kFEy36kmpMksLd93-Oo3RjRe4xf8YKpuET_Pv9vCNmQopGSyi5ducCbm5xkJw36GlNObdx6PzxukEARQE30CLapZ4XOF37Amq7ZKmSVc10mtMKsPTJyAsuRt6geV4wvFMJ11G4F7EdmZXxVVRU6a0QO-FYlu5UyRKOh91Bg77GjmxyvU21_LiW4D8c2_CHwA_6Y8_38RcgjcjeLMsUvxpue4ds58gpqCoIy_Dn9Jw4OqcFTZxTSJyMqLvEecEMYrSMHkXqnGpl6JFjyoxoOmVko0jRHr78BdzDkzE)

### Core Subsystem Roles

- **Precision Bronze Bushing Pivot:** A ground `5/16" × 2"` alloy-steel socket-head shoulder screw (`91259A591`) rides inside `2x` SAE 841 oil-embedded sintered bronze flanged sleeve bearings (`6338K453`, `5/16"` ID × `7/16"` OD × `3/8"` L). Because the `50.80 mm` shoulder stops `1.20 mm` inside the `52.00 mm` aluminum side-plate span, tightening the `1/4"-20` locknut clamps the axle rigidly without ever pinching the moving rocker (`0.0925 mm/side` axial thrust clearance per bronze flange).
- **Captive `1/4" NPSL` Brass Locknuts & Open Wire-Clearance Conduit:** Both ends of the hollow `1/4" NPT x 6"` stainless steel shaft (`4830K138`, `Ø9.25 mm` ID) thread `~10.0 mm` (`ASME L2`) wrench-tight into captive machined brass `1/4" NPSL` hex locknuts (`50785K142`, `22.10 mm` AF × `6.35 mm` H) trapped inside flat-roofed side-entry chutes in `lever_core` (`+X` entry inside a reinforced `36.6 × 32.4 mm` collar shoulder with `5.33 mm` `-X` / `4.97 mm` `±Y` walls and an open `Ø14.0 mm` bore down to `Z = 69.5 mm` with `0` plastic stop) and `knob_24mm_arcade.stl` (`-X` entry) / `knob.stl` (`-Y` entry). Below the open pipe bore, a `Ø8.4 → Ø14.0 mm` entry funnel transitions into a `Ø6.80 mm` swept wire conduit routing `4× 22 AWG` button leads cleanly out the `+X/+Y` hub exit.
- **2-Piece Flat-Bed Modular Base, `6.5°` Coaxially Canted Spring/Stop Cups & Glue-Free `98380A133` Stainless-Pin Detent Insert:** Unified `base_core.stl` (`181.8 mm × 51.6 mm`, hidden internal rear `M8` rig well at `Y = -65.0 mm`, fits `250 × 210 mm` MK3.5S bed with `68.2 mm` spare, enclosed `3.40 × 4.40 mm` flat-roofed `+X` wire tunnel `X = 14.70..18.10` with `0` gables) and symmetric transverse `base_electronics.stl` (locked by `2x` recessed horizontal `M3 × 8` SHCS + captive `M3` nuts) both print **100% flat on `Z = 0` with zero supports**. Canting both `Y = ±36.50 mm` unbroken 360° circular spring cups (`Ø19.80 mm`) and `Ø14.34 mm` pin sockets inward by `±6.5°` around `SPR_CANT_PIVOT_Z = 30.00 mm` seats **`2× 91259A621`** (`3/8" × 5/8"` shoulder, `PIN_Z_BOT = 3.66 mm`) internal-spring hard-stop pins so their hardened tips meet the tilted `47065T259` spine bar squarely at exact `±13.40°` (`<= 0.01 mm` contact). The upright `25.4 mm` boltless `detent_insert.stl` seats `2x` horizontal `3 × 24 mm` `98380A133` hardened `416` stainless steel dowel pins across symmetric `4.70 mm` side walls at `±6.5°` (`0` glue, `0.000 mm³` base/insert overlap).
- **2-Piece Symmetric `57.6 mm` Slide-In Bolted Fastback Clamshell:** `case_rear.stl` (`100%` solid closed `-` nose) and `case_front.stl` (`+` fastback with `-X` side Micro-USB window) slide linearly `±Y` onto self-supporting `45°` horizontal `±X` rails and lock with `4x` semi-flush `M3 × 10 mm` SHCS + captive `M3` nuts (`0` hinges, `0` magnets, clears the installed shift knob along `0..120 mm` slide-out once the side Micro-USB cable is unplugged!).

---

## 2. Captive Hardware Retention, 3D DFA & Fastener Bearing Discipline

Every primary mechanical nut and M3 fastener is verified directly in 3D CAD (`tests/test_fastener_bearing_and_reqs.py`):

- **Captive Side-Entry Locknut Chutes (`50785K142`, `94846A213`, `95615A120`):** Verified for `100%` thread/nylon-collar engagement, per-side closed wall thickness, flat bridgeable roofs, and `0.0000 mm³` 3D `manifold3d` insertion-path sweeps.
- **Verified Fastener Head Bearing & 3D DFA (`tests/test_dynamic_cad_guardrails.py`):** Every structural bolt (`4x` switch `M3 × 14`, `4x` bolt-on switch-cam `M3 × 10`, `2x` switch-mount lock `M3 × 8`, `2x` electronics lap-joint `M3 × 8`, `4x` clamshell slide-rail `M3 × 10`, `2x` Euro-strip `M3 × 22`, `1x` `pico_keeper` `M3 × 10` = `19` metric groups, plus `2x` spine keeper `M3 × 16` & `2x` top `M8` rig bolts) is verified via annular B-Rep probe rings to clamp onto a solid bearing shoulder (`0` pass-through counterbores) into `100%` captive hex nuts (`0` self-tapping into plastic!).

---

## 3. Structural Stress & 3D Finite Element Analysis (`HEX8` + Body-Fitted `TET4`)

### Voxel `HEX8` Linear-Elastic FEA (`cad/fea_solver.py` & `cad/run_fea_studies.py`)

Solved directly on the exported `.stl` solids (`relative CG residual < 1e-6`):

| FEA Study | Material (`Sy`) | `HEX8` Elements | `99th-Pct / Peak` von Mises | Max Deflection | Safety Factor | Key Takeaway |
| --- | --- | --- | --- | --- | --- | --- |
| **1A · Side Plate (`50 lbf` Panic Slam)** | `6063-T6` (`145 MPa`) | `4,028` | `6.2 / 8.1 MPa` | `0.010 mm` | **`23.55x`** | Negligible deflection (`10 µm`) under full `50 lbf` dynamic slam (`Y_stop = 39.9 mm`) |
| **1B · Side Plate Yaw Torsion (Naked Frame)** | `6063-T6` (`145 MPa`) | `4,028` | `9.8 / 12.5 MPa` | `0.122 mm` | **`14.74x`** | Stress concentrates around `Z=+20 mm` hole; `14.7x` below yield |
| **1B · Side Plate Yaw Torsion (Base-Pocket Braced)** | `6063-T6` (`145 MPa`) | `4,028` | `7.7 / 15.5 MPa` | `0.044 mm` | **`18.73x`** | `base_core` pocket (`Z <= 31.8 mm`) cuts yaw deflection `2.8x` (honest BC respecting `0.30 mm` air gap to `case_front`) |
| **2 · Rocker Spine (`15` / `50 lbf` Hard-Stop)** | `6063-T6` (`145 MPa`) | `3,312` | `0.1 / 1.2 MPa` | `0.0001 mm` | **`1,934.3x`** | Backed directly over `Y_stop = 39.9 mm` by `lever_core` + `Y = ±39.75 mm` `M3×16` keepers (`50 lbf` slam: `0.25 MPa`, `580.3x`) |
| **3 · `lever_core.stl` Hex Collar (`15 lbf`)** | CF-PLA (`50 MPa`) | `7,890` | `6.8 / 9.6 MPa` | `0.075 mm` | **`7.34x`** | Widened `X = ±18.30 mm` cheeks, `45°` V-ear seats for bolt-on `switch_cam_*.stl`, reinforced full-width brass-nut collar (`5.33 mm` `-X` / `4.97 mm` `±Y` walls up to `Z = 81.8 mm`, `45°` taper to `Z = 84.6 mm`), open `Ø14.0 mm` pipe bore down to `Z = 69.5 mm` (`0` plastic stop, generous wire escape), solid spine tunnel + `2× M3×16` outboard keepers, unbroken `360°` `Ø11.24 mm` bushing seats, `Z = 30.5 mm` flat dead-stop plunger ceiling & teardrop `Ø6.8 mm` wire conduit |
| **4 · `base_core.stl` Unified Core (`50 lbf` + M8)** | CF-PLA (`50 MPa`) | `5,352` | `5.0 / 13.9 MPa` | `0.032 mm` | **`10.05x`** | Unified core (internal hidden rear M8 well at `Y = -65.0 mm`, `6.5°` canted spring cups, `3.4 × 4.4 mm` flat-roofed `+X` wire tunnel, `1,500 N` M8 preload + `928 N` stop + `346 N` spring) carries combined slam & bolt preload with `10.1x` margin |
| **5 · `detent_insert.stl` Wedge (`50 lbf` Plunger)** | CF-PLA (`50 MPa`) | `2,598` | `3.0 / 4.4 MPa` | `0.005 mm` | **`16.62x`** | Upright `25.4 mm` glue-free boltless wedge supporting `2×` horizontal `3 × 24 mm` `98380A133` hardened `416` stainless dowel pins across symmetric `4.70 mm` side walls holds `5 µm` max deflection at `50 lbf` |
| **6 · `case_front.step` Fastback Shell (`TET4`)** | CF-PLA (`50 MPa`) | `46,199` | `2.6 / 9.1 MPa` | `0.200 mm` | **`19.53x`** | Body-fitted `TET4` on exact `2.50 mm` thin-walled fastback shell (`0` voxel bloat, honest slide-rail + front lock BCs under `89.3 N` lateral load) |

![FEA Study 1A — Aluminum Side Plate 50 lbf Panic Slam](/fea/fea_01_side_plate_slam.png)

![FEA Study 1B — Aluminum Side Plate Lateral + Yaw Torsion (Naked vs Case-Braced)](/fea/fea_02_side_plate_torsion.png)

![FEA Study 2 — Aluminum Rocker Spine Hard-Stop Impact](/fea/fea_03_rocker_spine_stop.png)

![FEA Study 3 — CF-PLA Lever Core Hex Collar](/fea/fea_04_lever_core_collar.png)

![FEA Study 4 — CF-PLA Unified Modular Base Core 50 lbf Panic Slam](/fea/fea_08_base_core_slam.png)

![FEA Study 5 — CF-PLA Top-Drop Detent Insert 50 lbf Plunger Load](/fea/fea_06_detent_insert_snap.png)

![FEA Study 6 — CF-PLA Fastback Clamshell Yaw Bracing](/fea/fea_07_case_clamshell_torsion.png)

---

## 3b. Native `build123d` B-Rep Verification, Body-Fitted `TET4` FEA & HLR Drawings

All `13` printable housings are authored directly as native OpenCASCADE B-Rep solids under [`cad/b123d/`](https://github.com/spelech/shifter-design/tree/main/cad/b123d), mated with real `RigidJoint`, `RevoluteJoint`, and `LinearJoint` kinematic constraints, and verified directly against all `17` genuine vendor `.STEP` files via `BRepExtrema_DistShapeShape` clearance floors and an all-pairs swept `manifold3d` collision matrix (`-13.4°` to `+13.4°`).

### Body-Fitted 3D Tetrahedral FEA (`gmsh` + `scikit-fem`)

[`cad/b123d/fea_tet.py`](https://github.com/spelech/shifter-design/blob/main/cad/b123d/fea_tet.py) meshes native `.STEP` B-Rep solids directly into body-fitted 3D `TET4` meshes and solves linear elasticity in CI:

| Study | Mesh (`Nodes / TET4`) | Peak / `99th-Pct` von Mises | Max Deflection | Safety Factor / Validation |
| --- | --- | --- | --- | --- |
| **Euler-Bernoulli Cantilever Benchmark** (`80 × 12 × 12 mm`, `100 N`) | `3,931 / 16,951` | — | `0.1370 mm` *(vs `0.1431 mm` exact)* | **`4.27%`** relative error (`residual 6.8e-11`) |
| **`lever_core.step` 15 lbf (`9.8 N·m`) Collar Couple** (`CF-PLA`, `E = 5.5 GPa`, `Sy = 50 MPa`) | `7,541 / 28,344` | `8.49 MPa` (`p99`) | `0.0665 mm` | **`5.89×`** (`residual 8.4e-13`, matches `HEX8` `7.34×`) |
| **`case_front.step` `89.3 N` Thin-Shell Load** (`CF-PLA`, `2.50 mm` wall) | `15,020 / 46,199` | `2.56 / 9.13 MPa` | `0.1997 mm` | **`19.53×`** (`residual 2.9e-11`) |

### Automated 2D Millimeter Cross-Sections (`scripts/inspect_section.py`)

![Centerline X=0 Cross-Section at Neutral (0 deg)](/engineering_assets/centerline_x0_neutral.png)

![Centerline X=0 Cross-Section at Full Throw (+13.4 deg)](/engineering_assets/centerline_x0_throw13.png)

![Pivot Plane Z=60 mm Cross-Section](/engineering_assets/pivot_z60.png)

![Pico Side Micro-USB Access Plane Y=+124.74 mm](/engineering_assets/pico_usb_x_m20.png)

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
        EXP["build_colored_assembly.py<br/>13 Printed + 34 OTS STLs & 2 GLBs"]
        SIM["build_motion_simulator.py<br/>42-Mesh WebGL Bundle (0.4s Cached)"]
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

[Interactive Mermaid Studio](https://preview.wileyriley.com/m-shifter-v8-arch/) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNp9VNtu2kAQ_ZWRH6rcDORSpYrSSGBcJxUGGtM0aanQ2jvgVWyvtZekKMq_d9ZcVNKqfgA8O3vmzJkzvHiZ5OhdePNCPmc5UwYGt9MK6NE2XShW55BIqzL8MfUSUS0KXL-DnMNEWZPDXmpFwY9PTvn-1Pu5uuyeHoX6dC1jvJ2643bNFCt1q17CIZSsEnPUht4uU9W-GjIjnhBGNVZBNwm6_RB6_i3WMCZSGt7BZykqo3cqJJNwvC7whBWXqn3Q0gbrBvD4HO5QiblA3iSu4HYB-qMgIYDeKG6VHKa200nPoZskYdwbPFCoAboNv3y9uQ3jcDhJ_kgLrrvDKByMIoptQYnFG_V6Thyq0UeDqhSV0EZkEGGFihmpNOxdfnzf6cBgFOzKF9673hptZ5kspEI-Y1pjmRbLjWjHpzBWJAu1eAinZzCaJNTrwMl1AtGg90aum3iLWEojZDXTorSF47FBPDvxY9Q5fMM0GhD5itPE9zqtMw0By3J8M-NPYZcgla1mc2QzbSwXuB6wCxjczve0D9fh_QdiFpWEPwknZ-72LsGHYUBwOlOiNrqtl1VGDA02fRu9gfqOSvp9W8MdnY0Vag2JYQv8zxQiZpyDx0tDliNywU0T2tUn7g4ppwNDWfmxs6csOFyzYu6HfIG6qZ08Y20gkEUhNAkIMTNK_KKuyCX-ASSWKO2AjgfdB1e5YMtnJRY5LRhbSmugS1qZBrOP-tHImmjFMhWk9ydh_tPL2KYEGAlzbVPaDmIGe1sl9t9MfBI6QWssMMtbC2Fym7aEbOtczMmPPkctFlV7M6FElBt7005sfzrHQGQFx03Imayd3EX6b57N2pMgzc75_pUzcvNN9qOwm3m19rfL2gTp023jKpN8sL4yCf-d7U5pXqtDl9ZEnNjekVfSpjHB6W_tZeqZHEsayQVMPc7U49R7pQxmjUzIXt6FURaPPFtzskNfMJK4XAVffwMSJo_y)

Every commit runs `pytest` (`tests/test_*.py`) and Playwright (`tests/e2e/site.spec.ts`) verifying:
- **`0` non-manifold directed half-edges** across all `13` printable rigid CF-PLA `.stl` meshes
- Valid `glTF 2.0` binary headers & node graphs on both `.glb` assemblies (`38` nodes)
- SHA-256 checksum & `ISO-10303-21` B-Rep product identity across all `17` archived vendor `.step` models (`16/16` McMaster BOM SKUs + `Pico-R3`)
- Zlib decompression integrity & Python-to-WebGL `SIM_PARAMS` parity across all `42` articulated simulator mesh groups
- All-pairs static, moving & swept (`-13.4°..+13.4°`) `manifold3d` 3D collision matrix (`0` unexpected collisions), plus `0.0000 mm³` pairwise intra-group wire overlap across all 4 harnesses & dynamic flex loop
- Exact OpenCASCADE B-Rep clearances (`0.000 mm³` Pico R3 & `98380A133` stainless detent pin overlap, `<= 0.01 mm` canted `91259A621` hard-stop contact at `±13.40°`, `BRepExtrema` running clearance floors, and annular fastener head bearing shoulders)
- 3D `HEX8` voxel FEA + Gmsh/scikit-fem body-fitted `TET4` STEP FEA analytical cantilever convergence and structural safety factor bounds
- Compiled 4-button RP2040 TinyUSB HID `.uf2` validation (`firmware/prebuilt/shifter_pico.uf2`) + host C unit tests (`shifter_logic.c`)

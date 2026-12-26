# Mechanical Design & Structural Verification (`v8.9`)

Most DIY 3D-printed sequential shifters fail in the same three places: **printed threads strip** under repeated 20–50 lbf slam shifts, **plastic detent ramps wear smooth** within weeks, and **microswitch levers get crushed** when forced to act as mechanical end stops.

This design eliminates all three failure modes by putting **standard off-the-shelf metal hardware** in every high-stress, wear, and thread-engagement role, while authoring all **`13` printable rigid housings** natively as OpenCASCADE B-Rep solids in [`cad/b123d/`](https://github.com/spelech/shifter-design/tree/main/cad/b123d) driven by a single declarative parameter and manifest source of truth ([`params.py`](https://github.com/spelech/shifter-design/blob/main/cad/b123d/params.py) + [`manifest.py`](https://github.com/spelech/shifter-design/blob/main/cad/b123d/manifest.py)).

---

## 1. All-Metal Load Path & Signal Architecture

```mermaid
flowchart TD
    Hand["Driver Shift Input (15-50 lbf)<br/>±13.4° Throw at Grip"] --> Knob["Barrel Knob + Captive 50785K142 Brass Locknut<br/>Zero-Wire-Twist Socket (0 Set Screws)"]
    Knob --> Shaft["Hollow 1/4 NPT Stainless Pipe Shaft (6 in)<br/>Rigid Lever + Internal Button Wire Conduit"]
    Shaft --> BotCpl["Lower Captive 50785K142 1/4 NPSL Brass Locknut<br/>Captive +X Hex Chute in lever_core"]
    BotCpl --> Spine["3/16 in Anodized Aluminum Rocker Bar<br/>Flanged Bronze Bushings on 5/16 in Shoulder Screw"]
    Spine --> Plunger["5/8-11 Stainless Ball-Nose Spring Plunger<br/>Adjustable 7-50 lbf Tactile Snap"]
    Spine --> Springs["Dual 3/4 in Chrome-Silicon Die Springs<br/>Unbroken 360-deg Cups + Internal-Spring Pins"]
    Spine --> Stops["Dual 3/8x5/8 Internal-Spring Steel Shoulder Pins<br/>Metal-on-Aluminum Over-Travel Limit @ ±13.4°"]
    Spine --> Cams["YZ Rolling Dwell Cam (~1.88 mm Y Travel)<br/>Omron Roller Microswitches -> 7618K614 -> Pi Pico USB"]
    Plunger --> Insert["Boltless Top-Drop Curved R = 56 mm Insert<br/>Three CA-Bonded #10 Grade-8 Steel Washers"]
```

[Short Diagram Link](https://da.gd/XWiN) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNptlH1P2zAQxr_KKfsHxEyT9YUKbWhNqw1EgYoUMVinyU2ujTfHjmyHIhD77DsnbYdGo0pJk8vze-4tz0GqMwyOg4XUqzTnxsF0NFNAxylX2fdZMDLiAQ0kuVg4OFNl5WAv6rJuCHK-2P84N62TWRWG8yhqH3bqqxCmudEr4A6-GlHOgh_A2AmcKz0nvZgbg7L-Bwcw5KUjfeiGR_3uedT5ALHh1sJYp79V5Wr5ezSa3QqDbLoS1kFCz5BchJDQKUkNruw-URrbtbDnJTlfOAKeakm5QdTqwOVkConjQkkkxkSU2ETBXg-EapK5FkuRwRh90geUsEOjuIS4ck4r8DZgqFVWCbdFNhqeGWs3LCVBx3pF77_NrnGRjHekuQk--Aan-AjDvHJIrkB6Kz9TbXALbDBNlqVQSMB2K_I5wEDpTDxhBgNZFUJVBVz7chmguteYL5KrJT2PjVZPSHnZXKilBUquu9ZIcl3JzDfd1_Zfmh5VQyeyIg1D2G6rz6LoVVFjLiW71JYqWxoS3sTW7EH2q7KOzyXC0XqCYMpTJ-hGoni5A9WoWD-IFbWhTfUjh0MasAJZIqRIyfhIbHC25tyoudG_UUG7F7IMlzCsSvuqm2zjTSi7i-l0-YrYf6Qs37ybOKQx3pbKS9XsC3QUpBXbNuCK-semhj9Q_FgUwsFn-H9ldrgY8sKbuLunDkrpkaMVSunvw96f6LDfh6KAO2iUm-G9KqirdTxZuhCp0XYlXJqjBVI86kX9817U8dcTQb9Uw00Sb9nrVtX0M2XR-PWJtXR1Z6e6ZCOjSyqmeaABuoZP0O15D01sbYA2H2lBBiymHaGgd1FIHwGeIeuvK3bLbY7Glz14HxRoCi4y-v48zwKXY0EzfgyzIMMFryRt2Evw8hcsH328==)

### Core Subsystem Roles

- **Precision Bronze Bushing Pivot:** A ground `5/16" × 2"` alloy-steel socket-head shoulder screw (`91259A591`) rides inside `2x` SAE 841 oil-embedded sintered bronze flanged sleeve bearings (`6338K453`, `5/16"` ID × `7/16"` OD × `3/8"` L). Because the `50.80 mm` shoulder stops `1.20 mm` inside the `52.00 mm` aluminum side-plate span, tightening the `1/4"-20` locknut clamps the axle rigidly without ever pinching the moving rocker (`0.0925 mm/side` axial thrust clearance per bronze flange).
- **Captive `1/4" NPSL` Brass Locknuts & Internal Wire Conduit:** Both ends of the hollow `1/4" NPT x 6"` stainless steel shaft (`4830K138`, `Ø9.25 mm` ID) thread `~6.7 mm` wrench-tight into captive machined brass `1/4" NPSL` hex locknuts (`50785K142`, `22.10 mm` AF × `6.35 mm` H) trapped inside flat-roofed side-entry chutes in `lever_core` (`+X` entry under a tapered `Ø14.0 mm` guide collar) and `knob.stl` / `knob_24mm_arcade.stl` (`-Y` entry). Below the lower locknut, a `Ø8.4 → Ø13.8 mm` entry funnel transitions into a `Ø6.80 mm` swept wire conduit routing `3–4× 22 AWG` button leads cleanly out the `+X/+Y` hub exit with zero M3 set screws.
- **2-Piece Flat-Bed Modular Base, `6.5°` Coaxially Canted Spring/Stop Cups & Glue-Free `M3×22` Steel Detent Insert:** Unified `base_core.stl` (`181.8 mm × 51.6 mm`, fits `250 × 210 mm` MK3.5S bed with `68.2 mm` spare, enclosed `3.40 × 4.40 mm` flat-roofed `+X` wire tunnel `X = 14.70..18.10` with `0` gables) and symmetric `base_electronics.stl` (locked by `2x` recessed horizontal `M3 × 8` SHCS + captive `M3` nuts) both print **100% flat on `Z = 0` with zero supports**. Canting both `Y = ±36.50 mm` unbroken 360° circular spring cups (`Ø19.80 mm`) and `Ø14.45 mm` pin sockets inward by `±6.5°` around `SPR_CANT_PIVOT_Z = 38.80 mm` seats **`2× 91259A621`** (`3/8" × 5/8"` shoulder, `PIN_Z_BOT = 3.66 mm`) internal-spring hard-stop pins so their hardened tips meet the tilted `47065T259` spine bar squarely at exact `±13.40°` (`<= 0.01 mm` contact). The upright `25.4 mm` boltless `detent_insert.stl` seats `2x` horizontal `M3 × 22 mm` hardened steel SHCS speed-bump pins at `±6.5°` (`0` glue, `0.000 mm³` base/insert overlap).
- **2-Piece Symmetric `57.6 mm` Slide-In Bolted Fastback Clamshell:** `case_rear.stl` and `case_front.stl` slide linearly `±Y` onto self-supporting `45°` horizontal `±X` rails and lock with `4x` semi-flush `M3 × 10 mm` SHCS + captive `M3` nuts (`0` hinges, `0` magnets, clears the installed shift knob and even a plugged-in Micro-USB cable!).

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
        EXP["build_colored_assembly.py<br/>11 Printed + 34 OTS STLs & 2 GLBs"]
        SIM["build_motion_simulator.py<br/>39-Mesh WebGL Bundle (0.9s Cached)"]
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

[Interactive Mermaid Studio](https://preview.wileyriley.com/m-shifter-v8-arch/) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNp9VF1v2kAQ_CsrP1QkqfkIqdJEaSQwjkllA8U0TVoqdLYXfKrts-7OSVGU_949B1ChVfwAeG9vdnZ2lmcrFglal9YyE09xyqQGfzovgB5VRSvJyhRCUckYf8ytkBerDDfvIJYwk5VOoRFVPEs6p93kaG79fL1snj6FBnQtZkkrMsetkkmWq2a5hhPIWcGXqDS9XUWydT1imj8ijEssnF7o9AYu9O0pljAhUgrewWfBC632KoQzd7Ip8IhFImTruKk0ljVg5xzuUPIlx6ROfIXbBxiMnZAA-uOgmScwr9rt6Bx6YegGff-BQjXQ1P3y9XbqBu5oFv6V5gx7I8_1xx7FdqDE4kC9vhGHagxQo8x5wZXmMXhYoGRaSAWNq08f2m3wx86-fO696a3WdhGLTEhMFkwpzKNsvRWt04GJJFmoxRPonsF4FlKvvpHrFDy_fyDXbbBDzIXmolgonleZ4bFF7F7YAaoUvmHk-US-SGjijXbzQoHD4hQPZnzj9ghSVsViiWyhdJVw3AzYBDTu5tsdwNC9_0jMvJzwZ-7szNzeJ_gwcghOxZKXWrXUuoiJoca6b622UN9RCntQlXBHZxOJSkGo2QrfmILHtHHwZK3JckTOua1D-_oEvRHltGEkCjsw9hRZAkOWLW03WaGqa4dPWGpwRJZxRQJCwLTkv6krcol9DGFFlPZAJ37vwVTO2PpJ8lVKC8bWotLQI610jTlA9UuLkmgFIuKk9w3Xb_QyqSIC9LgeVhFtBzGDxk6Jo4OJz1wjaIkZxmlzxXVaRU0uWirlS_KjnaDiq6K1nVDI8629aSd2P41jwKt4gtuQMVkrvPPUvzzrtSdB6p2z7Wtj5Pqb7EdhM_Ni42-TtQ3Sp9nG10zywebKzP1_tjmleb0emrQ6YsS23ls5bRrjCf2tPc8tnWJOI7mEuZXgklUZaftivfwB472D3A)

Every commit runs `pytest` (`tests/test_*.py`) and Playwright (`tests/e2e/site.spec.ts`) verifying:
- **`0` non-manifold directed half-edges** across all `13` printable rigid CF-PLA `.stl` meshes
- Valid `glTF 2.0` binary headers & node graphs on both `.glb` assemblies (`38` nodes)
- SHA-256 checksum & `ISO-10303-21` B-Rep product identity across all `16` archived vendor `.step` models (`15/15` McMaster BOM SKUs + `Pico-R3`)
- Zlib decompression integrity & Python-to-WebGL `SIM_PARAMS` parity across all `42` articulated simulator mesh groups
- All-pairs static, moving & swept (`-13.4°..+13.4°`) `manifold3d` 3D collision matrix (`0` unexpected collisions), plus `0.0000 mm³` pairwise intra-group wire overlap across all 4 harnesses & dynamic flex loop
- Exact OpenCASCADE B-Rep clearances (`0.000 mm³` Pico R3 & `M3×22` detent pin overlap, `<= 0.01 mm` canted `91259A621` hard-stop contact at `±13.40°`, `BRepExtrema` running clearance floors, and annular fastener head bearing shoulders)
- 3D `HEX8` voxel FEA + Gmsh/scikit-fem body-fitted `TET4` STEP FEA analytical cantilever convergence and structural safety factor bounds
- Compiled 4-button RP2040 TinyUSB HID `.uf2` validation (`firmware/prebuilt/shifter_pico.uf2`) + host C unit tests (`shifter_logic.c`)

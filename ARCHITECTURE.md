# System Architecture — Sequential Sim Shifter (`v8.8`)

Living architecture blueprint for the **57.6 mm Enclosed All-Metal Sequential Sim Shifter** built around a **single-source-of-truth `build123d` OpenCASCADE B-Rep pipeline** and its automated **VitePress + GitHub Pages** interactive showcase.

---

## 1. End-to-End `build123d` B-Rep to GitHub Pages Pipeline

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

---

## 2. Repository Modules & Documentation Map

| Path | Responsibility | Key Invariants |
| :--- | :--- | :--- |
| [`cad/b123d/params.py`](cad/b123d/params.py) & [`cad/b123d/manifest.py`](cad/b123d/manifest.py) | Master STEP-verified mechanical parameters, kinematic functions, and declarative `PartTargetSpec` / `SimMeshSpec` manifest | Single source of truth driving B-Rep solids, GLB nodes, collision matrix, section slicer, and WebGL simulator |
| [`cad/b123d/part_*.py`](cad/b123d/) & [`cad/b123d/assembly.py`](cad/b123d/assembly.py) | Native OpenCASCADE B-Rep builders for all `13` printable housings mated via `RigidJoint`, `RevoluteJoint` & `LinearJoint` | `57.6 mm` symmetric slide-in width, `±13.40°` throw, `Ø11.24 mm` bronze bushing seats, `10 µs` cached `clone_solid()` isolation |
| [`cad/b123d/features.py`](cad/b123d/features.py) & [`cad/b123d/fasteners.py`](cad/b123d/fasteners.py) | Semantic fastener feature wizards (teardrop bores, captive M3 nut traps, head counterbores) + `bd_warehouse` ISO 4762/4032/68-1 threads | Full axial SHCS head bearing shoulders (`REQ-SW-01`, `REQ-DET-01`, `REQ-RIG-01`) |
| [`cad/b123d/drawings.py`](cad/b123d/drawings.py) & [`cad/b123d/exporters.py`](cad/b123d/exporters.py) | Native OpenCASCADE HLR 4-view orthographic `.SVG` / `.DXF` sheets, `.GLB` assemblies, and `.3MF` build plates | Exact visible + dashed hidden B-Rep edge projection; zero flat-plate overlap |
| [`cad/vendor/`](cad/vendor/) & [`cad/b123d/vendor.py`](cad/b123d/vendor.py) | Archived `ISO-10303-21` `.STEP` B-Rep reference models (`16` verified parts: `15/15` McMaster BOM SKUs + `Pico-R3`, `0` orphan files) | Exact 1-to-1 SHA-256 checksummed ground truth (`vendor_manifest.yaml`) |
| [`cad/collision_check.py`](cad/collision_check.py) & [`scripts/inspect_section.py`](scripts/inspect_section.py) | SolidWorks-style all-pairs & swept-angle (`-13.4°..+13.4°`) `manifold3d` collision matrix (`--only <part>`) + `< 1 s` 2D millimeter cross-section PNG slicer | `0` unexpected collisions; explicit allowlist volume ceilings in `cad/collision_rules.json` |
| [`cad/fea_solver.py`](cad/fea_solver.py), [`cad/run_fea_studies.py`](cad/run_fea_studies.py) & [`cad/b123d/fea_tet.py`](cad/b123d/fea_tet.py) | Vectorized 3D `HEX8` voxel FEA + Gmsh/scikit-fem body-fitted `TET4` STEP FEA & stress heatmap generator | Validated within `<= 8%` of analytical Euler-Bernoulli cantilever theory |
| [`cad/build_motion_simulator.py`](cad/build_motion_simulator.py) & [`cad/sim_viewer/`](cad/sim_viewer/) | Sub-second (`~0.4 s`) cached STL mesh compressor and WebGL kinematic/force engine receiving `SIM_PARAMS` & `EXPLODE_VEC` from Python SSoT | Packs `42` articulated mesh groups + 4-wire dynamic flex harness, canted `±6.5°` springs, slide-in clamshell & switch rollers |
| [`firmware/`](firmware/) | Pico SDK + TinyUSB `1000 Hz` 4-button USB HID Gamepad firmware, asymmetric debounce logic, host C tests & prebuilt `shifter_pico.uf2` | `3 ms` press / `25 ms` release, Neutral tap + Reverse chord (`down_used_in_reverse` latch), `5 s` `BOOTSEL`, `GP5` LED PWM |
| [`scripts/sync_site_assets.py`](scripts/sync_site_assets.py) & [`docs/.vitepress/`](docs/.vitepress/) | Zero-duplication VitePress + Mermaid showcase staging root Markdown, STLs, GLBs, SVGs, FEA heatmaps, and WebGL simulator | Auto-adjusts `base` path (`/` locally, `/shifter-design/` on GitHub Pages) |
| [`tests/`](tests/) & [`REQUIREMENTS.md`](REQUIREMENTS.md) | Tiered `pytest` suite (`-m "not slow"` inner loop + full B-Rep/FEA CI gate) & `REQ-*` requirements traceability matrix | Enforces `≤ 500 LOC`, `0` non-manifold edges, zero legacy drift, B-Rep clearances, and Playwright layout stability |

---

## 3. Design Provenance & Requirement Attribution Matrix

Every master dimension in [`cad/b123d/params.py`](cad/b123d/params.py) traces directly to an active requirement in [`REQUIREMENTS.md`](REQUIREMENTS.md) and a verified vendor `.STEP` or DfAM constraint:

| Parameter / Feature | Value | Governing Active Requirement & Provenance |
| :--- | :--- | :--- |
| **`CASE_HALF_X` (`2 × 28.80 mm`)** | `57.60 mm` | Symmetric `51.60 mm` modular base + `0.50 mm` clearance + `2.50 mm` walls (`5537T951.step` aluminum side plates inside) framed by the 2-piece slide-in bolted fastback clamshell (`REQ-RIG-01`, `REQ-CASE-01`). |
| **`LEVER_CHEEK_X`** | `18.30 mm` | `18.30 mm` cheek + `1.5875 mm` (`6338K453.step`) bronze flange = `19.89 mm`, preserving `+0.11 mm/side` running clearance inside `5537T951.step`'s `±20.00 mm` inner faces; coplanar `-18.30 mm` cheek + `YZ` dwell cam print flat on the PEI bed (`REQ-LOAD-01`, `REQ-DFAM-01`). |
| **`PIVOT_SH_L` vs `52.00 mm` span** | `50.80 mm` (`2.000"`) | `91259A591.step` ground `5/16"` shoulder stops `1.20 mm` inside the `52.00 mm` outer plate span so tightening the `1/4"-20` locknut clamps the axle rigidly without pinching `lever_core` (`REQ-LOAD-01`). |
| **`R_DET` & `BUMP_DEG`** | `56.00 mm` · `±6.50°` | Upright `25.4 mm` boltless top-drop `detent_insert.stl` seats `2x` horizontal `M3 × 22 mm` hardened steel speed-bump pins at `±6.50°` (`0` glue, `0.000 mm³` base/insert overlap, `REQ-DET-01`). |
| **`MAX_THROW_DEG`, `SPR_Y` & `SPR_CANT_DEG`** | `±13.40°` · `36.50 mm` · `6.5°` | All-metal over-travel arrest (`47065T259.step` `4"` spine landing squarely on `2×` `6.5°` canted `91259A621.step` `3/8"×5/8"` hardened shoulder pins at `PIN_Z_BOT = 3.66 mm`, `dist <= 0.01 mm`) inside unbroken `360°` canted spring cups while flat-printed bolt-on `switch_cam_{rear,front}.stl` (`SW_Z_CTR = 45.00 mm`) actuate `7779K62.step` rollers `~1.88 mm` symmetrically (`REQ-LOAD-01`, `REQ-SW-01`). |
| **`SHAFT_Z0` & `CPL_TOP_Z0`** | `69.85 mm` · `212.05 mm` | Bench-measured `1/4" NPT` make-up between `4830K138.step` (`152.4 mm` pipe) and `2x` captive `50785K142.step` `1/4" NPSL` brass hex locknuts (`22.10 mm` AF, `0` set screws, `REQ-KNOB-01`). |
| **`MOD_DT_CLR` & 2-Pc Base** | `0.18 mm` · `181.8 mm` | Unified `base_core.stl` (`181.8 mm`, fits `250 × 210 mm` MK3.5S bed with `68.2 mm` spare) + `base_electronics.stl` + `2x` flat-printed `switch_mount_{rear,front}.stl` vertical dovetail cartridges (`REQ-MOD-01`, `REQ-SW-01`). |
| **On-Edge Pico R3 & `7618K614` Strip** | `X = -20.0 mm` · `Y = 115.60 mm` | Self-contained `base_electronics` card-slot cradle + non-conductive `pico_keeper.stl` vertical bar (blind floor slot + horizontal `M3×10` into raised top-tab `-X` captive nut) + `90°`-rotated longitudinal 6-pole `7618K614.step` Euro strip (`0` Y-splices, `0` wires in clamshell, `REQ-ELEC-01`, `REQ-WIRE-01`). |
| **2-Pc Slide-In Clamshell (`case_rear` / `case_front`)** | `Z = 0.4..92.0 mm` | Self-supporting `45°` horizontal `±X` rails + `4x` `M3 × 10` rail-lock bolts into captive `M3` nuts (`Y = -65.8 / +132.3 mm`, `0` hinges, `0` magnets, `Ø20.5 mm` `+X` pivot/washer cutout, clears installed shift knob and plugged-in Micro-USB cable along `0..120 mm` linear slide-out, `REQ-CASE-01`). |

---

## Intentional Design Decisions & Accepted Hardware Stackups

These assembly choices are deliberate (owner-approved) and should **not** be flagged as defects in future audits:

1. **Bench Pre-Mount of `7618K614` Euro Strip (`Step 1`):** `base_electronics.stl` uses bottom-entry M3 nut traps (`Z = 0..5.55 mm`) so `7618K614` is bolted on the bench *before* mounting the base to the `40×80` rig (flip `base_electronics` over to push the `2× M3` nuts onto the `M3 × 22` bolts).
2. **Main Pivot Shoulder Stackup (`91259A591` in `5537T951`):** The `Ø7.938 mm` (`5/16"`) × `50.80 mm` ground shoulder spans the two `6 mm` `5537T951` cheek plates (`Ø9.00 mm` holes) with `95615A120` nyloc + `1/4"` washer snugged to zero axial play **without bending the cheeks**. Upward plunger preload (`7–50 lbf`) biases the axle consistently; an optional `0.5 mm` shim wrap can be added at assembly time if zero radial play is desired.
3. **Out-of-Frame Ball Plunger Tuning (`3408A87`):** `lever_core.stl` retains a solid flat dead-stop ceiling at `Z = 30.50 mm` above the plunger (`0 mm` shim = lightest zero-rattle contact; optional `0.5–1.0 mm` printed `Ø15 mm` shim discs for medium-to-heavy snap); preload is tuned on the bench with a `5/8"-11` ball-nose plunger wrench.
4. **Bench Finger-Retention of Slip-Fit Captive Chutes:** Open-entry hex chutes (`switch_mount`, `lever_core`, `knob`) use slip-fit tolerances (`+0.16..0.25 mm` AF) and are finger-retained on the bench while starting the mating bolt/shaft.
5. **Low-Z Horizontal Side Bolts (`Z = 5.3 / 5.9 mm`):** Driven with the base overhanging a bench edge or mounted on the `40 mm`-wide `40×80` rig arm (the `51.6–57.6 mm` shifter overhangs the extrusion cleanly on both sides).
6. **Hard-Stop Helical Tip Spread & Optional Red Die Spring:** Unclocked `91259A621` `5/16"-18` tip threads introduce `±0.08°` (`13.39°–13.56°`, `~0.4 mm` at knob) throw spread. **Blue `9573K32`** is the primary spec (`+2.85 mm` outer-coil bind margin, `32.3% <= 37%` max); optional **Red `9584K32`** remains non-binding (`+1.33 mm` nominal / `+0.26 mm` WC outer-coil margin) with `32.3%` local outer-coil compression vs `30%` catalog fatigue guideline.

# System Architecture — Sequential Sim Shifter (`v8.0`)

Living architecture blueprint for the **52 mm Enclosed All-Metal Sequential Sim Shifter** built around a **single-source-of-truth `build123d` OpenCASCADE B-Rep pipeline** and its automated **VitePress + GitHub Pages** interactive showcase.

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
        EXP["build_colored_assembly.py<br/>15 Printed + 30 OTS STLs & 2 GLBs"]
        SIM["build_motion_simulator.py<br/>37-Group WebGL Bundle (0.4s Cached)"]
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

---

## 2. Repository Modules & Documentation Map

| Path | Responsibility | Key Invariants |
| :--- | :--- | :--- |
| [`cad/b123d/params.py`](cad/b123d/params.py) & [`cad/b123d/manifest.py`](cad/b123d/manifest.py) | Master STEP-verified mechanical parameters, kinematic functions, and declarative `PartTargetSpec` / `SimMeshSpec` manifest | Single source of truth driving B-Rep solids, GLB nodes, collision matrix, section slicer, and WebGL simulator |
| [`cad/b123d/part_*.py`](cad/b123d/) & [`cad/b123d/assembly.py`](cad/b123d/assembly.py) | Native OpenCASCADE B-Rep builders for all `15` printable housings (`13` rigid CF-PLA + `2` TPU) mated via `RigidJoint` & `RevoluteJoint` | `52 mm` enclosed width, `±13.40°` throw, `Ø11.35 mm` bronze bushing seats, `10 µs` cached `clone_solid()` isolation |
| [`cad/b123d/features.py`](cad/b123d/features.py) & [`cad/b123d/fasteners.py`](cad/b123d/fasteners.py) | Semantic fastener feature wizards (teardrop bores, captive M3 nut traps, head counterbores) + `bd_warehouse` ISO 4762/4032/68-1 threads | Full axial SHCS head bearing shoulders (`REQ-SW-01`, `REQ-DET-01`, `REQ-RIG-01`) |
| [`cad/b123d/drawings.py`](cad/b123d/drawings.py) & [`cad/b123d/exporters.py`](cad/b123d/exporters.py) | Native OpenCASCADE HLR 4-view orthographic `.SVG` / `.DXF` sheets, `.GLB` assemblies, and `.3MF` build plates | Exact visible + dashed hidden B-Rep edge projection; zero flat-plate overlap |
| [`cad/vendor/`](cad/vendor/) & [`cad/b123d/vendor.py`](cad/b123d/vendor.py) | Archived `ISO-10303-21` `.STEP` B-Rep reference models (`17` verified parts: `16/16` McMaster BOM SKUs + `Pico-R3`, `0` orphan files) | Exact 1-to-1 SHA-256 checksummed ground truth (`vendor_manifest.yaml`) |
| [`cad/collision_check.py`](cad/collision_check.py) & [`scripts/inspect_section.py`](scripts/inspect_section.py) | SolidWorks-style all-pairs & swept-angle (`-13.4°..+13.4°`) `manifold3d` collision matrix (`--only <part>`) + `< 1 s` 2D millimeter cross-section PNG slicer | `0` unexpected collisions; explicit allowlist volume ceilings in `cad/collision_rules.json` |
| [`cad/fea_solver.py`](cad/fea_solver.py), [`cad/run_fea_studies.py`](cad/run_fea_studies.py) & [`cad/b123d/fea_tet.py`](cad/b123d/fea_tet.py) | Vectorized 3D `HEX8` voxel FEA + Gmsh/scikit-fem body-fitted `TET4` STEP FEA & stress heatmap generator | Validated within `<= 8%` of analytical Euler-Bernoulli cantilever theory |
| [`cad/build_motion_simulator.py`](cad/build_motion_simulator.py) & [`cad/sim_viewer/`](cad/sim_viewer/) | Sub-second (`~0.4 s`) cached STL mesh compressor and WebGL kinematic/force engine receiving `SIM_PARAMS` & `EXPLODE_VEC` from Python SSoT | Packs `37` articulated mesh groups + 4-wire dynamic flex harness, hinged clamshell & switch rollers |
| [`firmware/`](firmware/) | Pico SDK + TinyUSB `1000 Hz` USB HID Gamepad firmware, asymmetric debounce logic, host C tests & prebuilt `shifter_pico.uf2` | `3 ms` press / `25 ms` release, `5 s` chord `BOOTSEL`, `GP5` LED PWM |
| [`scripts/sync_site_assets.py`](scripts/sync_site_assets.py) & [`docs/.vitepress/`](docs/.vitepress/) | Zero-duplication VitePress + Mermaid showcase staging root Markdown, STLs, GLBs, SVGs, FEA heatmaps, and WebGL simulator | Auto-adjusts `base` path (`/` locally, `/shifter-design/` on GitHub Pages) |
| [`tests/`](tests/) & [`REQUIREMENTS.md`](REQUIREMENTS.md) | Tiered `pytest` suite (`-m "not slow"` inner loop + full B-Rep/FEA CI gate) & `REQ-*` requirements traceability matrix | Enforces `≤ 500 LOC`, `0` non-manifold edges, zero legacy drift, B-Rep clearances, and Playwright layout stability |

---

## 3. Design Provenance & Requirement Attribution Matrix

Every master dimension in [`cad/b123d/params.py`](cad/b123d/params.py) traces directly to an active requirement in [`REQUIREMENTS.md`](REQUIREMENTS.md) and a verified vendor `.STEP` or DfAM constraint:

| Parameter / Feature | Value | Governing Active Requirement & Provenance |
| :--- | :--- | :--- |
| **`OUTER_W` (`2 × 26.00 mm`)** | `52.00 mm` | `20.00 mm` Sim-Lab `40x80` half-width + `6.00 mm` (`5537T951.step`) aluminum side plate framed by the 2-piece hinged fastback clamshell (`REQ-RIG-01`, `REQ-CASE-01`). |
| **`LEVER_CHEEK_X`** | `16.15 mm` | `16.15 mm` cheek + `1.5875 mm` (`6338K453.step`) bronze flange = `17.74 mm`, preserving `+0.16 mm` running clearance inside `5537T951.step`'s `17.90 mm` `Slot-8` tab; coplanar `-16.15 mm` cheek + striker pads print flat on the PEI bed (`REQ-LOAD-01`, `REQ-DFAM-01`). |
| **`PIVOT_SH_L` vs `52.00 mm` span** | `50.80 mm` (`2.000"`) | `91259A591.step` ground `5/16"` shoulder stops `1.20 mm` inside the `52.00 mm` outer plate span so tightening the `1/4"-20` locknut clamps the axle rigidly without pinching `lever_core` (`REQ-LOAD-01`). |
| **`R_DET` & `POCKET_DEG`** | `56.00 mm` · `±12.94°` | `PIVOT_Z (60.0) - WASHER_TOP_Z (4.0) = 56.0 mm` concentric arc; `2 * atan(6.35 / 56.0) = 12.9385°` seats `3x` `98023A114.step` `#10` Grade-8 washers with `0.000 mm³` base overlap (`REQ-DET-01`). |
| **`MAX_THROW_DEG` & `SPR_Y`** | `±13.40°` · `36.50 mm` | All-metal over-travel arrest (`47065T259.step` `4"` spine landing on `2×` internal-spring `91259A621.step` `3/8"×5/8"` hardened shoulder pins at `Z = 38.68 mm`, `+0.46°` past pocket clack) inside unbroken `360°` circular spring cups while flat striker pads actuate `7779K62.step` rollers `1.60–2.30 mm` symmetrically (`REQ-LOAD-01`, `REQ-SW-01`). |
| **`SHAFT_Z0` & `CPL_TOP_Z0`** | `84.85 mm` · `230.25 mm` | Bench-measured `7.00 mm` tapered `1/4" NPT` make-up between `4830K138.step` (`152.4 mm` pipe) and `2x` `50785K92.step` brass hex couplings (`15.88–16.51 mm` AF bridged by `6x` sacrifice crush ribs + rear `M3` lock screws, `REQ-KNOB-01`). |
| **`MOD_DT_CLR` & `MOD_SW_Z0`** | `0.18 mm` · `6.02 mm` | Modular dovetail clearance slicing `base_core` (`187.5 mm`) into 3 MK3.5S sections (`rear`, `center`, `front`) + `base_electronics` + `2x` drop-in Omron switch cartridges clamped by full-shoulder `M3 × 16` SHCS (`REQ-MOD-01`, `REQ-SW-01`). |
| **On-Edge Pico R3 & `7618K614` Strip** | `X = -20.0 mm` · `Y = 101.45 mm` | Self-contained `base_electronics` card-slot cradle (`0.000 mm³` SMD overlap against `raspberry_pi_pico_r3.step`) + transverse 6-pole `7618K614.step` touch-safe Euro terminal strip (`0` Y-splices, `0` wires in clamshell, `REQ-ELEC-01`, `REQ-WIRE-01`). |
| **2-Pc Hinged Clamshell (`case_rear` / `case_front`)** | `Z = 0.4..89.0 mm` | Fixed-axle `M3 × 16` hinges (`Y = -76.8` & `+140.3 mm`) + `8x` `Ø6 × 3 mm` neodymium seam magnets (`>= 1.5 mm` boss floor) swing `90°+` open clear of the installed shift knob (`REQ-CASE-01`). |

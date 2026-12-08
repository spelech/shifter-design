# System Architecture — Sequential Sim Shifter

Living architecture blueprint for the **52 mm Enclosed All-Metal Sequential Sim Shifter** and its automated **VitePress + GitHub Pages** interactive showcase.

---

## 1. End-to-End Parametric CAD to GitHub Pages Pipeline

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

---

## 2. Repository Modules & Documentation Map

| Path | Responsibility | Key Invariants |
| :--- | :--- | :--- |
| [`cad/sequential_shifter.scad`](cad/sequential_shifter.scad) | Parametric OpenSCAD source for the `7` rigid CF-PLA housings (incl. snap-Pico sleeve & `19 mm` / `24 mm` knobs) and `25` off-the-shelf hardware solids | `52 mm` enclosed width, `±13.40°` throw, `Ø11.35 mm` bronze bushing seats, slotted `M3` hex pinch collar |
| [`cad/fit_tickets.scad`](cad/fit_tickets.scad) & [`cad/build_fit_tickets.py`](cad/build_fit_tickets.py) | Low-plastic (`~18 g`) pre-flight fit coupons (`Pico/Wago sleeve`, `lever_core hub`, `24 mm arcade knob`, `switch/flag bay`) inheriting live production geometry | `0` non-manifold edges, zero-drift `include <sequential_shifter.scad>` |
| [`cad/tpu_addons.scad`](cad/tpu_addons.scad) | Optional `95A` hard-stop cushion caps and `85A` NinjaFlex spring isolator shims | `0` supports, drop-in fit |
| [`cad/vendor/`](cad/vendor/) | Archived `ISO-10303-21` `.STEP` B-Rep reference models (`17` verified parts: `16/16` McMaster BOM SKUs + `Pico-R3`, `0` orphan files) | Exact 1-to-1 dimensional & hole-pattern ground truth |
| [`firmware/`](firmware/) | Pico SDK + TinyUSB `1000 Hz` USB HID Gamepad firmware, asymmetric debounce logic, host C tests & prebuilt `shifter_pico.uf2` | `3 ms` press / `25 ms` release, `5 s` chord `BOOTSEL`, `GP5` LED PWM |
| [`cad/fea_solver.py`](cad/fea_solver.py) & [`cad/run_fea_studies.py`](cad/run_fea_studies.py) | Vectorized 3D `HEX8` linear-elastic FEA solver & stress heatmap generator | Relative CG residual `< 1e-6`, validated against Euler-Bernoulli cantilever theory |
| [`cad/build_motion_simulator.py`](cad/build_motion_simulator.py) & [`cad/sim_viewer/`](cad/sim_viewer/) | Modular (`≤ 500 LOC`) OpenSCAD mesh compressor and WebGL kinematic/force engine | Packs `32` articulated mesh groups + 4-wire dynamic flex harness & hinged switch rollers |
| [`scripts/sync_site_assets.py`](scripts/sync_site_assets.py) | Stages root `BOM.md`, `ASSEMBLY.md`, `CHANGELOG.md`, STLs, GLBs, FEA heatmaps, renders, and simulator into VitePress | Zero committed binary or Markdown duplication |
| [`docs/.vitepress/`](docs/.vitepress/) | VitePress + Mermaid configuration and custom Vue components (`SimulatorFrame`, `McmasterQuickOrder`, `DownloadCatalog`) | Auto-adjusts `base` path (`/` locally, `/shifter-design/` on GitHub Pages) |
| [`tests/`](tests/) | `pytest` guardrail, FEA, and mechanical verification harness | Enforces `≤ 500 LOC`, `0` non-manifold edges, valid GLB/STEP headers, FEA convergence, and CSG fit |

---

## 3. Design Provenance & Requirement Attribution Matrix

Every critical master dimension and feature in [`cad/sequential_shifter.scad`](cad/sequential_shifter.scad) traces directly to an active physical, vendor `.STEP`, bench-measured, or DfAM constraint (orphan features from superseded layouts are explicitly pruned rather than carried forward):

| Parameter / Feature | Value | Governing Active Requirement & Provenance |
| :--- | :--- | :--- |
| **`outer_w` (`2 × 26.00 mm`)** | `52.00 mm` | `20.00 mm` Sim-Lab `40x80` half-width + `6.00 mm` (`5537T951.step`) aluminum side plate so `case_sleeve` frames the silver cheeks flush. |
| **`lever_cheek_x`** | `16.15 mm` | `16.15 mm` cheek + `1.5875 mm` (`6338K453.step`) bronze flange = `17.74 mm`, preserving `+0.16 mm` running clearance inside `5537T951.step`'s `17.90 mm` `Slot-8` tab; striker pads & lower plunger cheek share `-16.15 mm` so `-X` lies `100%` flat on the PEI bed (`--rotate-y -90`). |
| **`pivot_sh_l` vs `52.00 mm` span** | `50.80 mm` (`2.000"`) | `91259A591.step` ground `5/16"` shoulder stops `1.20 mm` inside the `52.00 mm` outer plate span so tightening the `1/4"-20` locknut clamps the axle rigidly without pinching `lever_core`. |
| **`r_det` & `pocket_deg`** | `56.00 mm` · `±12.94°` | `pivot_z (60.0) - washer_top_z (4.0) = 56.0 mm` concentric arc; `2 * atan(6.35 / 56.0) = 12.9385°` places `3x` `98023A114` `#10` Grade-8 washers (`Ø5.588` ID × `Ø12.70` OD × `0.036"–0.065"` [`0.914–1.651 mm`] ASME range: `1.68 mm` seat prevents chord clash on `0.065"` lots while merged `Ø12.94` bores keep `0.036"` STEP-min lots `+0.32 mm` proud of plastic). |
| **`max_throw_deg` & `stop_x`** | `±13.40°` · `-4.10 mm` | All-metal over-travel arrest (`47065T259` `4"` spine landing on `1/4"-20` steel stop bolts at `Z = 36.88 mm`, `+0.46°` past pocket clack). `stop_x = -4.10 mm` preserves `≥ 2.50 mm` solid wall to the `+6.10 mm` microswitch `M3` nut slot at `Y = ±48.6 mm`. |
| **`shaft_z0` & `cpl_top_z0`** | `84.85 mm` · `230.25 mm` | Bench-measured `7.00 mm` tapered `1/4" NPT` make-up between `4830K138.step` (`152.4 mm` pipe) and `2x` `50785K92.step` brass hex couplings (`16.51 mm` AF STEP / `15.88 mm` catalog nominal, bridged by `6x` sacrifice crush ribs + slotted `M3` pinch collar). |
| **Plunger OAL (`3408A87` / `3408A125`)** | `27.43 mm` (`24.99` body) | McMaster's `"Without Threadlocker"` option on `3408A87` resolves to child SKU `3408A125` (`mcmaster_3408A125.step`: `24.99 mm` body + `2.44 mm` extended `Ø3/8"` ball = `27.43 mm` OAL, matching `27.5 mm` bench measurement), locked by `2x` thin `94846A213` `5/8"-11` jam nuts. |
| **`gate_h` (`case_sleeve` roof)** | `8.50 mm` (`Z = 85..93.5`) | Non-impact `±14.15°` shaft clearance slot; `8.50 mm` roof thickness houses the `3.40 mm` `Pico-R3.step` component recess (`Z = 84.5..87.9`) and `7.00 mm` snap-clip flex bays (`Z = 84.5..91.5`) while preserving `≥ 2.00 mm` solid top skin. |
| **Switch Bump-Outs & Ceiling Harness** | `X = +26.0..+29.6 mm` | Clears `45.8 mm` measured span of `7779K62.step` (`Omron V-15G5-1C25-K`) + `7820K11.step` `90°` flag boots; front switch leads route up `case_sleeve`'s `+X` ceiling clips (`Z = 78.75..85.0 mm`, above `Z = 78.0 mm` aluminum pillars) so `base_tray` has `0` wire tunnels and `case_sleeve` detaches `100%` untethered. |
| **`+X` Wago `221-412` C-Holster** | `18.60 × 13.10 × 8.30 mm` | Verified from `mcmaster_8904T11.step`; `3`-high on-side stack (`GND, GP4, GP5`) seats in an integral support-free `+X` C-holster (`Z = 39.5..85.0 mm`) with an enclosed vertical zip-tie wall strap so the harness never shifts into the `X ≤ 11.1 mm` moving lever. |

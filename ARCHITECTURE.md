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
| [`cad/sequential_shifter.scad`](cad/sequential_shifter.scad) | Parametric OpenSCAD source for the `6` rigid CF-PLA housings (incl. `19 mm` & `24 mm` knobs) and `18` off-the-shelf hardware solids | `52 mm` enclosed width, `±13.40°` throw, `Ø11.35 mm` bronze bushing seats, slotted `M3` hex pinch collar |
| [`cad/tpu_addons.scad`](cad/tpu_addons.scad) | Optional `95A` hard-stop cushion caps and `85A` NinjaFlex spring isolator shims | `0` supports, drop-in fit |
| [`cad/vendor/`](cad/vendor/) | Archived `ISO-10303-21` `.STEP` B-Rep reference models (`13` verified parts incl. `91259A591`, `6338K453`, `7820K11`, and official `Pico-R3`) | Exact dimensional & hole-pattern ground truth |
| [`firmware/`](firmware/) | Pico SDK + TinyUSB `1000 Hz` USB HID Gamepad firmware, asymmetric debounce logic, host C tests & prebuilt `shifter_pico.uf2` | `3 ms` press / `25 ms` release, `5 s` chord `BOOTSEL`, `GP5` LED PWM |
| [`cad/fea_solver.py`](cad/fea_solver.py) & [`cad/run_fea_studies.py`](cad/run_fea_studies.py) | Vectorized 3D `HEX8` linear-elastic FEA solver & stress heatmap generator | Relative CG residual `< 1e-6`, validated against Euler-Bernoulli cantilever theory |
| [`cad/build_motion_simulator.py`](cad/build_motion_simulator.py) & [`cad/sim_viewer/`](cad/sim_viewer/) | Modular (`≤ 500 LOC`) OpenSCAD mesh compressor and WebGL kinematic/force engine | Packs `25` articulated mesh groups into a `~307 KB` zlib bundle |
| [`scripts/sync_site_assets.py`](scripts/sync_site_assets.py) | Stages root `BOM.md`, `ASSEMBLY.md`, `CHANGELOG.md`, STLs, GLBs, FEA heatmaps, renders, and simulator into VitePress | Zero committed binary or Markdown duplication |
| [`docs/.vitepress/`](docs/.vitepress/) | VitePress + Mermaid configuration and custom Vue components (`SimulatorFrame`, `McmasterQuickOrder`, `DownloadCatalog`) | Auto-adjusts `base` path (`/` locally, `/shifter-design/` on GitHub Pages) |
| [`tests/`](tests/) | `pytest` guardrail, FEA, and mechanical verification harness | Enforces `≤ 500 LOC`, `0` non-manifold edges, valid GLB/STEP headers, FEA convergence, and CSG fit |

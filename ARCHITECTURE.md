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
        SYNC["scripts/sync_site_assets.py<br/>Zero-Dup Asset Stage"]
    end
    subgraph Gate["Pytest + CI Gates"]
        MAN["0 Non-Manifold Half-Edges<br/>Multi-Lot CSG Fit Suite"]
        PLAY["Playwright Layout Audit<br/>Desktop + Mobile Fit"]
    end
    subgraph Pub["GitHub Pages (VitePress)"]
        SITE["spelech.github.io/shifter-design/<br/>3D Sim · BOM · Build Guide · STLs"]
    end
    SCAD & STEP --> EXP & SIM
    EXP & SIM & DOCS --> SYNC --> SITE
    EXP & SIM --> MAN
    SITE --> PLAY
```

[Short Diagram Link](https://da.gd/z8Xe2) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNp9VNtum0AQ_ZURD1XTBmy1qlpFaSSMXRIJbCtYbdO6shZ2gG2BJXtpZEX5987ii-RUCg-IPcycOTNz4NErJEfvwisb-VDUTBlIbtcd0KVtXinW15BJqwr8ufYy0VUN7s8gS1gpa-q192uX4K4sCqcUWTA-0nhvsTOCNRtdi9KgCjThl7kaXbn3prcbxrns9ICf0qxmyz3NX-y4VKM3gTbYD8mLshQF0UJapIxQBRP_Fnt9wjBdRBkxTBZp0HJY2_E4_whhls3SSXJH0MAUXYfzeJYsYgKO2VTv2QAmVjScyKZIxVrRCW1EATF2qJiRSsPry88fxmNIFtHZiYjZd9dF7tI3hWykQr5hWmObN9ug3w4aPlGziYa38A7iZHLaRHaTHvNbaYTsNlq0tnFVD_mrWiEGvzV8wzxOSGvHGzxluZtHRKMLJXqjR3rbFURjcJBi9IHoByrpT20PoYMhM6zCF4YSM-M8sdwa1IbkRzcDdNpAGs4pZgxz2fkp60QpGw7XrCn9Ga9QD3VT2xjhJ9JAlMXwRVBpS-pOeJZJeOeKNWz7oERVk0vZVloDoeXCDDRT1H-M7ElJKnNBNiWmF-QvbU6EsTDXNocltUpb_Epllwq1Pnu2hdXMza_HBos6qISpbR4IOdrb2ueoRdWNBhnvp5CJ9mA4st_x0W0RYis4HiC3-P8luk8IXg2fAPj-lTORO96ku9fHI92dyYcYt-LdA2l9HudwWsSenQIGxI3UO_dacjQT3Lt49EyNrfsVcCwZ7cR7OveYNTIjv3gXRlk892zPacdTwWiI7Q58-geEI1V_)

---

## 2. Repository Modules & Documentation Map

| Path | Responsibility | Key Invariants |
| :--- | :--- | :--- |
| [`cad/sequential_shifter.scad`](cad/sequential_shifter.scad) | Parametric OpenSCAD source for the `6` rigid CF-PLA housings and `18` off-the-shelf hardware solids | `52 mm` enclosed width, `±13.30°` throw, `15.88–16.51 mm` AF crush-rib hex sockets |
| [`cad/tpu_addons.scad`](cad/tpu_addons.scad) | Optional `95A` hard-stop cushion caps and `85A` NinjaFlex spring isolator shims | `0` supports, drop-in fit |
| [`cad/vendor/`](cad/vendor/) | Archived `ISO-10303-21` `.STEP` B-Rep reference models for standard hardware | Exact dimensional & hole-pattern ground truth |
| [`cad/build_motion_simulator.py`](cad/build_motion_simulator.py) & [`cad/sim_viewer/`](cad/sim_viewer/) | Modular (`≤ 500 LOC`) OpenSCAD mesh compressor and WebGL kinematic/force engine | Packs `26` articulated mesh groups into a `~300 KB` zlib bundle |
| [`scripts/sync_site_assets.py`](scripts/sync_site_assets.py) | Stages root `BOM.md`, `ASSEMBLY.md`, `CHANGELOG.md`, STLs, GLBs, renders, and simulator into VitePress | Zero committed binary or Markdown duplication |
| [`docs/.vitepress/`](docs/.vitepress/) | VitePress + Mermaid configuration and custom Vue components (`SimulatorFrame`, `McmasterQuickOrder`, `DownloadCatalog`) | Auto-adjusts `base` path (`/` locally, `/shifter-design/` on GitHub Pages) |
| [`tests/`](tests/) | `pytest` guardrail and mechanical verification harness | Enforces `≤ 500 LOC`, `0` non-manifold edges, valid GLB/STEP headers, and CSG fit |

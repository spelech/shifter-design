<div align="center">
  <img src="assets/icon.svg" width="72" height="72" alt="Sequential Sim Shifter Icon" />
  <h1>Sequential Sim Shifter (v6.4)</h1>
  <p><strong>52 mm Enclosed All-Metal Motorsport Sequential Sim Racing Shifter · STEP-Verified McMaster-Carr Hardware (`~$85` Core Kit MSRP)</strong></p>

  <p>
    <a href="https://spelech.github.io/shifter-design/"><img src="https://img.shields.io/badge/Live_Website-3D_Simulator_%26_Build_Guide-2563eb?style=flat-square&logo=github" alt="Live Showcase & 3D Simulator" /></a>
    <a href="https://github.com/spelech/shifter-design/actions/workflows/ci.yml"><img src="https://github.com/spelech/shifter-design/actions/workflows/ci.yml/badge.svg" alt="CI Pipeline" /></a>
    <a href="https://github.com/spelech/shifter-design/releases/tag/v6.4"><img src="https://img.shields.io/badge/release-v6.4-f97316?style=flat-square" alt="Release v6.4" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-22c55e?style=flat-square" alt="License: MIT" /></a>
  </p>
</div>

---

<table>
  <tr>
    <td width="50%" align="center">
      <img src="cad/renders/v6_enclosed_iso.png" alt="Sequential Sim Shifter v6.4 Enclosed Isometric Render" />
      <br /><sub><strong>52.0 mm Enclosed Motorsport Sleeve + Anodized Billet Cheeks</strong></sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/assembly_assets/gif_02_shift_action_xray.gif" alt="Live X-Ray Shift Kinematics" />
      <br /><sub><strong>Live X-Ray Kinematics: 440C Ball Detent, Die Springs &amp; Dwell Cams</strong></sub>
    </td>
  </tr>
</table>

---

## Interactive Website & 3D Motion Lab

Explore the interactive documentation and browser-based WebGL simulator at **[https://spelech.github.io/shifter-design/](https://spelech.github.io/shifter-design/)**:

| Section | What You Can Do |
| :--- | :--- |
| **[Interactive 3D Motion & Stress Lab](https://spelech.github.io/shifter-design/simulator)** | Orbit the 26-group CAD model, flick upshifts/downshifts with synthesized clack audio, toggle X-Ray wiring, pull out the front detent cassette, and tune die-spring vs. plunger forces live. |
| **[Illustrated Assembly Manual](https://spelech.github.io/shifter-design/assembly)** | Follow the 6-step bench-to-rig build sequence with cutaway renders and animated assembly GIFs. |
| **[Priced BOM & 1-Click Quick-Order](https://spelech.github.io/shifter-design/bom)** | Copy the verified McMaster-Carr SKUs directly into `mcmaster.com/orders` (`$84.88` core specialty kit MSRP / `$134.11` w/ all bulk fastener packs). |
| **[Engineering & Verification (`v1 → v6.4`)](https://spelech.github.io/shifter-design/engineering)** | Inspect the all-metal load path, multi-lot crush-rib hex socket tolerances, and `15–50 lbf` stress safety factors. |
| **[Printable STLs & CAD Downloads](https://spelech.github.io/shifter-design/downloads)** | Download all `8` watertight `.stl` files (`6` rigid CF-PLA + `2` optional TPU), color `.glb` assemblies, and `.scad` sources. |

---

## Key Mechanical Highlights (`v6.4`)

- **100% Metal Primary Load Path (`Zero` Printed Load Threads):** A hollow `304` stainless `1/4" NPT x 6"` pipe stick (`4830K138`) threads into machined **`50785K92` brass `1/4" NPTF` hex couplings** (`$2.17` MSRP ea), anchored to a `3/16"` anodized T-slot aluminum spine (`47065T259`) pivoting on dual `608-2RS` ball bearings and a Grade-8 `1/4"-20` axle (`91257A553`).
- **Crisp 7–50 lbf Steel-on-Steel Detent Clack:** A `5/8"-11` `440C` stainless ball plunger (`3408A87`, locked by dual thin Grade-5 jam nuts) snaps across three hardened `#10` SAE Grade-8 steel washers (`98023A114`) seated in a 15-second front pull-out `R = 56 mm` curved cassette.
- **GT3 / Rally Chrome-Silicon Die-Spring Centering:** Dual `3/4"` Chrome-Silicon die springs (`9573K32` Blue `200 lbf/in` or `9584K32` Red `320 lbf/in`) ride over ground **`91259A617` `3/8" x 3/8"` `140 ksi` alloy-steel shoulder pins** (`optional 85A NinjaFlex anti-ring shims included`).
- **All-Metal Hard Stops & Uncrushable Switch Cams:** Dual adjustable `1/4"-20` steel flanged button-head pedestals (`Y = ±46.2 mm`) arrest `50 lbf` panic slams metal-on-aluminum at `±13.40°`, while pivot-concentric `R = 61.65 mm` constant-dwell cams hold exact `2.06 mm` roller travel on both Omron `7779K62` microswitches without bottoming.
- **Zero-Wire-Twist Top Button & Multi-Lot Crush Ribs:** Button wires route straight down the `Ø9.25 mm` pipe bore into an integrated rear **Raspberry Pi Pico** USB cradle. Oversized `16.80–16.85 mm` AF hex sockets with `6` tapered sacrifice crush ribs fit both `5/8"` (`15.88 mm`) catalog and `16.51 mm` `.STEP` brass hex lots cleanly without filing or wall splitting.

---

## Key Specifications

| Parameter | Specification |
| :--- | :--- |
| **Enclosure Width & Rig Mount** | `52.0 mm` flush width · Direct bolt-on for `40x80` / `40x120` Slot-8 aluminum profiles (`6x` free M8 T-nuts included with `5537T951`) |
| **Shift Throw & Pocket Angles** | `±12.94°` detent pocket clack · `±11.4°` switch actuation · `±13.40°` adjustable steel hard stop |
| **Electronics & Button Inputs** | `2x` Omron `V15G51C25` (`7779K62`) roller microswitches (`Up` / `Down`) + `1x` `19 mm` top thumb button → Raspberry Pi Pico USB HID |
| **3D Printed Parts** | `6` rigid CF-PLA / PETG parts (`0` non-manifold edges) + `2` optional drop-in `95A` / `85A` TPU damping parts |
| **Structural Safety Factors** | `6.93x` (`304SS` pipe), `25.7x` (`50785K92` brass hex), `20.4x` (CF-PLA turret), `3.33x` (`6063-T6` spine) @ `15 lbf` race load |

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Parametric CAD-to-GitHub-Pages pipeline, Mermaid architecture diagram, and module invariants |
| [`BOM.md`](BOM.md) | STEP-verified McMaster-Carr Bill of Materials (`Order #1` + `Order #2` + bench fasteners) |
| [`ASSEMBLY.md`](ASSEMBLY.md) | Step-by-step illustrated and animated-GIF build manual |
| [`CHANGELOG.md`](CHANGELOG.md) | Milestone release history (`v1.0` through `v6.4`) |
| [`cad/sequential_shifter.scad`](cad/sequential_shifter.scad) | Master parametric OpenSCAD model (`6` rigid printable parts + `18` OTS reference solids) |
| [`cad/tpu_addons.scad`](cad/tpu_addons.scad) | Optional drop-in `95A` hard-stop caps and `85A` NinjaFlex spring isolator shims |
| [`cad/stl/`](cad/stl/) | Pre-oriented watertight binary `.stl` print files (`8` total) |
| [`cad/vendor/`](cad/vendor/) | Archived official McMaster-Carr `ISO-10303-21` `.STEP` B-Rep CAD models |
| [`docs/`](docs/) & [`scripts/sync_site_assets.py`](scripts/sync_site_assets.py) | VitePress living documentation showcase, Vue widgets, and zero-duplication asset staging |
| [`tests/`](tests/) & [`.github/workflows/`](.github/workflows/) | `pytest` CAD/manifold guardrails, Playwright Desktop/Mobile layout audit, and GitHub Pages CI/CD |
| [`AGENTS.md`](AGENTS.md) & [`.toolbelt/`](.toolbelt/) | [`AgenticEngineeringToolbelt`](https://github.com/spelech/AgenticEngineeringToolbelt) workflow rules (`≤ 500 LOC`, Git Flow, Anti-Test Theatre) |

---

## Local Verification & Site Development

```bash
# 1. Lint & run deterministic CAD manifold + <=500 LOC guardrail suite
ruff check cad/ scripts/ tests/
pytest -v

# 2. Rebuild parametric STLs, colored GLB assemblies & standalone WebGL simulator
python3 cad/build_colored_assembly.py
python3 cad/build_motion_simulator.py

# 3. Preview, build & Playwright-audit the VitePress showcase locally
npm install
npm run docs:dev
npm run docs:build
npm run test:e2e
```

---

## License

MIT © [Steven T. Pelech](LICENSE)

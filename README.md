<div align="center">
  <img src="assets/icon.svg" width="72" height="72" alt="Sequential Sim Shifter Icon" />
  <h1>Sequential Sim Shifter</h1>
  <p><strong>Compact 52 mm All-Metal Sequential Sim Racing Shifter Built From Standard Industrial Hardware &amp; 3D-Printed Housings</strong></p>

  <p>
    <a href="https://spelech.github.io/shifter-design/"><img src="https://img.shields.io/badge/Live_Website-3D_Simulator_%26_Build_Guide-2563eb?style=flat-square&logo=github" alt="Live Showcase & 3D Simulator" /></a>
    <a href="https://github.com/spelech/shifter-design/actions/workflows/ci.yml"><img src="https://github.com/spelech/shifter-design/actions/workflows/ci.yml/badge.svg" alt="CI Pipeline" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-22c55e?style=flat-square" alt="License: MIT" /></a>
  </p>
</div>

---

<table>
  <tr>
    <td width="50%" align="center">
      <img src="cad/renders/v6_enclosed_iso.png" alt="Sequential Sim Shifter Enclosed Isometric Render" />
      <br /><sub><strong>52.0 mm Enclosed Motorsport Sleeve + Anodized Aluminum Side Plates</strong></sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/assembly_assets/gif_02_shift_action_xray.gif" alt="Live X-Ray Shift Kinematics" />
      <br /><sub><strong>Live X-Ray Kinematics: Ball-Plunger Detent, Die Springs &amp; Dwell Cams</strong></sub>
    </td>
  </tr>
</table>

---

## Interactive Website & 3D Motion Lab

Explore the build guide, engineering analysis, and browser-based WebGL simulator at **[https://spelech.github.io/shifter-design/](https://spelech.github.io/shifter-design/)**:

| Section | What You Can Do |
| :--- | :--- |
| **[Interactive 3D Motion & Stress Lab](https://spelech.github.io/shifter-design/simulator)** | Orbit the 25-group CAD assembly, flick upshifts/downshifts with synthesized clack audio, toggle X-Ray wiring, inspect the top-drop bolt-in detent insert, and tune spring vs. plunger forces live. |
| **[Illustrated Assembly Manual](https://spelech.github.io/shifter-design/assembly)** | Follow the press-free bench-to-rig build sequence with cutaway renders and animated assembly GIFs. |
| **[Bill of Materials & Quick-Order](https://spelech.github.io/shifter-design/bom)** | Browse full hardware specifications, public MSRP pricing, and a 1-click McMaster-Carr bulk paste block. |
| **[Mechanical Design & Verification](https://spelech.github.io/shifter-design/engineering)** | Inspect the all-metal load path, slotted M3 hex pinch collar, captive M3 hex-nut joints, and 3D `HEX8` Finite Element Analysis heatmaps. |
| **[Printable STLs & CAD Downloads](https://spelech.github.io/shifter-design/downloads)** | Download all `9` watertight `.stl` files (`7` rigid CF-PLA incl. screw-mount & snap-in Pico `case_sleeve` variants and `19 mm` / `24 mm` arcade knobs + `2` optional TPU), color `.glb` assemblies, and `.scad` sources. |

---

## Mechanical Architecture Highlights

- **All-Metal Primary Load Path (`Zero` Printed Load Threads):** A hollow `1/4" NPT x 6"` stainless steel pipe shaft threads (`~7.0 mm` measured engagement) into machined brass hex couplings, clamps inside a press-free slotted `M3` pinch collar onto a `3/16"` anodized aluminum rocker bar, and pivots on oil-embedded sintered bronze flanged bushings (`Ø11.35 mm` bolt-drawn seats) riding over a ground `5/16" × 2"` alloy-steel shoulder screw.
- **Tactile Steel-on-Steel Detent Clack:** A heavy `5/8"-11` stainless ball-nose spring plunger (`7–50 lbf`, locked by dual thin jam nuts) snaps across three CA-bonded hardened `#10` Grade-8 steel washers seated in a swappable top-drop bolt-in curved `R = 56 mm` detent insert (`2x` flush `M3` SHCS into captive hex nuts).
- **Flat-Bed Printability & Solid Die-Spring Foundations:** Eliminating the horizontal cassette tunnel lets `base_tray.stl` print **100% flat with zero supports**, placing solid `9.05 mm` CF-PLA compression pads directly under both `3/4"` Chrome-Silicon compression die springs and ground `3/8"` alloy-steel shoulder pins.
- **Positive Hard Stops & Constant-Dwell Switch Cams:** Dual adjustable `1/4"-20` steel stop bolts arrest heavy shifts metal-on-aluminum at `±13.40°`, while pivot-concentric `R = 61.65 mm` cams hold a constant `2.06 mm` roller depression on both snap-action microswitches so they can never be crushed.
- **100% Captive `M3` Hex-Nut Fastening & Plug-and-Play Wiring:** All `12` `M3` socket-head cap screws clamp metal-on-metal into captive `M3` hex nuts with flush `Ø6.2 mm` counterbores (zero `M3` screws thread into plastic). Switch leads terminate with `90°` flag `.187"` quick-disconnects (`7820K11`) clearing internal `case_sleeve.stl` relief pockets and meet the `22 AWG` zero-twist knob conduit at reusable `8904T11` 2-wire lever connectors inside the rear bay.

---

## Key Specifications

| Parameter | Specification |
| :--- | :--- |
| **Enclosure Width & Rig Mount** | `52.0 mm` flush width between `6 mm` anodized aluminum side plates · Direct bolt-on for `40x80` / `40x120` Slot-8 aluminum sim rigs |
| **Shift Throw & Actuation Angles** | `±12.94°` detent pocket clack · `±11.4°` microswitch click · `±13.40°` adjustable steel hard stop |
| **Electronics & Inputs** | `2x` roller microswitches (`7820K11` 90° flag QC) + `1x` top button (`19 mm` M19×1.0 or `24 mm` M24×2.0 arcade via `knob_24mm_arcade.stl`) → `8904T11` lever-locks → Raspberry Pi Pico (`case_sleeve` exposed-USB roof mount + [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) `1000 Hz` HID) |
| **3D Printed Housings** | `7` rigid CF-PLA / PETG parts (incl. screw-mount & snap-in Pico `case_sleeve` variants + `19 mm` & `24 mm` knob variants, `0` non-manifold edges) + `2` optional drop-in `95A` / `85A` TPU acoustic damping parts |
| **Fastening Strategy** | `12x` flush `M3` SHCS into `12x` captive `M3` hex nuts (zero `M3` threads in plastic) · `4x` `M2 / #2` self-tap standoffs (`case_sleeve.stl`) or tool-free `45°` snap-clips (`case_sleeve_snap.stl`) for Raspberry Pi Pico PCB |
| **3D `HEX8` FEA Safety Factors** | `23.9x` side plate (`50 lbf` slam), `14.8x` naked / `157x` case-braced yaw torsion, `2.72x` rocker spine (`15 lbf`), `5.53x` slotted hex collar (`15 lbf`), `12.2x` base tray (`50 lbf`), `29.3x` detent insert (`50 lbf`) |

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Parametric CAD-to-GitHub-Pages pipeline, Mermaid architecture diagram, and module invariants |
| [`BOM.md`](BOM.md) | Complete hardware Bill of Materials with specifications, roles, public MSRP, and McMaster quick-order list |
| [`ASSEMBLY.md`](ASSEMBLY.md) | Step-by-step illustrated and animated-GIF build manual + modular wiring diagram |
| [`CHANGELOG.md`](CHANGELOG.md) | Design revision history |
| [`cad/sequential_shifter.scad`](cad/sequential_shifter.scad) | Master parametric OpenSCAD model (`6` rigid printable parts incl. both knob variants + `18` off-the-shelf reference solids) |
| [`cad/tpu_addons.scad`](cad/tpu_addons.scad) | Optional drop-in `95A` hard-stop cushion caps and `85A` NinjaFlex spring isolator shims |
| [`cad/stl/`](cad/stl/) | Pre-oriented watertight binary `.stl` print files (`8` total) |
| [`cad/vendor/`](cad/vendor/) | Archived `ISO-10303-21` `.STEP` B-Rep reference CAD models |
| [`firmware/`](firmware/) | `1000 Hz` RP2040 TinyUSB HID Gamepad C11 source, C logic unit tests & prebuilt [`shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) |
| [`docs/`](docs/) & [`scripts/sync_site_assets.py`](scripts/sync_site_assets.py) | VitePress documentation showcase, Vue widgets, and zero-duplication asset staging |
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

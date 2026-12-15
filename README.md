<div align="center">
  <img src="assets/icon.svg" width="72" height="72" alt="Sequential Sim Shifter Icon" />
  <h1>Sequential Sim Shifter (`v8.0`)</h1>
  <p><strong>Compact 52 mm All-Metal Sequential Sim Racing Shifter Built From Standard Industrial Hardware &amp; Native `build123d` B-Rep Housings</strong></p>

  <p>
    <a href="https://spelech.github.io/shifter-design/"><img src="https://img.shields.io/badge/Live_Website-3D_Simulator_%26_Build_Guide-2563eb?style=flat-square&logo=github" alt="Live Showcase & 3D Simulator" /></a>
    <a href="https://github.com/spelech/shifter-design/actions/workflows/ci.yml"><img src="https://img.shields.io/badge/CI-build123d_%2B_Playwright-22c55e?style=flat-square" alt="CI Pipeline" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-22c55e?style=flat-square" alt="License: MIT" /></a>
  </p>
</div>

---

<table>
  <tr>
    <td width="50%" align="center">
      <img src="cad/renders/v8_enclosed_iso.png" alt="Sequential Sim Shifter v8.0 Enclosed Isometric Render" />
      <br /><sub><strong>52.0 mm Hinged Fastback Clamshell + Anodized Aluminum Side Plates</strong></sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/assembly_assets/gif_02_shift_action_xray.gif" alt="Live X-Ray Shift Kinematics" />
      <br /><sub><strong>Live X-Ray Kinematics: Ball-Plunger Detent, Die Springs &amp; Flat Striker Pads</strong></sub>
    </td>
  </tr>
</table>

---

## Interactive Website & 3D Motion Lab

Explore the build guide, engineering analysis, and browser-based WebGL simulator at **[https://spelech.github.io/shifter-design/](https://spelech.github.io/shifter-design/)**:

| Section | What You Can Do |
| :--- | :--- |
| **[Interactive 3D Motion & Force Lab](https://spelech.github.io/shifter-design/simulator)** | Orbit the 37-group articulated CAD assembly, swing the 2-piece clamshell open `90°+`, flick upshifts/downshifts with synthesized clack audio, toggle X-Ray wiring, lift the detent insert, and tune spring vs. plunger forces live. |
| **[Illustrated Assembly Manual](https://spelech.github.io/shifter-design/assembly)** | Follow the press-free bench-to-rig modular build sequence with cutaway renders and animated assembly GIFs. |
| **[Bill of Materials & Quick-Order](https://spelech.github.io/shifter-design/bom)** | Browse full hardware specifications, public MSRP pricing, and a 1-click McMaster-Carr paste block (`10` core SKUs or `16` full-kit SKUs). |
| **[Mechanical Design & Verification](https://spelech.github.io/shifter-design/engineering)** | Inspect the all-metal load path, `RigidJoint`/`RevoluteJoint` B-Rep mates, 2D cross-sections, OpenCASCADE HLR vector sheets, and 3D `HEX8` + `TET4` Finite Element Analysis heatmaps. |
| **[Printable STLs & CAD Downloads](https://spelech.github.io/shifter-design/downloads)** | Download all `15` watertight `.stl` files (`13` rigid CF-PLA modular base, clamshell & `19 mm` / `24 mm` knobs + `2` optional TPU), color `.glb` assemblies, `.svg` HLR sheets, and MK3.5S profiles. |

---

## Mechanical Architecture Highlights

- **All-Metal Primary Load Path (`Zero` Printed Load Threads):** A hollow `1/4" NPT x 6"` stainless steel pipe shaft threads (`~7.0 mm` measured engagement) into machined brass hex couplings, locks inside a rear `M3`-clamped hex socket onto a `3/16"` anodized aluminum rocker bar, and pivots on oil-embedded sintered bronze flanged bushings (`Ø11.35 mm` bolt-drawn seats) riding over a ground `5/16" × 2"` alloy-steel shoulder screw.
- **Tactile Steel-on-Steel Detent Clack:** A heavy `5/8"-11` stainless ball-nose spring plunger (`7–50 lbf`, locked by dual thin jam nuts) snaps across three CA-bonded hardened `#10` Grade-8 steel washers seated in a swappable top-drop bolt-in curved `R = 56 mm` detent insert (`2x` flush `M3` SHCS into captive hex nuts).
- **Flat-Bed Modular Base & Drop-In Switch Cartridges:** The mechanical chassis prints **100% flat on `Z = 0` with zero supports** (either as unified `base_core.stl` or 3 MK3.5S-friendly dovetailed sections `rear`/`center`/`front`), paired with `base_electronics.stl` and `2x` drop-in Omron switch cartridges clamped directly by the `4x` switch `M3 × 16 mm` SHCS.
- **2-Piece Hinged Fastback Clamshell (`Knob Stays Installed`):** `case_rear.stl` and `case_front.stl` pivot `90°+` open on `4x` `M3 × 16 mm` fixed-axle hinge bolts and snap shut at `Y = 0` via `8x` `Ø6 × 3 mm` neodymium magnets—allowing instant trackside access to springs, switches, Pico `BOOTSEL`, and the terminal strip without removing the shift knob.
- **Solderless Euro-Strip Wiring & On-Edge Pi Pico:** `base_electronics.stl` seats a Raspberry Pi Pico on-edge (`X = -20.0 mm`, straight Micro-USB forward) beside a bolt-down **`7618K614`** 6-pole touch-safe Euro terminal strip (`0` heat-shrink Y-splices, `0` zip-ties, and `0` wires attached to the clamshell cover).

---

## Key Specifications

| Parameter | Specification |
| :--- | :--- |
| **Enclosure Width & Rig Mount** | `52.0 mm` main frame width (`5537T951` `6 mm` anodized aluminum cheeks) · Direct bolt-on for `40x80` / `40x120` Slot-8 aluminum sim rigs |
| **Shift Throw & Actuation Angles** | `±12.94°` detent pocket clack · `±11.4°` microswitch click · `±13.40°` adjustable steel hard stop |
| **Electronics & Inputs** | `2x` Omron `7779K62` roller microswitches (`7820K11` 90° flag QC) + `1x` top button (`19 mm` M19×1.0 or `24 mm` M24×2.0 arcade) → `7618K614` 6-pole Euro strip → On-edge Raspberry Pi Pico ([`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) `1000 Hz` HID) |
| **3D Printed Housings (`build123d`)** | `13` rigid CF-PLA / PETG STLs (modular 3-split or 1-pc `base_core`, `base_electronics`, `2x` switch cartridges, `detent_insert`, `lever_core`, `case_rear`, `case_front`, `19 mm` & `24 mm` knobs, `0` non-manifold edges) + `2` optional `95A` / `85A` TPU dampers |
| **Fastening Strategy** | `18x` standard `M3` SHCS + `12x` captive `M3` hex nuts + `8x` `Ø6 × 3 mm` neodymium clamshell magnets (`0` M2 hardware, `0` zip-ties) |
| **3D `HEX8` & `TET4` FEA Safety Factors** | `23.7x` side plate (`50 lbf` slam), `14.7x` naked / `157x` case-braced yaw torsion, `2.72x` rocker spine (`15 lbf`), `4.70x` `HEX8` (`15 lbf`) / `28.9x` `TET4` (`60 N`) lever collar, `15.6x` `base_core` (`50 lbf`), `17.3x` detent insert (`50 lbf`), `103.9x` clamshell brace |

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) & [`REQUIREMENTS.md`](REQUIREMENTS.md) | `build123d` B-Rep-to-GitHub-Pages pipeline, Mermaid architecture diagram, and `REQ-*` traceability matrix |
| [`BOM.md`](BOM.md) | Complete hardware Bill of Materials with specifications, roles, public MSRP, and McMaster quick-order list |
| [`ASSEMBLY.md`](ASSEMBLY.md) | Step-by-step illustrated and animated-GIF modular build manual + Euro-strip wiring diagram |
| [`CHANGELOG.md`](CHANGELOG.md) | Design revision history |
| [`cad/b123d/`](cad/b123d/) | Native OpenCASCADE `build123d` B-Rep single source of truth (`params.py`, `manifest.py`, `part_*.py`, `assembly.py`, `drawings.py`, `exporters.py`, `fea_tet.py`) |
| [`cad/stl/`](cad/stl/) & [`cad/ots_stl/`](cad/ots_stl/) | Pre-oriented watertight binary `.stl` print files (`15` printable + `30` OTS hardware meshes) |
| [`cad/vendor/`](cad/vendor/) | Archived `ISO-10303-21` `.STEP` B-Rep reference CAD models (`17` SHA-256 checksummed vendor parts) |
| [`firmware/`](firmware/) | `1000 Hz` RP2040 TinyUSB HID Gamepad C11 source, C logic unit tests & prebuilt [`shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) |
| [`docs/`](docs/) & [`scripts/sync_site_assets.py`](scripts/sync_site_assets.py) | VitePress documentation showcase, Vue widgets, and zero-duplication asset staging |
| [`tests/`](tests/) & [`.github/workflows/`](.github/workflows/) | Tiered `pytest` B-Rep/manifold/collision guardrails, Playwright Desktop/Mobile layout audit, and GitHub Pages CI/CD |
| [`AGENTS.md`](AGENTS.md) & [`.toolbelt/`](.toolbelt/) | [`AgenticEngineeringToolbelt`](https://github.com/spelech/AgenticEngineeringToolbelt) workflow rules (`≤ 500 LOC`, Git Flow, Anti-Test Theatre) |

---

## Fast Inner Loop & Local Development

```bash
# 1. Sub-second CAD + Collision + WebGL Simulator inner loop on an edited part
.venv/bin/python -m cad.build_colored_assembly --only lever_core --no-glb
.venv/bin/python -m cad.collision_check --only lever_core
.venv/bin/python -m cad.build_motion_simulator
.venv/bin/python -m pytest -m "not slow"

# 2. Full lint, B-Rep parity, Gmsh TET4 FEA, all-pairs swept collision & guardrail suite
.venv/bin/ruff check cad/ scripts/ tests/
.venv/bin/python -m pytest

# 3. Full release rebuild & VitePress Playwright layout audit
.venv/bin/python -m cad.build_colored_assembly
.venv/bin/python -m cad.build_motion_simulator
npm run docs:build
npm run test:e2e
```

---

## License

MIT © [Steven T. Pelech](LICENSE)

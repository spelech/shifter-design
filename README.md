<div align="center">
  <img src="assets/icon.svg" width="72" height="72" alt="Sequential Sim Shifter Icon" />
  <h1>Sequential Sim Shifter (`v8.9`)</h1>
  <p><strong>Compact 57.6 mm All-Metal Sequential Sim Racing Shifter Built From Standard Industrial Hardware &amp; Native `build123d` B-Rep Housings</strong></p>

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
      <img src="cad/renders/v8_enclosed_iso.png" alt="Sequential Sim Shifter v8.9 Enclosed Isometric Render" />
      <br /><sub><strong>57.6 mm Slide-In Bolted Fastback Clamshell + Anodized Aluminum Side Plates</strong></sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/assembly_assets/gif_02_shift_action_xray.gif" alt="Live X-Ray Shift Kinematics" />
      <br /><sub><strong>Live X-Ray Kinematics: Ball-Plunger Detent, Die Springs &amp; YZ Dwell Cam</strong></sub>
    </td>
  </tr>
</table>

---

## Interactive Website & 3D Motion Lab

Explore the build guide, engineering analysis, and browser-based WebGL simulator at **[https://spelech.github.io/shifter-design/](https://spelech.github.io/shifter-design/)**:

| Section | What You Can Do |
| :--- | :--- |
| **[Interactive 3D Motion & Force Lab](https://spelech.github.io/shifter-design/simulator)** | Orbit the 42-mesh articulated CAD assembly, slide the 2-piece clamshell off `±Y`, flick upshifts/downshifts with synthesized clack audio, toggle X-Ray wiring, lift the boltless detent insert, and tune spring vs. plunger forces live. |
| **[Illustrated Assembly Manual](https://spelech.github.io/shifter-design/assembly)** | Follow the press-free, glue-free bench-to-rig modular build sequence with cutaway renders, 14-lead wire cut-length table, and animated assembly GIFs. |
| **[Bill of Materials & Quick-Order](https://spelech.github.io/shifter-design/bom)** | Browse full hardware specifications, public MSRP pricing (`$100.89` core 11-SKU kit / `$140.84` full 16-SKU kit), and a 1-click McMaster-Carr paste block. |
| **[Mechanical Design & Verification](https://spelech.github.io/shifter-design/engineering)** | Inspect the all-metal load path, `RigidJoint`/`RevoluteJoint`/`LinearJoint` B-Rep mates, 2D cross-sections, OpenCASCADE HLR vector sheets, and 3D `HEX8` + `TET4` Finite Element Analysis heatmaps. |
| **[Printable STLs & CAD Downloads](https://spelech.github.io/shifter-design/downloads)** | Download all `13` watertight `.stl` files (2-piece modular base, flat-printed switch cartridges & bolt-on switch cams, insulating `pico_keeper`, slide-in clamshell & `24 mm` / `19 mm` knobs), color `.glb` assemblies, `.svg` HLR sheets, and MK3.5S profiles. |

---

## Mechanical Architecture Highlights

- **All-Metal Primary Load Path (`Zero` Printed Load Threads):** A hollow `1/4" NPT x 6"` stainless steel pipe shaft threads into captive machined brass `1/4" NPSL` locknuts (`50785K142`, reinforced collar with open wire-clearance bore), clamps onto a `3/16"` anodized aluminum rocker bar (`47065T259`), and pivots on oil-embedded sintered bronze flanged bushings (`6338K453`) riding over a ground `5/16" × 2"` alloy-steel shoulder screw (`91259A591`).
- **Tactile Steel-on-Steel Detent Clack (`Zero` Glue):** A heavy `5/8"-11` stainless ball-nose spring plunger (`7–50 lbf`) snaps across two horizontal `3 × 24 mm` hardened `416` stainless steel dowel pins (`98380A133`) at `±6.5°` seated across symmetric `4.70 mm` walls in a glue-free upright `25.4 mm` boltless top-drop detent insert.
- **2-Piece Flat-Bed Modular Base, Flat-Printed Switch Cartridges & Bolt-On Switch Cams:** Unified `base_core.stl` (`181.8 mm`, hidden internal rear `M8` rig well, `6.5°` coaxially canted spring/pin cups, `3.40 × 4.40 mm` flat-roofed `+X` wire tunnel, `0` gables) and symmetric `base_electronics.stl` print **100% flat on `Z = 0` with zero supports**, paired with flat-printed `switch_mount_{rear,front}.stl` cartridges (`17 mm` vertical dovetail keys at `SW_Z_CTR = 45.00 mm`), flat-printed `switch_cam_{rear,front}.stl` bolt-on cams (`4× M3 × 10`), and a non-conductive `pico_keeper.stl` bar.
- **2-Piece Symmetric `57.6 mm` Slide-In Bolted Fastback Clamshell (`Knob Stays Installed`):** `case_rear.stl` (`100%` solid closed nose) and `case_front.stl` (`-X` side Micro-USB window) slide linearly `±Y` on `45°` self-supporting horizontal rails and lock with `4x` `M3 × 10 mm` SHCS + captive `M3` nuts (`0` hinges, `0` magnets)—allowing instant trackside access without removing the shift knob (just unplug the side Micro-USB cable before sliding `case_front`).
- **Solderless Transverse Euro-Strip Wiring & Top-Edge Pi Pico:** `base_electronics.stl` seats a Raspberry Pi Pico transversely on-edge (`Y = +126.5 mm`, `-X` side Micro-USB exit, top-edge `Pins 21–40` + `Pin 40 VBUS 5 V`) behind a transverse **`7618K614`** 6-pole touch-safe Euro terminal strip (`0` heat-shrink Y-splices, `0` zip-ties, `0` jumper crossings, and `0` wires attached to the clamshell cover).

---

## Key Specifications

| Parameter | Specification |
| :--- | :--- |
| **Enclosure Width & Rig Mount** | `57.6 mm` symmetric slide-in clamshell (`5537T951` `6 mm` anodized aluminum cheeks) · Direct bolt-on for `40x80` / `40x120` Slot-8 aluminum sim rigs (both M8 wells hidden inside clamshell) |
| **Shift Throw & Actuation Angles** | `±6.50°` `98380A133` `3×24 mm` ground stainless dowel-pin detent snap · `±9.5°` microswitch click (bolt-on constant-dwell `YZ` cams) · `±13.40°` `6.5°`-canted internal-spring steel hard stops |
| **Electronics & Inputs** | `2x` Omron `7779K62` roller microswitches (`7820K11` 90° flag QC) + `1x` top button (`24 mm` illuminated arcade default or `19 mm` M19×1.0) → transverse `7618K614` 6-pole Euro strip → Transverse on-edge Raspberry Pi Pico (`GP16/18/21/28`, [`firmware/prebuilt/shifter_pico.uf2`](firmware/prebuilt/shifter_pico.uf2) `1000 Hz` 4-button HID) |
| **3D Printed Housings (`build123d`)** | `13` watertight rigid STLs (`base_core`, `base_electronics`, `switch_mount_{rear,front}`, `switch_cam_{rear,front}`, insulating `pico_keeper`, `detent_insert`, `lever_core`, `case_{rear,front}`, `24 mm` & `19 mm` knobs, `0` non-manifold edges, `100%` support-free) |
| **Fastening Strategy** | `23x` standard `M3` SHCS + `23x` captive `M3` hex nuts (`100%` captive nuts on bolted joints, `2x` `3×24 mm` `98380A133` stainless detent dowel pins, `0` M2 hardware, `0` magnets, `0` glue, `0` self-tapping into plastic, `0` zip-ties) |
| **3D `HEX8` & `TET4` FEA Safety Factors** | `23.55x` side plate (`50 lbf` slam), `14.74x` naked / `18.73x` base-pocket yaw torsion, `580.3x` rocker spine (`50 lbf`), `7.34x` `HEX8` / `5.89x` `TET4` lever collar (`15 lbf`), `10.05x` `base_core` (`50 lbf` + `1.5 kN` M8 preload), `16.62x` detent insert (`50 lbf`), `19.53x` `TET4` fastback shell (`89 N`) |

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) & [`REQUIREMENTS.md`](REQUIREMENTS.md) | `build123d` B-Rep-to-GitHub-Pages pipeline, Mermaid architecture diagram, and `REQ-*` traceability matrix |
| [`BOM.md`](BOM.md) | Complete hardware Bill of Materials with specifications, roles, public MSRP, and McMaster quick-order list |
| [`ASSEMBLY.md`](ASSEMBLY.md) | Step-by-step illustrated and animated-GIF modular build manual + Euro-strip wiring diagram |
| [`CHANGELOG.md`](CHANGELOG.md) | Design revision history |
| [`cad/b123d/`](cad/b123d/) | Native OpenCASCADE `build123d` B-Rep single source of truth (`params.py`, `manifest.py`, `part_*.py`, `assembly.py`, `drawings.py`, `exporters.py`, `fea_tet.py`) |
| [`cad/stl/`](cad/stl/) & [`cad/ots_stl/`](cad/ots_stl/) | Pre-oriented watertight binary `.stl` print files (`13` printable + `34` OTS hardware meshes) |
| [`cad/vendor/`](cad/vendor/) | Archived `ISO-10303-21` `.STEP` B-Rep reference CAD models (`17` SHA-256 checksummed vendor parts: `16` McMaster SKUs + `Pico-R3`) |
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

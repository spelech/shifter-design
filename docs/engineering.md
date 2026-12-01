# Engineering Walkthrough & Verification (`v1 → v6.4`)

Most 3D-printed sim shifters fail in the same three places: **printed threads strip** under repeated 20–50 lbf slam shifts, **plastic detent ramps wear smooth** within weeks, and **microswitch levers get crushed** when used as mechanical end stops.

`v6.4` eliminates every one of those failure modes by combining **off-the-shelf McMaster-Carr industrial hardware (`$84.88` core specialty kit MSRP)** — verified directly against official `ISO-10303-21` `.STEP` B-Rep solids — with **6 compact CF-PLA structural housings** that are loaded strictly in compression and multi-flat capture.

---

## 1. All-Metal Mechanical Load Path & Signal Flow

```mermaid
flowchart TD
    Hand["Driver Shift Input (15-50 lbf)<br/>±13.3° Throw @ Z = 207 mm"] --> Knob["knob.stl + Upper 50785K92 Brass Hex<br/>Zero-Wire-Twist Axial Socket + M3 Lock"]
    Knob --> Shaft["4830K138 304SS 1/4 NPT Pipe (6 in)<br/>Hollow Conduit (SF = 6.93x)"]
    Shaft --> BotCpl["Lower 50785K92 Brass Hex Coupling<br/>6-Flat Crush-Rib Turret (SF = 25.7x)"]
    BotCpl --> Spine["47065T259 T-Slot Aluminum Spine<br/>608-2RS Bearings on 91257A553 1/4-20 Axle"]
    Spine --> Plunger["3408A87 5/8-11 440C Ball Plunger<br/>7-50 lbf Snap Detent"]
    Spine --> Springs["2x 9573K32 / 9584K32 Die Springs<br/>Guided on 91259A617 3/8 Steel Pins"]
    Spine --> Stops["2x 1/4-20 Steel Hard-Stop Pedestals<br/>Positive Metal-on-Metal Limit @ ±13.4°"]
    Spine --> Cams["R = 61.65 mm Constant-Dwell Cams<br/>2x 7779K62 Omron Roller Switches -> Pi Pico USB"]
    Plunger --> Cassette["Curved R = 56 mm Pull-Out Cassette<br/>3x 98023A114 Grade-8 Steel Washers"]
```

[Short Diagram Link](https://da.gd/1zhWrC) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNptlFtv2kAQhf_KyE-NmgXfbaI2ChclqUgahIkipfRhwUtYZb1rrXcDVZT_3lkb0j6ALDGyx-ebczz2u7dWJfMuvI1Qu_WWagOLyVIC_m6pLH8tvYnmb0xDseUbAz9kbQ18CRKS-CBWm7NvK92_XFrfXwVB1IvayofFVqsdXMEzfIfQz6Cqlt5vIOQSplKtUPQV_3qNEfAVHusa5RM_y5PpIISRpk0Dt2zfKj8zrcgT14wsdrwxMNxzKqBQ61dm8N77CO6wRvFuZKfeYoot3RjkxHnkT4Moh8iPiwKCfgw_ZwuY8ZrBlxS47AzcKoH2YaxkaTn6K65x8LQ3iPZnn9qtZCs-UmZcC1S_U7uTo6OQrQWXL614Sq4FNTDWttmSOV_BwmrNjpQw6WX_UTrtzkPNJXMeMj9NFmEygAUphMIQhK24tFXX0TH8nITzAkaMauQ2oCQMgjDJhkkSOdsk9DE8wf7Zcfe2nJmw8oVpJEWxnw_zDJJ-ToIA4tgfw4gKcWxpUdnh0UMhaQ0TZpg0J1SLuh0EVcM9DJIsmkYh9LHKY1dNODu2tKo3lpesPI49GKZBBlE_h8Iwhnwum1MMo-oD4WCxa7-luiTuIsxYyRpDRQeZqYYb3Ga4Z3iOKEnaAu54hU_9Cj73OO72-ARyTCtHnLv9CHppgqvt1gYZ0pDJjmFYrqXF4VhZlg2maQgPlUZrc1wz9yrtuFlvWQMufI7HWsFjMfqkHdI-8JqGGeP2YGz1G0bk0EnquDMrBHnA9_HY1FIjjDv3w2gYBDHcaFoycozxiTZbpl2S3rlXMV1RXnoX757Zssp9A0q2oVYY7-Pco9ao4o9cexdGW3bu2bqkhk04fdG06k5-_AUfXkf3)

---

## 2. Multi-Lot Vendor Tolerance Engineering (`50785K92` & `91259A617`)

Real industrial fittings come from multiple bar-stock vendors. For McMaster **`50785K92`** (`1/4" NPTF` Brass Hex Coupling, `$2.17` MSRP ea), the catalog spec lists **`5/8"` (`15.88 mm`)** across flats, whereas McMaster's `.STEP` B-Rep model measures **`0.650"` (`16.51 mm`)** across flats — a **`0.63 mm`** spread before accounting for FDM seam tolerance.

Instead of tuning to a single lot, `v6.4` uses **oversized hex pockets (`16.80–16.85 mm` AF) with `6` narrow (`1.2–1.4 mm` wide) tapered sacrifice crush ribs (`15.92–16.02 mm` AF)**:
- **`5/8"` (`15.88 mm`) Catalog Lot:** Enters line-to-line against the `6` ribs with zero play; tapered `1/4" NPT` pipe make-up (`lever_core.stl`) and the rear `M3` lock screw (`knob.stl`) clamp it solid.
- **`0.650"` (`16.51 mm`) `.STEP` Lot:** Coins just `0.30 mm` off the thin sacrifice ribs (displaced plastic flows into the wide `16.80 mm` AF flanking flats) so the main turret walls experience **zero hoop-splitting stress**.
- **Zero-Support `45°` Hourglass Axial Stop (`knob.stl`):** Tapers inward at `45°` (`19.50 → Ø14.20 mm`) above `Z = 242.85 mm` so *both* `15.88 mm` and `16.51 mm` couplings positively bottom out, then flares back out at `45°` (`Ø14.20 → Ø23.0 mm`) into the top thumb-button chamber without needing print supports.

---

## 3. Structural Stress & Safety-Factor Audit

Evaluated at both **crisp race shifting (`15 lbf` / `66.7 N` at the knob)** and **full `50 lbf` (`222.4 N`) panic slam**:

| Component | Critical Section | Peak Stress @ `15 lbf` | Safety Factor (`15 lbf`) | Safety Factor (`50 lbf` Slam) |
| --- | --- | --- | --- | --- |
| **`4830K138` `304SS` `1/4" NPT` Stick** | Thread root above lower brass coupling (`M = 9.8 N·m`) | `31.0 MPa` (`vs 215 MPa yield`) | **`6.93x`** | **`2.08x`** *(elastic)* |
| **`50785K92` Brass Hex Coupling** | `3.1 mm` brass wall across `16.51 mm` AF (`M = 9.8 N·m`) | `10.1 MPa` (`vs 260 MPa yield`) | **`25.7x`** | **`7.7x`** |
| **`lever_core.stl` CF-PLA Hex Turret** | `26.5 mm` OD collar around `15 mm`-deep hex socket | `2.45 MPa` bearing (`vs 50 MPa`) | **`20.4x`** | **`6.1x`** |
| **`47065T259` `6063-T6` T-Slot Spine** | `Y = ±12.7 mm` bolt net section against `Y = ±46.2 mm` steel stop | `43.5 MPa` (`vs 145 MPa yield`) | **`3.33x`** | **`1.00x`** *(right at yield @ 50 lbf)* |
| **`91259A617` `140 ksi` Shoulder Pin** | `3/8"` (`9.53 mm`) ground alloy steel post | `< 5 MPa` lateral guide load | **`> 100x`** | **`> 38x`** |

---

## 4. Automated CAD-to-GitHub-Pages Verification Pipeline

```mermaid
flowchart LR
    subgraph Source["Single Source of Truth"]
        SCAD["cad/sequential_shifter.scad<br/>cad/tpu_addons.scad"]
        STEP["cad/vendor/*.step<br/>Official McMaster B-Reps"]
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

[Short Diagram Link](https://da.gd/z8Xe2) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNp9VNtum0AQ_ZURD1XTBmy1qlpFaSSMXRIJbCtYbdO6shZ2gG2BJXtpZEX5987ii-RUCg-IPcycOTNz4NErJEfvwisb-VDUTBlIbtcd0KVtXinW15BJqwr8ufYy0VUN7s8gS1gpa-q192uX4K4sCqcUWTA-0nhvsTOCNRtdi9KgCjThl7kaXbn3prcbxrns9ICf0qxmyz3NX-y4VKM3gTbYD8mLshQF0UJapIxQBRP_Fnt99wjBdRBkxTBZp0HJY2_E4_whhls3SSXJH0MAUXYfzeJYsYgKO2VTv2QAmVjScyKZIxVrRCW1EATF2qJiRSsPry88fxmNIFtHZiYjZd9dF7tI3hWykQr5hWmObN9ug3w4aPlGziYa38A7iZHLaRHaTHvNbaYTsNlq0tnFVD_mrWiEGvzV8wzxOSGvHGzxluZtHRKMLJXqjR3rbFURjcJBi9IHoByrpT20PoYMhM6zCF4YSM-M8sdwa1IbkRzcDdNpAGs4pZgxz2fkp60QpGw7XrCn9Ga9QD3VT2xjhJ9JAlMXwRVBpS-pOeJZJeOeKNWz7oERVk0vZVloDoeXCDDRT1H-M7ElJKnNBNiWmF-QvbU6EsTDXNocltUpb_Epllwq1Pnu2hdXMza_HBos6qISpbR4IOdrb2ueoRdWNBhnvp5CJ9mA4st_x0W0RYis4HiC3-P8luk8IXg2fAPj-lTORO96ku9fHI92dyYcYt-LdA2l9HudwWsSenQIGxI3UO_dacjQT3Lt49EyNrfsVcCwZ7cR7OveYNTIjv3gXRlk892zPacdTwWiI7Q58-geEI1V_)

Every commit runs `pytest` (`tests/test_cad_harness.py` & `tests/test_repo_guardrails.py`) verifying:
- **`0` non-manifold directed half-edges** across all `8` `.stl` meshes
- Valid `glTF 2.0` binary headers & node graphs on both `.glb` assemblies
- Valid `ISO-10303-21` B-Rep solids across all `9` required McMaster `.step` archives
- Zlib decompression integrity across all `26` articulated simulator mesh groups
- OpenSCAD Boolean clearances (`0` button-barrel clash, `0` `91259A617` clash, positive axial stop on both `15.88 mm` and `16.51 mm` couplings, and `0` cassette pull-out sweep clash)

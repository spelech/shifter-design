# Mechanical Design & Structural Verification

Most DIY 3D-printed sequential shifters fail in the same three places: **printed threads strip** under repeated 20–50 lbf slam shifts, **plastic detent ramps wear smooth** within weeks, and **microswitch levers get crushed** when forced to act as mechanical end stops.

This design eliminates all three failure modes by putting **standard off-the-shelf metal hardware** in every high-stress, wear, and thread-engagement role, while using **6 compact CF-PLA housings** strictly in compression and multi-flat capture.

---

## 1. All-Metal Load Path & Signal Architecture

```mermaid
flowchart TD
    Hand["Driver Shift Input (15-50 lbf)<br/>±13.3° Throw at Grip"] --> Knob["Barrel Knob + Upper Brass Hex Coupling<br/>Zero-Wire-Twist Axial Socket + M3 Set Screw"]
    Knob --> Shaft["Hollow 1/4 NPT Stainless Pipe Shaft (6 in)<br/>Rigid Lever + Internal Button Wire Conduit"]
    Shaft --> BotCpl["Lower Brass 1/4 NPTF Hex Coupling<br/>6-Flat Crush-Rib Turret Socket"]
    BotCpl --> Spine["3/16 in Anodized Aluminum Rocker Bar<br/>Dual 608-2RS Bearings on 1/4-20 Grade-8 Axle"]
    Spine --> Plunger["5/8-11 Stainless Ball-Nose Spring Plunger<br/>Adjustable 7-50 lbf Tactile Snap"]
    Spine --> Springs["Dual 3/4 in Chrome-Silicon Die Springs<br/>Guided Over 3/8 in Alloy-Steel Shoulder Pins"]
    Spine --> Stops["Dual 1/4-20 Steel Hard-Stop Pedestals<br/>Metal-on-Aluminum Over-Travel Limit @ ±13.4°"]
    Spine --> Cams["Concentric R = 61.65 mm Dwell Cams<br/>Roller Microswitches -> Raspberry Pi Pico USB"]
    Plunger --> Cassette["Front Pull-Out Curved R = 56 mm Cassette<br/>Three Hardened #10 Grade-8 Steel Washers"]
```

[Short Diagram Link](https://da.gd/nHybI) · [Explore on Mermaid.Live](https://mermaid.live/edit#pako:eNptlFtvGjEQhf_KaPuSKnFgQ6AoaqNyUULVXBBLFamlD2Y9sG699sqXbNIo_73jXUIqNYgHs2ufb86ZMU9JbgQmZ8lGmTovuPWwnK400GfGtfixSqZW3qOFrJAbD190FTwcpH3W74Jab95_XNvO-Sp0u-s07R33mlUXloU1NXAPl1ZWq-QnMHYOX7VZk96YW4uq-QWH8K2qSHxsuXMwwweYmFApqbeN7ne0ht1Ji2xZS-dh9CC5gszkv9HT2eseZLTIcos1QdqqG92Iywq-8cSbGUXWIO2cws18CZnnUisk3FxW2O6CgwFI3XpZyK0UcIXR8yH59Wg1QcfBe6MhFkM1ahGk3yNbjcgcGz-pFEGvTL23tSNf_O9vwC4UhTSxwRVsIdewDJSN3znc67eqralKaiT9XieNJcNIGyH_oICRCqXUoYRFPEtobhvENFDxg-6QnSwyGCO3xHZATqgqdtKlBnGBbEjRKnw1FCkNb66C3qIlYr8zZGn6T3xjrhS7MY4yrKLqy94GOxK_gvN8rRA-7EYFljz3kh5kmldvoFoVFycu1tyj1MjghCapRJZJJXOqeipfcK7hXAYpyP1t7FavM2wioXY_sswjDVlWmKAEvZtL7d5ielPtibtE2pMzbgWLr2GOAsmKaoHXSEtmNNsHHtlsafk9nbqSpfTwGfYX4rS9EG-gJ7yMZJqlHLW3MocFfIJBejzoQ1nCtEalmk3tVNIQk41rmVvjaunzAh2QyoK7ao3WPpJD-uYGvmXjPW3XkR3POfQ-Ds-FNdrDPFD_buk2T4K9pwwjvj-I7JetDZmuMmITB2ra9S59nZk2qTvuCrQx3eQoKdGWXIrk7CnxBZbxj0Xghgflk-ejhAdvskedJ2feBjxKQiW4x6nkW8vL9uHzX8opemk=)

### Core Subsystem Roles

- **Shaft & Zero-Twist Knob Couplings:** Rather than threading steel pipe into plastic, both ends of the hollow `1/4" NPT x 6"` stainless steel shaft thread into machined brass `1/4" NPTF` hex couplings. At the base, the brass hex sits in a deep `6`-flat turret pocket with exposed top wrench flats so tightening torque stays metal-on-metal. At the top, `knob.stl` slides straight down over the upper brass hex without spinning—preventing the internal thumb-button wires from twisting—and locks with a rear `M3` set screw.
- **Curved Steel-Washer Detent & Centering Die Springs:** A `5/8"-11` stainless ball-nose spring plunger rides along an `R = 56 mm` arc concentric with the main pivot, snapping cleanly into three hardened `#10` Grade-8 steel washers (`-12.94°`, `0°`, `+12.94°`). Two `3/4"` Chrome-Silicon compression die springs straddle the pivot on `3/8"` alloy-steel shoulder pins, returning the `3/16"` aluminum rocker bar crisply to neutral.
- **Metal-on-Metal Hard Stops & Constant-Dwell Cams:** At `±13.40°`, the underside of the `3/16"` aluminum rocker bar lands directly on two adjustable `1/4"-20` steel flanged button-head screws seated over captive locknuts. Meanwhile, the roller microswitches are actuated at `±11.4°` by pivot-concentric `R = 61.65 mm` cam arcs that hold a constant `2.06 mm` plunger depression across the rest of the stroke—making switch over-compression physically impossible.

---

## 2. Multi-Lot Hardware Tolerance Compensation (`Crush-Rib Hex Sockets`)

Standard brass `1/4" NPTF` hex couplings vary across bar-stock suppliers: nominal `5/8"` hex stock measures **`15.88 mm`** across flats, whereas heavy-hex lots measure up to **`16.51 mm` (`0.650"`)** across flats—a **`0.63 mm`** spread before accounting for FDM seam tolerances.

To fit any vendor lot cleanly without hand-filing or splitting printed walls, both hex sockets use **oversized base pockets (`16.80–16.85 mm` AF) lined with `6` narrow (`1.2–1.4 mm` wide), tapered sacrifice crush ribs (`15.92–16.02 mm` AF)**:
- **`5/8"` (`15.88 mm`) Nominal Stock:** Enters line-to-line against the `6` ribs with zero rotational play; tapered `1/4" NPT` pipe engagement (`lever_core.stl`) and the rear `M3` set screw (`knob.stl`) clamp it solid.
- **`0.650"` (`16.51 mm`) Heavy Stock:** Coins `0.30 mm` off the thin sacrifice ribs (displaced plastic flows into the wide `16.80 mm` AF flanking flats), keeping hoop stress out of the structural turret wall.
- **Support-Free `45°` Hourglass Axial Stop (`knob.stl`):** Tapers inward at `45°` (`19.50 → Ø14.20 mm`) above the upper coupling so both `15.88 mm` and `16.51 mm` couplings positively bottom out, then flares back out at `45°` (`Ø14.20 → Ø23.0 mm`) into the button solder cavity with zero print supports.

---

## 3. Structural Stress & Safety-Factor Audit

Evaluated at both **crisp race shifting (`15 lbf` / `66.7 N` at the knob)** and **full `50 lbf` (`222.4 N`) panic slam**:

| Component | Critical Section | Peak Stress @ `15 lbf` | Safety Factor (`15 lbf`) | Safety Factor (`50 lbf` Slam) |
| --- | --- | --- | --- | --- |
| **Hollow `304SS` `1/4" NPT` Pipe Shaft** | Thread root above lower brass coupling (`M = 9.8 N·m`) | `31.0 MPa` (`vs 215 MPa yield`) | **`6.93x`** | **`2.08x`** *(elastic)* |
| **Machined Brass `1/4" NPTF` Hex Coupling** | `3.1 mm` brass wall across hex flats (`M = 9.8 N·m`) | `10.1 MPa` (`vs 260 MPa yield`) | **`25.7x`** | **`7.7x`** |
| **`lever_core.stl` CF-PLA Hex Turret** | `26.5 mm` OD collar around `15 mm`-deep hex socket | `2.45 MPa` bearing (`vs 50 MPa`) | **`20.4x`** | **`6.1x`** |
| **Anodized `6063-T6` Aluminum Rocker Bar** | `Y = ±12.7 mm` bolt net section against `Y = ±46.2 mm` steel stop | `43.5 MPa` (`vs 145 MPa yield`) | **`3.33x`** | **`1.00x`** *(right at yield @ 50 lbf)* |
| **Ground `3/8"` Alloy-Steel Shoulder Pin** | `9.53 mm` (`140 ksi`) spring guide post | `< 5 MPa` lateral guide load | **`> 100x`** | **`> 38x`** |

---

## 4. Automated CAD-to-GitHub-Pages Verification Pipeline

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

Every commit runs `pytest` (`tests/test_cad_harness.py` & `tests/test_repo_guardrails.py`) verifying:
- **`0` non-manifold directed half-edges** across all `8` `.stl` meshes
- Valid `glTF 2.0` binary headers & node graphs on both `.glb` assemblies
- Valid `ISO-10303-21` B-Rep solids across all archived reference `.step` models
- Zlib decompression integrity across all `26` articulated simulator mesh groups
- OpenSCAD Boolean clearances (`0` button-barrel clash, `0` shoulder-pin clash, positive axial stop on both `15.88 mm` and `16.51 mm` brass hex lots, and `0` cassette pull-out sweep clash)

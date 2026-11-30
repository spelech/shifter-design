# Sequential Sim Shifter v6.1 — STEP-Verified 52 mm Enclosed Case Sleeve & Collision Audit

## 1. `v6.1` Official McMaster `.STEP` Audit & Engineering Fixes

All `7` McMaster-Carr components (`5537T951`, `47065T259`, `3408A87`, `4830K138`, `9573K32`, `9584K32`, `7779K62`) are archived as official `ISO-10303-21` `.STEP` solids in [`cad/vendor/`](file:///repos/shifter-design/cad/vendor/) and verified via automated 3D Boolean CSG collision and contact checks across `-13.40°`, `-12.94°`, `0.00°`, `+12.94°`, and `+13.40°`:

1. **`5537T951.step` (`156 × 36 × 6.0 mm` Side Cheeks):**
   - Accounts for the real **`Ø9.00 mm`** through-holes (`Ø8.88 × 8.00 mm` spigot on [`bearing_sleeve.stl`](file:///repos/shifter-design/cad/stl/bearing_sleeve.stl)) and the **`4×` `7.80 × 5.00 × 2.10 mm` (`|X| = 17.90..20.00 mm`) backside `Slot-8` alignment bosses** (`608-2RS` bearings centered at `|X| = 13.95 mm` -> outer boss at `|X| = 17.45 mm`, `+0.45 mm` clear of `±17.90 mm`, plus explicit `Z = +20 mm` boss reliefs in [`base_tray.stl`](file:///repos/shifter-design/cad/stl/base_tray.stl)).
2. **`47065T259.step` (`7/8"` [`22.225 mm`] × `4.00"` × `3/16"` Anodized Spine):**
   - Precision **`22.48 × 4.95 mm`** slot in [`lever_core.stl`](file:///repos/shifter-design/cad/stl/lever_core.stl) eliminates side play and widens the `+X` wire corridor clearance to **`+4.89 mm`**.
   - Relocating the `2×` spine clamp bolts from `Y = ±38.10 mm` to the **inner `Y = ±12.70 mm` holes** keeps bolt heads `+3.97 mm` clear of the `Y = ±33.0 mm` die springs and uses **`2×` of the FREE `1/4"-20 × 1/2"` (`12.7 mm`) flanged screws included with `47065T259`**.
3. **`7779K62.step` (`Omron V15G51C25` `0.5"` Short Roller Lever Microswitch):**
   - Raising the switch seat to **`Z = 15.00 mm` (`Y = ±48.50 mm`)**, moving the `4×` `#4-40` side case-retaining bosses to **`Y = ±31.0 mm`** (freeing `X = +8.80..+21.60 mm` for `7779K62`'s `+20.69 mm` `.187"` QC tabs), and adding **coplanar `Z = 48.40 mm` `-X` striker wings (`X = -16.80..-11.24 mm`)** on `lever_core.stl` guarantees crisp actuation at **`±11.2°`** (`1.74 mm` roller depression @ `±12.94°` pocket; `2.06 mm` @ `±13.40°` stop vs `2.67 mm` Omron limit = **`+0.61 mm` safe overtravel buffer**).

---

## 2. Architecture Diagram

```mermaid
flowchart LR
    subgraph McM["STEP-Verified McMaster Kit ($86.30 List, 7 SKUs)"]
        P5537["2x 5537T951 Side Cheeks (9.0mm Bore + 2.1mm Slot-8 Bosses)"]
        P4706["1x 47065T259 7/8x4 Spine (Uses 2x Free 1/4-20x1/2 Screws @ Y=+-12.7mm)"]
        P3408["1x 3408A87 Steel/440C 5/8-11 Plunger (7-50 lbf, No Threadlocker)"]
        P4830["1x 4830K138 1/4 NPT x 6in 304SS Pipe + 9573K32 & 9584K32 Springs"]
        P7779["2x 7779K62 Omron 0.5in Roller Switches (Clicks @ +-11.2 deg)"]
    end
    subgraph Printed["6 Watertight Printed STLs (0 Non-Manifold Edges, 0 Clash)"]
        BASE["Unified Base + Pico Tray (Z=15mm Switch Seats + Y=+-31mm Case Bosses)"]
        CORE["Rocker Core (22.48mm Spine Slot + Coplanar -X Striker + +X Wire Exit)"]
        SLV["1-Pc Motorsport Case Sleeve (52mm Flush Shroud + +-13.4 deg Stop Roof)"]
    end
    P5537 --> SLV
    P4706 --> CORE
    P3408 --> CORE
    P4830 --> CORE
    P7779 --> BASE
```

http://preview.lan/m-v6-case/

https://preview.wileyriley.com/m-v6-case/

[Open Interactive Diagram on Mermaid Live (`#pako:`)](https://mermaid.live/edit#pako:eNp9VF1vm0AQ_CtbVFWJbGLAQJyoimQ7SRXVTpBxk6p1Hy6wtk89OHQcMc5Hf3v3bJS2KCoP6LTandmZG3iyEpmidWothdwka6Y0TGaLHOgpq_uVYsUapsn0-8KiNys1KogLTDgTegs3udjCwa_3ftiFPkx4juXhwvqxHzdPFAT9Y5r1ajCn-UngwjCXKX_EFMZrxJ_lx3vVOzu4yhNRpVjCpUKE6QDiROGmhA8wt68rXb5r4frHTki4bg3mFMy94ATc2v8DHhe0zVvYbs-3PafBb8MOwkEDa05Dz4cexBpRQNAb2K4LkajyFao98LEdOCDul11YVI6TDvq9AfAcRkwIsM9gPBmOP__FgHnaMnaYPRLbMGOPModI8QwN31oWxlTPaS13FV2Y3Xo-XEdzqCE0ZH3Hj2OIeIFwzYtC4D8zcTQz7ju169T9QZbBSFTYm5E_5xzJI8XzVXMDl1yX8CXnD6hKJhpFnnMUAo2Nq6LtVXxHyDeZos1vbTcIYSaFMOnYcJ2sye0Drz7cQXfAPSGMqcww10xtYU4CR5XWMv-PN2NWIjGExpdc08YRZZNQv6GSdlwVhaSomiaIBeIDttYbDWPjFglachoemcYO-ZRIGCuWiiYbna-EUWhSDZ4zvPsEM5bghm1bWie3xnk7SkiFlqpsk-_BAo9kXoqqXNMlKlmlxNix3f6RDymuyCC5fCMNu28EbPvseWFd1IUsTXp5is33sbCeDX_Ta9Juenf6mpqJartGWdmVXicpCa2e-O61YHWtDFXGeGqdPll6jZn5I6S4ZJXQ1kvXYpWW8TZPrFOtKuxaVZEyjeec0V1l--LLb-cmQrk=)

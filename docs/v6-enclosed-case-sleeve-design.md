# Sequential Sim Shifter v6.0 — Enclosed 52 mm Motorsport Case Sleeve & Lean Specialty BOM

## 1. Architectural Evolution (`v5.4` Tagged Open Skeleton → `v6.0` Enclosed Motorsport Shroud)

With the internal mechanics, curved `3× #10` Grade-8 detent cassette, hollow `304SS` shaft, and zero-clash `X = +16.0 mm` wire loop locked and git-tagged at **`v5.4`** (`commit 54e7ab4`), **`v6.0`** wraps the entire mechanism in a cohesive, zero-support **1-piece Motorsport Protective Case Sleeve (`part_case_sleeve`)** while consolidating the printed part count from `7` down to **`6` parts** and trimming the McMaster-Carr order to **just `3` specialty lines (`~$46`)**:

1. **Flush `52.00 mm` Billet-Cheek Enclosure ([`case_sleeve.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/case_sleeve.stl)):**
   - Outer side walls (`X = ±22.80..±26.00 mm`, `3.20 mm` thick) sit **dead flush** with the outer faces of the `2× McMaster 5537T951` (`156 × 36 × 6.0 mm`) brushed silver anodized aluminum pillars, framing the exposed real anodized aluminum side cheeks on the flanks (`Y = -18.15..+18.15 mm`) while completely enclosing the front (`Y = +18.15..+60.0 mm`), rear (`Y = -84.0..-18.15 mm`), and top (`Z = 85.0..93.5 mm`).
   - **Direct Metal Stop Load Path:** The `8.50 mm` thick top roof (`±13.40°` V-flared full-face shaft stop) saddles directly onto the `Z = 78.00 mm` top edges and `Y = ±18.00 mm` front/rear vertical faces of the bolted `5537T951` aluminum pillars, transferring hard sequential shift stops straight into `6.0 mm` `6063-T5` aluminum (`eliminating the 4× 85 mm tall plastic tie posts from v5.4!`).
2. **Integrated Rear `Pi Pico` Backplane & Open-Bench Serviceability ([`base_tray.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/base_tray.stl)):**
   - Merging `pico_mount` directly into `part_base_tray` means you assemble, wire, solder, and test the **entire** shifter completely open on the bench, then slide `case_sleeve.stl` straight down over the `Ø13.72 mm` stainless stick and secure `4×` flush side `#4-40 × 1/2"` (or `M3 × 12`) screws (`Y = ±49.5, Z = 22.0 mm`).
   - **Zero-Disassembly Detent Tuning:** A dedicated front cassette portal (`Z = 0..7.5 mm`) lets you loosen `1×` front `M8` screw (`Y = +66.0 mm`, outside the case!) and pull out the `#10` Grade-8 washer cassette in 10 seconds without touching `case_sleeve.stl`, while a rear bottom portal (`Z = 0..14.0 mm`) provides clean USB-C / Micro-USB access.
3. **100% Support-Free Case Printing + Universal `Ø20.6 mm` Die-Spring Cups:**
   - Flipped `180°` onto its flat `Z = 93.50 mm` roof, every cutout on `case_sleeve.stl` (aluminum pillar arches, front cassette portal, rear USB portal, teardrop side counterbores) becomes an open upward U-slot—**zero supports required**.
   - Widening `base_tray`'s spring cups to `Ø20.6 mm` (with `Ø9.3 mm` inner mandrels) accepts both `$7.49` Amazon `20 × 10 × 38–40 mm` ISO mold die springs and McMaster `9573K32` / `9584K32` interchangeably.

---

## 2. Lean 3-Store Hardware & Enclosure Architecture

```mermaid
flowchart LR
    subgraph McM["McMaster Specialty Only (~$46, 3 Lines)"]
        P5537["2x 5537T951 Anodized Cheeks (Includes Free M8 Screws & T-Nuts)"]
        P4706["1x 47065T259 1x4 Anodized Spine (Includes Free 1/4-20 Screws)"]
        P8686["1x 8686A24 or Steel 5/8-11 Plunger (7-50 lbf, 3/8 in Ball)"]
    end
    subgraph Amz["Amazon Prime / Shop (~$20)"]
        PIPE["1/4 NPT x 6 in 304SS Pipe Nipple"]
        SPR["20x10x38mm Blue/Red Die Springs (Universal 20.6 mm Cups)"]
        SW["Omron V-156 Roller Switches (2x) + 19mm Momentary Top Button"]
    end
    subgraph Case["6 Printed Parts (Zero-Support Case Sleeve)"]
        BASE["Unified Base + Pico Cradle (+X Captive 20AWG Raceway)"]
        SLV["1-Pc Motorsport Case Sleeve (52mm Flush Shroud + 13.4 deg Roof)"]
    end
    P5537 -->|"Exposed Side Cheeks"| SLV
    P4706 --> BASE
    P8686 --> BASE
    PIPE --> SLV
    SPR --> BASE
    SW --> BASE
```

http://preview.lan/m-v6-case/

https://preview.wileyriley.com/m-v6-case/

[Open Interactive Diagram on Mermaid Live (`#pako:`)](https://mermaid.live/edit#pako:eNp9VF1vm0AQ_CtbVFWJbGLAQJyoimQ7SRXVTpBxk6p1Hy6wtk89OHQcMc5Hf3v3bJS2KCoP6LTandmZG3iyEpmidWothdwka6Y0TGaLHOgpq_uVYsUapsn0-8KiNys1KogLTDgTegs3udjCwa_3ftiFPkx4juXhwvqxHzdPFAT9Y5r1ajCn-UngwjCXKX_EFMZrxJ_lx3vVOzu4yhNRpVjCpUKE6QDiROGmhA8wt68rXb5r4frHTki4bg3mFMy94ATc2v8DHhe0zVvYbs-3PafBb8MOwkEDa05Dz4cexBpRQNAb2K4LkajyFao98LEdOCDul11YVI6TDvq9AfAcRkwIsM9gPBmOP__FgHnaMnaYPRLbMGOPModI8QwN31oWxlTPaS13FV2Y3Xo-XEdzqCE0ZH3Hj2OIeIFwzYtC4D8zcTQz7ju169T9QZbBSFTYm5E_5xzJI8XzVXMDl1yX8CXnD6hKJhpFnnMUAo2Nq6LtVXxHyDeZos1vbTcIYSaFMOnYcJ2sye0Drz7cQXfAPSGMqcww10xtYU4CR5XWMv-PN2NWIjGExpdc08YRZZNQv6GSdlwVhaSomiaIBeIDttYbDWPjFglachoemcYO-ZRIGCuWiiYbna-EUWhSDZ4zvPsEM5bghm1bWie3xnk7SkiFlqpsk-_BAo9kXoqqXNMlKlmlxNix3f6RDymuyCC5fCMNu28EbPvseWFd1IUsTXp5is33sbCeDX_Ta9Juenf6mpqJartGWdmVXicpCa2e-O61YHWtDFXGeGqdPll6jZn5I6S4ZJXQ1kvXYpWW8TZPrFOtKuxaVZEyjeec0V1l--LLb-cmQrk=)

---

## 3. Enclosed Clearance & Watertight Mesh Verification (`0` Non-Manifold Edges)

| Printable STL (`6` Parts Total) | Triangles | Non-Manifold Edges | Key `v6.0` Clearances & Fitment |
| :--- | :---: | :---: | :--- |
| [`case_sleeve.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/case_sleeve.stl) | `2,568` | **`0`** | `52.00 mm` outer width (`45.60 mm` inner cavity); `+5.75 mm` side clearance to `X = +16.0 mm` flex wire loop; flips `180°` for **0 supports** |
| [`base_tray.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/base_tray.stl) | `6,158` | **`0`** | Consolidates `base_tray` + `pico_mount`; universal `Ø20.6 × Ø9.3 mm` spring seats; `45.10 mm` locator cheeks (`0.25 mm/side` slip fit) |
| [`detent_cassette.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/detent_cassette.stl) | `1,652` | **`0`** | Extended `Y = +71.5 mm` front zero-lock tab protrudes cleanly outside `Y = +60.0 mm` front case wall |
| [`lever_core.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/lever_core.stl) | `30,368` | **`0`** | `X = +16.0 mm, Z = +60.0 mm` pivot-height side wire exit (`+3.3 mm` outboard of `47065T259` spine, `0` lever clash) |
| [`knob.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/knob.stl) | `52,224` | **`0`** | Helical `1/4"-18 NPT` shaft bore + parameterized `btn_mount_d` (`12 / 16 / 19 / 22 mm`) top button bore |
| [`bearing_sleeve.stl`](file:///home/steve/.t3/projects/shifter-design/cad/stl/bearing_sleeve.stl) | `1,536` | **`0`** | `2×` stepped `608-2RS` (`Ø8.0`) & `5537T951` (`Ø8.4`) → `1/4"-20` (`Ø6.35`) precision pivot sleeves |

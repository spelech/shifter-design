# Sequential Sim Shifter v6.2 — All-Metal Steel Bolt Hard Stops, Constant-Dwell Switch Cams & STEP-Verified 52 mm Case

## 1. `v6.2` All-Metal Positive Stops & Uncrushable Switch Dwell Cams (`Built Over v6.1 STEP Audit`)

1. **All-Metal Adjustable Positive Hard-Stop Pedestals (`stop_y = ±46.20 mm`):**
   - Uses **`2x` spare `1/4"-20 x 1/2"` steel flanged button-head screws** (included FREE with `47065T259`) threaded into **`2x` captive `95615A120` `1/4"-20` nylon-insert locknuts** (`Z = 23.80..31.80 mm`) directly underneath the outer ends of the **`47065T259` `3/16"` anodized aluminum spine** (`±50.80 mm`).
   - At **`±13.40°`**, solid aluminum (`47065T259`) bottoms squarely onto the `Ø13.50 mm` steel bolt heads (`Z = 36.85 mm`) in pure vertical compression straight down onto the `40x80` Sim-Lab extrusion—active **both with [`case_sleeve.stl`](file:///repos/shifter-design/cad/stl/case_sleeve.stl) installed and during bare open-skeleton testing**, while [`case_sleeve.stl`](file:///repos/shifter-design/cad/stl/case_sleeve.stl)'s top slot (`±14.15°`) acts purely as a non-impact protective shroud!
2. **Uncrushable `R = 61.65 mm` Pivot-Concentric Constant-Dwell Switch Cams (`sw_y = ±58.60 mm, sw_z_bot = 12.20 mm`):**
   - Smoothly engages `7779K62`'s `Ø4.80 mm` roller at `±10.6°`, fires the snap-action click (`OP`) at **`±11.4°`**, and rides a constant `R = 61.65 mm` concentric arc from `±12.0°` to `±20.0°` (`constant 2.06 mm roller depression = +0.61 mm safe buffer above Omron's 2.67 mm bottom-out limit at all angles!`).

## 2. Official McMaster `.STEP` Audit (`v6.1` Foundation Preserved in `v6.2`)

All `7` McMaster-Carr components (`5537T951`, `47065T259`, `3408A87`, `4830K138`, `9573K32`, `9584K32`, `7779K62`) are archived as official `ISO-10303-21` `.STEP` solids in [`cad/vendor/`](file:///repos/shifter-design/cad/vendor/) and verified via automated 3D Boolean CSG collision and contact checks across `-13.40°`, `-12.94°`, `0.00°`, `+12.94°`, and `+13.40°`:

1. **`5537T951.step` (`156 × 36 × 6.0 mm` Side Cheeks):**
   - Accounts for the real **`Ø9.00 mm`** through-holes (`Ø8.88 × 8.00 mm` spigot on [`bearing_sleeve.stl`](file:///repos/shifter-design/cad/stl/bearing_sleeve.stl)) and the **`4×` `7.80 × 5.00 × 2.10 mm` (`|X| = 17.90..20.00 mm`) backside `Slot-8` alignment bosses** (`608-2RS` bearings centered at `|X| = 13.95 mm` -> outer boss at `|X| = 17.45 mm`, `+0.45 mm` clear of `±17.90 mm`, plus explicit `Z = +20 mm` boss reliefs in [`base_tray.stl`](file:///repos/shifter-design/cad/stl/base_tray.stl)).
2. **`47065T259.step` (`7/8"` [`22.225 mm`] × `4.00"` × `3/16"` Anodized Spine):**
   - Precision **`22.48 × 4.95 mm`** slot in [`lever_core.stl`](file:///repos/shifter-design/cad/stl/lever_core.stl) eliminates side play and widens the `+X` wire corridor clearance to **`+4.89 mm`**.
   - Relocating the `2×` spine clamp bolts from `Y = ±38.10 mm` to the **inner `Y = ±12.70 mm` holes** keeps bolt heads `+3.97 mm` clear of the `Y = ±33.0 mm` die springs and uses **`2×` of the FREE `1/4"-20 × 1/2"` (`12.7 mm`) flanged screws included with `47065T259`**.
3. **`7779K62.step` (`Omron V15G51C25` `0.5"` Short Roller Lever Microswitch):**
   - Seating the switches at **`Z = 12.20 mm, Y = ±58.60 mm`** (outboard of the `Y = ±46.20 mm` steel hard-stop pedestals), keeping the `4×` `#4-40` side case-retaining bosses at **`Y = ±29.0 mm`** so `7779K62`'s `+20.69 mm` `.187"` QC tabs sit in open air, and contouring **`R = 61.65 mm` pivot-concentric constant-dwell cams (`X = -16.80..-11.30 mm`)** on `lever_core.stl` guarantees crisp actuation at **`±11.4°`** (`2.06 mm` constant roller depression across `±12.0° .. ±20.0°` vs `2.67 mm` Omron limit = **`+0.61 mm` uncrushable safety buffer**).

---

## 3. Architecture Diagram (`v6.2`)

```mermaid
flowchart LR
    subgraph McM["Ordered 11-Line STEP-Verified McMaster Kit"]
        P5537["2x 5537T951 Cheeks + 1x 91257A553 2.75in Pivot Bolt"]
        P4706["1x 47065T259 7/8x4 Spine (2x Free Screws Clamp + 2x Free Screws = Hard Stops!)"]
        PSTOP["2x 95615A120 1/4-20 Nylocs @ Y=+-46.2mm Steel Stop Pedestals"]
        P3408["1x 3408A87 Plunger + 3x 98023A114 #10 Grade-8 Washers"]
        P4830["1x 4830K138 1/4 NPT x 6in Pipe + 9573K32 & 9584K32 Springs"]
        P7779["2x 7779K62 Omron Roller Switches @ Y=+-58.6mm"]
    end
    subgraph Printed["6 Watertight Printed STLs (0 Non-Manifold Edges, 0 Clash)"]
        BASE["base_tray.stl (Stop Pedestals @ Y=+-46.2mm + Pico Cradle)"]
        CORE["lever_core.stl (R=61.65mm Uncrushable Dwell Cams + +X Wire)"]
        SLV["case_sleeve.stl (52mm Flush Shroud, +-14.15 deg Non-Impact Slot)"]
    end
    P5537 --> SLV
    P4706 --> CORE
    PSTOP --> BASE
    P3408 --> CORE
    P4830 --> CORE
    P7779 --> BASE
```

http://preview.lan/m-v6-case/

https://preview.wileyriley.com/m-v6-case/

[Open Interactive Diagram on Mermaid Live (`#pako:`)](https://mermaid.live/edit#pako:eNplk-tO20AQhV9l6koVVeIQ3x0kqoYAbZVArDiFVk2FFu8QW6wv2t2QIMS7dzYJSHH9x6Pj3W_OXPxiZTVH68R6EPU6y5nUMJktKqBHre6XkjU5XGVXfxbWVHKUyMFx7ElRIaTzi8S-QVk8FKTSGaY0ShgXemH93RHMkwSBF9F1dwMmmg8CB0Y54qOCDjgbGDhuEA3pE7i9KCgqSIqnWsNZLVocP-qHxKErJgrmbjCA6Dje-JA2xs8RZbiUSMYyiWsFI8HKhnK05FP4ziSHVNeN-vD5MEU6nyY7q4MgdIKh4_bBOfZtel0_izpT8BV-n3ZsP-y5ZUkMRLElQYIclWZCHQI9vx_vPJtoGEeQiFW1pDZ1wKMscd_1ho7jw0enD98k42jHcMtUjrJF8mOvv6-eorHjxcYZXCdz2EC4bVuDRB0EkTf2XPhEUeybKG1kUS1buCiKBrtKTTQOXZiWsq5gVgtB7tJ1obMc3-oN4l5Ylu8ErHhrQxJKoZETMST7tAa6WOb6TaZVmSg4oibWlX3FquKhFhwu-BJVF_pmUCo_nMTZML0g2D1TeKcle-4pLeDosNOHs-hQA7IaRtRDgYew0XRmYAKfUN5ltcQdbXYaOr0woLs_q0yuVM7uBcL5GoWAESvNenZ-wW0hW7h0ckO0zFhTAgm6wwXGxaUgDqS5rFe8Cx3b8XtOAByX29J_lA3LNKSi1p__b-b2RwHb_mIy7CWz6VvJ1LDXzJJuNdOkvWa2q33O7ElbM8N-v2t1rRJlyQpOv__LwtI5lriwTmBhcSYfF9YrnWArXafPVWadaLnCrrVqOM33vGA0-HInvv4DW7U3bA==)

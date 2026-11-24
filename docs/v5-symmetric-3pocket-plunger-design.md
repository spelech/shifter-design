# Sequential Sim Shifter v5.4 — 52 mm Skeleton · ±13.4° GT3 Throw · Zero-Collision `+X` Wire Loop

## 1. Architectural Overview & `v5.4` Zero-Collision Wire Upgrade

`v5.4` resolves the rear lever-arm wire-interference violation spotted in the `v5.3` simulator while locking every specialty hardware item to **exact, bulk-pasteable McMaster-Carr SKUs**:

1. **Zero-Collision `X = +16.0 mm` Side-Corridor Wire Loop (`0.0 mm` Lever Clash Across `±13.40°`):**
   - **Root Cause Fixed:** Exiting button wires at `X = 0` (`v5.3`) placed the service loop directly in the vertical sweep plane of `lever_core`'s rear rocker arm.
   - **`v5.4` Solution:** Inside `part_lever_core`, a smooth diagonal conduit (`+1.85 mm` solid wall above the `Z = 60 mm` `1/4"-20` pivot axle) sweeps from the `Ø9.25 mm` ID `4830K141` `304SS` pipe `(0, 0, 70.5)` out to a **`+X` pivot-height wire shoulder at `(X = +16.0 mm, Y = -18.5 mm, Z = 60.0 mm)`** with an integral zip-tie saddle.
   - Because `X = +16.0 mm` sits **`+3.30 mm` outboard** of the `47065T259` aluminum spine (`X = ±12.70 mm`), **`+8.00 mm` outboard** of `lever_core`'s rear beam (`X = ±8.00 mm`), and **`+2.80 mm` inboard** of the slimmed `X = +18.80 mm` gate tie post, **no moving part ever enters the `X = +16.0 mm` corridor**. Across `±13.40°` shifts, the `46.5 mm` open-air span to `pico_mount`'s `+X` saddle flexes by just **`±4.2 mm` (`< 5°` gentle bend)**—animated in real time via Cubic Bezier tube extrusion in `shifter-sim`!
2. **`1× McMaster 47065T259` (`1" × 4" × 3/16"`) Full-Span Anodized Aluminum Spine:**
   - Slides horizontally through `part_lever_core` (`Z = 48.40..53.16 mm`, `Y = -50.80..+50.80 mm`), clamped by `2×` `1/4"-20 × 1"` button-head screws (`91255A542`) at `Y = ±38.10 mm` (`zero drilling!`), so hard-anodized `6105-T5` aluminum bears directly on both `Y = ±33.0 mm` Chrome-Silicon die springs and both `Y = ±49.0 mm` microswitch rollers.
3. **Molded Helical `1/4"-18 NPT` Shaft Sockets (`Zero` Specialty Pipe Locknuts):**
   - Both `lever_core.stl` (with a `#4-40` anti-spin pinch ear) and `knob.stl` (clean uninterrupted `Ø36.5 mm` barrel + `Ø23.0 → Ø8.80 mm` anti-chafe funnel) thread directly onto the uncut **`McMaster 4830K141`** (`1/4" NPT × 6.00"`) `304SS` hollow pipe shaft.

```mermaid
flowchart LR
    subgraph Knob["1. Knob Crown (Z = 223..252 mm)"]
        BTN["Top Momentary Button<br/>(M19 / M16 / M12 Parametric Thread)"]
        FNL["Printed Anti-Chafe Funnel<br/>(Ø23.0 -> Ø8.80 mm inside Ø9.25 Pipe)"]
    end
    subgraph Stick["2. Hollow 304SS Stick & +X Shoulder"]
        SHF["McMaster 4830K141 304SS Pipe<br/>(1/4 NPT x 6 in, Ø9.25 mm ID)"]
        CND["Diagonal Conduit (+1.85 mm Above Axle)<br/>Exits @ (X=+16.0, Y=-18.5, Z=60.0 mm)"]
    end
    subgraph Corridor["3. Zero-Clash +X Corridors"]
        FLP["46.5 mm Open-Air +X Flex Loop<br/>(+3.3 mm Outboard of 47065T259 Spine!)"]
        RCW["+X Snap-Lip Floor Raceway<br/>(SW_DOWN + SW_UP 20 AWG Pairs)"]
    end
    subgraph Pod["4. Deep Rear Pico Pod (Y = -82.5..-64.5 mm)"]
        SDL["+X Stationary Zip-Tie Saddle"]
        PICO["Raspberry Pi Pico<br/>(15 mm Wire Bay + Bottom USB Slot)"]
    end
    BTN -->|"2x 20-22 AWG"| FNL --> SHF --> CND --> FLP --> SDL --> PICO
    RCW -->|"Lower +X Port"| PICO
```

http://preview.lan/m-v5-wires/

https://preview.wileyriley.com/m-v5-wires/

[Open in Mermaid.Live (`#pako:`)](https://mermaid.live/edit#pako:eNp9VG1v2jAQ_iu3fJioIG4SXkarUY2XsVYFGhEqWsY0mdgUa4kdOc4Atf3vuyRMW7Zp_pA457vnnufunGcrVIxbl9Y2UvtwR7WByXwtAVeabZ40TXZwK9Xm89pySbGDoVZ7CbUV9MDzmoR4bQ_i-GxtfSnj8jVYzDBioRKYqphLQ_URBpkxSr7f6POr2tS9gHOYup3i6YFPNY250SKExU5zyqpw49kE4XwtpOEM-tIIe7ijWw7jTEoelZjrzHFYFxk5YF9B-dUlXQfJgZCpYPxkvEDK4IuE_0rCJftDdGBE-A2TegSuVYTFgabTCoLSDm-h_gDBTmUR47pCNbgeY9Q0nNLUcA2tbtO5dVvuKTrPWrJ1z1sw8xdwgA6ya_xODfnejKoFGM5GiDoS9ElJGsFQSZYJA7W6S7pFQH-jvnPoHyJ-VuB_PAiTwgeoPfTqboc4DXjs2W6XtBuw6nUc4lRa9rf8odJaMKUxa5PAimtlDyOa7nLdP8_Sao8mPjq3OqTgc5dwafeFzv3HET_ARKmkVF5vkmbhkpmNopqB2kLrndNpL7z2BQSJkPxNVf18uETovOKSJvZEJAiplIY5DfmeHkvYYPl1dLecQR1wd--D50B_-QknS-j0f0p9xXLeBEacJzDnVGOXQpXbofaIQ253PdImxO60CmlVasFocqJmqBHYHBz0lUjsheAQUMYiXnH3b4Z36D-nabLhGn19UWQ7zURRuqXQHAb0iEoGCq9MDPfBAIJImX_IwIsGtn31goN6QMm25-Wq19ZLfmfyk3wgizeOUPHGPpX2UXmeUyqxsMwnrIna86J1vtImB8udrIYVcx1TwazLZ8vseJz_Nxjf0iwy1mvDoplRwVGG1qXRGW9YWcKo4fnQ4uUuja8_ANJJSM8=)

---

## 2. Preserved Future Variant Reference

* **Approach 3 (`92 mm` Over/Under Vertical Stack)** remains preserved in [`docs/v4-vertical-spring-design.md`](file:///home/steve/.t3/projects/shifter-design/docs/v4-vertical-spring-design.md).

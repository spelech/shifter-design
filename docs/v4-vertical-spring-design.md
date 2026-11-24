# DIY Sequential Sim Shifter `v4` — Zero-Overhang Split-Role Radial-Vertical Spring Design

**Status:** Approved (`Approach 1` active for `v4`; `Approach 3` preserved below for future exploration)
**Predecessor Tag:** `v3.1` (`35741e9`)

---

## 1. Design Goals & Motivation

While `v3.1` verified every manufacturer datasheet tolerance, added Collar-Up "Alt Mode" (`Reverse` + `Neutral` with zero moving wires), and damped open-palm flick bounce with integrated `Nyogel 767A` pivot shear rings, two architectural opportunities remained:

1. **True Over-the-Ridge Geometric Fall-Off (`ds/dθ < 0`):**
   In any single-spring cam, the lobe radius can never physically drop into a valley ($\frac{ds}{d\theta} < 0$) without locking the lever in gear (`v3.1` relied on a `4:1` compound-bow slope let-off). Splitting roles across **two radial-vertical springs** lets a dedicated **Front W-Ridge Plunger** physically climb over a real convex crest (`±5.0°`) and **pop down into a concave gear pocket** (`ds_2/dθ < 0`, pulling *into* gear), while a dedicated **Rear V-Saddle Plunger** (`ds_1/dθ > 0`) maintains positive net return force back to Neutral (`0°`).
2. **Compact Zero-Overhang Footprint (`116 mm` L × `44.5 mm` W):**
   Rotating both `3/4" × 1.50"` Chrome-Silicon die springs (`McMaster 9584K32`) from horizontal (`±Y`) to radial-vertical (`±25.5°` rays inside the `3"` `47065T278` tower footprint) and tucking `SW_ALT` *inside* `part_gate` cuts overall housing length in half (from `203–243 mm` down to **`116.0 mm`**) and eliminates `100%` of lateral `X` overhang (`44.525 mm` flush everywhere over the `40 mm` Sim-Lab GT1 `40×80` arm).

---

## 2. `v4` Mechanical Architecture (Approach 1: Split-Role Radial-Vertical Plungers)

### 2.1 Zero-Overhang 10-Series Frame & 4-Point Sim-Lab `M8` Anchoring
- **Outer Fixed Towers (`ots_towers`):** `2× McMaster 47065T278` (`3" × 3" × 3/16"` `10-Series` Tee Surface Brackets, `80/20 #4140` / `Tnutz JP-010-J`) standing upright at `X = ±17.50..±22.2625 mm` (`44.525 mm` total width — zero side wings). Setting `tower_z0 = 31.5 mm` places the Main Pivot at `(Y = 0, Z = 95.0 mm)` (`tower_top_z = 107.7 mm`), opening room underneath for both `1.50"` (`38.1 mm`) die springs above the spine.
- **Lighter Moving Lever Yoke (`ots_yoke`):** `2× McMaster 47065T255` (`1" × 2" × 3/16"` `10-Series` Straight Surface Brackets, `$10.16 ea`) spanning `Y = -12.7..+38.1 mm, Z = 82.3..107.7 mm` at `X = ±4.80..±9.5625 mm`. Eliminating the unused downward `T`-stem cuts `~64 g` of moving yoke mass (`-22%` lever rotational inertia for faster flick snap) and leaves `100%` of the under-pivot bay open for the vertical plungers, while still clamping the `3/8"-16 × 8"` B7 alloy steel shaft (`McMaster 99086A352` at `stick_y = +12.7 mm`) in steel-and-aluminum double shear between `(0, 95.0)` and `(+25.4, 95.0)`.
- **Compact Sim-Lab `M8` Spine (`ots_spine`) + Wide-Stance Feet:**
  - **Center Metal-to-Metal Spine:** `1× McMaster 5537T946` (`76.2 × 36.0 × 6.0 mm` anodized aluminum `40 mm` rail bracket, `$8.50`, **includes `2× M8 × 16 mm` button-head screws & `2×` drop-in M8 T-nuts**) bolted at `Y = -20.0, +20.0 mm`.
  - **Outer Anti-Rocking Rig Feet:** `part_base_spacer` (`116.0 mm` total length: `Y = -58.0..+58.0 mm`) steps down flush onto the `Z = 0` Sim-Lab `40×80` extrusion face outside the `76.2 mm` spine (`|Y| = 38.2..58.0 mm, Z = 0..10.0 mm`) with `2×` unobstructed vertical `M8 × 20 mm` (+ `1.6 mm` washer) bolt chimneys at `Y = -50.0, +50.0 mm`. All `4` bolts reach exact **`Z = -8.40 mm`** tip depth inside the `M8` drop-in T-nuts (`5.10 mm` thread engagement, `3.60 mm` clear of the `Z = -12.00 mm` slot floor).

### 2.2 Split-Role Dual `±25.5°` Radial-Vertical Plungers & Anti-Cocking Guidance
Both plungers (`part_plunger`, printed `2×` identically) translate along rays angled **`±25.5°` from vertical (`-Z`)** passing directly through the Main Pivot `(0, 95.0 mm)` (`R_rol0 = 39.5 mm`), guaranteeing `100%` symmetric kinematics on Push (`+10°`) and Pull (`-10°`):

| Unit | Ray Angle | Cam Profile on `part_lever_core` | Roller Pair (`McMaster 57155K376`) | Default Spring (`McMaster 9584K32`) | Mechanical Function |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Rear Plunger** | `-25.5°` | **Continuous V-Saddle** (`0 → +3.55 mm` lift) | `2× R188-2Z` (`1/4" ID × 1/2" OD × 3/16" W`, 440C SS ABEC-5, `180 lb` static / `480 lb` dyn pair) | Red `310 lbf/in` (`4.2 mm` preload → `7.75 mm` [`20.3%`] @ `10.25°`) | Zero-deadzone centering (`+11 → +13.5 lbf` continuous restoring force) |
| **Front Plunger** | `+25.5°` | **True W-Ridge + Concave Pocket** (`+0.78 mm` crest @ `±5.0°`, `-0.61 mm` physical drop into pocket @ `±9.4°`) | `2× R188-2Z` + `Ø7.35 mm` inner-race shims (never touches `2Z` shields) | Red `310 lbf/in` (`4.6 mm` preload → `5.38 mm` [`14.1%`] @ crest) | Climbs `+10.5 lbf` to crest, then **pops `-6.8 lbf` forward into gear**! |

- **Zero-Bind Plunger Guidance:** Each plunger's `1/4"-20 × 1-1/4"` steel roller axle extends outward (`X = ±8.5..±14.8 mm`) into precision `6.65 mm` radial guide slots inside `part_base_spacer`'s side walls right at the cam contact line of action (zero overturning moment), backed by a `22 mm`-long rectangular shuttle skirt and `Ø9.4 mm` die-spring ID spigot.
- **Combined Tactile Feel:** Peaks at **`~21.5 lbf`**, physically pops over the `±5.0°` convex crest (`-70%` drop) down to **`~6.4 lbf` positive return** as `SW_UP`/`SW_DOWN` click at `±8.5°`, and snaps dead to `0°` in `~28 ms` via the `Nyogel 767A` pivot shear-damping hub. Preload is independently tunable via two angled `1/4"-20` screws + captive hex nuts on the lower front/rear skirt.

### 2.3 Symmetric Upward-Facing `SW_UP` / `SW_DOWN` & Internal Zero-Overhang `SW_ALT`
- **Horizontal Upward-Facing `SW_UP` & `SW_DOWN` (`7779K62` #1 & #2):** Seated horizontally at `X = -5.15..+5.15 mm, |Y| = 30.2..58.0 mm` inside `part_base_spacer` with their rollers pointing **`+Z` (upward)** at `Y = ±31.0 mm` directly beneath `part_lever_core`'s horizontal yoke arms (`0.93 mm` overtravel between `±8.50°` click and `±10.25°` hard stop vs `1.60 mm` Omron max — eliminating long dangling striker stems).
- **Internal Zero-Overhang `SW_ALT` (`7779K62` #3):** Enclosed inside `part_gate` at **`X = +11.2..+21.5 mm`** (`0.76 mm` inside the `±22.2625 mm` outer tower face — **`0.0 mm` overhang!**) with its roller facing **`-Z` (downward)**. Lifting `part_collar` (`≥ +7.5 mm`) raises an internal pivot-concentric `+X` cam shelf (`X = +8.5..+18.5 mm`) straight into `SW_ALT`'s roller (`+1.20 mm` safe OT, invariant across `-10°..+10°`) so `Alt + Push = Reverse` (`BTN 3`) and `Alt + Pull = Neutral` (`BTN 4`) with zero moving wires.

---

## 3. Preserved Future Variant — Approach 3: `92 mm` Over/Under Vertical Plunger Stack

*(Saved per user request — `"hold on to approach 3 for later"` — if an ultra-short `< 95 mm` fore-aft base footprint is ever needed for tight cockpit/handbrake co-mounting.)*

```mermaid
flowchart TD
    subgraph Turret["Upper Gate Turret (Z = 108..144 mm, 44.5 mm W)"]
        TopSpr["Top-Down Detent Plunger (1/2 in x 1.25 in Die Spring + R188-2Z)"]
        AltSw["Internal -Z SW_ALT Switch (Inside 44.5 mm Gate)"]
    end
    subgraph Core["Moving Lever Core (Pivot Z = 86 mm)"]
        TopCam["Upper W-Ridge Fall-Off Cam Arc (Above Pivot)"]
        BotCam["Lower V-Saddle Centering Cam (Below Pivot @ Y = 0)"]
    end
    subgraph Base["Ultra-Short 92 mm Base Spacer (Y = -46..+46 mm)"]
        BotSpr["Bottom-Up Vertical Centering Plunger @ Y = 0 (3/4 in x 1.50 in Spring)"]
        RigM8["2x Sim-Lab M8 Drop-In T-Nuts @ Y = -32, +32 mm"]
    end
    TopSpr -->|"Pops over +-4.5 deg crest"| TopCam
    BotSpr -->|"Continuous +14 lbf return"| BotCam
    Base --- RigM8
```

LAN:
http://preview.lan/m-v4-a3/

Remote:
https://preview.wileyriley.com/m-v4-a3/

[Open in Mermaid.Live](https://mermaid.live/edit#pako:eNp9k2Fv2jAQhv_KyZ8ygVMSQpUhbRoQbUKCDhEoGmOaTGKCtcSOHAc6tf3vOy9pK4Y0fzrZuifve-_lkSQq5WRIDrk6J0emDayinQQ8Vb3PNCuPsKq15ub7jqzLkmv4wgxv78DZwgfweqHrekEARdGFIHAHWMDm3Y78aED2rFQZlxoZWNBInSVE3HBpYJHXMkOq4934ICQ8gOf6A1tFggP2CJlBB5ZeGFJ_ewkd5SY-I3MqDdeS5UC3EG9-jmYriM_CJEdwprISKX9VZbW_MbhM_7E6UZojcK5O9rMzfkJl9g6chTgpA9ZueIukK3cTVrxOaEOXIs04fGZ5Tr8eDoCPMNIJOKO9OnH4y7okjJVpCDN1RsI9jVma5hwm3HqzYizDGXOMqemHT_AN1fT-Z2fMKmtnnRvNaHxUmO57387BPuBwWWInbzE0uHXdTnBtDYU1wWFhVEHXJdxzbUSC434T95Jiqwmc_k3wkuagZ6smyUv2UmTzENH-A8SioDO2h3kIkcYVmUpY0bvaVC2S9v0udPpW_LXZrmA0o9PO7JQZQXKBtehNvWUZ5BoXpkdeWqDaroaZ23XREkjZK3qCjpeAPn-ALjftZa2qwmn7bKTo5Q24kmXFFwXTKRk-EjMkRf2X0qZ_kWeu4TVRsW_ZUKGRte8S-oyxf2LBMN0iuby-Q_oMRA6)

### Key Reference Parameters for Approach 3 (Future Build Notes)
1. **Footprint:** **`92.0 mm` L × `44.5 mm` W** (`-62%` shorter than `v3.1`), anchored via `2× M8` drop-in T-nuts on `McMaster 5537T946` (`76.2 × 36 × 6 mm`, `Y = ±20 mm`).
2. **Bottom Plunger (`Y = 0, 0°` vertical):** Single `3/4" × 1.50"` (`9584K32`) die spring directly below the pivot driving a symmetric V-saddle (`R_rol0 = 34 mm`). Because there is only *one* plunger under the pivot, the entire `Y = ±18..±44 mm` space is open for compact switch pockets.
3. **Top Turret Plunger (`Y = -12.7 mm` behind stick, firing `-Z` downward):** Houses a `1/2" OD × 1.25"` Chrome-Silicon die spring (`McMaster 9584K16` series) inside an enlarged `+36 mm` tall `part_gate` turret above the pivot, pressing a `R188-2Z` roller downward onto an upper W-ridge cam arc on top of `part_lever_core` (with a top-accessible vertical `1/4"-20` Allen preload screw).
4. **Trade-Off vs. `v4` (Approach 1):** Raises the lockout gate/collar stack by `~24–30 mm` along the stick shaft (`knob` moves up or collar stroke sits higher), whereas `v4` (Approach 1) keeps the top gate low and sleek (`8 mm` deck + compact internal `SW_ALT` boss) by packaging both `3/4" × 1.50"` springs underneath the pivot inside `116 mm`.

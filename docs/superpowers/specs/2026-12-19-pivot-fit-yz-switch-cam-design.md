# Design Specification — `v8.5` Pivot Fit, `YZ` Rolling Switch Dwell Cam & DfAM Polish

**Branch:** `feature/v8.5-pivot-fit-and-yz-switch-cam` (off `develop` @ `c09aca7`)
**Hardware Impact:** `0` new McMaster-Carr SKUs (`100%` reuse of existing `BOM.md` hardware; uses `4×` `7820K11` `90°` flag spades from the existing 25-pack on both `NO` and `COM` switch tabs).

---

## 1. Scope & Motivation

An independent B-Rep and printability audit of `origin/develop` (`c09aca7`), followed by a one-by-one engineering walkthrough of all 10 findings, scoped this release to **4 targeted fixes** (closing the other 6 items as-is by design):

| ID | Target | Summary of Change |
| :--- | :--- | :--- |
| **`C-01`** | Main Pivot & `lever_core` Width | Widen `LEVER_CHEEK_X` from `16.15 mm` to **`18.30 mm`** (`±19.91 mm` across seated `6338K453` bronze flanges inside `5537T951`'s `±20.00 mm` inner faces = `0.09 mm/side` free-running clearance, eliminating `4.49 mm` lateral float without cheek pinching while keeping `-X` flat on the PEI bed). Widen `base_core`'s lower swing bay to `X = ±18.90 mm`. |
| **`H-07`** | `7779K62` Switch Orientation & Concentric Dwell Cam | Rotate both `7779K62` Omron roller switches `90°` into the **`YZ` shift plane** (`VERT_TABS_UP` trailing-link: `X_sw = -14.80`, `Y_sw = ±60.50`, `Z_sw = 49.00`, tabs UP `+Z`, hinge ABOVE roller, roller trailing down facing inward `∓Y`, roller axle parallel to `X`) with open-`+X` `M3 × 16` SHCS into `-X` captive M3 nuts. Replace `lever_core`'s cantilevered `-Z` crush pads with a `4.40 mm`-wide `YZ` lead-in ramp (`7.15° → 10.20°`, firing at `~9.50°`) transitioning into a **pivot-concentric `R = const` circular dwell arc (`10.20° → 17.0°`)** with bed-flush `-X` inner backing up to `R_free - 1.50 mm` so hard-stop overtravel adds `0.00 mm` extra plunger depression while clearing the stamped roller arm across all throws. |
| **`H-08`** | Clamshell Magnet Boss Gusset & Slicer README | Flip the `45°` gusset on the `+X` mid-wall magnet boss (`Z = 38.0 mm`) in `cad/b123d/part_case.py` toward the roof (`+Z_CAD`) so `case_front.stl` and `case_rear.stl` print `100%` self-supporting upside-down (`0` `90°` cantilever shelf). Sync `cad/slicer/mk35s/README.md` (`detent_insert` `--rotate-y -90`, remove deleted `switch_cartridge_*.stl`). |
| **`C-04`** | Stale `M3 × 8 mm` Pico Keeper Text | Update `ASSEMBLY.md` Step 9 and `cad/b123d/manifest.py` from `M3 × 8 mm` to `M3 × 5 mm` matching CAD and `BOM.md`. |

**Explicitly Unchanged (Verified As-Is):** `WASHER_T = 1.651 mm` (`C-02`, matches real `0.065"` `#10` washers), bottom-entry M3 nut pockets (`C-03`, bench-assembled before rig mount), `1/4"-20` spine keepers (`H-05`), `±13.40°` throw & vertical die springs (`H-06`), `50785K142` locknut chutes & knobs (`M-09`), seam magnets & wire slack (`M-10`).

---

## 2. Detailed Geometry & Kinematics Contract

### 2.1 `C-01`: Widened `lever_core` & Pivot Thrust Clearance
- `params.py`: `LEVER_CHEEK_X = 18.30` (was `16.15`).
- `vendor_bearings()`: Outer flange face lands at `±(18.30 + 0.02 + 1.5875) = ±19.9075 mm` vs `5537T951` inner face `±20.00 mm` → **`0.0925 mm` per side (`0.185 mm` total) axial clearance**.
- `part_lever.py`: Shift `6338K453` bushing bores and `45°` inner cones outward by `+2.15 mm` to match `LEVER_CHEEK_X = 18.30`, keeping the entire `-X` face coplanar at `X = -18.30 mm` for flat-bed `--rotate-y -90` printing.
- `part_base_common.py`: Widen the central plunger swing bay cut from `X = [-16.60..+16.60]` to `X = [-18.90..+18.90]` (`+0.60 mm` radial clearance to the widened lower cheek).

### 2.2 `H-07`: `YZ`-Plane Trailing-Link Rolling `7779K62` Switches & Pivot-Concentric Dwell Cam
- **Switch Pose (`params.py`, `vendor.py`):**
  - `SW_X_CTR = -14.80`, `SW_Y = 60.50`, `SW_Z_CTR = 49.00` (**`VERT_TABS_UP`** trailing-link: hinge ABOVE roller at `Z = 49.00`, roller trailing down at `Z = 40.52` facing inward `∓Y`, tabs pointing `+Z`).
  - Front (`sy = +1`): `Rotation(90, 0, 0) * Rotation(0, 0, 90) * Rotation(90, 0, 0)`; Rear (`sy = -1`): `Rotation(0, 0, 180) * rot_f`.
  - Roller wheel (`Ø4.80 × 4.80 mm`): spans `X = [-17.20..-12.40 mm]`, free center at `|Y| = 45.75 mm`, `Z = 40.52 mm`. Depressed `Z_min >= 36.0 mm > 31.80 mm` deck, guaranteeing `0.000 mm³` overlap with `base_core` across `α = 0°..16°` without weakening the deck.
  - `M3 × 16 mm` SHCS mounting holes (horizontal along `X`, inserted from wide-open `+X` at `X = -9.65 mm` into captive `M3` nuts at `X = -23.02 mm` inside the `-X` tower wall `X = [-26.05..-20.00]`, height `64.20 mm`):
    - Upper outer: `Y = ±65.65 mm, Z = 60.10 mm`
    - Lower inner: `Y = ±55.35 mm, Z = 37.90 mm`
  - Terminals: `NO` tab (`Z = 70.60 mm` center) and `COM` tab (`Y = ±68.5..71.1 mm, Z = 58.00 mm` center) both use mirrored, blade-aligned `7820K11` `90°` insulated flag spades pointing `+X` (`0.00 mm³` switch-body overlap, `>= 9.0 mm` below clamshell roof).
- **Concentric Dwell Cam on `lever_core` (`part_lever.py`):**
  - `4.40 mm` wide (`X = [-17.00..-12.60 mm]`, strictly narrower than `4.80 mm` roller wheel `[-17.20..-12.40]` so it never rubs the roller axle clips or lever arm) with a bed-flush `-X` inner backing (`X = -18.30 mm`, `R <= R_free - 1.50 mm`) reducing the `z_bed = 1.30 mm` clip-clearance step to a compact `~4.0 mm` printed with `lever_core`'s standard organic supports.
  - Centered on main pivot `(Y = 0, Z = 60.0 mm)`:
    - Free roller radius: `R_free = hypot(45.75, 60.0 - 40.522) - 2.40 = 47.324 mm`.
    - Target constant radial depression: `SW_PAD_DEP = 2.35 mm` → **`R_dwell = 49.674 mm`** → `α ≈ 11.58°` hinge rotation and **`~1.88 mm` datasheet plunger-axis `Y` travel** (`+0.28 mm` past Omron V-15G5's `1.60 mm` max pretravel with **`0.48 mm` spare overtravel margin** before `2.36 mm`, `∂pen/∂α < -0.10 mm/deg` everywhere, zero jam, and `>= 0.85 mm` positive clearance to the stamped roller arm leaf across `0°..6.5°` and opposite throws).
    - `0.0° .. 6.5°`: clear of free roller (`>= 0.35 mm`) and stamped roller arm (`0.000 mm³` overlap).
    - `7.15° .. 10.20°`: smooth trailing-link ramp (`SW_FIRE_DEG = 9.50°`, `3.90°` ahead of the `13.40°` steel hard stop).
    - `10.20° .. 17.0°`: exact circular arc `R = R_dwell = 49.674 mm` → **`<= 0.05 mm` true plunger-axis `Y` dwell spread across `10.5°..14.5°`**.
- **WebGL Simulator (`cad/sim_viewer/sim_kinematics.js`, `sim_render_loop.js`):**
  - Update roller hinge animation to pivot around the `X` axis at the new `YZ` hinge coordinates `(SW_ROLLER_HINGE_Y, SW_ROLLER_HINGE_Z)` with constant dwell depression from `10.20°..13.40°`.

### 2.3 `H-08`, `H1` & `C-04`: Clamshell Gusset, Upper Magnet Boss Clearance & Docs
- `part_case.py`: Reverse the `+X` mid-wall magnet boss (`Z = 38.0 mm`) `45°` taper so it tapers toward `+Z_CAD` (the roof on the print bed when flipped `180°`), eliminating the `23.4 mm²` `90°` cantilever shelf; shift the two upper roof magnet bosses outward (`-19.50 -> -21.00 mm`, `+18.00 -> +20.00 mm`) so `lever_core` has `1.25 mm` (`>= 1.00 mm`) exact B-Rep clearance to the clamshell at `±13.40°`.
- `ASSEMBLY.md`, `manifest.py`, `cad/slicer/mk35s/README.md`: Sync Pico screws to `M3 × 5 mm`, update switch mounting steps/orientations, and sync `detent_insert` orientation.

---

## 3. Non-Negotiable Verification Gates (Zero Shortcuts)

1. **Axial Pivot Fit Gate:** Automated B-Rep test proving `0.05 <= (20.00 - max(|ots_bearings.X|)) <= 0.25 mm` on both `-X` and `+X` cheeks (no `4.49 mm` gap, no pinch).
2. **Concentric Switch Cam Invariance Gate:** Sweep `lever_core` in `0.5°` steps from `0°` to `14.5°` against real `mcmaster_7779K62.step` rollers (`±Y`), asserting:
   - `0.00 mm` contact across `0°..6.5°`
   - Firing threshold (`>= 1.60 mm` plunger-axis `Y` travel) reached by `<= 10.0°` (`>= 3.4°` before `13.40°` hard stop)
   - Dwell invariance: `max(dY) - min(dY) <= 0.05 mm` across `10.5°..14.5°` (`1.80..2.15 mm` with `0.48 mm` spare overtravel margin, `0` overtravel crush!)
   - Symmetry between `+Y` and `-Y` rollers within `<= 0.05 mm`, `0.000 mm³` overlap with the full `7779K62` roller arm/clips across `-13.4°..+6.5°`, and `>= 1.00 mm` exact B-Rep clamshell clearance at `±13.40°`.
3. **Clamshell Upside-Down Gusset Gate:** Assert `case_front.stl` and `case_rear.stl` have `0` horizontal cantilevers `>= 1.0 mm` at `z_bed > 10 mm`.
4. **Full Existing Suite + Independent Agent Audit:** `ruff check`, full `pytest` (`0` skips/weakened gates), `build_colored_assembly`, `collision_check`, `build_motion_simulator`, `npm run docs:sync && npm run docs:build`, followed by an independent fresh-context subagent verifying every changed file, B-Rep measurement, and visual cross-section.

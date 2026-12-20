# Design Specification — `v8.5` Pivot Fit, `YZ` Rolling Switch Dwell Cam & DfAM Polish

**Branch:** `feature/v8.5-pivot-fit-and-yz-switch-cam` (off `develop` @ `c09aca7`)
**Hardware Impact:** `0` new McMaster-Carr SKUs (`100%` reuse of existing `BOM.md` hardware; uses `4×` `7820K11` `90°` flag spades from the existing 25-pack on both `NO` and `COM` switch tabs).

---

## 1. Scope & Motivation

An independent B-Rep and printability audit of `origin/develop` (`c09aca7`), followed by a one-by-one engineering walkthrough of all 10 findings, scoped this release to **4 targeted fixes** (closing the other 6 items as-is by design):

| ID | Target | Summary of Change |
| :--- | :--- | :--- |
| **`C-01`** | Main Pivot & `lever_core` Width | Widen `LEVER_CHEEK_X` from `16.15 mm` to **`18.30 mm`** (`±19.91 mm` across seated `6338K453` bronze flanges inside `5537T951`'s `±20.00 mm` inner faces = `0.09 mm/side` free-running clearance, eliminating `4.49 mm` lateral float without cheek pinching while keeping `-X` flat on the PEI bed). Widen `base_core`'s lower swing bay to `X = ±18.90 mm`. |
| **`H-07`** | `7779K62` Switch Orientation & Concentric Dwell Cam | Rotate both `7779K62` Omron roller switches `90°` into the **`YZ` shift plane** (`X_sw = -14.80`, `Y_sw = ±61.50`, `Z_sw = 34.00`, tabs down, roller up facing inward `∓Y`, roller axle parallel to `X`) with side-accessible `X`-axis `M3 × 18` mounting bolts. Replace `lever_core`'s cantilevered `-Z` crush pads with a 2D `YZ` lead-in ramp (`7.0° → 10.0°`, firing at `~9.5°`) transitioning into a **pivot-concentric `R = const` circular dwell arc (`10.0° → 15.0°`)** so hard-stop overtravel adds `0.00 mm` extra plunger depression. |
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

### 2.2 `H-07`: `YZ`-Plane Rolling `7779K62` Switches & Pivot-Concentric Dwell Cam
- **Switch Pose (`params.py`, `vendor.py`):**
  - `SW_X_CTR = -14.80`, `SW_Y = 61.50`, `SW_Z_CTR = 34.00`.
  - Front (`sy = +1`): `Rotation(0, 0, 180) * Rotation(0, 90, 0)` (`X_raw → -Z`, `Y_raw → -Y`, `Z_raw → -X`).
  - Rear (`sy = -1`): `Rotation(0, 90, 0)` (`X_raw → -Z`, `Y_raw → +Y`, `Z_raw → +X`).
  - Roller wheel (`Ø4.80 × 4.80 mm`): spans `X = [-17.20..-12.40 mm]`, free inner face at `|Y| = 44.35 mm`, `Z_ctr = 42.48 mm`.
  - `M3 × 18 mm` SHCS mounting holes (horizontal along `X`, inserted from `-X` into captive `M3` nuts at `X = -7.80 mm`):
    - Upper outer: `Y = ±66.65 mm, Z = 45.10 mm`
    - Lower inner: `Y = ±56.35 mm, Z = 22.90 mm`
  - Terminals: `NO` tab (`Z = 10.1..20.1 mm`) and `COM` tab (`Y = ±69.5..72.1 mm, Z = 21.4..31.4 mm`) both use `7820K11` `90°` insulated flag spades pointing `+X` directly toward the `+X` wire raceway.
- **Concentric Dwell Cam on `lever_core` (`part_lever.py`):**
  - `6.00 mm` wide (`X = [-18.30..-12.30 mm]`, coplanar with `-X` bed face, centered on roller `X = [-17.20..-12.40]`).
  - Centered on main pivot `(Y = 0, Z = 60.0 mm)`:
    - Free roller radius: `R_free = hypot(44.35, 60.0 - 42.48) = 47.69 mm`.
    - Target constant radial depression: `SW_PAD_DEP = 2.05 mm` → **`R_dwell = hypot(44.35 + 2.05, 60.0 - 42.48) = 49.59 mm`** (`φ_rol = 20.69°`).
    - `0.0° .. 6.8°`: recessed (`R <= 46.2 mm`, `>= 1.4 mm` clear of free roller).
    - `7.0° .. 10.0°`: smooth ramp from `R_free` to `R_dwell` (`SW_ENGAGE_DEG = 7.20°`, `SW_FIRE_DEG = 9.50°` — `3.90°` ahead of the `13.40°` steel hard stop).
    - `10.0° .. 15.0°`: exact circular arc `R = R_dwell = 49.59 mm` centered at `(0, 60.0)` → **`≤ 0.05 mm` depression variation across `10.0°..14.5°`**.
- **WebGL Simulator (`cad/sim_viewer/sim_kinematics.js`, `sim_render_loop.js`):**
  - Update roller hinge animation to pivot around the `X` axis at the new `YZ` hinge coordinates `(SW_ROLLER_HINGE_Y, SW_ROLLER_HINGE_Z)` with constant dwell depression from `10.0°..13.4°`.

### 2.3 `H-08` & `C-04`: Clamshell Gusset & Docs
- `part_case.py`: Reverse the `+X` mid-wall magnet boss (`Z = 38.0 mm`) `45°` taper so it tapers toward `+Z_CAD` (the roof on the print bed when flipped `180°`), eliminating the `23.4 mm²` `90°` cantilever shelf.
- `ASSEMBLY.md`, `manifest.py`, `cad/slicer/mk35s/README.md`: Sync Pico screws to `M3 × 5 mm`, update switch mounting steps/orientations, and sync `detent_insert` orientation.

---

## 3. Non-Negotiable Verification Gates (Zero Shortcuts)

1. **Axial Pivot Fit Gate:** Automated B-Rep test proving `0.05 <= (20.00 - max(|ots_bearings.X|)) <= 0.25 mm` on both `-X` and `+X` cheeks (no `4.49 mm` gap, no pinch).
2. **Concentric Switch Cam Invariance Gate:** Sweep `lever_core` in `0.5°` steps from `0°` to `14.5°` against real `mcmaster_7779K62.step` rollers (`±Y`), asserting:
   - `0.00 mm` contact across `0°..6.5°`
   - Firing threshold (`>= 1.55 mm` depression) reached by `<= 10.0°` (`>= 3.4°` before `13.40°` hard stop)
   - Dwell invariance: `max(dep) - min(dep) <= 0.10 mm` across `10.5°..14.5°` (`0` overtravel crush!)
   - Symmetry between `+Y` and `-Y` rollers within `<= 0.10 mm`, and `0` opposite-roller contact.
3. **Clamshell Upside-Down Gusset Gate:** Assert `case_front.stl` and `case_rear.stl` have `0` horizontal cantilevers `>= 1.0 mm` at `z_bed > 10 mm`.
4. **Full Existing Suite + Independent Agent Audit:** `ruff check`, full `pytest` (`0` skips/weakened gates), `build_colored_assembly`, `collision_check`, `build_motion_simulator`, `npm run docs:sync && npm run docs:build`, followed by an independent fresh-context subagent verifying every changed file, B-Rep measurement, and visual cross-section.

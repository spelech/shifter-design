# Sequential Sim Shifter v8.6 — Prusa MK3.5S (0.4 mm Hardened) Profiles

Built on PrusaSlicer `0.20mm STRUCTURAL @MK3.5 0.4` and `0.15mm STRUCTURAL @MK3.5 0.4` for **Original Prusa MK3.5 & MK3.5S (`0.4 mm` hardened nozzle, non-HF)** with **`55°C` bed** and **`230°C` / `228°C` nozzle** (`MVS = 12 mm³/s`, `100%` cooling fan), matching both Polymaker PLA-CF (`190–230°C`, `25–60°C` bed) and Proto-pasta CF-HTPLA (`Tg ≈ 60°C`).

## Printable Parts & Profiles (11 Rigid STLs)

| Part(s) | Orientation & Supports | Print Profile | Filament Profile | Resolved `--load` Config |
| :--- | :--- | :--- | :--- | :--- |
| `base_core.stl` (`181.8 mm`) & `base_electronics.stl` | Flat on bed (**`0` supports**) | `0.20mm STRUCTURAL - Shifter Modular Base (4W 30% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/modular_base_cf_pla.ini` |
| `switch_mount_rear.stl` & `switch_mount_front.stl` | **`+X` inner face flat on bed `--rotate-y +90`** (**`0` supports**, hex pockets open upward, continuous `XY` fibers along `Z` stem) | `0.20mm STRUCTURAL - Shifter Modular Base (4W 30% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/modular_base_cf_pla.ini` |
| `pico_keeper.stl` | **Flat on `-Y` side `--rotate-x +90`** (**`0` supports**, print in **non-conductive neat PLA or PETG**) | `0.20mm STRUCTURAL - Shifter Modular Base (4W 30% Cubic) @MK3.5 0.4` | `Shifter Inland PETG+ (240C) @MK3.5` (or neat PLA) | `resolved/modular_base_petg_plus.ini` |
| `lever_core.stl` | **`-X` cheek flat on bed `--rotate-y -90`** (**`0` supports**, `45°` `-X` collar ramp & `+X` teardrop wire conduit/keeper bores, `0.15–0.20 mm` elephant-foot comp) | `0.20mm STRUCTURAL - Shifter Lever & Detent (5W 50% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/lever_detent_cf_pla.ini` |
| `detent_insert.stl` | **`-X` side flat on bed `--rotate-y -90`**, `4 mm` outer brim (**`0` supports**) | `0.15mm STRUCTURAL - Shifter Detent Insert (5W 50% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/detent_insert_cf_pla.ini` |
| `case_rear.stl` & `case_front.stl` | Flip `180°` upside-down on flat roof (**`0` supports**) | `0.20mm STRUCTURAL - Shifter Slide-In Clamshell (4W 35% Gyroid) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/clamshell_cf_pla.ini` |
| `knob.stl` (`19 mm`) & `knob_24mm_arcade.stl` (`24 mm`) | Upright, `5 mm` outer brim (**`0` supports**) | `0.15mm STRUCTURAL - Shifter Knob (5W 50% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/knob_cf_pla.ini` |

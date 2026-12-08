# Sequential Sim Shifter — Prusa MK3.5S (0.4 mm Hardened) Profiles

Built on PrusaSlicer `0.20mm STRUCTURAL @MK3.5 0.4` and `0.15mm STRUCTURAL @MK3.5 0.4` for **Original Prusa MK3.5 & MK3.5S (`0.4 mm` hardened nozzle, non-HF)** with **`55°C` bed** and **`230°C` / `228°C` nozzle** (`MVS = 12 mm³/s`, `100%` cooling fan), matching both Polymaker PLA-CF (`190–230°C`, `25–60°C` bed) and Proto-pasta CF-HTPLA (`Tg ≈ 60°C`).

## Separate Plates (1 Part Per Plate)

| Plate File | Part & Orientation | Print Profile | Filament Profile | Resolved `--load` Config |
| :--- | :--- | :--- | :--- | :--- |
| `01_base_tray_cf_pla.3mf` | `base_tray.stl` (flat on bed, `0` supports) | `0.20mm STRUCTURAL - Shifter Base Tray (4W 30% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/base_tray_cf_pla.ini` |
| `02_lever_core_cf_pla.3mf` | `lever_core.stl` (**`-X` cheek flat on bed `--rotate-y -90`**, `organic` buildplate supports, `dont_support_bridges = 1`) | `0.20mm STRUCTURAL - Shifter Lever & Detent (5W 50% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/lever_detent_cf_pla.ini` |
| `03_detent_insert_cf_pla.3mf` | `detent_insert.stl` (upright, build-plate `snug` supports) | `0.15mm STRUCTURAL - Shifter Detent Insert (5W 50% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/detent_insert_cf_pla.ini` |
| `04_knob_19mm_cf_pla.3mf` | `knob.stl` (`19 mm`, upright, `5 mm` brim) | `0.15mm STRUCTURAL - Shifter Knob (5W 50% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/knob_cf_pla.ini` |
| `05_knob_24mm_arcade_cf_pla.3mf` | `knob_24mm_arcade.stl` (`24 mm`, upright, `5 mm` brim) | `0.15mm STRUCTURAL - Shifter Knob (5W 50% Cubic) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/knob_cf_pla.ini` |
| `case_sleeve.stl` | Screw-mount Pico (`M2 / #2`), flip `180°` upside-down (`0` supports) | `0.20mm STRUCTURAL - Shifter Case Sleeve (4W 35% Gyroid) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/case_sleeve_cf_pla.ini` |
| `case_sleeve_snap.stl` | Tool-free snap-in Pico, flip `180°` upside-down (`0` supports) | `0.20mm STRUCTURAL - Shifter Case Sleeve (4W 35% Gyroid) @MK3.5 0.4` | `Shifter CF-PLA (228C / 55C Bed) @MK3.5` | `resolved/case_sleeve_cf_pla.ini` |

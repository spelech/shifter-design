<img src="assets/icon.svg" width="64" height="64" alt="">

# shifter-design (v3 — Sleek Open-Frame 25-Series Edition)

Parametric DIY **sequential sim racing shifter** inspired by the DIY Sim Studio open-frame architecture, engineered to bolt directly onto the top `40 mm` 1-slot face of a **Sim-Lab GT1** `40×80` shifter arm with **zero metal machining** and **zero structural plastic in the lever yoke**.

Built around stock **McMaster-Carr 25-Series (`25 mm` grid, `4 mm` thick, `M6`)** aluminum plates on a **40-Series `M8`** spine & spring anchor with an **exposed forward (`+Y`) centering spring stack**, keeping the entire housing **42.0 mm wide** (`1.0 mm`/side over the `40 mm` Sim-Lab arm) and **89 mm tall**:
* **Base Spine:** `1× McMaster 5537T951` (`156 × 36 × 6 mm`, `4× Ø8.4 mm` M8 @ `40 mm` pitch — uses user `M8 × 16/20 mm` SHCS + `M8` `4040`/`4080` drop-in T-nuts)
* **Outer Side Towers:** `2× McMaster 4844N125` (`75 × 75 × 4 mm` 5-hole Flush Tee plates)
* **Lever Yoke Cheeks:** `2× McMaster 4844N132` (`75 × 75 × 4 mm` 5-hole 90° angle plates)
* **Forward Spring Anchor & V-Cam:** `1× McMaster 5537T937` (`40 × 40 × 36 mm` `M8` bracket) + printed `spring_bushing` + `M6 × 1.0` RH rod end (`59935K52` or `SI6T/K`) + `93675A520` (`M6 × 150 mm` stud) + `2× 1804N119` (`12.21 × 6 × 51 mm` Green die springs), plus an Option 2 **V-Cam "Kthunk" tactile detent** (`1× McMaster 1804N19` Red `12.5 × 25 mm` die spring driving **`2× McMaster 7804K113` (`6×13×5 mm`)** rocker rollers against `lever_core`'s V-cam nose)
* **Shift Stick & Bearings:** `1× McMaster 99055A322` (`M10 × 200 mm` Class 8.8 rod, uncut) + **`2× User 608-2RS` (`8×22×7 mm`)** main pivot bearings (with printed flanged `8→6 mm` `bearing_sleeve` adapters) + **`2× McMaster 7804K113`** `M6`-direct V-cam roller bearings

The 11 compact 3D-printed parts handle bearing/switch seating (`base_spacer`), yoke clamping, switch cams & V-cam nose (`lever_core`), the pivoted V-cam cradle (`cam_cradle`) & roller rocker arm (`cam_rocker`), the Reverse lockout step (`gate`), lift collar (`collar`), shift knob (`knob`), rear **Raspberry Pi Pico** cradle (`pico_mount`), the `M6`-in-`M8` eccentric alignment bushing (`spring_bushing`), the `8→6 mm` flanged pivot sleeves (`bearing_sleeve`), and the `4×` rod-end/roller centering shims (`rod_spacer`).

## Project Files

* [`cad/sequential_shifter.scad`](cad/sequential_shifter.scad) — Complete parametric multi-part OpenSCAD `v3` assembly (`part_select` for full, exploded, all 11 individual printable parts, and OTS hardware ghosts).
* [`cad/build_colored_assembly.py`](cad/build_colored_assembly.py) — Exports all 11 printed STLs + 14 OTS hardware STLs and packs color-coded [`cad/sequential_shifter_colored.glb`](cad/sequential_shifter_colored.glb) & [`cad/sequential_shifter_colored_exploded.glb`](cad/sequential_shifter_colored_exploded.glb).
* [`cad/build_motion_simulator.py`](cad/build_motion_simulator.py) — Builds the self-contained 3D WebGL + virtual-work force-curve simulator ([`cad/motion_simulator.html`](cad/motion_simulator.html)) with live V-cam rocker articulation, spring selection (`1804N19` / `1804N159` / `1804N115`), and preload tuning.
* [`BOM.md`](BOM.md) — Streamlined 12-line McMaster-Carr cart (`$166.15` list / `~$83.08` @ 50% off, or 10 core lines = `$142.86` list), local Ace/Home Depot `M6`/`M10`/`M2` shopping list, user `608-2RS`/`M8`/`M3` hardware, and 11-part print settings.

## Kinematics & Controls

| Action | Lever Throw | Collar State | Switch / Output |
| :--- | :---: | :--- | :--- |
| **Upshift** (Pull `-Y`) | `-10°` | Down (locked) | Front-Bridge `7779K62` (`Y = +30.8..+41.1`) — crisp break-over @ `-3.0°` (`23.3 lbf`) then 73% drop-off to `6.2 lbf` (`@ -8.75°`) |
| **Neutral** | `0°` | Down (locked) | Centered by forward coaxial `1804N119` (`12.21×6×51 mm`) springs + `2× 7804K113` V-cam rollers |
| **Downshift** (Push `+Y`) | `+10°` | Down (locked against `gate` step at `Y = +28.8`) | Rear-Left `7779K62` (`-X`) — crisp break-over @ `+3.0°` (`20.9 lbf`) then 60% drop-off to `8.4 lbf` (`@ +8.5°`) |
| **Reverse** (Push `+Y`) | `+17°` | **Lifted (`+13 mm`)** (clears `Z = 103.5` step) | Rear-Right `7779K62` (`+X`) |

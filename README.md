<img src="assets/icon.svg" width="64" height="64" alt="">

# shifter-design

Parametric DIY **sequential sim racing shifter** designed to bolt directly onto the top `40 mm` 1-slot face of a **Sim-Lab GT1** `40×80` shifter arm with **zero metal machining**—combining pre-drilled 40-series aluminum joining plates (`80/20 #40-4305` & `#40-4306` / McMaster-Carr equivalents), `608-2RS` pivot bearings, ISO 10243 die springs, an `M10` ball-plunger V-cam tactile snap, a **lift-collar lockout Reverse gate** (forward past Downshift), and an internal **Raspberry Pi Pico** USB HID bay.

## Project Files

* [`cad/sequential_shifter.scad`](cad/sequential_shifter.scad) — Complete parametric multi-part OpenSCAD assembly (CADAM-compatible `part_select` for full, exploded, and individual printable parts + hardware ghosts).
* [`BOM.md`](BOM.md) — Itemized zero-machining McMaster-Carr / Amazon hardware list and 3D printing settings.

## Kinematics & Controls

| Action | Lever Throw | Collar State | Switch / Output |
| :--- | :---: | :---: | :--- |
| **Upshift** (Pull `-Y`) | `-10°` | Down (locked) | Left-Front `V-156-1C25` |
| **Neutral** | `0°` | Down (locked) | Center V-cam notch |
| **Downshift** (Push `+Y`) | `+10°` | Down (stopped by gate step) | Left-Rear `V-156-1C25` |
| **Reverse** (Push `+Y`) | `+17°` | **Lifted (`+8 mm`)** | Right-Rear `V-156-1C25` (plus Downshift plateau) |

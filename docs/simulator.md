---
title: Interactive 3D Motion & Force Lab
pageClass: sim-page-wide
outline: false
aside: false
---

# Interactive 3D Motion & Force Lab

Explore the complete **42-mesh articulated `build123d` CAD assembly** directly in your browser. Drag to orbit (`Shift + Drag` or right-click to pan, scroll to zoom), slide the 2-piece bolted clamshell straight off `±Y`, trigger damped spring-return flicks, inspect internal wiring in **X-Ray Internals**, lift the boltless top-drop detent insert, and tune ball-plunger preload against die-spring return rate in real time.

<SimulatorFrame height="860px" />

## Quick Controls & Inspection Presets

| Control | What to Watch in the Viewport |
| --- | --- |
| **Release `+13.2°` / `-13.2°`** | Releases the lever from full throw under real die-spring + ball-plunger torque and plays the mechanical pocket clack as it locks back into `0.0°`. |
| **Open Clamshell / Case Mode** | Unplugs the `-X` side Micro-USB cable and slides `case_rear` and `case_front` linearly `110 mm` off `±Y` along their `45°` horizontal rails (without removing the shift knob) or switches the enclosure to translucent/hidden. |
| **Lift Detent Insert** | Lifts the `25.4 mm` boltless detent insert vertically out of `base_core`'s keyed `16°` YZ-wedge pocket to inspect the `2x` `3 × 24 mm` `98380A133` hardened stainless dowel pins. |
| **X-Ray Internals** | Highlights the internal wire harness down the hollow stainless shaft, the pivot-height flex loop, flat-roofed `+X` switch wire tunnel, transverse `7618K614` Euro strip, and transverse on-edge Raspberry Pi Pico with `pico_keeper.stl`. |

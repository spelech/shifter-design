# Zero-Machining Bill of Materials (Sequential Sim Shifter)

Designed to bolt **directly on top of a 40 mm wide, 1-slot Sim-Lab GT1 shifter arm** using off-the-shelf 40-series aluminum framing plates (no metal cutting, drilling, or tapping) and standard Amazon/McMaster-Carr hardware.

---

## 1. Metal Structural Core (Zero Machining)

| Qty | Component | Spec / Reference | Source | Notes |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **40-Series 4-Hole Flat Plate** | `160 × 39.8 × 6.0 mm`, `4 × Ø8.3 mm` @ `40 mm` pitch (`80/20 #40-4305` / McMaster 40-series flat joining bar) | McMaster / Amazon / 8020.net | Sits metal-on-metal on the Sim-Lab arm inside the base pocket; end holes (`Y = ±60 mm`) bolt straight to the top T-slot. |
| 2 | **40-Series 3-Hole Flat Plates** | `120 × 39.8 × 6.0 mm`, `3 × Ø8.3 mm` @ `40 mm` pitch (`80/20 #40-4306` / McMaster 40-series flat joining bar) | McMaster / Amazon / 8020.net | Bolt onto Left & Right walls (`Z = 44.1..83.9 mm`). Center hole holds the pivot axle; `±40 mm` holes carry M8 cross-bolts. |

---

## 2. Mechanical & Motion Hardware

| Qty | Component | Spec / Reference | Source | Notes |
| :---: | :--- | :--- | :--- | :--- |
| 2 | **Pivot Ball Bearings** | `608-2RS` (`8 × 22 × 7 mm`) sealed bearings | Amazon (10-pack) | Press into printed housing pockets, retained axially by the aluminum side plates. |
| 1 | **Pivot Axle Bolt** | `M8 × 80 mm` partial-thread DIN 912 socket bolt + M8 nyloc nut (or `8 mm` McMaster `90265A` shoulder bolt) | McMaster / Amazon | Smooth unthreaded shank rides inside both `608-2RS` inner races. |
| 2 | **Housing Cross-Bolts** | `M8 × 75–80 mm` socket head cap screws + M8 washers & nyloc nuts | McMaster / Amazon | Clamp the aluminum side plates through the housing at `Y = ±40 mm`. |
| 2 | **Rig T-Slot Mounting Bolts** | `M8 × 20 mm` socket head cap screws + M8 washers + 40-series M8 roll-in T-nuts | Sim-Lab spares / Amazon | Pass through top access chimneys at `Y = ±60 mm` into the Sim-Lab `40×80` top slot. |
| 2 | **Centering Die Springs** | ISO 10243 `16 mm OD × 8 mm ID × 32 mm` (Green = light, Blue = medium) | McMaster / Amazon | *(25 mm length also fits by adding a 7 mm printed spacer puck behind the spring.)* |
| 1 | **Ball-Nose Spring Plunger** | `M10 × 1.5` stainless ball plunger (~17–20 mm body, e.g. McMaster `84765A` / Amazon) + `1× M10` hex nut | McMaster / Amazon | Threads horizontally into the Right (`+X`) wall nut trap at `Y = 0, Z = 20 mm` for adjustable tactile snap. |
| 1 | **Shift Shaft** | `M10 × 1.5` threaded rod, `180–200 mm` length + `2× M10` jam nuts | McMaster / Amazon | Bottom jam nut locks inside the lever yoke slot; top jam nut retains the knob. |
| 1 | **Lockout Collar Return Spring** | Light compression spring (~`12–14 mm ID × 25–30 mm`, ~`1–2 N/mm`) + `1× M10` shaft collar | McMaster / Amazon | Internal to the lockout collar; returns the collar downward against the M10 shaft collar stop. |

---

## 3. Electronics & Fasteners

| Qty | Component | Spec / Reference | Source | Notes |
| :---: | :--- | :--- | :--- | :--- |
| 3 | **Roller Microswitches** | Omron `V-156-1C25` (or generic `27.8 × 15.9 × 10.3 mm`, `22.2 × 10.3 mm` hole pitch, `34 mm` roller lever) | Amazon (10-pack) | 2× on Left wall (`Downshift`, `Upshift`), 1× on Right wall (`Reverse`). |
| 1 | **Microcontroller** | Raspberry Pi Pico (or Pico 2 / RP2040 clone, `51 × 21 mm`) + Micro-USB cable | Already owned | Mounts in the front bay (`47 × 11.4 mm` standoffs) with `-X` USB cable exit. |
| 6 | **Switch Screws & Nuts** | `M3 × 16 mm` screws + `M3` hex nuts | Amazon assortment | Thread horizontally through side walls into outer M3 nut traps. |
| 4 | **Top Gate Screws** | `M4 × 16 mm` socket screws *(optional: M4 heat-set inserts)* | Amazon assortment | Clamp the Top Lockout Gate cover onto the housing corners. |
| 4 | **Pico Bay Lid Screws** | `M3 × 10 mm` screws | Amazon assortment | Fasten the front electronics bay lid (`Y = +67` and `Y = +100.5 mm`). |
| 4 | **Pico Mounting Screws** | `M2 × 6 mm` self-tapping screws | Amazon assortment | Fasten the Raspberry Pi Pico onto the printed bay standoffs. |

---

## 4. Recommended 3D Print Settings

* **Material:** **PETG** or **ASA/ABS** (PLA+ also works well since the metal side/base plates carry the high-stress loads).
* **Walls / Perimeters:** `5–6` perimeters (`≥ 2.4 mm` solid wall around bearing pockets and spring chambers).
* **Infill:** `40–50%` Gyroid.
* **Print Orientation:**
  * `housing`: Upright (`Z = 0` flat on the print bed). Horizontal M8/M3 holes already use teardrop profiles—no supports needed for holes.
  * `lever`: Lay flat on the side (`X` vertical) or upright with light tree supports under the side cam wings for maximum layer-line strength along the shaft axis.
  * `gate`, `collar`, `knob`, `lid`: Flat on their natural base faces (`Z` up), zero supports needed (except light bridge/collar interior if desired).

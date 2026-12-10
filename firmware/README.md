# Sequential Sim Shifter — Raspberry Pi Pico (RP2040) USB HID Firmware

Zero-lag **1000 Hz** (`bInterval = 1 ms`) USB HID Gamepad firmware built directly on the official Raspberry Pi **Pico SDK + TinyUSB** stack (`C11`), compiled to [`firmware/prebuilt/shifter_pico.uf2`](prebuilt/shifter_pico.uf2).

---

## 1. Electrical Pinout (`-X` Edge, Pins `3–8`)

The Pi Pico mounts horizontally components-up directly on `base_tray`'s centered front (`+Y`) snap-cradle (`Z = 14.0–15.0 mm`) so the Micro-USB cable exits forward toward the wheelbase/PC (`Y = +140.55 mm`, strain-relieved directly to `base_tray`), while **all active GPIO pigtails (`Pins 3–8`) loop smoothly on `base_tray` (`R ≥ 5.9 mm`) into the beside-Pico `+X` `2 × 3` `8904T11` Wago bank** (leaving `case_sleeve` a `100%` passive, wire-free lift-off cover):

| Wire / Function | Pico Pin | GPIO | Electrical Behavior |
| :--- | :---: | :---: | :--- |
| **Common Ground** (`8904T11` bus) | Pin `3` or `8` | `GND` | Common return for all switches + LED cathode (`LED-`) |
| **Shift Up (`+`, Pull Back)** | Pin `4` | `GP2` | Internal pull-up (`INPUT_PULLUP`), pulls LOW via rear `7779K62` NO/COM |
| **Shift Down (`-`, Push Forward)** | Pin `5` | `GP3` | Internal pull-up (`INPUT_PULLUP`), pulls LOW via front `7779K62` NO/COM |
| **Top Handle Momentary Button** | Pin `6` | `GP4` | Internal pull-up (`INPUT_PULLUP`), pulls LOW via `19 mm` / `24 mm` button |
| **Top Button Ring LED (`LED+`)** | Pin `7` | `GP5` | PWM feedback (`20%` idle glow, `100%` `80 ms` flash per shift, rapid blink before `BOOTSEL`); requires appropriate current-limiting resistor if LED lacks an internal resistor |

---

## 2. Firmware Features (`shifter_logic.c` / `main.c`)

- **Native 1000 Hz USB HID Gamepad:** Appears plug-and-play as `Sim Shifter RP2040 (1000Hz)` (`Buttons 1–3`) in Windows `joy.cpl`, iRacing, Assetto Corsa, EA WRC / DiRT Rally, Euro/American Truck Simulator, and Linux `evtest`/`jstest` — **no drivers required**.
- **Asymmetric Hardware Debounce:** `3 ms` press confirmation for instant actuation + `25 ms` paddle release blanking (`18 ms` top button) to prevent double-shifts during hard detent snap-back.
- **Hands-Free Software `BOOTSEL` Chord:** Hold **`Shift Up` (Pull Back) + `Top Button`** simultaneously for **`5.0 seconds`** (`LED` blinks rapidly after `2.5 s` as a warning) to reboot straight into `RPI-RP2` USB bootloader mode without removing `case_sleeve`.
- **Hardware Pinhole Fallback:** A `Ø3.5 mm` top-deck pinhole at `(X = -3.50 mm, Y = +125.00 mm)` provides a straight vertical sightline down onto the base-mounted Pico's physical `BOOTSEL` switch with a long `1.5 mm` hex key or stiff rod, or simply lift the wire-free `case_sleeve` straight off.

---

## 3. Flashing & Building from Source

### Option A — Drag-and-Drop Prebuilt `.UF2` (30 Seconds)
1. Hold `BOOTSEL` (directly on the open `base_tray`, via the `Ø3.5 mm` top pinhole, or via the 5-second `Shift Up + Top Button` chord if upgrading).
2. Plug any standard straight or `90°` **Micro-USB** cable into `base_tray`'s exposed front port (`Y = +140.55 mm, Z = 16.26 mm`).
3. Drag [`prebuilt/shifter_pico.uf2`](prebuilt/shifter_pico.uf2) onto the `RPI-RP2` USB drive.

### Option B — Build from Source (`Pico SDK 2.1.1`)
```bash
# Host unit tests (debounce, snap-back rejection, 5s BOOTSEL chord)
gcc -std=c11 -Wall -Wextra -Werror firmware/shifter_logic.c firmware/tests/test_shifter_logic.c -o /tmp/test_shifter_logic && /tmp/test_shifter_logic

# Cross-compile RP2040 .uf2 binary
cmake -S firmware -B firmware/build -G Ninja -DPICO_BOARD=pico
cmake --build firmware/build -j4
```

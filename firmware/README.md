# Sequential Sim Shifter — Raspberry Pi Pico (RP2040) USB HID Firmware

Zero-lag **1000 Hz** (`bInterval = 1 ms`) USB HID Gamepad firmware built directly on the official Raspberry Pi **Pico SDK + TinyUSB** stack (`C11`), compiled to [`firmware/prebuilt/shifter_pico.uf2`](prebuilt/shifter_pico.uf2).

---

## 1. Electrical Pinout (`Top Edge Pins 21–40` + `Pin 40 VBUS 5V` → Transverse `7618K614` Euro Strip)

The Pi Pico mounts **transversely on-edge** inside [`base_electronics.stl`](../cad/stl/base_electronics.stl) (`Y = 126.5 mm, Z = 10.5–31.5 mm`) with the straight Micro-USB cable exiting the **side port** (outward toward the Skadis board when the shifter is mounted with the electronics bay on the upshift/seat side). **All `6` active pads (`Pins 21, 23, 24, 27, 33, 34`) plus `Pin 40 (VBUS 5 V)` sit right along the top accessible edge (`Z = 29.89 mm`)** in strictly monotonic order with zero wire crossings into the transverse bolt-down `7618K614` `6`-circuit Touch-Safe Euro Terminal Strip:

| Wire / Function | Pico Pin | GPIO | Euro Strip Pole (`7618K614`) | Electrical Behavior |
| :--- | :---: | :---: | :---: | :--- |
| **Top Button LED (`LED+`) — Mode A (`3.3 V` PWM)** | Pin `21` | `GP16` | Pole `0` (`X = +20 mm`) | `8 mA` PWM feedback (`20%` idle glow, `100%` `80 ms` flash per shift, rapid blink before `BOOTSEL`); add a `220–330 Ω` (`1/4 W`) inline resistor for bare unresisted LEDs |
| **Top Button LED (`LED+`) — Mode B (`5 V` Always-On)** | Pin `40` | `VBUS` | Pole `0` (`X = +20 mm`) | Full-brightness `5 V` rail right on the top edge — ideal for `5 V` internally-resisted `24 mm` illuminated arcade pushbuttons (`2.8 mm / .110"` spade lugs) |
| **Button Common Ground** (`COM + LED-`) | Pin `23` | `GND` | Pole `1` (`X = +12 mm`) | Dedicated `2`-wire `22 AWG` button ground clamp (`0` Y-splices) |
| **Top Handle Momentary Button** | Pin `24` | `GP18` | Pole `2` (`X = +4 mm`) | Internal pull-up (`INPUT_PULLUP`), pulls LOW via `19 mm` / `24 mm` button |
| **Shift Up (`+`, Pull Back)** | Pin `27` | `GP21` | Pole `3` (`X = -4 mm`) | Internal pull-up (`INPUT_PULLUP`), pulls LOW via near-bay `7779K62` NO/COM |
| **Switch Common Ground** (`Near + Far COM`) | Pin `33` | `GND` | Pole `4` (`X = -12 mm`) | Dedicated `2`-wire `22 AWG` switch ground clamp (`0` Y-splices) |
| **Shift Down (`-`, Push Forward)** | Pin `34` | `GP28` | Pole `5` (`X = -20 mm`) | Internal pull-up (`INPUT_PULLUP`), pulls LOW via far-side `7779K62` NO/COM |

---

## 2. Firmware Features (`shifter_logic.c` / `main.c`)

- **Native 1000 Hz 4-Button USB HID Gamepad:** Appears plug-and-play as `Sim Shifter RP2040 (1000Hz)` (`Buttons 1–4`: `Btn 1 = Shift Up`, `Btn 2 = Shift Down`, `Btn 3 = Top Button Neutral Tap on clean release`, `Btn 4 = Top Button + Shift Down Reverse Chord` with `down_used_in_reverse` latch suppressing any spurious `Btn 2` / `Btn 3` pulse on release!) in Windows `joy.cpl`, iRacing, Assetto Corsa, EA WRC / DiRT Rally, Euro/American Truck Simulator, and Linux `evtest`/`jstest` — **no drivers required**.
- **Asymmetric Hardware Debounce:** `3 ms` press confirmation for instant actuation + `25 ms` paddle release blanking (`18 ms` top button) to prevent double-shifts during hard detent snap-back.
- **Hands-Free Software `BOOTSEL` Chord:** Hold **`Shift Up` (Pull Back) + `Top Button`** simultaneously for **`5.0 seconds`** (`LED` blinks rapidly after `2.5 s` as a warning) to reboot straight into `RPI-RP2` USB bootloader mode without removing the slide-in clamshell.
- **Direct Bench `BOOTSEL` Access:** Because `case_front` is `100%` wire-free and slides straight off `+Y` without removing the knob (just unplug the `-X` side Micro-USB cable first), sliding `case_front` off gives unobstructed finger access to the on-edge Pico's inward-facing `BOOTSEL` button (`X = -13.15 mm, Y = +124.75 mm, Z = +17.50 mm`).

---

## 3. Flashing & Building from Source

### Option A — Drag-and-Drop Prebuilt `.UF2` (30 Seconds)
1. Hold `BOOTSEL` (directly on the open `base_electronics` tray with `case_front` slid off `+Y`, or via the 5-second `Shift Up + Top Button` chord if upgrading).
2. Plug a standard **straight Micro-USB** cable into `base_electronics`'s exposed `-X` side port (`X = -26.45 mm` plug lip, `Y = +124.74 mm, Z = 21.00 mm`).
3. Drag [`prebuilt/shifter_pico.uf2`](prebuilt/shifter_pico.uf2) onto the `RPI-RP2` USB drive.

### Option B — Build from Source (`Pico SDK 2.1.1`)
```bash
# Host unit tests (debounce, snap-back rejection, 5s BOOTSEL chord)
gcc -std=c11 -Wall -Wextra -Werror firmware/shifter_logic.c firmware/tests/test_shifter_logic.c -o /tmp/test_shifter_logic && /tmp/test_shifter_logic

# Cross-compile RP2040 .uf2 binary
cmake -S firmware -B firmware/build -G Ninja -DPICO_BOARD=pico
cmake --build firmware/build -j4
```

# Sequential Sim Shifter — Raspberry Pi Pico (RP2040) USB HID Firmware

Zero-lag **1000 Hz** (`bInterval = 1 ms`) USB HID Gamepad firmware built directly on the official Raspberry Pi **Pico SDK + TinyUSB** stack (`C11`), compiled to [`firmware/prebuilt/shifter_pico.uf2`](prebuilt/shifter_pico.uf2).

---

## 1. Electrical Pinout (`Top Edge Pins 3–8` + Optional `Pin 40 VBUS 5V` → Bolt-Down `7618K614` Euro Strip)

The Pi Pico mounts **on-edge pointing forward (`+Y`)** inside [`base_electronics.stl`](../cad/stl/base_electronics.stl)'s `-X` vertical card-slot cradle (`X = -20.0 mm, Z = 10.5–31.5 mm`) so the straight Micro-USB cable exits forward toward the wheelbase/PC (`Y = +137.75 mm` plug lip), while **all `6` active pads (`Pins 3–8`) sit right along the top accessible edge (`Z = 29.89 mm`) and jumper straight across `-X → +X` into the `-X` side of the `90°`-rotated bolt-down `7618K614` `6`-circuit Touch-Safe Euro Terminal Strip** (leaving the 2-piece slide-in bolted clamshell `case_rear` / `case_front` a `100%` passive, wire-free cover). A dedicated front `+X` solder-wire relief notch on `base_electronics.stl` also exposes **`Pin 40 (VBUS 5 V)`** (`Z = 12.11 mm`) for full-brightness `5 V` illuminated arcade buttons:

| Wire / Function | Pico Pin | GPIO | Euro Strip Pole (`7618K614`) | Electrical Behavior |
| :--- | :---: | :---: | :---: | :--- |
| **Switch Common Ground** (`Front + Rear COM`) | Pin `3` | `GND` | Pole `4` (`Y = 127.6 mm`) | Dedicated `2`-wire `22 AWG` switch ground clamp (`0` Y-splices) |
| **Shift Up (`+`, Pull Back)** | Pin `4` | `GP2` | Pole `5` (`Y = 135.6 mm`) | Internal pull-up (`INPUT_PULLUP`), pulls LOW via rear `7779K62` NO/COM |
| **Shift Down (`-`, Push Forward)** | Pin `5` | `GP3` | Pole `3` (`Y = 119.6 mm`) | Internal pull-up (`INPUT_PULLUP`), pulls LOW via front `7779K62` NO/COM |
| **Top Handle Momentary Button** | Pin `6` | `GP4` | Pole `2` (`Y = 111.6 mm`) | Internal pull-up (`INPUT_PULLUP`), pulls LOW via `19 mm` / `24 mm` button |
| **Top Button LED (`LED+`) — Mode A (`3.3 V` PWM)** | Pin `7` | `GP5` | Pole `0` (`Y = 95.6 mm`) | `8 mA` PWM feedback (`20%` idle glow, `100%` `80 ms` flash per shift, rapid blink before `BOOTSEL`); safe for `5 V` internally-resisted LEDs (dimmer glow), add a `220–330 Ω` (`1/4 W`) inline resistor for bare unresisted LEDs |
| **Top Button LED (`LED+`) — Mode B (`5 V` Always-On)** | Pin `40` | `VBUS` | Pole `0` (`Y = 95.6 mm`) | Full-brightness `5 V` rail via `base_electronics` front relief notch — ideal for `5 V` internally-resisted `24 mm` illuminated arcade pushbuttons (`2.8 mm / .110"` spade lugs) |
| **Button Common Ground** (`COM + LED-`) | Pin `8` | `GND` | Pole `1` (`Y = 103.6 mm`) | Dedicated `2`-wire `22 AWG` button ground clamp (`0` Y-splices) |

---

## 2. Firmware Features (`shifter_logic.c` / `main.c`)

- **Native 1000 Hz 4-Button USB HID Gamepad:** Appears plug-and-play as `Sim Shifter RP2040 (1000Hz)` (`Buttons 1–4`: `Btn 1 = Shift Up`, `Btn 2 = Shift Down`, `Btn 3 = Top Button Neutral Tap on clean release`, `Btn 4 = Top Button + Shift Down Reverse Chord` with `down_used_in_reverse` latch suppressing any spurious `Btn 2` / `Btn 3` pulse on release!) in Windows `joy.cpl`, iRacing, Assetto Corsa, EA WRC / DiRT Rally, Euro/American Truck Simulator, and Linux `evtest`/`jstest` — **no drivers required**.
- **Asymmetric Hardware Debounce:** `3 ms` press confirmation for instant actuation + `25 ms` paddle release blanking (`18 ms` top button) to prevent double-shifts during hard detent snap-back.
- **Hands-Free Software `BOOTSEL` Chord:** Hold **`Shift Up` (Pull Back) + `Top Button`** simultaneously for **`5.0 seconds`** (`LED` blinks rapidly after `2.5 s` as a warning) to reboot straight into `RPI-RP2` USB bootloader mode without removing the slide-in clamshell.
- **Direct Bench `BOOTSEL` Access:** Because `case_front` is `100%` wire-free and slides straight off `+Y` without unplugging USB or removing the knob, sliding `case_front` off gives unobstructed finger access to the on-edge Pico's inward-facing `BOOTSEL` button (`X = -17.0 mm, Y = +125.8 mm, Z = +24.5 mm`).

---

## 3. Flashing & Building from Source

### Option A — Drag-and-Drop Prebuilt `.UF2` (30 Seconds)
1. Hold `BOOTSEL` (directly on the open `base_electronics` tray with `case_front` slid off `+Y`, or via the 5-second `Shift Up + Top Button` chord if upgrading).
2. Plug a standard **straight Micro-USB** cable into `base_electronics`'s exposed front `-X` port (`X = -18.24 mm, Y = +137.75 mm` plug lip, `Z = 21.00 mm`).
3. Drag [`prebuilt/shifter_pico.uf2`](prebuilt/shifter_pico.uf2) onto the `RPI-RP2` USB drive.

### Option B — Build from Source (`Pico SDK 2.1.1`)
```bash
# Host unit tests (debounce, snap-back rejection, 5s BOOTSEL chord)
gcc -std=c11 -Wall -Wextra -Werror firmware/shifter_logic.c firmware/tests/test_shifter_logic.c -o /tmp/test_shifter_logic && /tmp/test_shifter_logic

# Cross-compile RP2040 .uf2 binary
cmake -S firmware -B firmware/build -G Ninja -DPICO_BOARD=pico
cmake --build firmware/build -j4
```

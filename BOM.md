# McMaster-Carr Copy-Paste Order Pad & BOM — Sequential Sim Shifter v5.4

Ready to paste straight into **`https://www.mcmaster.com/orders/`** → click **`"Paste part numbers and quantities"`** → paste → press **`Tab` then `Enter`** (avoids McMaster's sticky bottom footer overlapping the `Add` button!).

---

## 1. Copy-Paste Block A: MUST-HAVE McMaster-Carr Items (`6` Lines)

*(Specialty engineered parts that Home Depot / Ace Hardware do NOT carry — remember **`2× 5537T951` already include `8× M8×16` screws + `8×` drop-in `M8` T-nuts FREE** in the box!)*

```text
5537T951 2
47065T259 1
8686A24 1
9573K32 2
7779K62 2
4830K141 1
```

---

## 2. Copy-Paste Block B: OPTIONAL McMaster-Carr Add-Ons (Pick Any or Paste All)

*(Tuning springs, `#10` Grade-8 detent washers, `19 mm` flush stainless top button, and exact SAE socket screws/nuts if you want a 1-box build without stopping by Home Depot/Ace — except grab `2×` loose `5/8"-11` hex jam nuts locally for `$0.65` ea instead of a McMaster bulk pack!)*

```text
9584K32 2
98023A011 1
6023T13 1
91251A552 1
91255A542 1
91831A029 1
92196A113 1
92196A112 1
92196A110 1
91841A005 1
90126A029 1
```

### Combined All-in-One Copy-Paste Block (Must-Have + All Optional Lines Together)

```text
5537T951 2
47065T259 1
8686A24 1
9573K32 2
9584K32 2
7779K62 2
4830K141 1
98023A011 1
6023T13 1
91251A552 1
91255A542 1
91831A029 1
92196A113 1
92196A112 1
92196A110 1
91841A005 1
90126A029 1
```

---

## 3. Line-by-Line Reference Key (Must-Have & Optional McMaster SKUs)

| Group | Qty | Exact McMaster SKU | Verified Specification | Role in `v5.4` Assembly |
| :---: | :---: | :---: | :--- | :--- |
| **MUST** | `2` | **`5537T951`** | `40 mm` Framing **4-Hole Straight Bracket**, `156 × 36 × 6 mm`, Silver Anodized *(includes `8× M8×16` screws + `8×` drop-in `M8` T-nuts FREE!)* | Symmetric `52.0 mm` outer metal walls + all `6` Sim-Lab `M8` rig mounts. |
| **MUST** | `1` | **`47065T259`** | `10 Series` **4-Hole Anodized Aluminum Joining Plate**, `1" W × 4" L × 3/16" T` (`25.4 × 101.6 × 4.76 mm`, `Ø0.281"` holes) | Full-span horizontal anodized spring & switch-striker spine inside `lever_core` (`0` drilling, `1` plate!). |
| **MUST** | `1` | **`8686A24`** | **`5/8"-11` Heavy Ball-Nose Spring Plunger**, `316` SS, `0.98"` Body, **`Ø3/8"` Ball**, **`7 → 50 lbf`** | Threads into `lever_core` (`R = 56 mm`) for `0°` lock + `±12.94°` steel shift `"CLACK!"`. |
| **MUST** | `2` | **`9573K32`** | Chrome-Silicon Die Spring, **`3/4"` Hole × `1-1/2"` Long**, Blue Medium (**`200 lb/in`**) | Default GT3/Rally vertical return springs (`~15 lbf` feel, `2.3×` auto-return SF). |
| **MUST** | `2` | **`7779K62`** | Miniature **Roller-Lever** SPDT Snap-Action Switch (`OP = 20.7 mm`) | Transverse `SW_UP` & `SW_DOWN` (`±12.15°` click, `+X` raceway terminals). |
| **MUST** | `1` | **`4830K141`** | **`1/4" NPT × 6"`** Standard-Wall (`Sched 40`) Seamless `304/304L` SS Pipe Nipple (`Ø13.72 mm` OD × **`Ø9.25 mm` ID**) | Uncut hollow shift stick + internal `20–22 AWG` wire conduit (`threads directly into knob & lever_core!`). |
| **OPT** | `2` | **`9584K32`** | Chrome-Silicon Die Spring, **`3/4"` Hole × `1-1/2"` Long**, Red Heavy (**`310 lb/in`**) | Heavy cup-car / rally return spring upgrade (`~24 lbf` feel, `3.5×` return SF). |
| **OPT** | `1` | **`98023A011`** | **`#10` SAE Grade-8 Thru-Hardened Washers** (`7/32"` ID × `1/2"` OD × `0.065"` T, Pack of 100) | `3×` seated in curved `R = 56 mm` cassette *(or grab `3×` `#10 SAE` Grade-8 washers at Ace/HD)*. |
| **OPT** | `1` | **`6023T13`** | **`19 mm` (`M19 × 1.0`) IP67 Flush Stainless Momentary Pushbutton** | Top-of-knob Alt button *(skip if using `12/16/19 mm` shop buttons via `btn_mount_d`)*. |
| **OPT** | `1` | **`91251A552`** | `1/4"-20 × 2-1/2"` Alloy Steel Socket Head Cap Screws (Pack) | Continuous double-shear Main Pivot Axle (`Z = 60.0 mm`). |
| **OPT** | `1` | **`91255A542`** | `1/4"-20 × 1"` Alloy Steel Button Head Hex Screws (Pack) | `2×` clamp `47065T259` anodized spine into `lever_core` at `Y = ±38.1 mm`. |
| **OPT** | `1` | **`91831A029`** | `1/4"-20` `18-8` Stainless Nylon-Insert Locknuts (Pack) | Locks Main Pivot axle (`1×`) + `47065T259` spine bolts (`2×`). |
| **OPT** | `1` | **`92196A113`** | `#4-40 × 3/4"` `18-8` Stainless Socket Head Cap Screws (Pack) | `4×` clamp flat `gate` bridge + `1×` `lever_core` shaft anti-spin pinch clamp. |
| **OPT** | `1` | **`92196A112`** | `#4-40 × 5/8"` `18-8` Stainless Socket Head Cap Screws (Pack) | `4×` mount `SW_UP` & `SW_DOWN`. |
| **OPT** | `1` | **`92196A110`** | `#4-40 × 1/2"` `18-8` Stainless Socket Head Cap Screws (Pack) | `4×` mount `pico_mount` to `base_tray`. |
| **OPT** | `1` | **`91841A005`** | `#4-40` `18-8` Stainless Hex Nuts (Pack of 100) | Captive nut slots in `base_tray`, `gate` tie-posts, & `lever_core` pinch ear. |
| **OPT** | `1` | **`90126A029`** | `5/16"` SAE Steel Flat Washers (Pack) | `6×` under the free `M8 × 16` Sim-Lab rig bolts (`exact 8.4 mm slot depth`). |

*(Local Home Depot / Ace Bin Item: **`2× 5/8"-11` Grade-8 Hex Jam Nuts** [`~$0.65 ea`] for mounting & locking the `8686A24` ball plunger!)*

---

## 4. `v5.4` Zero-Collision `+X` Side-Corridor Wire Loop Verification

* **Why `v5.3` Had a Shift-Throw Wire Violation:** Exiting the button wires along `X = 0` placed the rear loop directly in the vertical sweep plane of `lever_core`'s rear rocker arm (`X = -8..+8 mm`), which bent/clipped the loop at `±13.4°`.
* **How `v5.4` Eliminates It `100%`:**
  1. Inside `lever_core`, the `Ø7.6 → Ø6.6 mm` smooth internal conduit curves diagonally above the `1/4"-20` pivot axle (`+1.85 mm` solid wall) out to a **`+X` pivot-height wire shoulder at `(X = +16.0 mm, Y = -18.5 mm, Z = 60.0 mm)`** (`with built-in zip-tie saddle`).
  2. That **`X = +16.0 mm` corridor** sits **`+3.30 mm` outboard** of the `47065T259` `1" × 4"` aluminum spine (`X = ±12.70 mm`), **`+8.00 mm` outboard** of `lever_core`'s rear beam (`X = ±8.00 mm`), and **`+2.80 mm` inboard** of the slimmed `X = +18.80 mm` gate tie post!
  3. Across the full `±13.40°` shift stroke, the `46.5 mm` open-air span (`Y = -18.5 → -65.0 mm`) flexes vertically by only **`±4.2 mm` (`< 5°` gentle bend)** in completely unobstructed air—**zero lever contact at any angle!**

#!/usr/bin/env python3
"""Export and manifold-verify the 4 individual pre-flight fit-ticket STLs + 1 combined plate STL."""
from __future__ import annotations

import subprocess
from pathlib import Path

from cad.build_colored_assembly import check_manifold

CAD_DIR = Path(__file__).resolve().parent
FIT_SCAD = CAD_DIR / "fit_tickets.scad"
OUT_DIR = CAD_DIR / "stl" / "fit_tickets"

TICKETS = [
    "ticket_a_pico_wago_sleeve",
    "ticket_b_lever_core_hub",
    "ticket_c_knob_24mm_arcade",
    "ticket_d_switch_flag_bay",
    "all_plate",
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name in TICKETS:
        out_stl = OUT_DIR / f"{name}.stl"
        res = subprocess.run(
            [
                "openscad",
                "--export-format",
                "binstl",
                "-D",
                "$fn=48",
                "-D",
                f'ticket_select="{name}"',
                "-o",
                str(out_stl),
                str(FIT_SCAD),
            ],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0 or not out_stl.exists():
            raise RuntimeError(f"OpenSCAD failed on fit ticket {name}:\n{res.stderr}\n{res.stdout}")
        nt, bad = check_manifold(out_stl)
        if bad != 0:
            raise AssertionError(f"Fit ticket {out_stl.name} has {bad} non-manifold edges!")
        print(f"FitTicket {out_stl.name:32s}: {nt:6d} tris | non-manifold edges: {bad}")


if __name__ == "__main__":
    main()

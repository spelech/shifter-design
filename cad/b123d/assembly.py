"""Native build123d multi-part B-Rep assembly with kinematic articulation and STEP export."""
from __future__ import annotations

import argparse
from pathlib import Path

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import STEP_OUT_DIR, export_step_and_stl
from cad.b123d.part_base_modular import (
    build_base_core,
    build_base_core_center,
    build_base_core_front,
    build_base_core_rear,
    build_base_electronics,
    build_switch_cartridge,
)
from cad.b123d.part_base_tray import build_base_tray
from cad.b123d.part_case import build_case_front, build_case_rear
from cad.b123d.part_detent_insert import build_detent_insert
from cad.b123d.part_knobs import build_knob, build_knob_24mm_arcade
from cad.b123d.part_lever import build_lever_core
from cad.b123d.vendor import (
    vendor_bearings,
    vendor_couplings,
    vendor_detent_washers,
    vendor_pico,
    vendor_pillars,
    vendor_pivot_bolt,
    vendor_plunger_and_jam_nut,
    vendor_spring_pins,
    vendor_stick,
    vendor_switches,
    vendor_yoke,
)


def pivot_rotation(angle_deg: float) -> bd.Location:
    """Exact revolute-joint transform around the main pivot axis (Y=0, Z=60.0 mm)."""
    return bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(-angle_deg, 0, 0) * bd.Pos(0.0, 0.0, -P.PIVOT_Z)


def build_moving_subassembly(angle_deg: float = 0.0, dual_nut: bool = False) -> bd.Compound:
    """Articulated moving lever group (printed lever_core + knob + native McMaster STEP hardware)."""
    children = [
        build_lever_core(),
        build_knob(),
        vendor_yoke(),
        vendor_couplings(),
        vendor_stick(),
        vendor_bearings(),
        vendor_plunger_and_jam_nut(dual_nut=dual_nut),
    ]
    sub = bd.Compound(label="Moving_Lever_Group", children=children)
    if abs(angle_deg) > 1e-9:
        sub = sub.moved(pivot_rotation(angle_deg))
    return sub


def build_static_subassembly() -> bd.Compound:
    """Complete static assembly (modular printed base + clamshell + detent + native vendor STEP hardware)."""
    tray = build_base_tray()
    core = build_base_core(tray)
    children = [
        build_base_core_rear(core),
        build_base_core_center(core),
        build_base_core_front(core),
        build_base_electronics(),
        build_switch_cartridge(1.0, for_print=False, base_tray=tray),
        build_switch_cartridge(-1.0, for_print=False, base_tray=tray),
        build_detent_insert(),
        build_case_rear(),
        build_case_front(),
        vendor_pillars(),
        vendor_detent_washers(),
        vendor_spring_pins(),
        vendor_pivot_bolt(),
        vendor_switches(),
        vendor_pico(),
    ]
    return bd.Compound(label="Static_Chassis_Group", children=children)


def build_assembly(angle_deg: float = 0.0, dual_nut: bool = False) -> bd.Compound:
    """Full native OpenCASCADE B-Rep assembly at the specified lever throw angle."""
    return bd.Compound(
        label="Sequential_Sim_Shifter_B123D",
        children=[
            build_static_subassembly(),
            build_moving_subassembly(angle_deg=angle_deg, dual_nut=dual_nut),
        ],
    )


def export_all_parts(out_dir: Path = STEP_OUT_DIR) -> list[Path]:
    """Export all 14 build123d printed parts to native ISO-10303-21 STEP."""
    tray = build_base_tray()
    core = build_base_core(tray)
    parts: list[tuple[str, bd.Solid]] = [
        ("base_tray", tray),
        ("base_core", core),
        ("base_core_rear", build_base_core_rear(core)),
        ("base_core_center", build_base_core_center(core)),
        ("base_core_front", build_base_core_front(core)),
        ("base_electronics", build_base_electronics()),
        ("switch_cartridge_front", build_switch_cartridge(1.0, for_print=True, base_tray=tray)),
        ("switch_cartridge_rear", build_switch_cartridge(-1.0, for_print=True, base_tray=tray)),
        ("detent_insert", build_detent_insert()),
        ("lever_core", build_lever_core()),
        ("case_rear", build_case_rear()),
        ("case_front", build_case_front()),
        ("knob", build_knob()),
        ("knob_24mm_arcade", build_knob_24mm_arcade()),
    ]
    written: list[Path] = []
    for stem, part in parts:
        step_p, _ = export_step_and_stl(part, stem, step_dir=out_dir)
        print(f"Exported {step_p} | valid={part.is_valid} | vol={part.volume:.1f} mm^3")
        written.append(step_p)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Build & export native build123d STEP parts and assembly.")
    parser.add_argument("--angle", type=float, default=0.0, help="Lever throw angle in degrees (default: 0.0).")
    parser.add_argument("--assembly", action="store_true", help="Also export the full multi-part STEP assembly.")
    args = parser.parse_args()

    export_all_parts()
    if args.assembly:
        asm = build_assembly(angle_deg=args.angle)
        step_p, _ = export_step_and_stl(asm, f"sequential_shifter_b123d_a{args.angle:+.1f}")
        print(f"Exported full B-Rep assembly: {step_p}")


if __name__ == "__main__":
    main()

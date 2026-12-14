"""Native build123d multi-part B-Rep assembly driven by RigidJoint & RevoluteJoint mates."""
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
from cad.b123d.part_base_common import build_base_mechanical_blank
from cad.b123d.part_case import build_case_front, build_case_rear
from cad.b123d.part_detent_insert import build_detent_insert
from cad.b123d.part_knobs import build_knob, build_knob_24mm_arcade
from cad.b123d.part_lever import build_lever_core
from cad.b123d.part_tpu import build_tpu_spring_shims_85a, build_tpu_stop_caps_95a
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


def build_assembly(
    angle_deg: float = 0.0,
    open_deg: float = 0.0,
    dual_nut: bool = False,
) -> bd.Compound:
    """Full native OpenCASCADE B-Rep assembly mated via RigidJoint & RevoluteJoint.

    - `base_core.joints["detent_pocket"]` -> `detent_insert.joints["mount_seat"]`
    - `base_core.joints["main_pivot"]` -> `lever_core(local=True).joints["pivot"]` (`angle=-angle_deg`)
    - `lever_core.joints["upper_coupling_seat"]` -> `knob(local=True).joints["coupling_seat"]`
    - `base_core.joints["rear_hinge"]` -> `case_rear(local=True).joints["hinge"]` (`angle=+open_deg`)
    - `base_electronics.joints["front_hinge"]` -> `case_front(local=True).joints["hinge"]` (`angle=-open_deg`)
    """
    blank = build_base_mechanical_blank()
    core = build_base_core(blank)
    elec = build_base_electronics()
    detent = build_detent_insert()
    lever = build_lever_core(local=True)
    knob = build_knob(local=True)
    case_r = build_case_rear(local=True)
    case_f = build_case_front(local=True)

    # Mate printed sub-assemblies via real build123d kinematic joints
    core.joints["detent_pocket"].attach(detent.joints["mount_seat"])
    core.joints["main_pivot"].attach(lever.joints["pivot"], angle=-angle_deg)
    lever.joints["upper_coupling_seat"].attach(knob.joints["coupling_seat"])
    core.joints["rear_hinge"].attach(case_r.joints["hinge"], angle=open_deg)
    elec.joints["front_hinge"].attach(case_f.joints["hinge"], angle=-open_deg)

    static_children = [
        build_base_core_rear(core),
        build_base_core_center(core),
        build_base_core_front(core),
        elec,
        build_switch_cartridge(1.0, for_print=False, mech_blank=blank),
        build_switch_cartridge(-1.0, for_print=False, mech_blank=blank),
        detent,
        case_r,
        case_f,
        vendor_pillars(),
        vendor_detent_washers(),
        vendor_spring_pins(),
        vendor_pivot_bolt(),
        vendor_switches(),
        vendor_pico(),
    ]

    moving_ots = bd.Compound(
        label="Moving_OTS_Hardware",
        children=[
            vendor_yoke(),
            vendor_couplings(),
            vendor_stick(),
            vendor_bearings(),
            vendor_plunger_and_jam_nut(dual_nut=dual_nut),
        ],
    )
    if abs(angle_deg) > 1e-9:
        moving_ots = moving_ots.moved(pivot_rotation(angle_deg))

    return bd.Compound(
        label="Sequential_Sim_Shifter_B123D",
        children=[
            bd.Compound(label="Static_Chassis_Group", children=static_children),
            bd.Compound(label="Moving_Lever_Group", children=[lever, knob, moving_ots]),
        ],
    )


def build_all_printable_parts() -> list[tuple[str, bd.Shape]]:
    """Build all 15 v8.0 printable parts (13 rigid CF-PLA + 2 optional TPU)."""
    blank = build_base_mechanical_blank()
    core = build_base_core(blank)
    return [
        ("base_core", core),
        ("base_core_rear", build_base_core_rear(core)),
        ("base_core_center", build_base_core_center(core)),
        ("base_core_front", build_base_core_front(core)),
        ("base_electronics", build_base_electronics()),
        ("switch_cartridge_front", build_switch_cartridge(1.0, for_print=True, mech_blank=blank)),
        ("switch_cartridge_rear", build_switch_cartridge(-1.0, for_print=True, mech_blank=blank)),
        ("detent_insert", build_detent_insert()),
        ("lever_core", build_lever_core()),
        ("case_rear", build_case_rear()),
        ("case_front", build_case_front()),
        ("knob", build_knob()),
        ("knob_24mm_arcade", build_knob_24mm_arcade()),
        ("tpu_stop_caps_95a", build_tpu_stop_caps_95a()),
        ("tpu_spring_shims_85a", build_tpu_spring_shims_85a()),
    ]


def export_all_parts(out_dir: Path = STEP_OUT_DIR) -> list[Path]:
    """Export all 15 v8.0 build123d printed parts to native ISO-10303-21 STEP."""
    written: list[Path] = []
    for stem, part in build_all_printable_parts():
        step_p, _ = export_step_and_stl(part, stem, step_dir=out_dir)
        print(f"Exported {step_p} | valid={part.is_valid} | vol={part.volume:.1f} mm^3")
        written.append(step_p)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Build & export native build123d STEP parts and joint-mated assembly.")
    parser.add_argument("--angle", type=float, default=0.0, help="Lever throw angle in degrees (default: 0.0).")
    parser.add_argument("--open-deg", type=float, default=0.0, help="Clamshell hinge open angle in degrees (default: 0.0).")
    parser.add_argument("--assembly", action="store_true", help="Also export the full multi-part STEP assembly.")
    args = parser.parse_args()

    export_all_parts()
    if args.assembly:
        asm = build_assembly(angle_deg=args.angle, open_deg=args.open_deg)
        step_p, _ = export_step_and_stl(asm, f"sequential_shifter_b123d_a{args.angle:+.1f}_o{args.open_deg:.0f}")
        print(f"Exported full B-Rep assembly: {step_p}")


if __name__ == "__main__":
    main()

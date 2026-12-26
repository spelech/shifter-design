"""Native build123d multi-part B-Rep assembly driven by RigidJoint & RevoluteJoint mates."""
from __future__ import annotations

import argparse
from pathlib import Path

import build123d as bd

from cad.b123d import params as P
from cad.b123d.fasteners import build_all_metric_fasteners
from cad.b123d.helpers import STEP_OUT_DIR, export_step_and_stl
from cad.b123d.manifest import PART_TARGETS
from cad.b123d.part_base_common import build_base_mechanical_blank
from cad.b123d.part_base_modular import (
    build_base_core,
    build_base_electronics,
)
from cad.b123d.part_case import build_case_front, build_case_rear
from cad.b123d.part_detent_insert import build_detent_insert
from cad.b123d.part_knobs import build_knob_24mm_arcade
from cad.b123d.part_lever import build_lever_core
from cad.b123d.part_switch_cam import build_switch_cam_front, build_switch_cam_rear
from cad.b123d.part_switch_mount import build_pico_keeper, build_switch_mount_front, build_switch_mount_rear
from cad.b123d.registry import build_named_shape
from cad.b123d.vendor import (
    vendor_bearings,
    vendor_couplings,
    vendor_detent_washers,
    vendor_pico,
    vendor_pillars,
    vendor_plunger_and_jam_nut,
    vendor_spring_pins,
    vendor_stick,
    vendor_switches,
    vendor_yoke,
)
from cad.b123d.vendor_aux import (
    vendor_base_wires,
    vendor_bolts,
    vendor_euro_strip,
    vendor_pico_pigtails,
    vendor_return_springs,
    vendor_sloop_wires,
    vendor_tnuts,
    vendor_top_button,
    vendor_usb_cable,
    vendor_wire_harness,
    vendor_yoke_bolts,
)


def pivot_rotation(angle_deg: float) -> bd.Location:
    """Exact revolute-joint transform around the main pivot axis (Y=0, Z=60.0 mm)."""
    return bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(-angle_deg, 0, 0) * bd.Pos(0.0, 0.0, -P.PIVOT_Z)


def build_assembly(
    angle_deg: float = 0.0,
    open_deg: float = 0.0,
) -> bd.Compound:
    """Full native OpenCASCADE B-Rep assembly mated via RigidJoint, RevoluteJoint & LinearJoint.

    - `base_core.joints["detent_pocket"]` -> `detent_insert.joints["mount_seat"]`
    - `base_core.joints["main_pivot"]` -> `lever_core(local=True).joints["pivot"]` (`angle=-angle_deg`)
    - `lever_core.joints["upper_coupling_seat"]` -> `knob_24mm_arcade(local=True).joints["coupling_seat"]`
    - `base_core.joints["rear_slide"]` -> `case_rear(local=True).joints["slide_rail"]` (`position=slide_mm`)
    - `base_electronics.joints["front_slide"]` -> `case_front(local=True).joints["slide_rail"]` (`position=slide_mm`)
    """
    blank = build_base_mechanical_blank()
    core = build_base_core(blank)
    elec = build_base_electronics()
    detent = build_detent_insert()
    lever = build_lever_core(local=True)
    knob = build_knob_24mm_arcade(local=True)
    case_r = build_case_rear(local=True)
    case_f = build_case_front(local=True)

    # Mate printed sub-assemblies via real build123d kinematic joints (RevoluteJoint + LinearJoint)
    core.joints["detent_pocket"].attach(detent.joints["mount_seat"])
    core.joints["main_pivot"].attach(lever.joints["pivot"], angle=-angle_deg)
    lever.joints["upper_coupling_seat"].attach(knob.joints["coupling_seat"])
    # Clock grip 180 deg around shaft axis so ergonomic front faces -Y (downshift/wheelbase side, away from upshift electronics bay!)
    knob = knob.moved(bd.Rotation(0, 0, 180))
    knob.label = "knob_24mm_arcade"
    slide_mm = (open_deg / 85.0) * 110.0 if abs(open_deg) > 1e-9 else 0.0
    core.joints["rear_slide"].attach(case_r.joints["slide_rail"], position=slide_mm)
    elec.joints["front_slide"].attach(case_f.joints["slide_rail"], position=slide_mm)

    static_children = [
        core,
        elec,
        build_switch_mount_rear(),
        build_switch_mount_front(),
        build_pico_keeper(),
        detent,
        case_r,
        case_f,
        vendor_pillars(),
        vendor_detent_washers(),
        vendor_spring_pins(),
        vendor_return_springs(),
        vendor_bolts(),
        vendor_tnuts(),
        vendor_switches(),
        vendor_euro_strip(),
        vendor_pico(),
        vendor_usb_cable(),
        vendor_sloop_wires(),
        vendor_base_wires(),
        vendor_pico_pigtails(),
        build_all_metric_fasteners(),
    ]

    moving_ots = bd.Compound(
        label="Moving_OTS_Hardware",
        children=[
            build_switch_cam_rear(),
            build_switch_cam_front(),
            vendor_yoke(),
            vendor_yoke_bolts(),
            vendor_couplings(),
            vendor_stick(),
            vendor_top_button(),
            vendor_wire_harness(),
            vendor_bearings(),
            vendor_plunger_and_jam_nut(),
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
    """Build all 13 v8.8 printable rigid parts from PART_TARGETS."""
    return [(spec.name, build_named_shape(spec.name)) for spec in PART_TARGETS if spec.is_printed]


def export_all_parts(out_dir: Path = STEP_OUT_DIR) -> list[Path]:
    """Export all 13 v8.8 build123d printed parts to native ISO-10303-21 STEP."""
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

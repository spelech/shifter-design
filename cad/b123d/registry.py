"""Central build123d registry for all 15 printable v8.0 parts and OTS hardware assemblies."""
from __future__ import annotations

from pathlib import Path
from typing import Callable

import build123d as bd

from cad.b123d.fasteners import (
    build_detent_insert_fasteners,
    build_dovetail_fasteners,
    build_euro_strip_fasteners,
    build_hinge_fasteners,
    build_switch_fasteners,
)
from cad.b123d.part_base_common import build_base_mechanical_blank
from cad.b123d.part_base_modular import (
    build_base_core,
    build_base_core_center,
    build_base_core_front,
    build_base_core_rear,
    build_base_electronics,
    build_switch_cartridge,
)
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
    vendor_plunger_and_jam_nut,
    vendor_spring_pins,
    vendor_stick,
    vendor_switches,
    vendor_yoke,
)
from cad.b123d.vendor_aux import (
    vendor_base_wires,
    vendor_bolts,
    vendor_btn_bezel,
    vendor_btn_cap,
    vendor_euro_strip,
    vendor_pico_pigtails,
    vendor_pico_screws,
    vendor_plunger_ball,
    vendor_plunger_body,
    vendor_return_springs,
    vendor_simlab,
    vendor_sloop_wires,
    vendor_stop_bolts,
    vendor_sw_roller,
    vendor_tnuts,
    vendor_top_button,
    vendor_usb_cable,
    vendor_wire_harness,
    vendor_yoke_bolts,
)


def _printed_builders() -> dict[str, Callable[[], bd.Shape]]:
    return {
        "base_core": build_base_core,
        "base_core_rear": build_base_core_rear,
        "base_core_center": build_base_core_center,
        "base_core_front": build_base_core_front,
        "base_electronics": build_base_electronics,
        "switch_cartridge_front": lambda: build_switch_cartridge(1.0, for_print=True),
        "switch_cartridge_rear": lambda: build_switch_cartridge(-1.0, for_print=True),
        "switch_cartridge_front_asm": lambda: build_switch_cartridge(1.0, for_print=False),
        "switch_cartridge_rear_asm": lambda: build_switch_cartridge(-1.0, for_print=False),
        "detent_insert": build_detent_insert,
        "lever_core": build_lever_core,
        "case_rear": build_case_rear,
        "case_front": build_case_front,
        "knob": build_knob,
        "knob_24mm_arcade": build_knob_24mm_arcade,
        "tpu_stop_caps_95a": build_tpu_stop_caps_95a,
        "tpu_spring_shims_85a": build_tpu_spring_shims_85a,
    }


def _ots_builders() -> dict[str, Callable[[], bd.Shape]]:
    return {
        "ots_simlab": vendor_simlab,
        "ots_tnuts": vendor_tnuts,
        "ots_pillars": vendor_pillars,
        "ots_detent_washers": vendor_detent_washers,
        "ots_yoke": vendor_yoke,
        "ots_ball_plunger": vendor_plunger_and_jam_nut,
        "ots_plunger_body": vendor_plunger_body,
        "ots_plunger_ball": vendor_plunger_ball,
        "ots_couplings": vendor_couplings,
        "ots_spring_pins": vendor_spring_pins,
        "ots_stick": vendor_stick,
        "ots_top_button": vendor_top_button,
        "ots_btn_bezel": vendor_btn_bezel,
        "ots_btn_cap": vendor_btn_cap,
        "ots_wire_harness": vendor_wire_harness,
        "ots_sloop_wires": vendor_sloop_wires,
        "ots_base_wires": vendor_base_wires,
        "ots_bearings": vendor_bearings,
        "ots_return_springs": vendor_return_springs,
        "ots_yoke_bolts": vendor_yoke_bolts,
        "ots_stop_bolts": vendor_stop_bolts,
        "ots_bolts": vendor_bolts,
        "ots_switches": lambda: vendor_switches(include_roller=False),
        "ots_sw_roller_f": lambda: vendor_sw_roller(1.0),
        "ots_sw_roller_r": lambda: vendor_sw_roller(-1.0),
        "ots_wagos": vendor_euro_strip,
        "ots_pico": vendor_pico,
        "ots_pico_pigtails": vendor_pico_pigtails,
        "ots_pico_screws": vendor_pico_screws,
        "ots_usb_cable": vendor_usb_cable,
        "ots_hinge_bolts": build_hinge_fasteners,
        "ots_dovetail_bolts": build_dovetail_fasteners,
        "ots_detent_bolts": build_detent_insert_fasteners,
        "ots_switch_bolts": build_switch_fasteners,
        "ots_euro_bolts": build_euro_strip_fasteners,
    }


def build_named_shape(name: str) -> bd.Shape:
    """Build any printable part or OTS assembly by name."""
    printed = _printed_builders()
    if name in printed:
        return printed[name]()
    ots = _ots_builders()
    if name in ots:
        return ots[name]()
    raise KeyError(f"Unknown build123d target: {name!r}")


def export_named_stl(
    name: str,
    out_path: Path,
    *,
    is_printed: bool = True,
) -> Path:
    """Build *name* via native OpenCASCADE B-Rep and write binary STL."""
    shape = build_named_shape(name)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tol = 0.02 if is_printed else 0.08
    ang = 0.15 if is_printed else 0.25
    bd.export_stl(shape, str(out_path), tolerance=tol, angular_tolerance=ang, ascii_format=False)
    return out_path


def build_base_core_family() -> dict[str, bd.Shape]:
    """Fast shared-blank builder for base_core + 3 splits + both switch cartridges."""
    blank = build_base_mechanical_blank()
    core = build_base_core(blank)
    return {
        "base_core": core,
        "base_core_rear": build_base_core_rear(core),
        "base_core_center": build_base_core_center(core),
        "base_core_front": build_base_core_front(core),
        "switch_cartridge_front": build_switch_cartridge(1.0, for_print=True, mech_blank=blank),
        "switch_cartridge_rear": build_switch_cartridge(-1.0, for_print=True, mech_blank=blank),
    }

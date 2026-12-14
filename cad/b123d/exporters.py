"""Native build123d GLB (glTF 2.0 binary) and 3MF build-plate exporters."""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

import build123d as bd

from cad.b123d.assembly import build_assembly
from cad.b123d.helpers import STEP_OUT_DIR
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
from cad.b123d.part_knobs import build_knob
from cad.b123d.part_lever import build_lever_core

if TYPE_CHECKING:
    from collections.abc import Sequence

# (hex_rgba, explode_xyz_mm) matching cad/build_colored_assembly.py GLB_NODES.
PART_STYLES: dict[str, tuple[str, tuple[float, float, float]]] = {
    # 3D-printed parts
    "base_tray": ("#2563EBFF", (0.0, 0.0, 0.0)),
    "base_core": ("#2563EBFF", (0.0, 0.0, 0.0)),
    "base_core_rear": ("#2563EBFF", (0.0, -14.0, 0.0)),
    "base_core_center": ("#7C3AEDFF", (0.0, 0.0, 0.0)),
    "base_core_front": ("#0891B2FF", (0.0, 14.0, 0.0)),
    "base_electronics": ("#0D9488FF", (0.0, 34.0, 0.0)),
    "switch_cartridge_front": ("#D97706FF", (0.0, 0.0, 18.0)),
    "switch_cartridge_rear": ("#EA580CFF", (0.0, 0.0, 18.0)),
    "detent_insert": ("#F97316FF", (0.0, 0.0, 18.0)),
    "lever_core": ("#06B6D4FF", (0.0, 0.0, 32.0)),
    "case_rear": ("#1E293BFF", (0.0, -34.0, 62.0)),
    "case_front": ("#1E3A5FFF", (0.0, 34.0, 62.0)),
    "knob": ("#EF4444FF", (0.0, 0.0, 150.0)),
    "knob_24mm_arcade": ("#EF4444FF", (0.0, 0.0, 150.0)),
    # Off-the-shelf (OTS) vendor hardware
    "OTS_5537T951_Pillars": ("#E2E8F0EE", (0.0, 0.0, 0.0)),
    "OTS_98023A114_DetentWashers": ("#EAB308FF", (0.0, 0.0, 28.0)),
    "OTS_47065T259_Yoke": ("#94A3B8FF", (0.0, 0.0, 32.0)),
    "OTS_3408A125_Plunger": ("#CBD5E1FF", (0.0, 0.0, 32.0)),
    "OTS_50785K92_Couplings": ("#D97706FF", (0.0, 0.0, 44.0)),
    "OTS_91259A617_SpringPins": ("#334155FF", (0.0, 0.0, 6.0)),
    "OTS_4830K138_Stick": ("#F1F5F9EE", (0.0, 0.0, 58.0)),
    "OTS_6338K453_Bearings": ("#C88A3BFF", (0.0, 0.0, 32.0)),
    "OTS_91259A591_PivotAxle": ("#334155FF", (0.0, 0.0, 0.0)),
    "OTS_7779K62_Switches": ("#18181BFF", (0.0, 0.0, 0.0)),
    "OTS_RaspberryPi_Pico_R3": ("#15803DFF", (0.0, 0.0, 0.0)),
}


def _apply_color_recursive(shape: bd.Shape, color: bd.Color) -> None:
    """Assign a build123d Color to a shape and all nested children (overrides STEP colors)."""
    shape.color = color
    for child in getattr(shape, "children", ()):
        _apply_color_recursive(child, color)


def style_assembly(node: bd.Shape, *, exploded: bool = False) -> bd.Shape:
    """Return a color-coded (and optionally exploded) copy of a build123d assembly tree."""
    label = node.label or ""
    if label in PART_STYLES:
        hex_rgba, exp_vec = PART_STYLES[label]
        offset = exp_vec if exploded else (0.0, 0.0, 0.0)
        styled = node.moved(bd.Pos(*offset))
        styled.label = label
        _apply_color_recursive(styled, bd.Color(hex_rgba))
        return styled

    if isinstance(node, bd.Compound) and node.children:
        children = [style_assembly(child, exploded=exploded) for child in node.children]
        comp = bd.Compound(label=label, children=children)
        if node.color is not None:
            comp.color = node.color
        return comp

    return node


def export_assembly_glb(
    out_path: Path,
    *,
    exploded: bool = False,
    angle_deg: float = 0.0,
    open_deg: float = 0.0,
    dual_nut: bool = False,
    assembly: bd.Compound | None = None,
    linear_deflection: float = 0.1,
    angular_deflection: float = 0.2,
) -> Path:
    """Export a color-coded multi-part glTF 2.0 binary (.glb) from a build123d assembly."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    asm = assembly if assembly is not None else build_assembly(
        angle_deg=angle_deg, open_deg=open_deg, dual_nut=dual_nut
    )
    styled = style_assembly(asm, exploded=exploded)
    ok = bd.export_gltf(
        styled,
        out_path,
        unit=bd.Unit.MM,
        binary=True,
        linear_deflection=linear_deflection,
        angular_deflection=angular_deflection,
    )
    if not ok or not out_path.exists():
        raise RuntimeError(f"build123d.export_gltf failed to write {out_path}")
    return out_path


def export_glb_pair(
    out_dir: Path = STEP_OUT_DIR,
    *,
    angle_deg: float = 0.0,
    open_deg: float = 0.0,
    dual_nut: bool = False,
    linear_deflection: float = 0.1,
    angular_deflection: float = 0.2,
) -> tuple[Path, Path]:
    """Export both assembled and exploded color-coded .glb files from a single assembly build."""
    asm = build_assembly(angle_deg=angle_deg, open_deg=open_deg, dual_nut=dual_nut)
    assembled_p = export_assembly_glb(
        out_dir / "sequential_shifter_b123d.glb",
        exploded=False,
        assembly=asm,
        linear_deflection=linear_deflection,
        angular_deflection=angular_deflection,
    )
    exploded_p = export_assembly_glb(
        out_dir / "sequential_shifter_b123d_exploded.glb",
        exploded=True,
        assembly=asm,
        linear_deflection=linear_deflection,
        angular_deflection=angular_deflection,
    )
    return assembled_p, exploded_p


def layout_parts_on_plate(
    parts: Sequence[bd.Shape],
    *,
    spacing_mm: float = 10.0,
    max_row_width_mm: float = 220.0,
) -> list[bd.Shape]:
    """Arrange printable parts flat on Z=0 in a spaced row-wrapped grid with colors & labels."""
    placed_parts: list[bd.Shape] = []
    cursor_x = 0.0
    cursor_y = 0.0
    row_depth = 0.0

    for part in parts:
        bb = part.bounding_box()
        if cursor_x > 0.0 and cursor_x + bb.size.X > max_row_width_mm:
            cursor_x = 0.0
            cursor_y += row_depth + spacing_mm
            row_depth = 0.0

        dx = -bb.min.X + cursor_x
        dy = -bb.min.Y + cursor_y
        dz = -bb.min.Z
        placed = part.moved(bd.Pos(dx, dy, dz))
        label = part.label or f"part_{len(placed_parts)}"
        placed.label = label
        if label in PART_STYLES:
            _apply_color_recursive(placed, bd.Color(PART_STYLES[label][0]))
        elif part.color is not None:
            _apply_color_recursive(placed, part.color)

        placed_parts.append(placed)
        cursor_x += bb.size.X + spacing_mm
        row_depth = max(row_depth, bb.size.Y)

    return placed_parts


def build_base_and_mech_plate_parts() -> list[bd.Solid]:
    """Build the 8 modular base, switch cartridge, detent, and lever printable parts."""
    blank = build_base_mechanical_blank()
    core = build_base_core(blank)
    return [
        build_base_core_rear(core),
        build_base_core_center(core),
        build_base_core_front(core),
        build_base_electronics(),
        build_switch_cartridge(1.0, for_print=True, mech_blank=blank),
        build_switch_cartridge(-1.0, for_print=True, mech_blank=blank),
        build_detent_insert(),
        build_lever_core(),
    ]


def build_case_and_knob_plate_parts() -> list[bd.Solid]:
    """Build the 3 clamshell enclosure and shift knob printable parts."""
    return [
        build_case_rear(),
        build_case_front(),
        build_knob(),
    ]


def export_3mf_plate(
    parts: Sequence[bd.Shape],
    out_path: Path,
    *,
    spacing_mm: float = 10.0,
    max_row_width_mm: float = 220.0,
    linear_deflection: float = 0.05,
    angular_deflection: float = 0.15,
) -> Path:
    """Export a list of build123d parts arranged flat on Z=0 to a multi-object .3mf plate."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    placed = layout_parts_on_plate(parts, spacing_mm=spacing_mm, max_row_width_mm=max_row_width_mm)
    mesher = bd.Mesher(unit=bd.Unit.MM)
    for part in placed:
        mesher.add_shape(
            part,
            linear_deflection=linear_deflection,
            angular_deflection=angular_deflection,
        )
    mesher.write(out_path)
    if not out_path.exists():
        raise RuntimeError(f"build123d.Mesher failed to write {out_path}")
    return out_path


def export_default_3mf_plates(
    out_dir: Path = STEP_OUT_DIR,
    *,
    linear_deflection: float = 0.05,
    angular_deflection: float = 0.15,
) -> list[Path]:
    """Export both standard printable .3mf build plates (base+mech and case+knob)."""
    plate_mech = export_3mf_plate(
        build_base_and_mech_plate_parts(),
        out_dir / "shifter_plate_modular_base_and_mech.3mf",
        linear_deflection=linear_deflection,
        angular_deflection=angular_deflection,
    )
    plate_case = export_3mf_plate(
        build_case_and_knob_plate_parts(),
        out_dir / "shifter_plate_case_and_knob.3mf",
        linear_deflection=linear_deflection,
        angular_deflection=angular_deflection,
    )
    return [plate_mech, plate_case]


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Export native build123d color-coded GLB assemblies and 3MF build plates."
    )
    parser.add_argument("--glb", action="store_true", help="Export assembled & exploded .glb files.")
    parser.add_argument("--3mf", dest="three_mf", action="store_true", help="Export printable .3mf build plates.")
    parser.add_argument("--out-dir", type=Path, default=STEP_OUT_DIR, help="Output directory (default: cad/step).")
    parser.add_argument("--angle", type=float, default=0.0, help="Lever throw angle in degrees (default: 0.0).")
    parser.add_argument("--open-deg", type=float, default=0.0, help="Clamshell hinge open angle (default: 0.0).")
    args = parser.parse_args(argv)

    run_glb = args.glb or not args.three_mf
    run_3mf = args.three_mf or not args.glb

    if run_glb:
        asm_p, exp_p = export_glb_pair(args.out_dir, angle_deg=args.angle, open_deg=args.open_deg)
        print(f"Exported GLB: {asm_p} ({asm_p.stat().st_size // 1024} KB)")
        print(f"Exported GLB: {exp_p} ({exp_p.stat().st_size // 1024} KB)")

    if run_3mf:
        for plate_p in export_default_3mf_plates(args.out_dir):
            print(f"Exported 3MF: {plate_p} ({plate_p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

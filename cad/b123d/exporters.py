"""Native build123d GLB (glTF 2.0 binary) and 3MF build-plate exporters."""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

import build123d as bd

from cad.b123d.assembly import build_assembly
from cad.b123d.helpers import STEP_OUT_DIR
from cad.b123d.manifest import B123D_PART_STYLES as PART_STYLES
from cad.b123d.registry import build_named_shape

if TYPE_CHECKING:
    from collections.abc import Sequence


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
    assembly: bd.Compound | None = None,
    linear_deflection: float = 0.1,
    angular_deflection: float = 0.2,
) -> Path:
    """Export a color-coded multi-part glTF 2.0 binary (.glb) from a build123d assembly."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    asm = assembly if assembly is not None else build_assembly(
        angle_deg=angle_deg, open_deg=open_deg
    )
    styled = style_assembly(asm, exploded=exploded)
    # Present assembly in exact physical rig orientation: +Y = front/downshift (-) w/ knob facing forward,
    # -Y = rear/upshift (+) w/ transverse electronics bay, +X = right/Skadis side w/ Micro-USB exit!
    styled = styled.moved(bd.Rotation(0, 0, 180))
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
    linear_deflection: float = 0.1,
    angular_deflection: float = 0.2,
) -> tuple[Path, Path]:
    """Export both assembled and exploded color-coded .glb files from a single assembly build."""
    asm = build_assembly(angle_deg=angle_deg, open_deg=open_deg)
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


MK35S_BED_X_MM = 250.0
MK35S_BED_Y_MM = 210.0

DEFAULT_3MF_PLATES: dict[str, tuple[str, ...]] = {
    "shifter_plate_01_base_and_switches.3mf": (
        "base_core",
        "base_electronics",
        "switch_mount_rear",
        "switch_mount_front",
    ),
    "shifter_plate_02_lever_and_clamshell.3mf": (
        "lever_core",
        "case_rear",
        "case_front",
    ),
    "shifter_plate_03_knobs_and_detent.3mf": (
        "knob",
        "knob_24mm_arcade",
        "detent_insert",
        "switch_cam_rear",
        "switch_cam_front",
    ),
    "shifter_plate_04_pico_keeper_insulating.3mf": (
        "pico_keeper",
    ),
}

# Backwards-compatible aliases
BASE_AND_MECH_PLATE_NAMES: tuple[str, ...] = DEFAULT_3MF_PLATES["shifter_plate_01_base_and_switches.3mf"]
CASE_AND_KNOB_PLATE_NAMES: tuple[str, ...] = DEFAULT_3MF_PLATES["shifter_plate_02_lever_and_clamshell.3mf"]


def _orient_solid_for_print(solid: bd.Solid, orientation: str) -> bd.Solid:
    """Rotate a CAD-frame B-Rep solid into its MK3.5S print-bed orientation, preserving label."""
    lbl = solid.label
    if orientation == "rot_y_neg90":
        rot = solid.moved(bd.Rotation(0, -90, 0)).solid()
    elif orientation == "rot_y_pos90":
        rot = solid.moved(bd.Rotation(0, 90, 0)).solid()
    elif orientation == "rot_x_pos90":
        rot = solid.moved(bd.Rotation(90, 0, 0)).solid()
    elif orientation == "flip_x_180":
        rot = solid.moved(bd.Rotation(180, 0, 0)).solid()
    elif orientation == "upright":
        rot = solid
    else:
        raise ValueError(f"Unsupported print orientation: {orientation!r}")
    rot.label = lbl
    return rot


def build_oriented_plate_parts(part_names: Sequence[str]) -> list[bd.Solid]:
    """Build print-oriented B-Rep solids with preserved labels and PART_STYLES colors."""
    from cad.dfam_overhang_audit import PRINT_SPECS

    solids: list[bd.Solid] = []
    for name in part_names:
        raw = build_named_shape(name).solid()
        raw.label = name
        spec = PRINT_SPECS.get(f"{name}.stl")
        oriented = _orient_solid_for_print(raw, spec.orientation if spec else "upright")
        oriented.label = name
        solids.append(oriented)
    return solids


def build_base_and_mech_plate_parts() -> list[bd.Solid]:
    """Build the 4 print-oriented base and switch-cartridge parts (Plate 1)."""
    return build_oriented_plate_parts(BASE_AND_MECH_PLATE_NAMES)


def build_case_and_knob_plate_parts() -> list[bd.Solid]:
    """Build the 3 print-oriented lever and slide-in clamshell parts (Plate 2)."""
    return build_oriented_plate_parts(CASE_AND_KNOB_PLATE_NAMES)


def export_3mf_plate(
    parts: Sequence[bd.Shape],
    out_path: Path,
    *,
    spacing_mm: float = 6.0,
    max_row_width_mm: float = 240.0,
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
    """Export all 4 print-oriented, material-separated MK3.5S .3mf build plates covering all 13 rigid STLs."""
    written: list[Path] = []
    for filename, part_names in DEFAULT_3MF_PLATES.items():
        plate_p = export_3mf_plate(
            build_oriented_plate_parts(part_names),
            out_dir / filename,
            linear_deflection=linear_deflection,
            angular_deflection=angular_deflection,
        )
        written.append(plate_p)
    return written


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

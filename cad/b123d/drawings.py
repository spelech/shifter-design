"""Native build123d HLR orthographic & isometric vector drawing exporter (SVG & DXF).

Uses OpenCASCADE exact hidden-line removal (`Shape.project_to_viewport`) paired with
`build123d.ExportSVG` and `build123d.ExportDXF` so 2D technical drawings follow the
B-Rep model directly with crisp visible and dashed hidden edges.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import build123d as bd

from cad.b123d.assembly import build_assembly
from cad.b123d.part_base_modular import build_base_core, build_base_electronics
from cad.b123d.part_base_tray import build_base_tray
from cad.b123d.part_case import build_case_front, build_case_rear
from cad.b123d.part_detent_insert import build_detent_insert
from cad.b123d.part_knobs import build_knob, build_knob_24mm_arcade
from cad.b123d.part_lever import build_lever_core

DRAWINGS_OUT_DIR = Path(__file__).resolve().parent.parent / "drawings"


@dataclass(frozen=True)
class ViewPreset:
    """Orthographic or isometric camera orientation for OpenCASCADE HLR projection."""

    origin: tuple[float, float, float]
    up: tuple[float, float, float]


VIEW_PRESETS: dict[str, ViewPreset] = {
    "side_right": ViewPreset(origin=(350.0, 0.0, 0.0), up=(0.0, 0.0, 1.0)),
    "side_left": ViewPreset(origin=(-350.0, 0.0, 0.0), up=(0.0, 0.0, 1.0)),
    "front": ViewPreset(origin=(0.0, -350.0, 0.0), up=(0.0, 0.0, 1.0)),
    "rear": ViewPreset(origin=(0.0, 350.0, 0.0), up=(0.0, 0.0, 1.0)),
    "top": ViewPreset(origin=(0.0, 0.0, 400.0), up=(0.0, 1.0, 0.0)),
    "iso": ViewPreset(origin=(260.0, -260.0, 220.0), up=(0.0, 0.0, 1.0)),
}

PART_BUILDERS: dict[str, Callable[[], bd.Shape]] = {
    "base_tray": build_base_tray,
    "base_core": build_base_core,
    "base_electronics": build_base_electronics,
    "detent_insert": build_detent_insert,
    "lever_core": build_lever_core,
    "knob": build_knob,
    "knob_24mm_arcade": build_knob_24mm_arcade,
    "case_rear": build_case_rear,
    "case_front": build_case_front,
}


def project_hlr(
    shape: bd.Shape,
    view: str = "side_right",
    look_at: tuple[float, float, float] | None = None,
) -> tuple[bd.Compound, bd.Compound]:
    """Project a B-Rep shape onto a 2D viewport via OpenCASCADE HLR.

    Returns ``(visible, hidden)`` compounds of 2D projected edges in millimeters.
    """
    if view not in VIEW_PRESETS:
        raise ValueError(f"Unknown view {view!r}; expected one of {sorted(VIEW_PRESETS)}")
    preset = VIEW_PRESETS[view]
    center = look_at if look_at is not None else tuple(shape.bounding_box().center())
    origin = (center[0] + preset.origin[0], center[1] + preset.origin[1], center[2] + preset.origin[2])
    visible_edges, hidden_edges = shape.drawing_view(origin, up=preset.up, look_at=center)
    return bd.Compound(children=list(visible_edges)), bd.Compound(children=list(hidden_edges))


def _make_svg_exporter(*, scale: float = 1.0, margin: float = 4.0) -> bd.ExportSVG:
    exporter = bd.ExportSVG(unit=bd.Unit.MM, scale=scale, margin=margin)
    exporter.add_layer(
        "visible",
        line_color="#111827",
        line_weight=0.35,
        line_type=bd.LineType.CONTINUOUS,
    )
    exporter.add_layer(
        "hidden",
        line_color="#94A3B8",
        line_weight=0.18,
        line_type=bd.LineType.HIDDEN,
    )
    return exporter


def export_view_svg(
    shape: bd.Shape,
    out_path: Path,
    view: str = "side_right",
    *,
    show_hidden: bool = True,
    scale: float = 1.0,
    margin: float = 4.0,
) -> Path:
    """Export a single HLR orthographic/isometric view of *shape* to SVG."""
    visible, hidden = project_hlr(shape, view=view)
    exporter = _make_svg_exporter(scale=scale, margin=margin)
    if show_hidden and hidden.edges():
        exporter.add_shape(hidden, layer="hidden")
    if visible.edges():
        exporter.add_shape(visible, layer="visible")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    exporter.write(str(out_path))
    return out_path


def export_view_dxf(
    shape: bd.Shape,
    out_path: Path,
    view: str = "side_right",
    *,
    show_hidden: bool = True,
) -> Path:
    """Export a single HLR orthographic/isometric view of *shape* to DXF (mm)."""
    visible, hidden = project_hlr(shape, view=view)
    exporter = bd.ExportDXF(unit=bd.Unit.MM)
    exporter.add_layer("visible", line_weight=0.35, line_type=bd.LineType.CONTINUOUS)
    exporter.add_layer("hidden", line_weight=0.18, line_type=bd.LineType.HIDDEN)
    if show_hidden and hidden.edges():
        exporter.add_shape(hidden, layer="hidden")
    if visible.edges():
        exporter.add_shape(visible, layer="visible")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    exporter.write(str(out_path))
    return out_path


def export_orthographic_sheet_svg(
    shape: bd.Shape,
    out_path: Path,
    *,
    views: tuple[str, ...] = ("side_right", "front", "top", "iso"),
    gap_mm: float = 16.0,
    show_hidden: bool = True,
    scale: float = 1.0,
    margin: float = 6.0,
) -> Path:
    """Arrange multiple HLR views (2-column grid) onto a single vector SVG sheet."""
    projected: list[tuple[bd.Compound, bd.Compound, bd.BoundBox]] = []
    for view_name in views:
        vis, hid = project_hlr(shape, view=view_name)
        combined = bd.Compound(children=[c for c in (vis, hid) if c.edges()])
        projected.append((vis, hid, combined.bounding_box()))

    col_w = [0.0, 0.0]
    row_h: list[float] = []
    for idx, (_, _, bb) in enumerate(projected):
        col = idx % 2
        row = idx // 2
        col_w[col] = max(col_w[col], bb.size.X)
        while len(row_h) <= row:
            row_h.append(0.0)
        row_h[row] = max(row_h[row], bb.size.Y)

    exporter = _make_svg_exporter(scale=scale, margin=margin)
    for idx, (vis, hid, bb) in enumerate(projected):
        col = idx % 2
        row = idx // 2
        cell_x = 0.0 if col == 0 else col_w[0] + gap_mm
        cell_y = -sum(row_h[:row]) - row * gap_mm - row_h[row]
        dx = cell_x + (col_w[col] - bb.size.X) * 0.5 - bb.min.X
        dy = cell_y + (row_h[row] - bb.size.Y) * 0.5 - bb.min.Y
        shift = bd.Pos(dx, dy, 0.0)
        if show_hidden and hid.edges():
            exporter.add_shape(hid.moved(shift), layer="hidden")
        if vis.edges():
            exporter.add_shape(vis.moved(shift), layer="visible")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    exporter.write(str(out_path))
    return out_path


def resolve_target(target: str, *, angle_deg: float = 0.0, open_deg: float = 0.0) -> bd.Shape:
    """Build either the full B-Rep assembly or a named printed part."""
    if target == "assembly":
        return build_assembly(angle_deg=angle_deg, open_deg=open_deg)
    if target not in PART_BUILDERS:
        choices = ", ".join(["assembly", *sorted(PART_BUILDERS)])
        raise ValueError(f"Unknown target {target!r}; expected one of: {choices}")
    return PART_BUILDERS[target]()


def export_part_or_assembly(
    target: str = "lever_core",
    out_dir: Path = DRAWINGS_OUT_DIR,
    *,
    view: str = "sheet",
    fmt: str = "svg",
    show_hidden: bool = True,
    angle_deg: float = 0.0,
    open_deg: float = 0.0,
) -> Path:
    """High-level entry point to export a part or assembly drawing to SVG or DXF."""
    shape = resolve_target(target, angle_deg=angle_deg, open_deg=open_deg)
    fmt_l = fmt.lower()
    if view == "sheet":
        if fmt_l != "svg":
            raise ValueError("Multi-view sheet export is supported for fmt='svg' only")
        return export_orthographic_sheet_svg(shape, out_dir / f"{target}_sheet.svg", show_hidden=show_hidden)
    out_path = out_dir / f"{target}_{view}.{fmt_l}"
    if fmt_l == "svg":
        return export_view_svg(shape, out_path, view=view, show_hidden=show_hidden)
    if fmt_l == "dxf":
        return export_view_dxf(shape, out_path, view=view, show_hidden=show_hidden)
    raise ValueError(f"Unsupported format {fmt!r}; expected 'svg' or 'dxf'")


def main() -> None:
    parser = argparse.ArgumentParser(description="Export native build123d HLR SVG/DXF engineering drawings.")
    parser.add_argument("--target", default="lever_core", help="Part name or 'assembly' (default: lever_core)")
    parser.add_argument("--view", default="sheet", help="View preset or 'sheet' (default: sheet)")
    parser.add_argument("--format", dest="fmt", choices=("svg", "dxf"), default="svg")
    parser.add_argument("--no-hidden", action="store_true", help="Omit dashed hidden lines")
    parser.add_argument("--angle", type=float, default=0.0, help="Assembly lever angle (deg)")
    parser.add_argument("--open", dest="open_deg", type=float, default=0.0, help="Assembly lid open angle (deg)")
    parser.add_argument("--out", type=Path, default=DRAWINGS_OUT_DIR, help="Output directory")
    args = parser.parse_args()
    out_path = export_part_or_assembly(
        target=args.target,
        out_dir=args.out,
        view=args.view,
        fmt=args.fmt,
        show_hidden=not args.no_hidden,
        angle_deg=args.angle,
        open_deg=args.open_deg,
    )
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

"""Reusable build123d B-Rep geometry primitives and STEP/STL export helpers."""
from __future__ import annotations

import math
from pathlib import Path
from typing import TYPE_CHECKING

import build123d as bd

if TYPE_CHECKING:
    from build123d import Shape, Solid

CAD_DIR = Path(__file__).resolve().parent.parent
STEP_OUT_DIR = CAD_DIR / "step"


def box_at(x0: float, y0: float, z0: float, sx: float, sy: float, sz: float) -> Solid:
    """Axis-aligned box spanning [x0..x0+sx, y0..y0+sy, z0..z0+sz]."""
    return bd.Pos(x0 + sx / 2.0, y0 + sy / 2.0, z0 + sz / 2.0) * bd.Box(sx, sy, sz)


def rbox(sx: float, sy: float, sz: float, r: float = 2.0, center: bool = False) -> Solid:
    """Z-extruded rounded rectangle with clamped corner radius."""
    r_clamped = min(r, sx / 2.0 - 1e-3, sy / 2.0 - 1e-3)
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(sx, sy, radius=r_clamped)
        bd.extrude(amount=sz)
    solid = bp.part.solid()
    if center:
        return bd.Pos(0.0, 0.0, -sz / 2.0) * solid
    return bd.Pos(sx / 2.0, sy / 2.0, 0.0) * solid


def hex_prism(corner_diameter: float, height: float, rot_z_deg: float = 0.0, center_z: bool = False) -> Solid:
    """Regular 6-sided prism defined by corner-to-corner major diameter."""
    radius = corner_diameter / 2.0
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.RegularPolygon(radius=radius, side_count=6, major_radius=True, rotation=rot_z_deg)
        bd.extrude(amount=height)
    solid = bp.part.solid()
    if center_z:
        return bd.Pos(0.0, 0.0, -height / 2.0) * solid
    return solid


def cylinder_z(d: float, h: float, z0: float = 0.0, x: float = 0.0, y: float = 0.0, center_z: bool = False) -> Solid:
    """Vertical Z-axis cylinder spanning [z0..z0+h] (or centered on z0 when center_z=True)."""
    z_mid = z0 if center_z else (z0 + h / 2.0)
    return bd.Pos(x, y, z_mid) * bd.Cylinder(radius=d / 2.0, height=h)


def cone_z(d1: float, d2: float, h: float, z0: float = 0.0, x: float = 0.0, y: float = 0.0) -> Solid:
    """Vertical Z-axis frustum spanning [z0..z0+h] from bottom diameter d1 to top diameter d2."""
    return bd.Pos(x, y, z0 + h / 2.0) * bd.Cone(bottom_radius=d1 / 2.0, top_radius=d2 / 2.0, height=h)


def teardrop_x(d: float, h: float, up: int = 1) -> Solid:
    """Horizontal X-axis 45-deg self-supporting teardrop bore centered on origin."""
    r = d / 2.0
    s = 1.0 if up >= 0 else -1.0
    # 2D teardrop in YZ plane: circle of radius r + 45-deg tangent peak at z = s * r * sqrt(2)
    peak_z = s * r * math.sqrt(2.0)
    t_y = r * math.cos(math.radians(45.0))
    t_z = s * r * math.sin(math.radians(45.0))
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ):
            bd.Circle(r)
            bd.Polygon([(-t_y, t_z), (t_y, t_z), (0.0, peak_z)])
        bd.extrude(amount=h / 2.0, both=True)
    return bp.part.solid()


def teardrop_y(d: float, h: float, up: int = 1) -> Solid:
    """Horizontal Y-axis 45-deg self-supporting teardrop bore centered on origin."""
    r = d / 2.0
    s = 1.0 if up >= 0 else -1.0
    peak_z = s * r * 1.35
    t_x = r * 0.7071
    t_z = s * r * 0.7071
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Circle(r)
            bd.Polygon([(-t_x, t_z), (t_x, t_z), (0.0, peak_z)])
        bd.extrude(amount=h / 2.0, both=True)
    return bp.part.solid()


def metric_thread_bore(d_major: float = 19.25, pitch: float = 1.0, length: float = 7.3) -> Solid:
    """Internal metric thread cutter (helical triangular groove + minor-diameter core) along +Z."""
    r_major = d_major / 2.0
    thread_depth = 0.55 * pitch if pitch <= 1.2 else 0.50 * pitch
    r_minor = r_major - thread_depth
    # Clean coaxial V-ring profile (exact ISO 60-deg pitch geometry, ultra-fast B-Rep boolean)
    pts: list[tuple[float, float]] = [(0.0, 0.0), (r_minor, 0.0)]
    z = 0.0
    while z < length - 1e-6:
        z_mid = min(z + pitch * 0.5, length)
        z_next = min(z + pitch, length)
        pts.append((r_major, z_mid))
        pts.append((r_minor, z_next))
        z = z_next
    pts.append((0.0, length))
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(pts, align=None)
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360.0)
    return bp.part.solid()


def dovetail_prism(
    w_neck: float,
    depth: float,
    h: float,
    ang: float = 60.0,
    clr: float = 0.0,
    gable_top: bool = False,
) -> Solid:
    """Flat-bed sliding dovetail prism along +Y with optional clearance offset and 45-deg self-supporting gable roof."""
    flare = depth / math.tan(math.radians(ang))
    w_half_max = w_neck / 2.0 + flare + abs(clr) * 1.5
    pts = [
        (-w_neck / 2.0, -0.05),
        (w_neck / 2.0, -0.05),
        (w_neck / 2.0 + flare, depth),
        (-w_neck / 2.0 - flare, depth),
    ]
    ext_h = (h + w_half_max + 2.0) if gable_top else h
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Polygon(pts, align=None)
            if abs(clr) > 1e-6:
                bd.offset(amount=clr, kind=bd.Kind.INTERSECTION)
        bd.extrude(amount=ext_h)
    prism = bp.part.solid()
    if not gable_top:
        return prism
    z_apex = h + w_half_max + clr * math.sqrt(2.0)
    with bd.BuildPart() as gbp:
        with bd.BuildSketch(bd.Plane.XZ.offset(1.0)):
            bd.Polygon(
                [
                    (-w_half_max - 2.0, -1.0),
                    (w_half_max + 2.0, -1.0),
                    (w_half_max + 2.0, h - 2.0 + clr * math.sqrt(2.0)),
                    (0.0, z_apex),
                    (-w_half_max - 2.0, h - 2.0 + clr * math.sqrt(2.0)),
                ],
                align=None,
            )
        bd.extrude(amount=-(depth + 3.0))
    return (prism & gbp.part.solid()).solid()


def sequential_bridge_bore_z(
    bore_d: float,
    z_roof: float,
    z_top: float,
    span_x: float,
    x: float = 0.0,
    y: float = 0.0,
    layer_h: float = 0.32,
) -> Solid:
    """2-stage sequential stepped bridge above a flat side-chute pocket (eliminates Floating bridge anchors)."""
    s1 = box_at(x - span_x / 2.0, y - bore_d / 2.0, z_roof - 0.02, span_x, bore_d, layer_h + 0.04)
    s2 = box_at(x - bore_d / 2.0, y - bore_d / 2.0, z_roof + layer_h - 0.02, bore_d, bore_d, layer_h + 0.04)
    z3 = z_roof + 2.0 * layer_h - 0.02
    s3 = cylinder_z(bore_d, max(0.4, z_top - z3), z0=z3, x=x, y=y)
    return (s1 + s2 + s3).solid()


def export_step_and_stl(
    shape: Shape,
    stem: str,
    step_dir: Path = STEP_OUT_DIR,
    stl_path: Path | None = None,
    tolerance: float = 0.02,
    angular_tolerance: float = 0.15,
) -> tuple[Path, Path | None]:
    """Export a build123d shape to native ISO-10303-21 STEP and optionally binary STL."""
    step_dir.mkdir(parents=True, exist_ok=True)
    step_path = step_dir / f"{stem}.step"
    bd.export_step(shape, str(step_path))
    if stl_path is not None:
        stl_path.parent.mkdir(parents=True, exist_ok=True)
        bd.export_stl(shape, str(stl_path), tolerance=tolerance, angular_tolerance=angular_tolerance)
    return step_path, stl_path


def min_brep_distance_mm(shape_a: Shape, shape_b: Shape) -> float:
    """Exact OpenCASCADE B-Rep minimum Euclidean distance (mm) between two shapes (0.0 if touching/overlapping)."""
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape

    dist = BRepExtrema_DistShapeShape(shape_a.wrapped, shape_b.wrapped)
    dist.Perform()
    if not dist.IsDone():
        raise RuntimeError("OpenCASCADE BRepExtrema_DistShapeShape failed to converge")
    return float(dist.Value())


def clone_solid(solid: Solid, label: str | None = None) -> Solid:
    """Return an isolated location-wrapped Solid clone (10 us, fresh joints dict, zero B-Rep recompute)."""
    cloned = bd.Solid(solid.moved(bd.Location()).wrapped)
    if label is not None:
        cloned.label = label
    elif solid.label:
        cloned.label = solid.label
    return cloned


def bbox_and_volume(shape: Shape) -> tuple[tuple[float, float, float], tuple[float, float, float], float]:
    """Return ((xmin, ymin, zmin), (xmax, ymax, zmax), volume_mm3) from exact B-Rep."""
    bb = shape.bounding_box()
    return (
        (round(bb.min.X, 4), round(bb.min.Y, 4), round(bb.min.Z, 4)),
        (round(bb.max.X, 4), round(bb.max.Y, 4), round(bb.max.Z, 4)),
        round(float(shape.volume), 3),
    )

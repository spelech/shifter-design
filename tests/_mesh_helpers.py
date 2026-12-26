"""Shared 3D manifold mesh & B-Rep fastener grouping helpers for dynamic CAD guardrails."""
from __future__ import annotations

import math
import tempfile
from pathlib import Path

import build123d as bd
import manifold3d as m3d
import numpy as np
import trimesh

REPO_ROOT = Path(__file__).resolve().parent.parent
STL_DIR = REPO_ROOT / "cad" / "stl"
OTS_DIR = REPO_ROOT / "cad" / "ots_stl"

_CHUTE_DIRS: tuple[tuple[str, tuple[float, float, float]], ...] = (
    ("+X", (1.0, 0.0, 0.0)),
    ("-X", (-1.0, 0.0, 0.0)),
    ("+Y", (0.0, 1.0, 0.0)),
    ("-Y", (0.0, -1.0, 0.0)),
    ("+Z", (0.0, 0.0, 1.0)),
    ("-Z", (0.0, 0.0, -1.0)),
    ("+X/+Yf", (22.0, 0.8, 0.0)),
    ("+X/-Yf", (22.0, -0.8, 0.0)),
    ("+X/+Yf2", (22.0, 1.5, 0.0)),
    ("+X/-Yf2", (22.0, -1.5, 0.0)),
    ("+Z/-Y_cant", (0.0, -math.sin(math.radians(6.5)), math.cos(math.radians(6.5)))),
    ("+Z/+Y_cant", (0.0, math.sin(math.radians(6.5)), math.cos(math.radians(6.5)))),
)


def _to_m(mesh: trimesh.Trimesh, z_off: float = 0.0, *, allow_hull_for_ots: bool = False) -> m3d.Manifold:
    """Convert trimesh to manifold3d.Manifold; fail loudly on non-manifold printed meshes (no silent hull masking)."""
    pts = mesh.triangles.reshape(-1, 3).astype(np.float64)
    if abs(z_off) > 1e-6:
        pts[:, 2] += float(z_off)
    q = np.round(pts * 10000.0).astype(np.int64)
    _, uidx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    mm = m3d.Mesh(vert_properties=pts[uidx].astype(np.float32), tri_verts=inv.reshape(-1, 3).astype(np.uint32))
    mm.merge()
    try:
        return m3d.Manifold(mm)
    except m3d.ManifoldError as exc:
        if not allow_hull_for_ots:
            raise AssertionError(f"Non-manifold mesh rejected (no silent convex_hull fallback): {exc}") from exc
        hull = mesh.convex_hull
        v = np.ascontiguousarray(hull.vertices, dtype=np.float32)
        if abs(z_off) > 1e-6:
            v = v.copy()
            v[:, 2] += float(z_off)
        return m3d.Manifold(m3d.Mesh(v, np.ascontiguousarray(hull.faces, dtype=np.uint32)))


def _load_m(path: Path, z_off: float = 0.0) -> m3d.Manifold:
    is_ots = Path(path).parent == OTS_DIR
    return _to_m(trimesh.load(path, force="mesh"), z_off=z_off, allow_hull_for_ots=is_ots)


def _shape_to_m(shape: bd.Shape, *, allow_hull_for_ots: bool = True) -> m3d.Manifold:
    with tempfile.NamedTemporaryFile(suffix=".stl") as tf:
        bd.export_stl(shape, tf.name)
        return _to_m(trimesh.load(Path(tf.name), force="mesh"), allow_hull_for_ots=allow_hull_for_ots)


def _group_brep_bolts_and_nuts(comp: bd.Shape) -> list[bd.Shape]:
    """Merge adjacent head+shank B-Rep primitives into unified bolt shapes while keeping hex nuts distinct."""
    raw = list(comp.solids())
    is_nut = [
        sorted((s.bounding_box().size.X, s.bounding_box().size.Y, s.bounding_box().size.Z))[0] <= 2.65
        and sorted((s.bounding_box().size.X, s.bounding_box().size.Y, s.bounding_box().size.Z))[2] <= 6.60
        for s in raw
    ]
    used, out = [False] * len(raw), []
    for i, si in enumerate(raw):
        if used[i]:
            continue
        used[i] = True
        if is_nut[i]:
            out.append(si)
            continue
        acc: bd.Shape = si
        for j in range(i + 1, len(raw)):
            if used[j] or is_nut[j]:
                continue
            ba, bb = acc.bounding_box(), raw[j].bounding_box()
            if (
                ba.max.X + 0.2 >= bb.min.X
                and bb.max.X + 0.2 >= ba.min.X
                and ba.max.Y + 0.2 >= bb.min.Y
                and bb.max.Y + 0.2 >= ba.min.Y
                and ba.max.Z + 0.2 >= bb.min.Z
                and bb.max.Z + 0.2 >= ba.min.Z
            ):
                acc = bd.Compound(children=[*acc.solids(), raw[j]])
                used[j] = True
        out.append(acc)
    return out


def _group_fastener_solids(shape: bd.Shape) -> list[m3d.Manifold]:
    """Split a fastener compound into individual rigid bodies (fusing bolt head+shank, keeping nuts separate)."""
    children = list(shape.children) if hasattr(shape, "children") and len(shape.children) > 0 else list(shape.solids())
    manifolds = [_shape_to_m(c) for c in children if len(c.solids()) > 0]
    is_hex_nut = [
        len([f for f in c.faces() if f.geom_type == bd.GeomType.PLANE]) >= 7 for c in children if len(c.solids()) > 0
    ]
    used = [False] * len(manifolds)
    out: list[m3d.Manifold] = []
    for i, mi in enumerate(manifolds):
        if used[i]:
            continue
        used[i] = True
        if is_hex_nut[i]:
            out.append(mi)
            continue
        acc = mi
        for j in range(i + 1, len(manifolds)):
            if used[j] or is_hex_nut[j]:
                continue
            ba, bb = acc.bounding_box(), manifolds[j].bounding_box()
            if (
                ba[3] + 0.2 >= bb[0]
                and bb[3] + 0.2 >= ba[0]
                and ba[4] + 0.2 >= bb[1]
                and bb[4] + 0.2 >= ba[1]
                and ba[5] + 0.2 >= bb[2]
                and bb[5] + 0.2 >= ba[2]
            ):
                acc = acc + manifolds[j]
                used[j] = True
        out.append(acc)
    return out


def _ray_max_ov(pm: m3d.Manifold, host_m: m3d.Manifold, dvec: tuple[float, float, float], dist: float, steps: int) -> float:
    norm = math.sqrt(dvec[0] ** 2 + dvec[1] ** 2 + dvec[2] ** 2)
    ux, uy, uz = dvec[0] / norm, dvec[1] / norm, dvec[2] / norm
    worst = 0.0
    for s in np.linspace(0.5, dist, steps):
        ov = float((pm.translate([ux * s, uy * s, uz * s]) ^ host_m).volume())
        if ov > worst:
            worst = ov
        if worst > 0.20:
            break
    return worst


def _has_rigid_3d_assembly_path(pm: m3d.Manifold, host_m: m3d.Manifold, max_dist: float = 42.0) -> tuple[bool, str, float]:
    """Universal 1-stage straight OR 2-stage dogleg rigid-body assembly path solver."""
    best_lbl, best_vol = "NONE", 1e9
    for lbl, dvec in _CHUTE_DIRS:
        ov = _ray_max_ov(pm, host_m, dvec, max_dist, 24)
        if ov < best_vol:
            best_vol, best_lbl = ov, lbl
        if ov <= 0.06:
            return True, lbl, ov

    cardinals = _CHUTE_DIRS[:6]
    for lbl1, d1 in _CHUTE_DIRS:
        n1 = math.sqrt(d1[0] ** 2 + d1[1] ** 2 + d1[2] ** 2)
        u1 = (d1[0] / n1, d1[1] / n1, d1[2] / n1)
        for dist1 in (8.0, 14.0, 18.0):
            ov1 = _ray_max_ov(pm, host_m, d1, dist1, 12)
            if ov1 > 0.06:
                continue
            pm_mid = pm.translate([u1[0] * dist1, u1[1] * dist1, u1[2] * dist1])
            for lbl2, d2 in cardinals:
                if lbl2 == lbl1:
                    continue
                ov2 = _ray_max_ov(pm_mid, host_m, d2, max_dist, 20)
                tot = max(ov1, ov2)
                if tot < best_vol:
                    best_vol, best_lbl = tot, f"{lbl1}({dist1:.0f}mm)->{lbl2}"
                if tot <= 0.06:
                    return True, f"{lbl1}({dist1:.0f}mm)->{lbl2}", tot
    return False, best_lbl, best_vol

"""Mesh-based DfAM audit for print-bed adhesion, floating islands, overhangs, and bridges."""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import trimesh
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from cad.b123d.manifest import PRINTED_STL_NAMES

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STL_DIR = REPO_ROOT / "cad" / "stl"

# Prusa MK3.5S (0.4 mm hardened nozzle, 100% bridge fan) unsupported bridge limits (mm)
MK35S_MAX_BRIDGE_MM: dict[str, float] = {
    "CF-PLA": 25.0,
    "PETG": 20.0,
    "TPU": 8.0,
}


@dataclass(frozen=True)
class PartPrintSpec:
    """MK3.5S print-bed orientation, material, and support policy per printable STL."""

    stl_name: str
    orientation: str = "upright"  # "upright" | "rot_y_neg90" | "flip_x_180"
    material: str = "CF-PLA"  # "CF-PLA" | "TPU"
    uses_supports: bool = False
    support_style: str = "none"


PRINT_SPECS: dict[str, PartPrintSpec] = {
    "base_core.stl": PartPrintSpec("base_core.stl"),
    "base_electronics.stl": PartPrintSpec("base_electronics.stl"),
    "switch_mount_rear.stl": PartPrintSpec("switch_mount_rear.stl", "rot_y_pos90", "CF-PLA", False, "none"),
    "switch_mount_front.stl": PartPrintSpec("switch_mount_front.stl", "rot_y_pos90", "CF-PLA", False, "none"),
    "switch_cam_rear.stl": PartPrintSpec("switch_cam_rear.stl", "rot_y_neg90", "CF-PLA", False, "none"),
    "switch_cam_front.stl": PartPrintSpec("switch_cam_front.stl", "rot_y_neg90", "CF-PLA", False, "none"),
    "pico_keeper.stl": PartPrintSpec("pico_keeper.stl", "rot_y_neg90", "PETG", False, "none"),
    "detent_insert.stl": PartPrintSpec("detent_insert.stl", "upright", "CF-PLA", False, "none"),
    "lever_core.stl": PartPrintSpec("lever_core.stl", "rot_y_neg90", "CF-PLA", False, "none"),
    "case_rear.stl": PartPrintSpec("case_rear.stl", "flip_x_180"),
    "case_front.stl": PartPrintSpec("case_front.stl", "flip_x_180"),
    "knob.stl": PartPrintSpec("knob.stl"),
    "knob_24mm_arcade.stl": PartPrintSpec("knob_24mm_arcade.stl", "rot_y_pos90", "CF-PLA", False, "none"),
}


@dataclass(frozen=True)
class FloatingIsland:
    """Unsupported floating 3D component or mid-air Z-slice island."""
    z_mm: float
    area_mm2: float
    centroid_xy: tuple[float, float]
    kind: str  # "disconnected_body" | "midair_slice"


@dataclass(frozen=True)
class CeilingFeature:
    """Horizontal ceiling (normal_z < -0.95) classified as bridge, cantilever, pierced, or floating."""
    z_mm: float
    area_mm2: float
    kind: str  # "bridge" | "cantilever" | "pierced_ceiling" | "floating_ceiling"
    span_mm: float
    centroid_xy: tuple[float, float]


@dataclass(frozen=True)
class PartDfamAudit:
    """Complete DfAM overhang, bridge, and bed-adhesion audit for one STL."""
    stl_name: str
    orientation: str
    material: str
    uses_supports: bool
    z_height_mm: float
    component_count: int
    bed_contact_area_mm2: float
    bed_footprint_ratio: float
    floating_islands: tuple[FloatingIsland, ...]
    max_overhang_deg: float
    overhang_area_mm2: float
    overhang_island_count: int
    largest_overhang_island_mm2: float
    largest_steep_sloped_island_mm2: float
    bridge_count: int
    max_bridge_span_mm: float
    cantilever_count: int
    max_cantilever_reach_mm: float
    ceilings: tuple[CeilingFeature, ...]


def orient_for_print_bed(mesh: trimesh.Trimesh, orientation: str) -> trimesh.Trimesh:
    """Transform a CAD-frame mesh into its MK3.5S print-bed frame with Z_min = 0."""
    m = mesh.copy()
    if orientation == "rot_y_neg90":
        m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2.0, [0.0, 1.0, 0.0]))
    elif orientation == "rot_y_pos90":
        m.apply_transform(trimesh.transformations.rotation_matrix(+math.pi / 2.0, [0.0, 1.0, 0.0]))
    elif orientation == "rot_x_pos90":
        m.apply_transform(trimesh.transformations.rotation_matrix(+math.pi / 2.0, [1.0, 0.0, 0.0]))
    elif orientation == "flip_x_180":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1.0, 0.0, 0.0]))
    elif orientation != "upright":
        raise ValueError(f"Unsupported print orientation: {orientation!r}")
    m.apply_translation([0.0, 0.0, -float(m.bounds[0][2])])
    return m


def _point_to_segments_min_dist(pts: np.ndarray, seg_a: np.ndarray, seg_b: np.ndarray) -> np.ndarray:
    """Euclidean distance from each 2D point (P, 2) to the closest segment in (S, 2)."""
    ab = seg_b - seg_a
    ab_len2 = np.sum(ab * ab, axis=1) + 1e-12
    ap = pts[:, None, :] - seg_a[None, :, :]
    t = np.clip(np.sum(ap * ab[None, :, :], axis=2) / ab_len2[None, :], 0.0, 1.0)
    proj = seg_a[None, :, :] + t[:, :, None] * ab[None, :, :]
    return np.sqrt(np.min(np.sum((pts[:, None, :] - proj) ** 2, axis=2), axis=1))


def _points_in_segs(pts: np.ndarray, segs: np.ndarray) -> np.ndarray:
    """Even-odd +X ray-cast inclusion test for 2D points against closed 2D segments."""
    if len(segs) == 0 or len(pts) == 0:
        return np.zeros(len(pts), dtype=bool)
    smin = segs.reshape(-1, 2).min(axis=0)
    smax = segs.reshape(-1, 2).max(axis=0)
    in_bb = (pts[:, 0] >= smin[0]) & (pts[:, 0] <= smax[0]) & (pts[:, 1] >= smin[1]) & (pts[:, 1] <= smax[1])
    out = np.zeros(len(pts), dtype=bool)
    if not np.any(in_bb):
        return out
    sub = pts[in_bb]
    p0, p1 = segs[:, 0, :], segs[:, 1, :]
    y0, y1, x0, x1 = p0[:, 1], p1[:, 1], p0[:, 0], p1[:, 0]
    py, px = sub[:, 1:2], sub[:, 0:1]
    cond_y = (y0[None, :] > py) != (y1[None, :] > py)
    dy = np.where(np.abs(y1 - y0) > 1e-12, y1 - y0, 1e-12)
    x_int = x0[None, :] + (py - y0[None, :]) * (x1 - x0)[None, :] / dy[None, :]
    out[in_bb] = ((cond_y & (px < x_int)).sum(axis=1) % 2) == 1
    return out


def _loop_polygon_area(loop_segs: np.ndarray) -> float:
    """Compute unsigned 2D polygon area of a closed segment loop via Green's theorem."""
    p0, p1 = loop_segs[:, 0, :], loop_segs[:, 1, :]
    # Orient segments into a consistent chain using edge adjacency so shoelace is exact
    pts = loop_segs.reshape(-1, 2)
    q = np.round(pts * 1000.0).astype(np.int64)
    _, inv = np.unique(q, axis=0, return_inverse=True)
    e0, e1 = inv[0::2], inv[1::2]
    n_v = int(inv.max()) + 1
    adj: list[list[int]] = [[] for _ in range(n_v)]
    for u, v in zip(e0.tolist(), e1.tolist()):
        if u != v:
            adj[u].append(v)
            adj[v].append(u)
    v_coords = np.zeros((n_v, 2), dtype=np.float64)
    v_coords[inv] = pts
    # Walk the ring starting from vertex 0
    order = [0]
    prev = -1
    cur = 0
    for _ in range(n_v):
        nxt = next((nb for nb in adj[cur] if nb != prev), -1)
        if nxt == -1 or nxt == order[0]:
            break
        order.append(nxt)
        prev, cur = cur, nxt
    if len(order) >= 3:
        ring = v_coords[order]
        x, y = ring[:, 0], ring[:, 1]
        return 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))
    ext = np.vstack([p0, p1])
    span = ext.max(axis=0) - ext.min(axis=0)
    return float(span[0] * span[1])


def _extract_outer_loops(segs: np.ndarray) -> list[tuple[np.ndarray, np.ndarray, float]]:
    """Extract outer solid 2D contour loops (excluding interior holes) with areas."""
    if len(segs) == 0:
        return []
    pts = segs.reshape(-1, 2)
    q = np.round(pts * 1000.0).astype(np.int64)
    _, inv = np.unique(q, axis=0, return_inverse=True)
    e0, e1 = inv[0::2], inv[1::2]
    n_v = int(inv.max()) + 1
    g = csr_matrix((np.ones(len(e0)), (e0, e1)), shape=(n_v, n_v))
    g = g + g.T
    n_comp, labels = connected_components(g, directed=False)
    v_coords = np.zeros((n_v, 2), dtype=np.float64)
    v_coords[inv] = pts
    seg_comp = labels[e0]
    outer: list[tuple[np.ndarray, np.ndarray, float]] = []
    for c in range(n_comp):
        vids = np.where(labels == c)[0]
        if len(vids) < 3:
            continue
        loop_pts = v_coords[vids]
        other_segs = segs[seg_comp != c]
        if len(other_segs) > 0 and bool(_points_in_segs(loop_pts[:1], other_segs)[0]):
            continue
        loop_segs = segs[seg_comp == c]
        outer.append((loop_pts, loop_segs, _loop_polygon_area(loop_segs)))
    return outer


def _detect_floating_islands(
    mesh: trimesh.Trimesh,
    z_step: float = 0.50,
    min_island_area_mm2: float = 2.0,
    bed_tol_mm: float = 0.25,
) -> tuple[int, tuple[FloatingIsland, ...]]:
    """Detect disconnected floating 3D bodies and unsupported mid-air Z-slice islands."""
    islands: list[FloatingIsland] = []
    comps = mesh.split(only_watertight=False)
    for comp in comps:
        cmin, cmax = comp.bounds
        if float(cmin[2]) > bed_tol_mm:
            ext = cmax - cmin
            cxy = (round(float(comp.centroid[0]), 2), round(float(comp.centroid[1]), 2))
            islands.append(FloatingIsland(round(float(cmin[2]), 2), round(float(ext[0] * ext[1]), 2), cxy, "disconnected_body"))

    z_max = float(mesh.bounds[1][2])
    z_levels = np.arange(0.15, max(0.25, z_max - 0.05), z_step)
    if len(z_levels) < 2:
        return len(comps), tuple(islands)

    lines_list, _, _ = trimesh.intersections.mesh_multiplane(
        mesh, plane_origin=[0.0, 0.0, 0.0], plane_normal=[0.0, 0.0, 1.0], heights=z_levels
    )
    support_reach = max(1.2, z_step * 2.0)
    for iz in range(1, len(z_levels)):
        cur_segs, prev_segs = lines_list[iz], lines_list[iz - 1]
        if len(cur_segs) == 0:
            continue
        prev_pts = prev_segs.reshape(-1, 2) if len(prev_segs) > 0 else np.empty((0, 2))
        tree = cKDTree(prev_pts) if len(prev_pts) > 0 else None
        for loop_pts, loop_segs, area in _extract_outer_loops(cur_segs):
            if area < min_island_area_mm2:
                continue
            if tree is not None:
                dists, _ = tree.query(loop_pts, k=1)
                if float(dists.min()) <= support_reach:
                    continue
                if np.any(_points_in_segs(loop_pts, prev_segs)) or np.any(_points_in_segs(prev_pts, loop_segs)):
                    continue
            cxy = (round(float(loop_pts[:, 0].mean()), 2), round(float(loop_pts[:, 1].mean()), 2))
            islands.append(FloatingIsland(round(float(z_levels[iz]), 2), round(area, 2), cxy, "midair_slice"))
    return len(comps), tuple(islands)


def _cluster_faces(mesh: trimesh.Trimesh, face_idx: np.ndarray) -> dict[int, list[int]]:
    """Group face indices into edge-connected islands via mesh.face_adjacency."""
    mask = np.zeros(len(mesh.faces), dtype=bool)
    mask[face_idx] = True
    adj = mesh.face_adjacency
    adj_sub = adj[mask[adj[:, 0]] & mask[adj[:, 1]]]
    g = csr_matrix((np.ones(len(adj_sub)), (adj_sub[:, 0], adj_sub[:, 1])), shape=(len(mesh.faces), len(mesh.faces)))
    _, labels = connected_components(g + g.T, directed=False)
    islands: dict[int, list[int]] = {}
    for f in face_idx.tolist():
        islands.setdefault(int(labels[f]), []).append(f)
    return islands


def _audit_overhangs(
    mesh: trimesh.Trimesh,
    angle_thresh_deg: float = 45.0,
    bed_tol_mm: float = 0.25,
) -> tuple[float, float, float, int, float, float]:
    """Measure bed contact area, non-bed downward faces, and steep non-bridge sloped overhang islands."""
    normals = mesh.face_normals
    areas = mesh.area_faces
    tris = mesh.triangles
    z_max_face = tris[:, :, 2].max(axis=1)
    z_cent = tris[:, :, 2].mean(axis=1)

    bed_mask = (normals[:, 2] < -0.95) & (z_max_face <= bed_tol_mm)
    bed_area = float(areas[bed_mask].sum())

    nz_thresh = -math.cos(math.radians(angle_thresh_deg))
    ov_idx = np.where((normals[:, 2] < nz_thresh) & (~bed_mask) & (z_cent > bed_tol_mm))[0]
    if len(ov_idx) == 0:
        return bed_area, 0.0, 0.0, 0, 0.0, 0.0

    max_ov_deg = float(np.degrees(np.arcsin(np.clip(-normals[ov_idx, 2], 0.0, 1.0))).max())
    total_ov_area = float(areas[ov_idx].sum())
    islands = _cluster_faces(mesh, ov_idx)
    island_areas = [float(areas[fids].sum()) for fids in islands.values()]

    # Steep non-horizontal sloped faces (>60 deg from vertical / <30 deg from horizontal, excluding flat ceilings)
    nz_steep = -math.sin(math.radians(60.0))
    steep_idx = np.where((normals[:, 2] < nz_steep) & (normals[:, 2] >= -0.965) & (~bed_mask) & (z_cent > 0.60))[0]
    max_steep_isl = 0.0
    if len(steep_idx) > 0:
        steep_islands = _cluster_faces(mesh, steep_idx)
        max_steep_isl = max(float(areas[fids].sum()) for fids in steep_islands.values())
    return bed_area, max_ov_deg, total_ov_area, len(island_areas), max(island_areas), max_steep_isl


def _sample_tris_2d(tris_xy: np.ndarray, areas: np.ndarray) -> np.ndarray:
    """Sample vertices, edge midpoints, centroids, and interior points for 2D triangles."""
    v0, v1, v2 = tris_xy[:, 0, :], tris_xy[:, 1, :], tris_xy[:, 2, :]
    pts = [v0, v1, v2, 0.5 * (v0 + v1), 0.5 * (v1 + v2), 0.5 * (v2 + v0), tris_xy.mean(axis=1)]
    big = np.where(areas > 2.0)[0]
    if len(big):
        bary = np.array([(i / 5.0, j / 5.0, (5 - i - j) / 5.0) for i in range(1, 5) for j in range(1, 5 - i)])
        pts.append(np.einsum("ij,kjl->kil", bary, tris_xy[big]).reshape(-1, 2))
    return np.vstack(pts)


def _audit_ceilings_and_bridges(
    mesh: trimesh.Trimesh,
    ceil_z_min: float = 0.40,
    min_area_mm2: float = 0.25,
) -> tuple[CeilingFeature, ...]:
    """Cluster horizontal ceilings (normal_z < -0.95) and classify bridges vs cantilevers."""
    normals = mesh.face_normals
    areas = mesh.area_faces
    tris = mesh.triangles
    z_cent = tris[:, :, 2].mean(axis=1)
    ceil_idx = np.where((normals[:, 2] < -0.95) & (z_cent > ceil_z_min))[0]
    if len(ceil_idx) == 0:
        return ()

    adj = mesh.face_adjacency
    adj_edges = mesh.face_adjacency_edges
    islands = _cluster_faces(mesh, ceil_idx)

    island_list = [
        (fids, float(areas[fids].sum()), float(z_cent[fids].mean()))
        for fids in islands.values()
        if float(areas[fids].sum()) >= min_area_mm2
    ]
    if not island_list:
        return ()

    slice_zs = np.array([max(0.05, zc - 0.10) for _, _, zc in island_list])
    below_slices, _, _ = trimesh.intersections.mesh_multiplane(
        mesh, plane_origin=[0.0, 0.0, 0.0], plane_normal=[0.0, 0.0, 1.0], heights=slice_zs
    )

    features: list[CeilingFeature] = []
    for (fids, area, zc), bsegs in zip(island_list, below_slices):
        in0 = np.isin(adj[:, 0], fids)
        in1 = np.isin(adj[:, 1], fids)
        bedges = adj_edges[in0 ^ in1]
        if len(bedges) == 0:
            continue
        p0 = mesh.vertices[bedges[:, 0], :2]
        p1 = mesh.vertices[bedges[:, 1], :2]
        mids = 0.5 * (p0 + p1)
        if len(bsegs) > 0:
            d_below = _point_to_segments_min_dist(mids, bsegs[:, 0, :], bsegs[:, 1, :])
            sup_mask = (d_below <= 0.35) | _points_in_segs(mids, bsegs)
        else:
            sup_mask = np.zeros(len(bedges), dtype=bool)

        pts2d = _sample_tris_2d(tris[fids, :, :2], areas[fids])
        cxy = (round(float(pts2d[:, 0].mean()), 2), round(float(pts2d[:, 1].mean()), 2))
        if not np.any(sup_mask):
            diag = float(np.linalg.norm(pts2d.max(axis=0) - pts2d.min(axis=0)))
            features.append(CeilingFeature(round(zc, 2), round(area, 2), "floating_ceiling", round(diag, 2), cxy))
            continue

        dists = _point_to_segments_min_dist(pts2d, p0[sup_mask], p1[sup_mask])
        if len(bsegs) > 0:
            d_pts_below = np.where(
                _points_in_segs(pts2d, bsegs),
                0.0,
                _point_to_segments_min_dist(pts2d, bsegs[:, 0, :], bsegs[:, 1, :]),
            )
            dists = np.minimum(dists, d_pts_below)
        max_d = float(dists.max())

        # Check for floating interior bore loops piercing the flat ceiling ("Floating bridge anchors")
        uniq_v, inv_v = np.unique(bedges, return_inverse=True)
        inv_e = inv_v.reshape(-1, 2)
        eg = csr_matrix((np.ones(len(inv_e)), (inv_e[:, 0], inv_e[:, 1])), shape=(len(uniq_v), len(uniq_v)))
        n_loops, v_lbl = connected_components(eg + eg.T, directed=False)
        has_floating_hole = False
        if n_loops >= 2:
            elens = np.linalg.norm(p1 - p0, axis=1)
            e_lbl = v_lbl[inv_e[:, 0]]
            loop_bboxes = {lb: float(np.ptp(p0[e_lbl == lb], axis=0).max()) for lb in range(n_loops) if np.any(e_lbl == lb)}
            outer_lb = max(loop_bboxes, key=loop_bboxes.get)
            for lb, span_xy in loop_bboxes.items():
                if lb == outer_lb:
                    continue
                lm = e_lbl == lb
                perim = float(elens[lm].sum())
                sup_perim = float(elens[lm & sup_mask].sum())
                if perim >= 8.0 and span_xy >= 2.4 and (sup_perim / max(perim, 1e-6)) < 0.45:
                    has_floating_hole = True
                    break

        if has_floating_hole:
            features.append(CeilingFeature(round(zc, 2), round(area, 2), "pierced_ceiling", round(2.0 * max_d, 2), cxy))
            continue

        p_far = pts2d[int(np.argmax(dists))]
        vecs = mids[sup_mask] - p_far[None, :]
        vlen = np.linalg.norm(vecs, axis=1, keepdims=True)
        valid = vlen[:, 0] > 1e-4
        has_opposing = False
        if int(np.sum(valid)) >= 2:
            u = vecs[valid] / vlen[valid]
            has_opposing = bool(np.min(u @ u.T) < -0.5)

        if has_opposing:
            features.append(CeilingFeature(round(zc, 2), round(area, 2), "bridge", round(2.0 * max_d, 2), cxy))
        else:
            features.append(CeilingFeature(round(zc, 2), round(area, 2), "cantilever", round(max_d, 2), cxy))
    return tuple(features)


def audit_stl(
    stl_path: Path, orientation: str | None = None, material: str | None = None, uses_supports: bool | None = None
) -> PartDfamAudit:
    """Run full print-bed, floating-island, overhang, and bridge audit on one STL."""
    spec = PRINT_SPECS.get(stl_path.name, PartPrintSpec(stl_path.name))
    orient, mat = orientation or spec.orientation, material or spec.material
    sup = spec.uses_supports if uses_supports is None else uses_supports
    mesh = orient_for_print_bed(trimesh.load(stl_path, force="mesh"), orient)
    ext = mesh.extents
    bbox_xy_area = max(float(ext[0] * ext[1]), 1e-6)
    comp_count, floating = _detect_floating_islands(mesh)
    bed_area, max_ov_deg, ov_area, ov_islands, largest_ov, max_steep_isl = _audit_overhangs(mesh)
    ceilings = _audit_ceilings_and_bridges(mesh)
    bridges = [c for c in ceilings if c.kind in ("bridge", "pierced_ceiling")]
    cants = [c for c in ceilings if c.kind == "cantilever"]
    return PartDfamAudit(
        stl_name=stl_path.name, orientation=orient, material=mat, uses_supports=sup,
        z_height_mm=round(float(ext[2]), 2), component_count=comp_count,
        bed_contact_area_mm2=round(bed_area, 2), bed_footprint_ratio=round(bed_area / bbox_xy_area, 3),
        floating_islands=floating, max_overhang_deg=round(max_ov_deg, 1), overhang_area_mm2=round(ov_area, 2),
        overhang_island_count=ov_islands, largest_overhang_island_mm2=round(largest_ov, 2),
        largest_steep_sloped_island_mm2=round(max_steep_isl, 2),
        bridge_count=len(bridges), max_bridge_span_mm=round(max((b.span_mm for b in bridges), default=0.0), 2),
        cantilever_count=len(cants), max_cantilever_reach_mm=round(max((c.span_mm for c in cants), default=0.0), 2),
        ceilings=ceilings,
    )


def audit_all_printed_stls(
    stl_dir: Path | None = None,
    only_parts: set[str] | None = None,
) -> list[PartDfamAudit]:
    """Audit all 15 manifest printable STLs (or a filtered subset)."""
    base = stl_dir or DEFAULT_STL_DIR
    results: list[PartDfamAudit] = []
    for stl_name in PRINTED_STL_NAMES:
        stem = stl_name[:-4] if stl_name.endswith(".stl") else stl_name
        if only_parts and stl_name not in only_parts and stem not in only_parts:
            continue
        results.append(audit_stl(base / stl_name))
    return results


def format_markdown_report(audits: list[PartDfamAudit]) -> str:
    """Format a clean per-part Markdown table for CLI and PR summaries."""
    lines = [
        "| STL | Orient | Mat | Supports | Bed Area (mm²) | Float Islands | Max Ov (°) | Ov Area (mm²) | Max Ov Isl (mm²) | Max Bridge (mm) | Max Cant (mm) |",
        "| :--- | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for a in audits:
        sup_lbl = PRINT_SPECS.get(a.stl_name, PartPrintSpec(a.stl_name)).support_style if a.uses_supports else "none"
        lines.append(
            f"| `{a.stl_name}` | `{a.orientation}` | {a.material} | {sup_lbl} | "
            f"{a.bed_contact_area_mm2:.1f} | {len(a.floating_islands)} | "
            f"{a.max_overhang_deg:.1f} | {a.overhang_area_mm2:.1f} | {a.largest_overhang_island_mm2:.1f} | "
            f"{a.max_bridge_span_mm:.1f} | {a.max_cantilever_reach_mm:.1f} |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DfAM overhang, bridge span, and bed-adhesion audit for printable STLs.")
    parser.add_argument("--stl-dir", type=Path, default=DEFAULT_STL_DIR, help="Directory containing printable STLs.")
    parser.add_argument("--only", nargs="+", help="Restrict audit to specific STL names or stems.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of a Markdown table.")
    args = parser.parse_args(argv)

    audits = audit_all_printed_stls(args.stl_dir, set(args.only) if args.only else None)
    if args.json:
        print(json.dumps([asdict(a) for a in audits], indent=2))
    else:
        print(format_markdown_report(audits))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

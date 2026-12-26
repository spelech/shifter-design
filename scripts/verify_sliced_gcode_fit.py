#!/usr/bin/env python3
"""Reconstruct 3D extruded bead geometry from PrusaSlicer G-code to verify hardware fit & multi-wall backing."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np

FILAMENT_AREA = math.pi * (1.75 / 2.0) ** 2
SKIP_TYPES = {"Skirt/Brim", "Support material", "Support material interface", "Custom", "Wipe tower"}


@dataclass
class ExtrudedModel:
    """3D extruded capsule segments in CAD assembly coordinates: (x0, y0, x1, y1, z_bot, z_top, half_w)."""

    segs: np.ndarray  # shape (N, 7)

    def count_tracks_in_box(self, xmin: float, xmax: float, ymin: float, ymax: float, zmin: float, zmax: float) -> int:
        """Count distinct extruded bead crossings through a 3D probe box (2D Liang-Barsky clip per layer)."""
        mz = 0.5 * (self.segs[:, 4] + self.segs[:, 5])
        cand = self.segs[(mz >= zmin) & (mz <= zmax)]
        hits = 0
        for x0, y0, x1, y1, _zb, _zt, hw in cand:
            # Sample 9 points along segment to test whether its extruded width enters [xmin,xmax]x[ymin,ymax]
            ts = np.linspace(0.0, 1.0, 9)
            xs = x0 + ts * (x1 - x0)
            ys = y0 + ts * (y1 - y0)
            if np.any((xs + hw >= xmin) & (xs - hw <= xmax) & (ys + hw >= ymin) & (ys - hw <= ymax)):
                hits += 1
        return hits

    def max_intrusion(self, pts: np.ndarray) -> tuple[float, np.ndarray | None]:
        """Return max bead intrusion (mm) into hardware sample points (shape M, 3)."""
        worst = 0.0
        worst_pt = None
        for pt in pts:
            px, py, pz = float(pt[0]), float(pt[1]), float(pt[2])
            z_mask = (pz >= self.segs[:, 4] + 0.02) & (pz <= self.segs[:, 5] - 0.02)
            if not np.any(z_mask):
                continue
            sub = self.segs[z_mask]
            ax, ay, bx, by, hw = sub[:, 0], sub[:, 1], sub[:, 2], sub[:, 3], sub[:, 6]
            dx, dy = bx - ax, by - ay
            l2 = dx * dx + dy * dy + 1e-12
            t = np.clip(((px - ax) * dx + (py - ay) * dy) / l2, 0.0, 1.0)
            cx, cy = ax + t * dx, ay + t * dy
            dist = np.hypot(px - cx, py - cy)
            intr = hw - dist
            m = float(np.max(intr))
            if m > worst:
                worst = m
                worst_pt = pt
        return worst, worst_pt


def parse_gcode_to_cad(
    gcode_path: Path,
    cad_bbox_min: tuple[float, float, float],
    cad_bbox_max: tuple[float, float, float],
    orientation: str = "upright",
) -> ExtrudedModel:
    """Parse ASCII PrusaSlicer G-code extrusions and map print-bed coordinates back into CAD space."""
    cur_type = "Perimeter"
    x = y = z = 0.0
    layer_h = 0.20
    prev_z = 0.0
    raw: list[tuple[float, float, float, float, float, float, float]] = []

    re_x = re.compile(r"X([-\d.]+)")
    re_y = re.compile(r"Y([-\d.]+)")
    re_z = re.compile(r"Z([-\d.]+)")
    re_e = re.compile(r"E([-\d.]+)")

    for line in gcode_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith(";TYPE:"):
            cur_type = line[6:].strip()
            continue
        if not line.startswith(("G0 ", "G1 ")):
            continue
        mx, my, mz, me = re_x.search(line), re_y.search(line), re_z.search(line), re_e.search(line)
        nx = float(mx.group(1)) if mx else x
        ny = float(my.group(1)) if my else y
        if mz:
            nz = float(mz.group(1))
            if nz > prev_z + 0.04 and nz - prev_z < 0.45:
                layer_h = nz - prev_z
            if nz != z:
                prev_z = z
            z = nz
        de = float(me.group(1)) if me else 0.0
        if de > 0.0005 and cur_type not in SKIP_TYPES:
            seg_l = math.hypot(nx - x, ny - y)
            if seg_l > 0.08:
                w = min(0.85, max(0.32, (de * FILAMENT_AREA) / (seg_l * max(0.10, layer_h))))
                raw.append((x, y, nx, ny, z - layer_h, z, 0.5 * w))
        x, y = nx, ny

    arr = np.array(raw, dtype=np.float64)
    # Compute print-bed bounding box of extruded bead centers + half-widths
    bx_min = float(np.min(np.minimum(arr[:, 0], arr[:, 2]) - arr[:, 6]))
    bx_max = float(np.max(np.maximum(arr[:, 0], arr[:, 2]) + arr[:, 6]))
    by_min = float(np.min(np.minimum(arr[:, 1], arr[:, 3]) - arr[:, 6]))
    by_max = float(np.max(np.maximum(arr[:, 1], arr[:, 3]) + arr[:, 6]))
    bz_min = float(np.min(arr[:, 4]))
    bz_max = float(np.max(arr[:, 5]))

    cx0, cy0, cz0 = 0.5 * (bx_min + bx_max), 0.5 * (by_min + by_max), bz_min
    cad_cx = 0.5 * (cad_bbox_min[0] + cad_bbox_max[0])
    cad_cy = 0.5 * (cad_bbox_min[1] + cad_bbox_max[1])

    out = np.zeros_like(arr)
    out[:, 6] = arr[:, 6]
    if orientation == "upright":
        out[:, 0] = arr[:, 0] - cx0 + cad_cx
        out[:, 2] = arr[:, 2] - cx0 + cad_cx
        out[:, 1] = arr[:, 1] - cy0 + cad_cy
        out[:, 3] = arr[:, 3] - cy0 + cad_cy
        out[:, 4] = arr[:, 4] - cz0 + cad_bbox_min[2]
        out[:, 5] = arr[:, 5] - cz0 + cad_bbox_min[2]
    elif orientation == "flip_x_180":
        # --rotate-x 180: X_cad = X_bed, Y_cad = -Y_bed, Z_cad = cad_zmax - Z_bed
        out[:, 0] = arr[:, 0] - cx0 + cad_cx
        out[:, 2] = arr[:, 2] - cx0 + cad_cx
        out[:, 1] = -(arr[:, 1] - cy0) + cad_cy
        out[:, 3] = -(arr[:, 3] - cy0) + cad_cy
        out[:, 4] = cad_bbox_max[2] - (arr[:, 5] - cz0)
        out[:, 5] = cad_bbox_max[2] - (arr[:, 4] - cz0)
    elif orientation == "rot_y_neg90":
        # --rotate-y -90 (-X cheek on bed):
        # PrusaSlicer R_y(-90): X_bed = -Z_cad, Y_bed = Y_cad, Z_bed = X_cad - cad_xmin
        # Note: segment endpoints in CAD YZ plane become (Y_bed, -X_bed) while Z_bed is X_cad!
        # Store CAD (Y_cad, Z_cad) as 2D capsule plane and X_cad as layer axis?
        # Even cleaner: keep (X_cad, Y_cad, Z_cad) by storing 3D capsules on X_cad layers!
        cad_cz = 0.5 * (cad_bbox_min[2] + cad_bbox_max[2])
        _ = bz_max
        # For rot_y_neg90 we map (u, v, w_layer) = (Y_cad, Z_cad, X_cad) when querying, OR store X_cad/Y_cad/Z_cad:
        # Here we return in (Y_cad, Z_cad, X_cad_bot, X_cad_top) if needed, handled by LeverCoreSlicedView below.
        out[:, 0] = arr[:, 1] - cy0 + cad_cy          # u = Y_cad
        out[:, 2] = arr[:, 3] - cy0 + cad_cy
        out[:, 1] = -(arr[:, 0] - cx0) + cad_cz       # v = Z_cad
        out[:, 3] = -(arr[:, 2] - cx0) + cad_cz
        out[:, 4] = arr[:, 4] - cz0 + cad_bbox_min[0] # layer = X_cad
        out[:, 5] = arr[:, 5] - cz0 + cad_bbox_min[0]
    elif orientation == "rot_y_pos90":
        # --rotate-y +90 (+X face on bed): X_bed = Z_cad, Y_bed = Y_cad, Z_bed = cad_xmax - X_cad
        cad_cz = 0.5 * (cad_bbox_min[2] + cad_bbox_max[2])
        out[:, 0] = arr[:, 1] - cy0 + cad_cy
        out[:, 2] = arr[:, 3] - cy0 + cad_cy
        out[:, 1] = (arr[:, 0] - cx0) + cad_cz
        out[:, 3] = (arr[:, 2] - cx0) + cad_cz
        out[:, 4] = cad_bbox_max[0] - (arr[:, 5] - cz0)
        out[:, 5] = cad_bbox_max[0] - (arr[:, 4] - cz0)
    elif orientation == "rot_x_pos90":
        # --rotate-x +90 (-Y side on bed): X_bed = X_cad, Y_bed = -Z_cad, Z_bed = Y_cad - cad_ymin
        cad_cz = 0.5 * (cad_bbox_min[2] + cad_bbox_max[2])
        out[:, 0] = arr[:, 0] - cx0 + cad_cx
        out[:, 2] = arr[:, 2] - cx0 + cad_cx
        out[:, 1] = -(arr[:, 1] - cy0) + cad_cz
        out[:, 3] = -(arr[:, 3] - cy0) + cad_cz
        out[:, 4] = arr[:, 4] - cz0 + cad_bbox_min[1]
        out[:, 5] = arr[:, 5] - cz0 + cad_bbox_min[1]
    else:
        raise ValueError(f"Unknown orientation: {orientation}")
    return ExtrudedModel(segs=out)


def sample_cylinder_z(cx: float, cy: float, r: float, z0: float, z1: float, n_ang: int = 24, n_z: int = 5) -> np.ndarray:
    angs = np.linspace(0.0, 2.0 * math.pi, n_ang, endpoint=False)
    zs = np.linspace(z0, z1, n_z)
    pts = []
    for z in zs:
        for a in angs:
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return np.array(pts, dtype=np.float64)


def sample_box(xmin: float, xmax: float, ymin: float, ymax: float, zmin: float, zmax: float, n: int = 5) -> np.ndarray:
    xs = np.linspace(xmin, xmax, n)
    ys = np.linspace(ymin, ymax, n)
    zs = np.linspace(zmin, zmax, n)
    grid = np.meshgrid(xs, ys, zs, indexing="ij")
    return np.stack([g.ravel() for g in grid], axis=-1)


def _stl_bounds(stl_path: Path) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """Read live (min_xyz, max_xyz) bounds from a binary STL so G-code alignment never drifts."""
    import trimesh

    mesh = trimesh.load(stl_path, force="mesh")
    bmin, bmax = mesh.bounds
    return (float(bmin[0]), float(bmin[1]), float(bmin[2])), (float(bmax[0]), float(bmax[1]), float(bmax[2]))


def verify_base_core_sliced(gcode_path: Path, stl_path: Path | None = None) -> dict[str, float | int]:
    """Verify 3D sliced extrusions of base_core against OTS hardware & multi-wall nut backing."""
    from cad.b123d import params as P

    stl = stl_path or (Path(__file__).resolve().parent.parent / "cad" / "stl" / "base_core.stl")
    cad_min, cad_max = _stl_bounds(stl)
    em = parse_gcode_to_cad(gcode_path, cad_min, cad_max, "upright")

    def _cant_pts(pts: np.ndarray, sy: float) -> np.ndarray:
        ang = math.radians(sy * P.SPR_CANT_DEG)
        ca, sa = math.cos(ang), math.sin(ang)
        y0, z0 = sy * P.SPR_Y, P.SPR_CANT_PIVOT_Z
        dy, dz = pts[:, 1] - y0, pts[:, 2] - z0
        return np.column_stack([pts[:, 0], y0 + dy * ca - dz * sa, z0 + dy * sa + dz * ca])

    hw_checks = {
        "spring_pin_heads_91259A621": np.vstack([
            _cant_pts(sample_cylinder_z(0.0, -P.SPR_Y, 14.29 / 2 - 0.12, P.PIN_Z_BOT + 0.30, P.SPR_SEAT_Z - 0.30), -1.0),
            _cant_pts(sample_cylinder_z(0.0, P.SPR_Y, 14.29 / 2 - 0.12, P.PIN_Z_BOT + 0.30, P.SPR_SEAT_Z - 0.30), 1.0),
        ]),
        "die_springs_9573K32": np.vstack([
            _cant_pts(sample_cylinder_z(0.0, -P.SPR_Y, 18.80 / 2 - 0.10, P.SPR_SEAT_Z + 0.40, 31.50), -1.0),
            _cant_pts(sample_cylinder_z(0.0, P.SPR_Y, 18.80 / 2 - 0.10, P.SPR_SEAT_Z + 0.40, 31.50), 1.0),
        ]),
        "pillars_5537T951": np.vstack([
            sample_box(20.15, 25.85, -17.90, 17.90, 0.40, 31.50),
            sample_box(-25.85, -20.15, -17.90, 17.90, 0.40, 31.50),
        ]),
    }
    report: dict[str, float | int] = {}
    for name, pts in hw_checks.items():
        intr, wpt = em.max_intrusion(pts)
        assert intr <= 0.25, f"Sliced base_core extrusion intrudes {intr:.2f} mm into {name} at {wpt}"
        report[f"intr_{name}"] = round(intr, 3)

    wall_probes = {
        "rear_lock_nut_rear_wall": (-22.0, -18.5, P.CASE_LOCK_REAR_Y - 5.2, P.CASE_LOCK_REAR_Y - 2.6, 4.0, 6.0),
        "spring_cup_floor_rear": (-6.0, 6.0, -P.SPR_Y - 5.0, -P.SPR_Y + 5.0, 0.4, 2.0),
    }
    for wname, box in wall_probes.items():
        cnt = em.count_tracks_in_box(*box)
        assert cnt >= 4, f"Sliced base_core wall '{wname}' has only {cnt} extruded tracks (< 4)!"
        report[f"tracks_{wname}"] = cnt
    return report


def verify_lever_core_sliced_flat_x(gcode_path: Path, stl_path: Path | None = None) -> dict[str, float | int]:
    """Verify 3D sliced extrusions of lever_core (-X flat on bed) against OTS hardware & multi-wall backing."""
    from cad.b123d import params as P

    stl = stl_path or (Path(__file__).resolve().parent.parent / "cad" / "stl" / "lever_core.stl")
    cad_min, cad_max = _stl_bounds(stl)
    em = parse_gcode_to_cad(gcode_path, cad_min, cad_max, "rot_y_neg90")

    # Hardware clearance points mapped to (u=Y_cad, v=Z_cad, w_layer=X_cad)
    def to_uvx(pts_xyz: np.ndarray) -> np.ndarray:
        return np.column_stack([pts_xyz[:, 1], pts_xyz[:, 2], pts_xyz[:, 0]])

    hw_checks = {
        "spine_47065T259": to_uvx(sample_box(-10.95, 10.95, -45.0, 45.0, 48.60, 53.00, n=6)),
        "bushing_left_6338K453": to_uvx(
            np.column_stack([
                np.repeat(np.linspace(-15.8, -8.5, 4), 16),
                np.tile((11.18 / 2 - 0.12) * np.cos(np.linspace(0, 2 * math.pi, 16, endpoint=False)), 4),
                60.0 + np.tile((11.18 / 2 - 0.12) * np.sin(np.linspace(0, 2 * math.pi, 16, endpoint=False)), 4),
            ])
        ),
        "plunger_body_3408A87": to_uvx(sample_cylinder_z(0.0, 0.0, 15.88 / 2 - 0.15, 15.4, 30.1)),
        "jam_nut_94846A213": to_uvx(sample_box(-8.0, 12.0, -11.75, 11.75, 17.20, 26.60, n=5)),
        "brass_locknut_50785K142": to_uvx(sample_cylinder_z(0.0, 0.0, 13.75 / 2, P.CPL_BOT_Z0 + 0.3, P.CPL_BOT_Z0 + 6.0)),
    }
    report: dict[str, float | int] = {}
    for name, pts in hw_checks.items():
        intr, wpt = em.max_intrusion(pts)
        assert intr <= 0.25, f"Sliced lever_core (-X down) intrudes {intr:.2f} mm into {name} at (Y,Z,X)={wpt}"
        report[f"intr_{name}"] = round(intr, 3)

    # Multi-wall track checks on a narrow 0.5 mm X-layer band in (ymin, ymax, zmin, zmax, xmin_layer, xmax_layer)
    wall_probes = {
        "jam_nut_front_wall_yz": (12.15, 14.10, 18.5, 25.0, 10.2, 10.7),
        "jam_nut_rear_wall_yz": (-14.10, -12.15, 18.5, 25.0, 10.2, 10.7),
        "jam_nut_bottom_lip_yz": (-10.0, 10.0, 15.10, 16.70, 10.2, 10.7),
        "collar_top_wall_yz": (-12.0, 12.0, 80.5, 83.8, -5.0, -4.5),
    }
    for wname, box in wall_probes.items():
        cnt = em.count_tracks_in_box(*box)
        assert cnt >= 4, f"Sliced lever_core wall '{wname}' has only {cnt} extruded tracks (< 4)!"
        report[f"tracks_{wname}"] = cnt
    return report


def assert_mesh_min_structural_walls(
    stl_path: Path,
    min_wall_mm: float = 1.70,
    allow_zones: list[tuple[float, float]] | None = None,
    min_facet_area_mm2: float = 1.8,
) -> None:
    """Raycast opposing structural facets (>= min_facet_area_mm2) to forbid thin walls."""
    import struct

    b = stl_path.read_bytes()
    n = struct.unpack_from("<I", b, 80)[0]
    tris = np.array([struct.unpack_from("<12f", b, 84 + i * 50)[3:12] for i in range(n)], dtype=np.float64).reshape(n, 3, 3)
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    cross = np.cross(v1 - v0, v2 - v0)
    areas = 0.5 * np.linalg.norm(cross, axis=1)
    normals = cross / (2 * areas[:, None] + 1e-12)
    centers = tris.mean(axis=1)
    edge1, edge2 = v1 - v0, v2 - v0

    for idx in np.where(areas >= min_facet_area_mm2)[0]:
        o = centers[idx] - normals[idx] * 1e-3
        # Skip explicitly allowed compliant/diaphragm Z-zones (zmin, zmax)
        if allow_zones and any(z0 <= o[2] <= z1 for z0, z1 in allow_zones):
            continue
        d = -normals[idx]
        h = np.cross(d, edge2)
        a = np.einsum("ij,ij->i", edge1, h)
        mask = np.abs(a) > 1e-8
        f = np.zeros_like(a)
        f[mask] = 1.0 / a[mask]
        s = o - v0
        u = f * np.einsum("ij,ij->i", s, h)
        mask &= (u >= 0.0) & (u <= 1.0)
        q = np.cross(s, edge1)
        v = f * np.einsum("j,ij->i", d, q)
        mask &= (v >= 0.0) & (u + v <= 1.0)
        t = f * np.einsum("ij,ij->i", edge2, q)
        mask &= (t > 0.03) & (t < min_wall_mm)
        if np.any(mask):
            cand = np.where(mask)[0]
            opp = cand[np.dot(normals[cand], d) > 0.80]
            if len(opp):
                t_min = float(t[opp].min())
                raise AssertionError(
                    f"Thin wall {t_min:.2f} mm (< {min_wall_mm:.2f} mm) in {stl_path.name} at "
                    f"({o[0]:.2f}, {o[1]:.2f}, {o[2]:.2f}) area={areas[idx]:.1f} mm^2"
                )


def assert_mesh_no_flimsy_posts(
    stl_path: Path,
    max_area_mm2: float = 16.0,
    max_height_mm: float = 6.5,
    max_slenderness: float = 3.5,
    xy_step: float = 0.75,
    z_step: float = 1.0,
) -> None:
    """Flag tall, unbraced slender Z-slice islands (cantilever posts prone to layer-line snap)."""
    from cad.fea_solver import voxelize_stl

    mask, (x0, y0, z0) = voxelize_stl(stl_path, (xy_step, xy_step, z_step))
    nx, ny, nz = mask.shape
    px_area = xy_step * xy_step
    slender = np.zeros_like(mask)

    for iz in range(nz):
        sl = mask[:, :, iz]
        if not sl.any():
            continue
        vis = np.zeros((nx, ny), dtype=bool)
        xs, ys = np.nonzero(sl)
        for sx, sy in zip(xs.tolist(), ys.tolist()):
            if vis[sx, sy]:
                continue
            comp: list[tuple[int, int]] = []
            stack = [(sx, sy)]
            vis[sx, sy] = True
            while stack:
                cx, cy = stack.pop()
                comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    nx_i = cx + dx
                    if 0 <= nx_i < nx:
                        for dy in (-1, 0, 1):
                            ny_i = cy + dy
                            if 0 <= ny_i < ny and sl[nx_i, ny_i] and not vis[nx_i, ny_i]:
                                vis[nx_i, ny_i] = True
                                stack.append((nx_i, ny_i))
            if len(comp) * px_area < max_area_mm2:
                for cx, cy in comp:
                    slender[cx, cy, iz] = True

    vis3 = np.zeros_like(slender)
    xs, ys, zs = np.nonzero(slender)
    for sx, sy, sz in zip(xs.tolist(), ys.tolist(), zs.tolist()):
        if vis3[sx, sy, sz]:
            continue
        comp3: list[tuple[int, int, int]] = []
        stack3 = [(sx, sy, sz)]
        vis3[sx, sy, sz] = True
        while stack3:
            cx, cy, cz = stack3.pop()
            comp3.append((cx, cy, cz))
            for dx, dy, dz in ((-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)):
                nx_i, ny_i, nz_i = cx + dx, cy + dy, cz + dz
                if (
                    0 <= nx_i < nx
                    and 0 <= ny_i < ny
                    and 0 <= nz_i < nz
                    and slender[nx_i, ny_i, nz_i]
                    and not vis3[nx_i, ny_i, nz_i]
                ):
                    vis3[nx_i, ny_i, nz_i] = True
                    stack3.append((nx_i, ny_i, nz_i))
        arr = np.array(comp3, dtype=np.int32)
        z_lo, z_hi = int(arr[:, 2].min()), int(arr[:, 2].max())
        h_mm = (z_hi - z_lo + 1) * z_step
        mean_area = (len(comp3) / (z_hi - z_lo + 1)) * px_area
        slenderness = h_mm / math.sqrt(max(mean_area, 1e-6))
        if h_mm > max_height_mm and slenderness > max_slenderness:
            raise AssertionError(
                f"Flimsy tall post in {stl_path.name}: height={h_mm:.1f} mm, "
                f"area={mean_area:.1f} mm^2 (slenderness={slenderness:.2f} > {max_slenderness:.2f}) "
                f"at X={x0 + arr[:, 0].mean() * xy_step:.1f}, Y={y0 + arr[:, 1].mean() * xy_step:.1f}, "
                f"Z={z0 + z_lo * z_step:.1f}..{z0 + (z_hi + 1) * z_step:.1f}"
            )

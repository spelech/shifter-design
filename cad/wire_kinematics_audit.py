#!/usr/bin/env python3
"""Wire-harness mechanical kinematics audit: 3D bend radius, arc-length invariance, & dynamic clearance.

Driven strictly by Single Source of Truth wire paths from `cad.b123d.electrical`,
`cad.b123d.vendor_aux`, `cad.b123d.params`, and real `manifold3d` assembly STLs.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

import manifold3d
import numpy as np
from scipy.optimize import brentq

from cad.b123d import params as P
from cad.b123d.electrical import TERMINAL_PORTS, base_wire_paths, pico_pigtail_paths, sim_flex_wire_targets
from cad.b123d.vendor_aux import sloop_wire_paths, wire_harness_paths
from cad.collision_check import OTS_DIR, STL_DIR, _load_manifold, _rotate_around_pivot

STATIC_BEND_FACTOR = 5.0   # 22 AWG stranded static minimum bend radius (>= 5x OD)
DYNAMIC_BEND_FACTOR = 8.0  # 22 AWG stranded cyclic flex minimum bend radius (>= 8x OD)
FLEX_WIRE_OD_MM = 1.56     # 22 AWG stranded PVC/silicone insulation OD (r = 0.78 mm)

MAX_ARC_DELTA_MM = 0.10
MAX_AXIAL_STRAIN_PCT = 0.15
MIN_SLACK_MM = 5.0
MIN_SLACK_RATIO = 1.05

# Lever conduit exit mouth from cad/b123d/part_lever.py (_wire_conduit_cutout)
_CONDUIT_EXIT_PT = np.array([13.50, 29.00, 67.20], dtype=np.float64)
_CONDUIT_EXIT_RAW = np.array([8.00, 14.50, -1.65], dtype=np.float64)
_CONDUIT_EXIT_DIR = _CONDUIT_EXIT_RAW / float(np.linalg.norm(_CONDUIT_EXIT_RAW))
_CONDUIT_EXIT_LAT = np.array([-_CONDUIT_EXIT_DIR[1], _CONDUIT_EXIT_DIR[0], 0.0], dtype=np.float64)
_CONDUIT_EXIT_LAT /= float(np.linalg.norm(_CONDUIT_EXIT_LAT))
_CONDUIT_EXIT_UP = np.cross(_CONDUIT_EXIT_DIR, _CONDUIT_EXIT_LAT)

FLAG_7820K11_SIZE_XYZ = (10.0, 6.0, 6.8)
FLAG_7820K11_X_OFFSET = -1.5


@dataclass(frozen=True)
class BendRadiusResult:
    wire_id: str
    harness: str
    mode: Literal["static", "dynamic"]
    od_mm: float
    min_bend_radius_mm: float
    limit_factor: float
    min_allowed_mm: float
    ratio_to_od: float
    worst_angle_deg: float | None
    passed: bool


@dataclass(frozen=True)
class ArcLengthResult:
    wire_id: str
    od_mm: float
    lengths_by_angle_mm: dict[float, float]
    chords_by_angle_mm: dict[float, float]
    nominal_length_mm: float
    delta_length_mm: float
    axial_strain_pct: float
    min_slack_mm: float
    min_slack_ratio: float
    min_bend_radius_mm: float
    passed: bool


@dataclass(frozen=True)
class ClearanceResult:
    subject: str
    obstacle: str
    worst_angle_deg: float | None
    interference_vol_mm3: float
    min_clearance_mm: float
    passed: bool


@dataclass(frozen=True)
class UsbEntryResult:
    clearance_neg_x_mm: float
    clearance_pos_x_mm: float
    clearance_pos_z_mm: float
    case_front_min_clearance_mm: float
    sweep_interference_vol_mm3: float
    base_elec_interference_vol_mm3: float
    passed: bool


@dataclass(frozen=True)
class WireKinematicsAuditReport:
    bend_radii: list[BendRadiusResult]
    arc_lengths: list[ArcLengthResult]
    clearances: list[ClearanceResult]
    usb_entry: UsbEntryResult

    @property
    def all_passed(self) -> bool:
        return all(r.passed for r in (*self.bend_radii, *self.arc_lengths, *self.clearances)) and self.usb_entry.passed


class _TriMeshIndex:
    """Exact vectorized point-to-triangle distance evaluator with per-triangle bounding-sphere pruning."""

    def __init__(self, manifold: manifold3d.Manifold) -> None:
        me = manifold.to_mesh()
        verts = np.asarray(me.vert_properties[:, :3], dtype=np.float64)
        tris = np.asarray(me.tri_verts, dtype=np.int64)
        self.v0, self.v1, self.v2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
        self.centroids = (self.v0 + self.v1 + self.v2) / 3.0
        self.tri_r = np.maximum.reduce([
            np.linalg.norm(self.v0 - self.centroids, axis=1),
            np.linalg.norm(self.v1 - self.centroids, axis=1),
            np.linalg.norm(self.v2 - self.centroids, axis=1),
        ])

    def min_distance(self, pts: np.ndarray) -> float:
        if len(pts) == 0:
            return float("inf")
        best = float("inf")
        for p in pts:
            lb = np.linalg.norm(self.centroids - p, axis=1) - self.tri_r
            cand = np.flatnonzero(lb < best)
            if len(cand) > 0:
                best = min(best, _pt_to_tris_exact(p, self.v0[cand], self.v1[cand], self.v2[cand]))
        return best


def _pt_to_tris_exact(p: np.ndarray, a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    """Vectorized exact point-to-triangle Euclidean distance (Ericson algorithm)."""
    ab, ac, ap, bp, cp = b - a, c - a, p - a, p - b, p - c
    d1, d2 = np.einsum("ij,ij->i", ab, ap), np.einsum("ij,ij->i", ac, ap)
    d3, d4 = np.einsum("ij,ij->i", ab, bp), np.einsum("ij,ij->i", ac, bp)
    d5, d6 = np.einsum("ij,ij->i", ab, cp), np.einsum("ij,ij->i", ac, cp)
    vc, vb, va = d1 * d4 - d3 * d2, d5 * d2 - d1 * d6, d3 * d6 - d5 * d4
    denom = 1.0 / np.where(np.abs(va + vb + vc) > 1e-18, va + vb + vc, 1.0)
    closest = a + ab * (vb * denom)[:, None] + ac * (vc * denom)[:, None]

    m_a, m_b, m_c = (d1 <= 0.0) & (d2 <= 0.0), (d3 >= 0.0) & (d4 <= d3), (d6 >= 0.0) & (d5 <= d6)
    m_ab = (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0) & (~m_a) & (~m_b)
    m_ac = (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0) & (~m_a) & (~m_c)
    m_bc = (va <= 0.0) & ((d4 - d3) >= 0.0) & ((d5 - d6) >= 0.0) & (~m_b) & (~m_c)

    if np.any(m_ab):
        den = d1[m_ab] - d3[m_ab]
        closest[m_ab] = a[m_ab] + ab[m_ab] * (d1[m_ab] / np.where(np.abs(den) > 1e-18, den, 1.0))[:, None]
    if np.any(m_ac):
        den = d2[m_ac] - d6[m_ac]
        closest[m_ac] = a[m_ac] + ac[m_ac] * (d2[m_ac] / np.where(np.abs(den) > 1e-18, den, 1.0))[:, None]
    if np.any(m_bc):
        num = d4[m_bc] - d3[m_bc]
        den = num + (d5[m_bc] - d6[m_bc])
        closest[m_bc] = b[m_bc] + (c[m_bc] - b[m_bc]) * (num / np.where(np.abs(den) > 1e-18, den, 1.0))[:, None]
    closest[m_a], closest[m_b], closest[m_c] = a[m_a], b[m_b], c[m_c]
    return float(np.min(np.linalg.norm(closest - p, axis=1)))


def discrete_min_bend_radius(pts: np.ndarray) -> float:
    """Compute minimum 3D bend radius R_min = 1/kappa_max via 3-point Menger curvature."""
    arr = np.asarray(pts, dtype=np.float64)
    if len(arr) < 3:
        return float("inf")
    kmax = 0.0
    for i in range(1, len(arr) - 1):
        ab, bc, ac = arr[i] - arr[i - 1], arr[i + 1] - arr[i], arr[i + 1] - arr[i - 1]
        denom = float(np.linalg.norm(ab) * np.linalg.norm(bc) * np.linalg.norm(ac))
        if denom > 1e-12:
            kmax = max(kmax, (2.0 * float(np.linalg.norm(np.cross(ab, bc)))) / denom)
    return (1.0 / kmax) if kmax > 1e-12 else float("inf")


def polyline_arc_length(pts: np.ndarray) -> float:
    """Return total 3D piecewise-linear arc length of a sampled curve."""
    arr = np.asarray(pts, dtype=np.float64)
    return 0.0 if len(arr) < 2 else float(np.sum(np.linalg.norm(np.diff(arr, axis=0), axis=1)))


def evaluate_bend_radius(
    wire_id: str,
    harness: str,
    mode: Literal["static", "dynamic"],
    pts: np.ndarray | list[tuple[float, float, float]],
    od_mm: float,
    worst_angle_deg: float | None = None,
) -> BendRadiusResult:
    """Evaluate a single 3D wire path against 22 AWG static/dynamic bend-radius limits."""
    r_min = discrete_min_bend_radius(np.asarray(pts, dtype=np.float64))
    factor = STATIC_BEND_FACTOR if mode == "static" else DYNAMIC_BEND_FACTOR
    min_allowed = factor * od_mm
    ratio = r_min / od_mm if math.isfinite(r_min) else float("inf")
    return BendRadiusResult(
        wire_id, harness, mode, od_mm, r_min, factor, min_allowed, ratio, worst_angle_deg, r_min >= min_allowed
    )


def _rot_pt_pivot(pt: np.ndarray, ang_deg: float) -> np.ndarray:
    ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
    y, z = pt[1], pt[2] - P.PIVOT_Z
    return np.array([pt[0], y * ca + z * sa, P.PIVOT_Z - y * sa + z * ca], dtype=np.float64)


def _rot_vec_pivot(vec: np.ndarray, ang_deg: float) -> np.ndarray:
    ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
    return np.array([vec[0], vec[1] * ca + vec[2] * sa, -vec[1] * sa + vec[2] * ca], dtype=np.float64)


def _sample_cubic_bezier(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, steps: int = 80) -> np.ndarray:
    t = np.linspace(0.0, 1.0, steps + 1)[:, None]
    u = 1.0 - t
    return (u**3) * p0 + 3.0 * (u**2) * t * p1 + 3.0 * u * (t**2) * p2 + (t**3) * p3


def _flex_wire_specs() -> list[tuple[str, tuple[float, float], float, float, float, float]]:
    t = sim_flex_wire_targets()
    tz = t["TB_WIRE_Z"]
    return [
        ("flex_p0_led_pwm", (0.95, -0.95), 16.50, t["TB_P0_Y"], tz, 0.0),
        ("flex_p1b_led_gnd", (-0.95, -0.95), 18.90, t["TB_P1_Y"] - 0.65, tz - 0.55, 0.0),
        ("flex_p1a_btn_com", (0.95, 0.95), 17.70, t["TB_P1_Y"] + 0.65, tz + 0.55, 5.2),
        ("flex_p2_btn_no", (-0.95, 0.95), 20.10, t["TB_P2_Y"], tz, 5.2),
    ]


def _flex_ctrl_points(
    e_off: tuple[float, float], xl: float, ty: float, tze: float, dz_a: float, ang_deg: float, bow_scale: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    tx = sim_flex_wire_targets()["TB_P0_X"]
    p0 = _rot_pt_pivot(
        _CONDUIT_EXIT_PT + 2.5 * _CONDUIT_EXIT_DIR + e_off[0] * _CONDUIT_EXIT_LAT + e_off[1] * _CONDUIT_EXIT_UP,
        ang_deg,
    )
    # 4 non-crossing inboard lanes (X=16.5..20.1 < 21.0): clears ots_wagos (X<=15.15), ots_base_wires & case_front
    d = _rot_vec_pivot(_CONDUIT_EXIT_DIR, ang_deg)
    p1_r = p0 + (18.0 + 1.3 * bow_scale) * d + np.array([0.0, 1.5 + 0.6 * bow_scale, 2.5 + 1.2 * bow_scale + 0.4 * dz_a])
    p1 = np.array([0.65 * p1_r[0] + 0.35 * xl, p1_r[1], p1_r[2]], dtype=np.float64)
    p2 = np.array([xl, ty - 22.0, 48.0 + 2.6 * bow_scale + dz_a])
    return p0, p1, p2, np.array([tx + 4.50, ty, tze]), np.array([tx + 0.35, ty, tze])


def dynamic_flex_loop_paths(
    angles: tuple[float, ...] = P.SWEEP_ANGLES_DEG, steps: int = 80
) -> dict[str, dict[float, tuple[np.ndarray, np.ndarray]]]:
    """Solve inextensible constant-arc-length 3D flex-loop curves across lever sweep angles."""
    out: dict[str, dict[float, tuple[np.ndarray, np.ndarray]]] = {}
    for wire_id, e_off, xl, ty, tze, dz_a in _flex_wire_specs():
        l_ref = polyline_arc_length(_sample_cubic_bezier(*_flex_ctrl_points(e_off, xl, ty, tze, dz_a, -P.MAX_THROW_DEG, 0.0)[:4], steps))
        per_ang: dict[float, tuple[np.ndarray, np.ndarray]] = {}
        for ang in angles:
            s_sol = float(brentq(
                lambda s, eo=e_off, x=xl, y=ty, ze=tze, da=dz_a, a=ang, lt=l_ref: (
                    polyline_arc_length(_sample_cubic_bezier(*_flex_ctrl_points(eo, x, y, ze, da, a, s)[:4], steps)) - lt
                ),
                -0.5, 24.0,
            ))
            q0, q1, q2, q3, q4 = _flex_ctrl_points(e_off, xl, ty, tze, dz_a, ang, s_sol)
            per_ang[ang] = (_sample_cubic_bezier(q0, q1, q2, q3, steps), np.linspace(q3, q4, 10))
        out[wire_id] = per_ang
    return out


def audit_bend_radii(angles: tuple[float, ...] = P.SWEEP_ANGLES_DEG) -> list[BendRadiusResult]:
    """Audit 3D minimum bend radii for all static harnesses and the dynamic flex loop."""
    results = [
        evaluate_bend_radius(wid, harness, "static", pts, od)
        for harness, paths in (
            ("ots_wire_harness", wire_harness_paths()),
            ("ots_sloop_wires", sloop_wire_paths()),
            ("ots_base_wires", base_wire_paths()),
            ("ots_pico_pigtails", pico_pigtail_paths()),
        )
        for wid, od, pts in paths
    ]
    min_allowed = DYNAMIC_BEND_FACTOR * FLEX_WIRE_OD_MM
    for wire_id, by_angle in dynamic_flex_loop_paths(angles=angles).items():
        worst_r, worst_ang = min((discrete_min_bend_radius(bez), ang) for ang, (bez, _) in by_angle.items())
        results.append(
            BendRadiusResult(
                wire_id, "dynamic_flex_loop", "dynamic", FLEX_WIRE_OD_MM, worst_r,
                DYNAMIC_BEND_FACTOR, min_allowed, worst_r / FLEX_WIRE_OD_MM, worst_ang, worst_r >= min_allowed,
            ),
        )
    return results


def audit_flex_arc_length(angles: tuple[float, ...] = P.SWEEP_ANGLES_DEG) -> list[ArcLengthResult]:
    """Verify dynamic flex-loop arc-length invariance, zero taut pull, and non-kinking slack."""
    results: list[ArcLengthResult] = []
    for wire_id, by_angle in dynamic_flex_loop_paths(angles=angles).items():
        lengths = {a: polyline_arc_length(bez) + polyline_arc_length(tail) for a, (bez, tail) in by_angle.items()}
        chords = {a: float(np.linalg.norm(tail[-1] - bez[0])) for a, (bez, tail) in by_angle.items()}
        r_min = min(discrete_min_bend_radius(bez) for bez, _ in by_angle.values())
        nom = lengths.get(0.0, float(np.mean(list(lengths.values()))))
        delta = max(lengths.values()) - min(lengths.values())
        strain_pct = (delta / nom) * 100.0 if nom > 1e-9 else 0.0
        min_slack = min(lengths[a] - chords[a] for a in angles)
        min_ratio = min(lengths[a] / chords[a] for a in angles)
        passed = (
            delta <= MAX_ARC_DELTA_MM and strain_pct <= MAX_AXIAL_STRAIN_PCT
            and min_slack >= MIN_SLACK_MM and min_ratio >= MIN_SLACK_RATIO
            and r_min >= DYNAMIC_BEND_FACTOR * FLEX_WIRE_OD_MM
        )
        results.append(
            ArcLengthResult(wire_id, FLEX_WIRE_OD_MM, lengths, chords, nom, delta, strain_pct, min_slack, min_ratio, r_min, passed)
        )
    return results


def _sweep_tube_manifold(pts: np.ndarray, radius: float, segs: int = 8) -> manifold3d.Manifold:
    parts: list[manifold3d.Manifold] = []
    for a, b in zip(pts[:-1], pts[1:]):
        v = b - a
        seg_len = float(np.linalg.norm(v))
        if seg_len < 1e-6:
            continue
        z = v / seg_len
        up = np.array([1.0, 0.0, 0.0]) if abs(z[0]) < 0.9 else np.array([0.0, 0.0, 1.0])
        x = np.cross(up, z)
        x /= float(np.linalg.norm(x))
        y = np.cross(z, x)
        mat = np.array([[x[0], y[0], z[0], a[0]], [x[1], y[1], z[1], a[1]], [x[2], y[2], z[2], a[2]]], dtype=np.float64)
        parts.append(manifold3d.Manifold.cylinder(seg_len, radius, radius, segs).transform(mat))
    parts.extend(manifold3d.Manifold.sphere(radius, segs).translate(p.tolist()) for p in pts[1:-1])
    return manifold3d.Manifold.batch_boolean(parts, manifold3d.OpType.Add)


def _sample_box_surface(center: np.ndarray, size: tuple[float, float, float]) -> np.ndarray:
    hx, hy, hz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    return np.asarray([
        [center[0] + sx * hx, center[1] + sy * hy, center[2] + sz * hz]
        for sx in (-1.0, 0.0, 1.0) for sy in (-1.0, 0.0, 1.0) for sz in (-1.0, 0.0, 1.0)
        if abs(sx) == 1.0 or abs(sy) == 1.0 or abs(sz) == 1.0
    ], dtype=np.float64)


def audit_dynamic_clearances(
    angles: tuple[float, ...] = P.SWEEP_ANGLES_DEG,
) -> tuple[list[ClearanceResult], UsbEntryResult]:
    """Audit 3D clearances for dynamic flex-loop, 7820K11 flags, and Micro-USB cable entry."""
    static_obs = {
        "case_rear": _load_manifold(STL_DIR / "case_rear.stl"),
        "case_front": _load_manifold(STL_DIR / "case_front.stl"),
        "ots_pillars": _load_manifold(OTS_DIR / "ots_pillars.stl"),
        "ots_return_springs": _load_manifold(OTS_DIR / "ots_return_springs.stl"),
    }
    flex_extra = {"ots_wagos": _load_manifold(OTS_DIR / "ots_wagos.stl"), "ots_base_wires": _load_manifold(OTS_DIR / "ots_base_wires.stl")}
    all_static = static_obs | flex_extra
    static_idx = {k: _TriMeshIndex(m) for k, m in all_static.items()}
    lever_by_ang = {ang: _rotate_around_pivot(_load_manifold(STL_DIR / "lever_core.stl"), ang) for ang in angles}
    lever_idx = {ang: _TriMeshIndex(m) for ang, m in lever_by_ang.items()}
    base_elec, usb_m = _load_manifold(STL_DIR / "base_electronics.stl"), _load_manifold(OTS_DIR / "ots_usb_cable.stl")

    results: list[ClearanceResult] = []
    obs_names, flex_obs = (*static_obs, "lever_core"), (*static_obs, "lever_core", *flex_extra)

    # 1. Dynamic flex-loop bundle (full insulation OD = 1.56 mm, r = 0.78 mm) across sweep
    flex_paths, r_wire = dynamic_flex_loop_paths(angles=angles, steps=40), FLEX_WIRE_OD_MM / 2.0
    flex_clr: dict[str, tuple[float, float]] = {k: (float("inf"), 0.0) for k in flex_obs}
    flex_vol: dict[str, float] = {k: 0.0 for k in flex_obs}
    for ang in angles:
        pts_list = [np.vstack([by_ang[ang][0], by_ang[ang][1][1:]]) for by_ang in flex_paths.values()]
        bundle_m = manifold3d.Manifold.batch_boolean([_sweep_tube_manifold(p[::2], r_wire, segs=8) for p in pts_list], manifold3d.OpType.Add)
        bundle_pts, bez_pts = np.vstack(pts_list), np.vstack([by_ang[ang][0] for by_ang in flex_paths.values()])
        for obs_name in flex_obs:
            obs_m = lever_by_ang[ang] if obs_name == "lever_core" else all_static[obs_name]
            idx = lever_idx[ang] if obs_name == "lever_core" else static_idx[obs_name]
            flex_vol[obs_name] = max(flex_vol[obs_name], float((bundle_m ^ obs_m).volume()))
            clr = idx.min_distance(bez_pts if obs_name == "ots_wagos" else bundle_pts) - r_wire
            if clr < flex_clr[obs_name][0]:
                flex_clr[obs_name] = (clr, ang)
    for obs_name in flex_obs:
        clr, w_ang = flex_clr[obs_name]
        results.append(ClearanceResult("dynamic_flex_loop", obs_name, w_ang, flex_vol[obs_name], clr, flex_vol[obs_name] <= 0.01 and clr > 0.0))

    # 2. 4x McMaster 7820K11 90-deg flag quick-disconnects at switch tabs
    flag_items = []
    for pid in ("sw_front_no", "sw_front_com", "sw_rear_no", "sw_rear_com"):
        x, y, z = TERMINAL_PORTS[pid].xyz
        ctr = np.array([x + FLAG_7820K11_X_OFFSET, y, z], dtype=np.float64)
        flag_items.append((
            manifold3d.Manifold.cube(list(FLAG_7820K11_SIZE_XYZ), center=True).translate(ctr.tolist()),
            _sample_box_surface(ctr, FLAG_7820K11_SIZE_XYZ),
        ))
    for obs_name in obs_names:
        best_clr, max_vol, worst_ang = float("inf"), 0.0, None
        for box, sample_pts in flag_items:
            if obs_name == "lever_core":
                for ang in angles:
                    max_vol = max(max_vol, float((box ^ lever_by_ang[ang]).volume()))
                    clr = lever_idx[ang].min_distance(sample_pts)
                    if clr < best_clr:
                        best_clr, worst_ang = clr, ang
            else:
                max_vol = max(max_vol, float((box ^ static_obs[obs_name]).volume()))
                best_clr = min(best_clr, static_idx[obs_name].min_distance(sample_pts))
        results.append(ClearanceResult("flag_7820K11_4x", obs_name, worst_ang, max_vol, best_clr, max_vol <= 0.01 and best_clr > 0.0))

    # 3. ots_usb_cable vs all 5 obstacles + straight Micro-USB plug entry at Pico cradle
    usb_bb = usb_m.bounding_box()
    usb_ctr = np.array([(usb_bb[0] + usb_bb[3]) / 2.0, (usb_bb[1] + usb_bb[4]) / 2.0, (usb_bb[2] + usb_bb[5]) / 2.0])
    usb_pts = np.vstack([
        np.asarray(usb_m.to_mesh().vert_properties[:, :3], dtype=np.float64),
        _sample_box_surface(usb_ctr, (usb_bb[3] - usb_bb[0], usb_bb[4] - usb_bb[1], usb_bb[5] - usb_bb[2])),
    ])
    cf_verts = np.asarray(static_obs["case_front"].to_mesh().vert_properties[:, :3], dtype=np.float64)
    near_cf = cf_verts[
        (cf_verts[:, 0] >= usb_bb[0] - 8.0) & (cf_verts[:, 0] <= usb_bb[3] + 8.0)
        & (cf_verts[:, 1] >= usb_bb[1] - 8.0) & (cf_verts[:, 1] <= usb_bb[4] + 8.0)
        & (cf_verts[:, 2] >= usb_bb[2] - 8.0) & (cf_verts[:, 2] <= usb_bb[5] + 8.0)
    ]
    usb_cf_clr = min(static_idx["case_front"].min_distance(usb_pts), _TriMeshIndex(usb_m).min_distance(near_cf))

    for obs_name in obs_names:
        if obs_name == "lever_core":
            max_vol = max(float((usb_m ^ lever_by_ang[ang]).volume()) for ang in angles)
            best_clr, worst_ang = min((lever_idx[ang].min_distance(usb_pts), ang) for ang in angles)
        else:
            max_vol = float((usb_m ^ static_obs[obs_name]).volume())
            best_clr = usb_cf_clr if obs_name == "case_front" else static_idx[obs_name].min_distance(usb_pts)
            worst_ang = None
        results.append(ClearanceResult("ots_usb_cable", obs_name, worst_ang, max_vol, best_clr, max_vol <= 0.01 and best_clr > 0.0))

    clr_neg_x, clr_pos_x = float(usb_bb[0] - P.USB_ARCH_X0), float((P.USB_ARCH_X0 + P.USB_ARCH_W) - usb_bb[3])
    clr_pos_z = float(P.USB_ARCH_Z_TOP - usb_bb[5])
    sweep_vol = max(
        float((usb_m.translate([0.0, dy, 0.0]) ^ static_obs["case_front"]).volume())
        for dy in (0.0, 5.0, 10.0, 15.0, 20.0, 25.0)
    )
    base_elec_vol = float((usb_m ^ base_elec).volume())
    usb_entry = UsbEntryResult(
        clr_neg_x, clr_pos_x, clr_pos_z, usb_cf_clr, sweep_vol, base_elec_vol,
        clr_neg_x > 1.0 and clr_pos_x > 1.0 and clr_pos_z > 1.0 and usb_cf_clr > 1.0 and sweep_vol <= 0.01 and base_elec_vol <= 0.01,
    )
    return results, usb_entry


def run_wire_kinematics_audit(angles: tuple[float, ...] = P.SWEEP_ANGLES_DEG) -> WireKinematicsAuditReport:
    """Execute the full wire-harness mechanical kinematics audit."""
    clearances, usb_entry = audit_dynamic_clearances(angles=angles)
    return WireKinematicsAuditReport(audit_bend_radii(angles), audit_flex_arc_length(angles), clearances, usb_entry)


def format_audit_summary(report: WireKinematicsAuditReport) -> str:
    """Format a concise CLI/PR summary table of bend radius, arc-length, and clearance results."""
    lines = [
        "=== 1. 3D Minimum Bend Radius Audit (22 AWG: >= 5x OD static, >= 8x OD dynamic) ===",
        f"{'Wire ID':22s} | {'Harness':18s} | {'Mode':7s} | {'OD':5s} | {'R_min':8s} | {'Limit':7s} | {'Ratio':7s} | Status",
        "-" * 96,
        *[
            f"{r.wire_id:22s} | {r.harness:18s} | {r.mode:7s} | {r.od_mm:4.2f} | "
            f"{('inf' if not math.isfinite(r.min_bend_radius_mm) else f'{r.min_bend_radius_mm:6.2f}mm'):>8s} | "
            f"{r.min_allowed_mm:5.2f}mm | "
            f"{('inf' if not math.isfinite(r.ratio_to_od) else f'{r.ratio_to_od:5.2f}x'):>7s} | {'PASS' if r.passed else 'FAIL'}"
            for r in report.bend_radii
        ],
        "",
        "=== 2. Dynamic Flex-Loop Arc-Length Invariance & Strain (-13.4 deg .. +13.4 deg) ===",
        f"{'Wire ID':22s} | {'Nom L':8s} | {'Delta L':8s} | {'Strain':7s} | {'MinSlack':8s} | {'L/Chord':7s} | {'R_min':8s} | Status",
        "-" * 96,
        *[
            f"{a.wire_id:22s} | {a.nominal_length_mm:6.2f}mm | {a.delta_length_mm:6.4f}mm | "
            f"{a.axial_strain_pct:6.3f}% | {a.min_slack_mm:6.2f}mm | {a.min_slack_ratio:6.3f}x | "
            f"{a.min_bend_radius_mm:6.2f}mm | {'PASS' if a.passed else 'FAIL'}"
            for a in report.arc_lengths
        ],
        "",
        "=== 3. Dynamic Flex-Loop, 7820K11 Flags & Micro-USB 3D Clearances ===",
        f"{'Subject':20s} | {'Obstacle':20s} | {'WorstAng':8s} | {'Vol(mm^3)':9s} | {'MinClr':8s} | Status",
        "-" * 82,
        *[
            f"{c.subject:20s} | {c.obstacle:20s} | "
            f"{('static' if c.worst_angle_deg is None else f'{c.worst_angle_deg:+6.1f}d'):>8s} | "
            f"{c.interference_vol_mm3:9.4f} | {c.min_clearance_mm:6.2f}mm | {'PASS' if c.passed else 'FAIL'}"
            for c in report.clearances
        ],
        "",
        "=== 4. Straight Micro-USB Plug Entry Clearance (Pico Cradle & case_front Arch) ===",
        f"  Arch margins: -X={report.usb_entry.clearance_neg_x_mm:.2f} mm, +X={report.usb_entry.clearance_pos_x_mm:.2f} mm, "
        f"+Z={report.usb_entry.clearance_pos_z_mm:.2f} mm | case_front min_clr={report.usb_entry.case_front_min_clearance_mm:.2f} mm | "
        f"+Y sweep vol={report.usb_entry.sweep_interference_vol_mm3:.4f} mm^3 | base_elec vol={report.usb_entry.base_elec_interference_vol_mm3:.4f} mm^3 | "
        f"{'PASS' if report.usb_entry.passed else 'FAIL'}",
        "",
        f"OVERALL WIRE-HARNESS KINEMATICS AUDIT: {'PASSED' if report.all_passed else 'FAILED'}",
    ]
    return "\n".join(lines)


def main() -> None:
    report = run_wire_kinematics_audit()
    print(format_audit_summary(report))
    if not report.all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

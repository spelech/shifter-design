#!/usr/bin/env python3
"""SolidWorks-style all-pairs & swept-angle 3D collision matrix using manifold3d.

Driven strictly by `cad.b123d.params` and `cad.b123d.manifest` (Single Source of Truth).
Supports `--only <part> [<part> ...]` for sub-second inner-loop verification of edited parts.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import struct
import time
from typing import Any

import manifold3d
import numpy as np

from cad.b123d import params as P
from cad.b123d.manifest import PART_TARGETS

CAD_DIR = Path(__file__).resolve().parent
STL_DIR = CAD_DIR / "stl"
OTS_DIR = CAD_DIR / "ots_stl"
RULES_PATH = CAD_DIR / "collision_rules.json"

PIVOT_Z = P.PIVOT_Z
SWEEP_ANGLES_DEG = P.SWEEP_ANGLES_DEG

STATIC_PARTS: list[tuple[str, bool, float]] = [
    (t.name, t.is_printed, t.asm_z_offset) for t in PART_TARGETS if t.kinematic_group == "static"
]
MOVING_PARTS: list[tuple[str, bool, float]] = [
    (t.name, t.is_printed, t.asm_z_offset) for t in PART_TARGETS if t.kinematic_group == "moving"
]


@dataclass
class CollisionHit:
    pair: tuple[str, str]
    angle_deg: float | None
    volume_mm3: float
    bbox_min: tuple[float, float, float]
    bbox_max: tuple[float, float, float]
    allowed_max_mm3: float
    reason: str | None

    @property
    def is_failure(self) -> bool:
        return self.volume_mm3 > self.allowed_max_mm3


def _load_manifold(stl_path: Path, z_offset: float = 0.0) -> manifold3d.Manifold:
    data = stl_path.read_bytes()
    tri_count = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([
        ("n", "<f4", 3),
        ("v0", "<f4", 3),
        ("v1", "<f4", 3),
        ("v2", "<f4", 3),
        ("attr", "<u2"),
    ])
    arr = np.frombuffer(data, dtype=dt, count=tri_count, offset=84)
    pts = np.stack([arr["v0"], arr["v1"], arr["v2"]], axis=1).reshape(-1, 3).astype(np.float64)
    if z_offset != 0.0:
        pts[:, 2] += z_offset
    q = np.round(pts * 10000.0).astype(np.int64)
    _, unique_idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    verts = pts[unique_idx].astype(np.float32)
    tris = inv.reshape(-1, 3).astype(np.uint32)
    mesh = manifold3d.Mesh(vert_properties=verts, tri_verts=tris)
    mesh.merge()
    return manifold3d.Manifold(mesh)


def _rotate_around_pivot(m: manifold3d.Manifold, angle_deg: float) -> manifold3d.Manifold:
    if abs(angle_deg) < 1e-9:
        return m
    rad = math.radians(-angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    ty = PIVOT_Z * s
    tz = PIVOT_Z * (1.0 - c)
    mat = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, c, -s, ty],
        [0.0, s, c, tz],
    ], dtype=np.float64)
    return m.transform(mat)


def _aabb_overlaps(a: tuple[float, ...], b: tuple[float, ...], eps: float = 1e-4) -> bool:
    return (
        a[0] <= b[3] + eps and a[3] >= b[0] - eps
        and a[1] <= b[4] + eps and a[4] >= b[1] - eps
        and a[2] <= b[5] + eps and a[5] >= b[2] - eps
    )


def _load_rules(rules_path: Path) -> tuple[float, dict[tuple[str, str], dict[str, Any]]]:
    if not rules_path.exists():
        return 0.05, {}
    raw = json.loads(rules_path.read_text(encoding="utf-8"))
    default_max = float(raw.get("default_max_volume_mm3", 0.05))
    rules: dict[tuple[str, str], dict[str, Any]] = {}
    for entry in raw.get("allow", []):
        p = tuple(sorted(entry["pair"]))
        rules[p] = entry
    return default_max, rules


def run_collision_matrix(
    angles: tuple[float, ...] = SWEEP_ANGLES_DEG,
    rules_path: Path = RULES_PATH,
    only_parts: set[str] | None = None,
) -> tuple[list[CollisionHit], list[CollisionHit]]:
    """Run all-pairs static, moving, and swept checks. Returns (failures, allowed_hits)."""
    default_max, rules = _load_rules(rules_path)
    all_valid = {pid for pid, _, _ in STATIC_PARTS} | {pid for pid, _, _ in MOVING_PARTS}
    if only_parts:
        unknown = only_parts - all_valid
        if unknown:
            raise ValueError(f"Unknown collision matrix part(s): {sorted(unknown)}")

    need_all_static = only_parts is None or bool(only_parts & {pid for pid, _, _ in MOVING_PARTS})
    need_all_moving = only_parts is None or bool(only_parts & {pid for pid, _, _ in STATIC_PARTS})

    static_m: dict[str, tuple[manifold3d.Manifold, tuple[float, ...]]] = {}
    for pid, is_p, zoff in STATIC_PARTS:
        if not need_all_static and only_parts is not None and pid not in only_parts:
            if not any(other in only_parts for other, _, _ in STATIC_PARTS):
                continue
        p = (STL_DIR if is_p else OTS_DIR) / f"{pid}.stl"
        m = _load_manifold(p, zoff)
        static_m[pid] = (m, m.bounding_box())

    moving_m: dict[str, manifold3d.Manifold] = {}
    for pid, is_p, zoff in MOVING_PARTS:
        if not need_all_moving and only_parts is not None and pid not in only_parts:
            if not any(other in only_parts for other, _, _ in MOVING_PARTS):
                continue
        p = (STL_DIR if is_p else OTS_DIR) / f"{pid}.stl"
        moving_m[pid] = _load_manifold(p, zoff)

    failures: list[CollisionHit] = []
    allowed_hits: list[CollisionHit] = []

    def check_pair(
        id_a: str,
        m_a: manifold3d.Manifold,
        bb_a: tuple[float, ...],
        id_b: str,
        m_b: manifold3d.Manifold,
        bb_b: tuple[float, ...],
        angle_deg: float | None,
    ) -> None:
        if only_parts is not None and id_a not in only_parts and id_b not in only_parts:
            return
        if not _aabb_overlaps(bb_a, bb_b):
            return
        inter = m_a ^ m_b
        vol = float(inter.volume())
        if vol <= default_max:
            return
        pair = tuple(sorted((id_a, id_b)))
        rule = rules.get(pair)
        allowed_max = default_max
        reason = None
        if rule is not None:
            rule_angles = rule.get("angles")
            if rule_angles is None or (angle_deg is not None and any(abs(angle_deg - a) < 0.05 for a in rule_angles)):
                allowed_max = float(rule["max_volume_mm3"])
                reason = str(rule.get("reason", ""))
        ibb = inter.bounding_box()
        hit = CollisionHit(
            pair=pair,
            angle_deg=angle_deg,
            volume_mm3=vol,
            bbox_min=(ibb[0], ibb[1], ibb[2]),
            bbox_max=(ibb[3], ibb[4], ibb[5]),
            allowed_max_mm3=allowed_max,
            reason=reason,
        )
        if hit.is_failure:
            failures.append(hit)
        else:
            allowed_hits.append(hit)

    # 1. Static x Static
    s_ids = list(static_m.keys())
    for i in range(len(s_ids)):
        for j in range(i + 1, len(s_ids)):
            a, b = s_ids[i], s_ids[j]
            check_pair(a, static_m[a][0], static_m[a][1], b, static_m[b][0], static_m[b][1], None)

    # 2. Moving x Moving (at 0 deg)
    m_ids = list(moving_m.keys())
    m_bbs = {k: moving_m[k].bounding_box() for k in m_ids}
    for i in range(len(m_ids)):
        for j in range(i + 1, len(m_ids)):
            a, b = m_ids[i], m_ids[j]
            check_pair(a, moving_m[a], m_bbs[a], b, moving_m[b], m_bbs[b], 0.0)

    # 3. Moving x Static (swept across ROM angles)
    active_m_ids = [k for k in m_ids if only_parts is None or k in only_parts or any(s in only_parts for s in s_ids)]
    for ang in angles:
        rot_m = {k: _rotate_around_pivot(moving_m[k], ang) for k in active_m_ids}
        rot_bb = {k: rot_m[k].bounding_box() for k in active_m_ids}
        for mid in active_m_ids:
            for sid in s_ids:
                check_pair(mid, rot_m[mid], rot_bb[mid], sid, static_m[sid][0], static_m[sid][1], ang)

    return failures, allowed_hits


def _fmt_hit(h: CollisionHit) -> str:
    ang_str = "static" if h.angle_deg is None else f"{h.angle_deg:+6.2f}°"
    return (
        f"  {h.pair[0]:24s} x {h.pair[1]:24s} | {ang_str:7s} | {h.volume_mm3:8.3f} mm^3 "
        f"(limit {h.allowed_max_mm3:.2f}) | "
        f"X=[{h.bbox_min[0]:.1f}..{h.bbox_max[0]:.1f}] Y=[{h.bbox_min[1]:.1f}..{h.bbox_max[1]:.1f}] Z=[{h.bbox_min[2]:.1f}..{h.bbox_max[2]:.1f}]"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run all-pairs & swept-angle 3D collision matrix.")
    parser.add_argument("--show-allowed", action="store_true", help="Also print allowlisted intentional contacts.")
    parser.add_argument("--only", nargs="+", help="Check only pairs involving the specified part ID(s).")
    args = parser.parse_args()

    t0 = time.perf_counter()
    only_set = set(args.only) if args.only else None
    failures, allowed = run_collision_matrix(only_parts=only_set)
    dt = time.perf_counter() - t0
    if args.show_allowed and allowed:
        print(f"Allowlisted contacts ({len(allowed)}):")
        for h in allowed:
            print(_fmt_hit(h) + (f"  [{h.reason}]" if h.reason else ""))
    if failures:
        print(f"\nUNEXPECTED 3D COLLISIONS ({len(failures)}):")
        for h in failures:
            print(_fmt_hit(h))
        raise SystemExit(1)
    scope = f"--only {sorted(only_set)}" if only_set else "all-pairs + swept"
    print(f"Collision matrix ({scope}) PASSED in {dt:.2f}s (0 unexpected collisions, {len(allowed)} allowlisted contacts).")


if __name__ == "__main__":
    main()

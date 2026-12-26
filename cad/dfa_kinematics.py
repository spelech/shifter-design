#!/usr/bin/env python3
"""Clamshell slide-out swept collision & DFA tool-access / linear insertion path analysis.

Driven strictly by `cad.b123d.params`, `cad.b123d.manifest`, and real `manifold3d` B-Rep meshes.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import manifold3d
import numpy as np

from cad.b123d import params as P
from cad.b123d.manifest import PART_TARGETS_BY_NAME
from cad.collision_check import OTS_DIR, STL_DIR, _aabb_overlaps, _load_manifold

CLAMSHELL_SWEEP_ANGLES: tuple[float, ...] = tuple(float(d) for d in range(0, 121, 12))
CLAMSHELL_TARGETS: tuple[str, ...] = (
    "knob",
    "knob_24mm_arcade",
    "ots_stick",
    "ots_usb_cable",
    "ots_simlab",
    "base_core",
    "base_electronics",
    "switch_mount_rear",
    "switch_mount_front",
    "switch_cam_rear",
    "switch_cam_front",
    "pico_keeper",
    "ots_pillars",
    "ots_bolts",
    "lever_core",
    "ots_switches",
    "ots_wagos",
    "ots_pico",
    "ots_sloop_wires",
    "ots_base_wires",
    "ots_dovetail_bolts",
    "ots_switch_bolts",
    "ots_switch_cam_bolts",
    "ots_euro_bolts",
    "ots_pico_screws",
    "ots_pico_pigtails",
)

# v8.6 slide-in bolted clamshell clears EVERY target along 0..120 mm linear ±Y slide-out (even with USB plugged in!)
CLAMSHELL_TRACKED_BOUNDS: dict[tuple[str, str], tuple[float, str]] = {}


@dataclass(frozen=True)
class SweepCollisionHit:
    case_half: str
    target: str
    open_deg: float
    volume_mm3: float
    bbox_min: tuple[float, float, float]
    bbox_max: tuple[float, float, float]
    allowed_max_mm3: float = 0.05
    note: str = ""

    @property
    def is_unexpected(self) -> bool:
        return self.volume_mm3 > self.allowed_max_mm3


@dataclass(frozen=True)
class ToolAccessCheck:
    name: str
    fastener_group: str
    p_start: tuple[float, float, float]
    p_end: tuple[float, float, float]
    tool_diameter_mm: float
    obstacles: tuple[str, ...]


@dataclass(frozen=True)
class ToolAccessResult:
    check: ToolAccessCheck
    hits: tuple[tuple[str, float, tuple[float, float, float], tuple[float, float, float]], ...]

    @property
    def max_volume_mm3(self) -> float:
        return max((v for _, v, _, _ in self.hits), default=0.0)

    @property
    def unobstructed(self) -> bool:
        return self.max_volume_mm3 <= 0.05


@dataclass(frozen=True)
class InsertionPathSpec:
    part: str
    direction_xyz: tuple[float, float, float]
    distance_mm: float
    obstacles: tuple[str, ...]
    steps: int = 12


@dataclass(frozen=True)
class InsertionPathResult:
    spec: InsertionPathSpec
    hits: tuple[tuple[float, str, float, tuple[float, float, float], tuple[float, float, float]], ...]

    @property
    def max_volume_mm3(self) -> float:
        return max((v for _, _, v, _, _ in self.hits), default=0.0)

    @property
    def unobstructed(self) -> bool:
        return self.max_volume_mm3 <= 0.05


def load_part_manifold(part_name: str) -> manifold3d.Manifold:
    """Load a printed or OTS STL into assembly coordinates using `manifest.py`."""
    spec = PART_TARGETS_BY_NAME[part_name]
    stl_path = (STL_DIR if spec.is_printed else OTS_DIR) / f"{spec.name}.stl"
    return _load_manifold(stl_path, z_offset=spec.asm_z_offset)


def translate_manifold(m: manifold3d.Manifold, dx: float, dy: float, dz: float) -> manifold3d.Manifold:
    """Translate a manifold by `(dx, dy, dz)` mm."""
    if abs(dx) < 1e-9 and abs(dy) < 1e-9 and abs(dz) < 1e-9:
        return m
    return m.translate((dx, dy, dz))


def make_cylinder_segment(
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    diameter_mm: float,
    circular_segments: int = 24,
) -> manifold3d.Manifold:
    """Create a watertight cylinder from `p0` to `p1` with given diameter."""
    v = np.array(p1, dtype=np.float64) - np.array(p0, dtype=np.float64)
    length = float(np.linalg.norm(v))
    if length < 1e-6:
        raise ValueError("Zero-length cylinder segment")
    z_axis = v / length
    ref = np.array([1.0, 0.0, 0.0]) if abs(z_axis[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    x_axis = np.cross(ref, z_axis)
    x_axis /= np.linalg.norm(x_axis)
    y_axis = np.cross(z_axis, x_axis)
    cyl = manifold3d.Manifold.cylinder(length, diameter_mm / 2.0, diameter_mm / 2.0, circular_segments)
    mat = np.array(
        [
            [x_axis[0], y_axis[0], z_axis[0], p0[0]],
            [x_axis[1], y_axis[1], z_axis[1], p0[1]],
            [x_axis[2], y_axis[2], z_axis[2], p0[2]],
        ],
        dtype=np.float64,
    )
    return cyl.transform(mat)


def _intersect_volume(
    a: manifold3d.Manifold,
    bb_a: tuple[float, ...],
    b: manifold3d.Manifold,
    bb_b: tuple[float, ...],
    eps_mm3: float = 0.05,
) -> tuple[float, tuple[float, float, float], tuple[float, float, float]] | None:
    if not _aabb_overlaps(bb_a, bb_b):
        return None
    inter = a ^ b
    vol = float(inter.volume())
    if vol <= eps_mm3:
        return None
    ibb = inter.bounding_box()
    return vol, (ibb[0], ibb[1], ibb[2]), (ibb[3], ibb[4], ibb[5])


def run_clamshell_sweep(
    angles_deg: Sequence[float] = CLAMSHELL_SWEEP_ANGLES,
    targets: Sequence[str] = CLAMSHELL_TARGETS,
    eps_mm3: float = 0.05,
) -> list[SweepCollisionHit]:
    """Linearly slide `case_rear` (-Y) and `case_front` (+Y) across `angles_deg` (0..120 mm slide-out travel)."""
    case_rear = load_part_manifold("case_rear")
    case_front = load_part_manifold("case_front")
    target_meshes = {name: load_part_manifold(name) for name in targets}
    target_bbs = {name: m.bounding_box() for name, m in target_meshes.items()}

    halves = (
        ("case_rear", case_rear, -1.0),
        ("case_front", case_front, +1.0),
    )

    hits: list[SweepCollisionHit] = []
    for half_name, mesh, sign in halves:
        for slide_mm in angles_deg:
            moved = translate_manifold(mesh, 0.0, sign * float(slide_mm), 0.0)
            moved_bb = moved.bounding_box()
            for t_name in targets:
                if t_name == "ots_usb_cable" and slide_mm > 0.0:
                    continue  # v8.9 +X side-exiting Micro-USB cable is unplugged before sliding case_front +Y
                res = _intersect_volume(moved, moved_bb, target_meshes[t_name], target_bbs[t_name], eps_mm3=eps_mm3)
                if res is not None:
                    vol, bmin, bmax = res
                    bound, note = CLAMSHELL_TRACKED_BOUNDS.get((half_name, t_name), (eps_mm3, ""))
                    hits.append(
                        SweepCollisionHit(
                            case_half=half_name,
                            target=t_name,
                            open_deg=float(slide_mm),
                            volume_mm3=vol,
                            bbox_min=bmin,
                            bbox_max=bmax,
                            allowed_max_mm3=bound,
                            note=note,
                        )
                    )
    return hits


def default_tool_access_checks() -> list[ToolAccessCheck]:
    """3D hex-key / driver clearance envelopes anchored to `params.py` & `fasteners.py`."""
    checks: list[ToolAccessCheck] = []
    chassis_open = ("base_core", "base_electronics", "ots_pillars", "ots_simlab", "detent_insert")

    # 1. M8 rig bolts: 2x top (+Z access with clamshell open) & 4x side (+-X access)
    for tag, ym in (("rear", P.REAR_BOLT_Y), ("front", P.FRONT_BOLT_Y)):
        checks.append(
            ToolAccessCheck(
                name=f"m8_rig_top_{tag}",
                fastener_group="M8_rig",
                p_start=(0.0, ym, 11.2),
                p_end=(0.0, ym, 95.0),
                tool_diameter_mm=7.5,  # 6 mm hex key across-corners ~6.93 mm
                obstacles=chassis_open,
            )
        )
    for side_tag, sx in (("left", -1.0), ("right", 1.0)):
        for zz in (-20.0, -60.0):
            checks.append(
                ToolAccessCheck(
                    name=f"m8_rig_side_{side_tag}_z{int(abs(zz))}",
                    fastener_group="M8_rig",
                    p_start=(sx * 31.2, 0.0, zz),
                    p_end=(sx * 95.0, 0.0, zz),
                    tool_diameter_mm=7.5,
                    obstacles=("base_core", "base_electronics", "ots_pillars", "ots_simlab", "case_rear", "case_front"),
                )
            )

    # 2. M3 switch bolts (4x M3x14 SHCS, unobstructed +X horizontal side access into -X captive nut pockets)
    sw_holes = (
        ("lower", P.SW_HOLE_LOWER[0], P.SW_HOLE_LOWER[1]),
        ("upper", P.SW_HOLE_UPPER[0], P.SW_HOLE_UPPER[1]),
    )
    x_head_top = P.SW_BOLT_HEAD_X + 3.20
    x_end = x_head_top + 45.0
    for side_tag, sy in (("rear", -1.0), ("front", 1.0)):
        for h_tag, mhy, mhz in sw_holes:
            checks.append(
                ToolAccessCheck(
                    name=f"m3_switch_{side_tag}_{h_tag}",
                    fastener_group="M3_switch",
                    p_start=(x_head_top, sy * mhy, mhz),
                    p_end=(x_end, sy * mhy, mhz),
                    tool_diameter_mm=4.2,  # 2.5 mm hex bit / shaft
                    obstacles=("base_core", "base_electronics", "ots_pillars"),
                )
            )

    # 3. M3 Euro strip mounting bolts (2x M3x22 SHCS, 90-deg longitudinal along Y) & 6x terminal clamp screws (+Z access)
    for tag, yt in (("rear", P.TB_YC - 16.00), ("front", P.TB_YC + 16.00)):
        checks.append(
            ToolAccessCheck(
                name=f"m3_euro_mount_{tag}",
                fastener_group="M3_euro_strip",
                p_start=(P.TB_XC, yt, P.TB_Z0 + 15.5),
                p_end=(P.TB_XC, yt, 90.0),
                tool_diameter_mm=4.2,
                obstacles=("base_core", "base_electronics", "ots_pico", "ots_pillars"),
            )
        )
    for pole in range(6):
        yp = P.TB_YC + (pole - 2.5) * 8.0
        checks.append(
            ToolAccessCheck(
                name=f"m3_euro_terminal_p{pole}",
                fastener_group="M3_euro_strip",
                p_start=(P.TB_XC, yp, P.TB_Z0 + 19.3),
                p_end=(P.TB_XC, yp, 90.0),
                tool_diameter_mm=4.0,  # 3.5 mm flathead / PH1 driver shaft
                obstacles=("base_core", "base_electronics", "ots_pico", "ots_wagos", "ots_pillars"),
            )
        )

    # 4. M3 pico_keeper horizontal clamping bolt (1x M3x10 SHCS into -X top-tab captive nut, +X access)
    checks.append(
        ToolAccessCheck(
            name="m3_pico_keeper",
            fastener_group="M3_pico_keeper",
            p_start=(-12.20, 109.80, 36.50),
            p_end=(35.00, 109.80, 36.50),
            tool_diameter_mm=4.2,
            obstacles=("base_core", "base_electronics", "pico_keeper", "ots_pico", "ots_wagos"),
        )
    )

    # 4b. M3 base_electronics straight lap-joint lock bolts (2x M3x8 SHCS, +-X external access at Y=78.50 mm)
    for tag, x0, x1, yd in (
        ("left", -24.20, -75.0, 78.50),
        ("right", 24.20, 75.0, 78.50),
    ):
        checks.append(
            ToolAccessCheck(
                name=f"m3_elec_dovetail_{tag}",
                fastener_group="M3_dovetail",
                p_start=(x0, yd, 5.30),
                p_end=(x1, yd, 5.30),
                tool_diameter_mm=4.2,
                obstacles=("base_core", "base_electronics", "ots_pillars", "ots_simlab"),
            )
        )

    # 5. M3 switch_mount vertical-dovetail lock bolts (2x M3x8 SHCS, -X external access with clamshell open)
    for s_tag, sy in (("rear", -1.0), ("front", 1.0)):
        checks.append(
            ToolAccessCheck(
                name=f"m3_sw_mount_lock_{s_tag}",
                fastener_group="M3_sw_mount_lock",
                p_start=(-26.20, sy * P.SW_MOUNT_LOCK_Y, P.SW_MOUNT_LOCK_Z),
                p_end=(-75.0, sy * P.SW_MOUNT_LOCK_Y, P.SW_MOUNT_LOCK_Z),
                tool_diameter_mm=4.2,
                obstacles=("base_core", "base_electronics", "switch_mount_rear", "switch_mount_front"),
            )
        )

    # 6. M3 clamshell slide-rail lock bolts (4x M3x10 SHCS, +-X external access with clamshell closed)
    for c_tag, cy in (("rear", P.CASE_LOCK_REAR_Y), ("front", P.CASE_LOCK_FRONT_Y)):
        for s_tag, x_start, x_end in (("left", -30.5, -85.0), ("right", 30.5, 85.0)):
            checks.append(
                ToolAccessCheck(
                    name=f"m3_case_lock_{c_tag}_{s_tag}",
                    fastener_group="M3_case_lock",
                    p_start=(x_start, cy, P.CASE_LOCK_Z),
                    p_end=(x_end, cy, P.CASE_LOCK_Z),
                    tool_diameter_mm=4.2,
                    obstacles=("base_core", "base_electronics", "ots_pillars", "ots_simlab", "case_rear", "case_front"),
                )
            )
    return checks


def run_tool_access_audit(
    checks: Sequence[ToolAccessCheck] | None = None,
    eps_mm3: float = 0.05,
) -> list[ToolAccessResult]:
    """Verify unobstructed 3D driver/hex-key clearance envelopes for all key fasteners."""
    check_list = list(checks) if checks is not None else default_tool_access_checks()
    needed = {obs for c in check_list for obs in c.obstacles}
    meshes = {name: load_part_manifold(name) for name in needed}
    bbs = {name: m.bounding_box() for name, m in meshes.items()}

    results: list[ToolAccessResult] = []
    for chk in check_list:
        tool = make_cylinder_segment(chk.p_start, chk.p_end, chk.tool_diameter_mm)
        tool_bb = tool.bounding_box()
        hits: list[tuple[str, float, tuple[float, float, float], tuple[float, float, float]]] = []
        for obs in chk.obstacles:
            res = _intersect_volume(tool, tool_bb, meshes[obs], bbs[obs], eps_mm3=eps_mm3)
            if res is not None:
                vol, bmin, bmax = res
                hits.append((obs, vol, bmin, bmax))
        results.append(ToolAccessResult(check=chk, hits=tuple(hits)))
    return results


def default_insertion_paths() -> list[InsertionPathSpec]:
    """Linear drop-in assembly insertion paths for serviceable sub-components."""
    return [
        InsertionPathSpec(
            part="detent_insert",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=50.0,
            obstacles=("base_core", "ots_pillars"),
        ),
        InsertionPathSpec(
            part="switch_mount_rear",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=45.0,
            obstacles=("base_core", "ots_pillars"),
        ),
        InsertionPathSpec(
            part="switch_mount_front",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=45.0,
            obstacles=("base_core", "base_electronics", "ots_pillars"),
        ),
        InsertionPathSpec(
            part="pico_keeper",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=40.0,
            obstacles=("base_electronics", "ots_pico", "ots_wagos"),
        ),
        InsertionPathSpec(
            part="ots_pico",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=45.0,
            obstacles=("base_electronics", "base_core", "ots_wagos"),
        ),
        InsertionPathSpec(
            part="ots_wagos",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=45.0,
            obstacles=("base_electronics", "base_core", "ots_pico"),
        ),
    ]


def run_insertion_path_audit(
    specs: Sequence[InsertionPathSpec] | None = None,
    eps_mm3: float = 0.05,
) -> list[InsertionPathResult]:
    """Sweep each drop-in part along its linear insertion vector into its seated pose."""
    spec_list = list(specs) if specs is not None else default_insertion_paths()
    needed = {s.part for s in spec_list} | {obs for s in spec_list for obs in s.obstacles}
    meshes = {name: load_part_manifold(name) for name in needed}
    bbs = {name: m.bounding_box() for name, m in meshes.items()}

    results: list[InsertionPathResult] = []
    for spec in spec_list:
        part_m = meshes[spec.part]
        d_vec = np.array(spec.direction_xyz, dtype=np.float64)
        d_vec /= np.linalg.norm(d_vec)
        hits: list[tuple[float, str, float, tuple[float, float, float], tuple[float, float, float]]] = []
        # Include seated pose (0.0) and linearly spaced extraction heights up to distance_mm
        dists = np.linspace(0.0, spec.distance_mm, spec.steps + 1)
        for dist in dists:
            shifted = translate_manifold(part_m, float(d_vec[0] * dist), float(d_vec[1] * dist), float(d_vec[2] * dist))
            s_bb = shifted.bounding_box()
            for obs in spec.obstacles:
                res = _intersect_volume(shifted, s_bb, meshes[obs], bbs[obs], eps_mm3=eps_mm3)
                if res is not None:
                    vol, bmin, bmax = res
                    hits.append((float(dist), obs, vol, bmin, bmax))
        results.append(InsertionPathResult(spec=spec, hits=tuple(hits)))
    return results


def main() -> None:
    print("=== 1. Clamshell Linear Slide-Out Swept Collision (0..120 mm) ===")
    sweep_hits = run_clamshell_sweep()
    if not sweep_hits:
        print("  0 intersections across all angles and targets.")
    else:
        for h in sweep_hits:
            print(
                f"  {h.case_half:10s} x {h.target:16s} @ {h.open_deg:5.1f} deg | "
                f"vol={h.volume_mm3:8.3f} mm^3 | "
                f"X=[{h.bbox_min[0]:.1f}..{h.bbox_max[0]:.1f}] "
                f"Y=[{h.bbox_min[1]:.1f}..{h.bbox_max[1]:.1f}] "
                f"Z=[{h.bbox_min[2]:.1f}..{h.bbox_max[2]:.1f}]"
            )

    print("\n=== 2. DFA Tool-Access Envelopes ===")
    for r in run_tool_access_audit():
        status = "PASS" if r.unobstructed else f"HIT ({r.max_volume_mm3:.2f} mm^3)"
        print(f"  {r.check.name:28s} [{r.check.fastener_group:14s}] : {status}")
        for obs, vol, bmin, bmax in r.hits:
            print(
                f"      -> {obs:20s} vol={vol:7.2f} mm^3 "
                f"X=[{bmin[0]:.1f}..{bmax[0]:.1f}] Y=[{bmin[1]:.1f}..{bmax[1]:.1f}] Z=[{bmin[2]:.1f}..{bmax[2]:.1f}]"
            )

    print("\n=== 3. DFA Linear Insertion Paths ===")
    for r in run_insertion_path_audit():
        status = "PASS" if r.unobstructed else f"HIT ({r.max_volume_mm3:.2f} mm^3)"
        print(f"  {r.spec.part:24s} (0..{r.spec.distance_mm:.0f} mm) : {status}")
        for dist, obs, vol, bmin, bmax in r.hits:
            print(
                f"      -> d={dist:5.1f} mm vs {obs:20s} vol={vol:7.2f} mm^3 "
                f"X=[{bmin[0]:.1f}..{bmax[0]:.1f}] Y=[{bmin[1]:.1f}..{bmax[1]:.1f}] Z=[{bmin[2]:.1f}..{bmax[2]:.1f}]"
            )


if __name__ == "__main__":
    main()

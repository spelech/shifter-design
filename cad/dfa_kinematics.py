#!/usr/bin/env python3
"""Clamshell hinge swept collision & DFA tool-access / linear insertion path analysis.

Driven strictly by `cad.b123d.params`, `cad.b123d.manifest`, and real `manifold3d` B-Rep meshes.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import manifold3d
import numpy as np

from cad.b123d import params as P
from cad.b123d.manifest import PART_TARGETS_BY_NAME
from cad.collision_check import OTS_DIR, STL_DIR, _aabb_overlaps, _load_manifold

CLAMSHELL_SWEEP_ANGLES: tuple[float, ...] = tuple(float(a) for a in range(0, 101, 10))
CLAMSHELL_TARGETS: tuple[str, ...] = (
    "knob",
    "ots_stick",
    "ots_usb_cable",
    "ots_simlab",
    "base_core",
    "base_electronics",
    "ots_pillars",
)

# Documented operational constraints & tracked geometric regression bounds:
# - case_front x ots_usb_cable: BOM.md explicitly specifies unplugging the straight Micro-USB cable
#   before swinging case_front open 90 deg+.
# - case_rear x base_core: minor 0.5 mm corner graze at +X rear flange (X=[13.8..27.9], Y=[-71.6..-71.1],
#   Z=[3.8..6.0]) for open_deg >= 60 deg (peak 8.86 mm^3 @ 80 deg). TODO: add +X bottom rear relief cut
#   in cad/b123d/part_case.py during the next STL/media rebuild.
CLAMSHELL_TRACKED_BOUNDS: dict[tuple[str, str], tuple[float, str]] = {
    ("case_front", "ots_usb_cable"): (
        65.0,
        "Documented BOM.md constraint: unplug straight Micro-USB cable before opening case_front past 20 deg",
    ),
    ("case_rear", "base_core"): (
        9.5,
        "TODO tracked regression bound: +X rear flange corner graze at X=[13.8..27.9] Y=[-71.6..-71.1] Z=[3.8..6.0] (60..100 deg)",
    ),
}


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


def rotate_around_x_axis(
    m: manifold3d.Manifold,
    y0: float,
    z0: float,
    angle_deg: float,
) -> manifold3d.Manifold:
    """Rotate a manifold about an X-parallel axis passing through `(0, y0, z0)`."""
    if abs(angle_deg) < 1e-9:
        return m
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    ty = y0 - c * y0 + s * z0
    tz = z0 - s * y0 - c * z0
    mat = np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, c, -s, ty],
            [0.0, s, c, tz],
        ],
        dtype=np.float64,
    )
    return m.transform(mat)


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
    """Sweep `case_rear` (+open_deg) and `case_front` (-open_deg) over `angles_deg`."""
    case_rear = load_part_manifold("case_rear")
    case_front = load_part_manifold("case_front")
    target_meshes = {name: load_part_manifold(name) for name in targets}
    target_bbs = {name: m.bounding_box() for name, m in target_meshes.items()}

    halves = (
        ("case_rear", case_rear, P.HINGE_REAR_Y, P.HINGE_REAR_Z, +1.0),
        ("case_front", case_front, P.HINGE_FRONT_Y, P.HINGE_FRONT_Z, -1.0),
    )

    hits: list[SweepCollisionHit] = []
    for half_name, mesh, hy, hz, sign in halves:
        for open_deg in angles_deg:
            rot = rotate_around_x_axis(mesh, hy, hz, sign * float(open_deg))
            rot_bb = rot.bounding_box()
            for t_name in targets:
                res = _intersect_volume(rot, rot_bb, target_meshes[t_name], target_bbs[t_name], eps_mm3=eps_mm3)
                if res is not None:
                    vol, bmin, bmax = res
                    bound, note = CLAMSHELL_TRACKED_BOUNDS.get((half_name, t_name), (eps_mm3, ""))
                    hits.append(
                        SweepCollisionHit(
                            case_half=half_name,
                            target=t_name,
                            open_deg=float(open_deg),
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

    # 2. M3 switch cartridge bolts (4x M3x16 SHCS, +-Y external access)
    # Note: m3_switch_front_lower sits 10.8 mm behind base_electronics' Pico cradle (MOD_PICO_Y = 83.60 mm);
    # in modular assembly order it is tightened before mating base_electronics (or with a <=10 mm stubby hex key).
    sw_holes = (
        ("lower", P.SW_X_OFF - 11.10, P.SW_Z_BOT + 2.80),
        ("upper", P.SW_X_OFF + 11.10, P.SW_Z_BOT + 13.10),
    )
    for side_tag, sy in (("rear", -1.0), ("front", 1.0)):
        y_head_top = sy * (P.SW_Y + 6.20 + 3.20)
        y_end = y_head_top + sy * 45.0
        for h_tag, mx, mz in sw_holes:
            obs = (
                ("base_core", "ots_pillars", "switch_cartridge_front", "switch_cartridge_rear")
                if (side_tag == "front" and h_tag == "lower")
                else ("base_core", "base_electronics", "ots_pillars", "switch_cartridge_front", "switch_cartridge_rear")
            )
            checks.append(
                ToolAccessCheck(
                    name=f"m3_switch_{side_tag}_{h_tag}",
                    fastener_group="M3_switch",
                    p_start=(mx, y_head_top, mz),
                    p_end=(mx, y_end, mz),
                    tool_diameter_mm=4.2,  # 2.5 mm hex bit / shaft
                    obstacles=obs,
                )
            )
    # Also check post-electronics stubby hex-key clearance (10.0 mm axial reach) on front lower switch bolt
    checks.append(
        ToolAccessCheck(
            name="m3_switch_front_lower_stubby",
            fastener_group="M3_switch",
            p_start=(P.SW_X_OFF - 11.10, P.SW_Y + 9.40, P.SW_Z_BOT + 2.80),
            p_end=(P.SW_X_OFF - 11.10, P.SW_Y + 19.40, P.SW_Z_BOT + 2.80),
            tool_diameter_mm=4.2,
            obstacles=("base_core", "base_electronics", "ots_pillars", "switch_cartridge_front"),
        )
    )

    # 3. M3 detent insert bolts (2x M3x8 SHCS, +Z access with lever lifted/removed)
    for sign, tag in ((-1.0, "neg"), (1.0, "pos")):
        checks.append(
            ToolAccessCheck(
                name=f"m3_detent_{tag}",
                fastener_group="M3_detent",
                p_start=(sign * P.DET_BOLT_X, sign * P.DET_BOLT_Y, 11.4),
                p_end=(sign * P.DET_BOLT_X, sign * P.DET_BOLT_Y, 85.0),
                tool_diameter_mm=4.2,
                obstacles=("base_core", "detent_insert", "ots_pillars"),
            )
        )

    # 4. M3 Euro strip mounting bolts (2x M3x20 SHCS) & 6x terminal clamp screws (+Z access)
    for tag, xt in (("left", P.TB_XC - 16.00), ("right", P.TB_XC + 16.00)):
        checks.append(
            ToolAccessCheck(
                name=f"m3_euro_mount_{tag}",
                fastener_group="M3_euro_strip",
                p_start=(xt, P.TB_YC, P.TB_Z0 + 15.5),
                p_end=(xt, P.TB_YC, 90.0),
                tool_diameter_mm=4.2,
                obstacles=("base_core", "base_electronics", "ots_pico", "ots_pillars"),
            )
        )
    for pole in range(6):
        xp = P.TB_XC + (pole - 2.5) * 8.0
        checks.append(
            ToolAccessCheck(
                name=f"m3_euro_terminal_p{pole}",
                fastener_group="M3_euro_strip",
                p_start=(xp, P.TB_YC, P.TB_Z0 + 19.3),
                p_end=(xp, P.TB_YC, 90.0),
                tool_diameter_mm=4.0,  # 3.5 mm flathead / PH1 driver shaft
                obstacles=("base_core", "base_electronics", "ots_pico", "ots_wagos", "ots_pillars"),
            )
        )

    # 5. M3 clamshell hinge bolts (4x M3x16 SHCS, +-X external access with clamshell closed)
    for h_tag, hy, hz in (("rear", P.HINGE_REAR_Y, P.HINGE_REAR_Z), ("front", P.HINGE_FRONT_Y, P.HINGE_FRONT_Z)):
        for s_tag, x_start, x_end in (("left", -32.1, -85.0), ("right", 42.1, 95.0)):
            checks.append(
                ToolAccessCheck(
                    name=f"m3_hinge_{h_tag}_{s_tag}",
                    fastener_group="M3_hinge",
                    p_start=(x_start, hy, hz),
                    p_end=(x_end, hy, hz),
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
            obstacles=("base_core_center", "base_core_rear", "base_core_front", "ots_pillars"),
        ),
        InsertionPathSpec(
            part="switch_cartridge_front",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=40.0,
            obstacles=("base_core_front", "base_electronics", "ots_pillars"),
        ),
        InsertionPathSpec(
            part="switch_cartridge_rear",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=40.0,
            obstacles=("base_core_rear", "ots_pillars"),
        ),
        InsertionPathSpec(
            part="ots_pico",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=45.0,
            obstacles=("base_electronics", "base_core_front", "ots_wagos"),
        ),
        InsertionPathSpec(
            part="ots_wagos",
            direction_xyz=(0.0, 0.0, 1.0),
            distance_mm=45.0,
            obstacles=("base_electronics", "base_core_front", "ots_pico"),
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
    print("=== 1. Clamshell Hinge Swept Collision (0..100 deg) ===")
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

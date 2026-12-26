"""Parametric ISO metric fasteners & internal threads via `bd_warehouse` for `cad/b123d/`.

Provides real ISO 4762 socket-head cap screws, ISO 4032 hex nuts, and ISO 68-1 internal
helical threads (`IsoThread`), plus assembly-positioned metric fastener groups driven by `params.py`.
"""
from __future__ import annotations

from functools import lru_cache

import build123d as bd
from bd_warehouse.fastener import HexNut, SocketHeadCapScrew
from bd_warehouse.thread import IsoThread

from cad.b123d import params as P


@lru_cache(maxsize=32)
def m3_shcs(length_mm: float, simple: bool = True) -> bd.Part:
    """ISO 4762 M3-0.5 socket-head cap screw (head in +Z [0..3], shank in -Z [-L..0])."""
    bolt = SocketHeadCapScrew(
        size="M3-0.5",
        length=float(length_mm),
        fastener_type="iso4762",
        simple=simple,
    )
    bolt.label = f"M3x{length_mm:g}_SHCS"
    return bolt


@lru_cache(maxsize=4)
def m3_hex_nut(simple: bool = True) -> bd.Part:
    """ISO 4032 M3-0.5 hex nut (5.5 mm AF, 2.4 mm height along +Z [0..2.4])."""
    nut = HexNut(
        size="M3-0.5",
        fastener_type="iso4032",
        simple=simple,
    )
    nut.label = "M3_Hex_Nut"
    return nut


@lru_cache(maxsize=16)
def m8_shcs(length_mm: float, simple: bool = True) -> bd.Part:
    """ISO 4762 M8-1.25 socket-head cap screw (head in +Z [0..8], shank in -Z [-L..0])."""
    bolt = SocketHeadCapScrew(
        size="M8-1.25",
        length=float(length_mm),
        fastener_type="iso4762",
        simple=simple,
    )
    bolt.label = f"M8x{length_mm:g}_SHCS"
    return bolt


@lru_cache(maxsize=16)
def iso_internal_thread(
    major_d: float,
    pitch: float,
    length: float,
    end_finishes: tuple[str, str] = ("square", "square"),
    interference: float = 0.0,
) -> bd.Compound:
    """ISO 68-1 internal helical thread (e.g. M19x1.0 and M24x2.0 pushbutton knob bores).

    Default `end_finishes=("square", "square")` and `interference=0.0` produce exact
    major diameter `major_d` and exact axial height `length` along +Z `[0..length]`.
    """
    thread = IsoThread(
        major_diameter=float(major_d),
        pitch=float(pitch),
        length=float(length),
        external=False,
        end_finishes=end_finishes,
        interference=float(interference),
    )
    thread.label = f"ISO_Internal_M{major_d:g}x{pitch:g}_L{length:g}"
    return thread


def build_euro_strip_fasteners(simple: bool = True) -> bd.Compound:
    """2x top-down M3x22 SHCS + 2x bottom captive M3 hex nuts at `(TB_XC ± 16, TB_YC)` (transverse Euro strip)."""
    bolt = m3_shcs(22.0, simple=simple)
    nut = m3_hex_nut(simple=simple)
    z_head_seat = P.TB_Z0 + 12.25  # 24.10 mm exact 7618K614 saddle height -> shank ends at Z=2.10 mm
    children: list[bd.Shape] = []
    for tag, xt in (("left", P.TB_XC - 16.00), ("right", P.TB_XC + 16.00)):
        b = bolt.moved(bd.Pos(xt, P.TB_YC, z_head_seat))
        b.label = f"euro_strip_m3x22_{tag}"
        n = nut.moved(bd.Pos(xt, P.TB_YC, 3.05))
        n.label = f"euro_strip_m3_nut_{tag}"
        children.extend([b, n])
    return bd.Compound(label="Fasteners_Euro_Strip", children=children)


def build_switch_fasteners(simple: bool = True) -> bd.Compound:
    """4x horizontal +X-entry M3x14 SHCS + 4x captive M3 hex nuts in -X switch_mount for both VERT_TABS_UP 7779K62 switches."""
    bolt = m3_shcs(14.0, simple=simple)
    nut = m3_hex_nut(simple=simple)
    nut_centered = nut.moved(bd.Pos(0.0, 0.0, -1.20))
    nut_rot = bd.Rotation(0.0, 90.0, 0.0)
    bolt_rot = bd.Rotation(0.0, 90.0, 0.0)  # head in +X, shank extending -X through switch into captive -X nut
    holes = (
        ("lower", P.SW_HOLE_LOWER[0], P.SW_HOLE_LOWER[1]),
        ("upper", P.SW_HOLE_UPPER[0], P.SW_HOLE_UPPER[1]),
    )
    children: list[bd.Shape] = []
    for side, sy in (("rear", -1.0), ("front", 1.0)):
        for h_tag, mhy, mhz in holes:
            b = bolt.moved(bd.Pos(P.SW_BOLT_HEAD_X, sy * mhy, mhz) * bolt_rot)
            b.label = f"switch_{side}_{h_tag}_m3x14"
            n = nut_centered.moved(bd.Pos(P.SW_NUT_X, sy * mhy, mhz) * nut_rot)
            n.label = f"switch_{side}_{h_tag}_m3_nut"
            children.extend([b, n])
    return bd.Compound(label="Fasteners_Switches", children=children)


def build_hinge_fasteners(simple: bool = True) -> bd.Compound:
    """4x flush horizontal M3x10 SHCS + 4x captive M3 nuts locking the slide-in clamshell halves onto the base rails."""
    bolt = m3_shcs(10.0, simple=simple)
    nut_centered = m3_hex_nut(simple=simple).moved(bd.Pos(0.0, 0.0, -1.20))
    nut_rot = bd.Rotation(0.0, 90.0, 0.0)
    locks = (
        ("rear", P.CASE_LOCK_REAR_Y, P.CASE_LOCK_Z),
        ("front", P.CASE_LOCK_FRONT_Y, P.CASE_LOCK_Z),
    )
    sides = (
        ("left", -27.30, -20.50, bd.Rotation(0.0, -90.0, 0.0)),
        ("right", +27.30, +20.50, bd.Rotation(0.0, 90.0, 0.0)),
    )
    children: list[bd.Shape] = []
    for h_tag, hy, hz in locks:
        for s_tag, x_seat, x_nut, rot in sides:
            b = bolt.moved(bd.Pos(x_seat, hy, hz) * rot)
            b.label = f"case_lock_{h_tag}_{s_tag}_m3x10"
            n = nut_centered.moved(bd.Pos(x_nut, hy, hz) * nut_rot)
            n.label = f"case_lock_{h_tag}_{s_tag}_m3_nut"
            children.extend([b, n])
    return bd.Compound(label="Fasteners_Clamshell_Locks", children=children)


def build_dovetail_fasteners(simple: bool = True) -> bd.Compound:
    """4x horizontal M3x8 SHCS + captive M3 hex nuts locking `base_electronics` (2x) and `switch_mount` (2x)."""
    nut_centered = m3_hex_nut(simple=simple).moved(bd.Pos(0.0, 0.0, -1.20))
    nut_rot = bd.Rotation(0.0, 90.0, 0.0)
    specs = (
        # base_electronics <-> base_core (2x M3x8 straight lap joints, head outer |X|=23.75 -> 0.25 mm clear of slide tongue!)
        ("elec_left", 8.0, -20.75, -15.50, 78.50, 5.30, bd.Rotation(0.0, -90.0, 0.0)),
        ("elec_right", 8.0, 20.75, 15.50, 78.50, 5.30, bd.Rotation(0.0, 90.0, 0.0)),
        # switch_mount_rear / switch_mount_front dovetail lock screws (2x M3x8, flush inside X=-25.80, 0 inner protrusion!)
        ("sw_rear_lock", 8.0, -22.75, -18.00, -P.SW_MOUNT_LOCK_Y, P.SW_MOUNT_LOCK_Z, bd.Rotation(0.0, -90.0, 0.0)),
        ("sw_front_lock", 8.0, -22.75, -18.00, P.SW_MOUNT_LOCK_Y, P.SW_MOUNT_LOCK_Z, bd.Rotation(0.0, -90.0, 0.0)),
    )
    children: list[bd.Shape] = []
    for tag, length, x_seat, x_nut, y, z, rot in specs:
        b = m3_shcs(length, simple=simple).moved(bd.Pos(x_seat, y, z) * rot)
        b.label = f"dovetail_{tag}_m3x{length:g}"
        n = nut_centered.moved(bd.Pos(x_nut, y, z) * nut_rot)
        n.label = f"dovetail_{tag}_m3_nut"
        children.extend([b, n])
    return bd.Compound(label="Fasteners_Dovetail_SideLock", children=children)


def build_pico_keeper_fasteners(simple: bool = True) -> bd.Compound:
    """1x horizontal Y-axis M3x10 SHCS + 1x captive M3 hex nut locking transverse pico_keeper.stl into base_electronics."""
    b = m3_shcs(10.0, simple=simple).moved(bd.Pos(0.0, 121.85, 36.50) * bd.Rotation(90, 0, 0))
    b.label = "pico_keeper_m3x10"
    n = (
        m3_hex_nut(simple=simple)
        .moved(bd.Pos(0.0, 0.0, -1.20))
        .moved(bd.Pos(0.0, 130.95, 36.50) * bd.Rotation(90, 0, 0) * bd.Rotation(0, 0, 30))
    )
    n.label = "pico_keeper_m3_nut"
    return bd.Compound(label="Fasteners_Pico_Keeper", children=[b, n])


def build_switch_cam_fasteners(simple: bool = True) -> bd.Compound:
    """4x horizontal -X-entry M3x10 SHCS + 4x captive M3 hex nuts locking switch_cam_front/rear onto lever_core cheek."""
    from cad.b123d.part_switch_cam import CAM_BOLT_YS, CAM_BOLT_Z, CAM_FLANGE_X_OUT

    bolt = m3_shcs(10.0, simple=simple)
    nut_centered = m3_hex_nut(simple=simple).moved(bd.Pos(0.0, 0.0, -1.20))
    bolt_rot = bd.Rotation(0.0, -90.0, 0.0)
    nut_rot = bd.Rotation(0.0, 90.0, 0.0)
    children: list[bd.Shape] = []
    for side, sy in (("rear", -1.0), ("front", 1.0)):
        for idx, by in enumerate(CAM_BOLT_YS):
            yc = sy * by
            b = bolt.moved(bd.Pos(CAM_FLANGE_X_OUT + 1.20, yc, CAM_BOLT_Z) * bolt_rot)
            b.label = f"switch_cam_{side}_{idx}_m3x10"
            n = nut_centered.moved(bd.Pos(-10.30, yc, CAM_BOLT_Z) * nut_rot)
            n.label = f"switch_cam_{side}_{idx}_m3_nut"
            children.extend([b, n])
    return bd.Compound(label="Fasteners_Switch_Cams", children=children)


def build_all_metric_fasteners(simple: bool = True) -> bd.Compound:
    """Return a labeled compound of all assembly-positioned metric fastener groups."""
    return bd.Compound(
        label="OTS_Metric_Fasteners",
        children=[
            build_euro_strip_fasteners(simple=simple),
            build_switch_fasteners(simple=simple),
            build_hinge_fasteners(simple=simple),
            build_dovetail_fasteners(simple=simple),
            build_pico_keeper_fasteners(simple=simple),
            build_switch_cam_fasteners(simple=simple),
        ],
    )

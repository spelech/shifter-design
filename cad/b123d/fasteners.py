"""Parametric ISO metric fasteners & internal threads via `bd_warehouse` for `cad/b123d/`.

Provides real ISO 4762 socket-head cap screws, ISO 4032 hex nuts, and ISO 68-1 internal
helical threads (`IsoThread`), plus assembly-positioned metric fastener groups matching
`cad/scad/ots_electronics_and_wiring.scad` 1-to-1.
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


def build_detent_insert_fasteners(simple: bool = True) -> bd.Compound:
    """2x diagonal M3x8 SHCS + 2x captive M3 hex nuts at `(±DET_BOLT_X, ±DET_BOLT_Y)`."""
    bolt = m3_shcs(8.0, simple=simple)
    nut = m3_hex_nut(simple=simple)
    children: list[bd.Shape] = []
    for sign in (-1.0, 1.0):
        x = sign * P.DET_BOLT_X
        y = sign * P.DET_BOLT_Y
        tag = "pos" if sign > 0 else "neg"
        b = bolt.moved(bd.Pos(x, y, 8.15))
        b.label = f"detent_m3x8_{tag}"
        n = nut.moved(bd.Pos(x, y, 0.05) * bd.Rotation(0.0, 0.0, 30.0))
        n.label = f"detent_m3_nut_{tag}"
        children.extend([b, n])
    return bd.Compound(label="Fasteners_Detent_Insert", children=children)


def build_euro_strip_fasteners(simple: bool = True) -> bd.Compound:
    """2x top-down M3x20 SHCS + 2x bottom captive M3 hex nuts at `(TB_XC ± 16, TB_YC)`."""
    bolt = m3_shcs(20.0, simple=simple)
    nut = m3_hex_nut(simple=simple)
    z_head_seat = P.TB_Z0 + 12.25  # 24.10 mm exact 7618K614 saddle height
    children: list[bd.Shape] = []
    for tag, xt in (("left", P.TB_XC - 16.00), ("right", P.TB_XC + 16.00)):
        b = bolt.moved(bd.Pos(xt, P.TB_YC, z_head_seat))
        b.label = f"euro_strip_m3x20_{tag}"
        n = nut.moved(bd.Pos(xt, P.TB_YC, 3.05) * bd.Rotation(0.0, 0.0, 30.0))
        n.label = f"euro_strip_m3_nut_{tag}"
        children.extend([b, n])
    return bd.Compound(label="Fasteners_Euro_Strip", children=children)


def build_switch_fasteners(simple: bool = True) -> bd.Compound:
    """4x M3x18 SHCS + 4x captive M3 hex nuts for both Omron V-15G5 switches (`Y = ±SW_Y`)."""
    bolt = m3_shcs(18.0, simple=simple)
    nut = m3_hex_nut(simple=simple)
    # Center hex nut along its Z axis (`2.40 mm` thick -> `-1.20 mm`) before Y-axis rotation
    nut_centered = nut.moved(bd.Pos(0.0, 0.0, -1.20))
    nut_rot = bd.Rotation(90.0, 0.0, 0.0) * bd.Rotation(0.0, 0.0, 30.0)
    holes = (
        ("lower", P.SW_X_OFF - 11.10, P.SW_Z_BOT + 2.80),
        ("upper", P.SW_X_OFF + 11.10, P.SW_Z_BOT + 13.10),
    )
    children: list[bd.Shape] = []
    for side, sy in (("rear", -1.0), ("front", 1.0)):
        bolt_rot = bd.Rotation(-90.0 * sy, 0.0, 0.0)
        # Seat SHCS head flush on outer switch_cartridge wall (Y = ±71.45 mm)
        y_head_seat = sy * 71.48
        y_nut = sy * (P.SW_Y - 8.68)
        for h_tag, mx, mz in holes:
            b = bolt.moved(bd.Pos(mx, y_head_seat, mz) * bolt_rot)
            b.label = f"switch_{side}_{h_tag}_m3x18"
            n = nut_centered.moved(bd.Pos(mx, y_nut, mz) * nut_rot)
            n.label = f"switch_{side}_{h_tag}_m3_nut"
            children.extend([b, n])
    return bd.Compound(label="Fasteners_Switches", children=children)


def build_hinge_fasteners(simple: bool = True) -> bd.Compound:
    """4x M3x10 SHCS clamshell hinge axle bolts on the `-X` (`-28.85`) and `+X` (`+38.85`) ears."""
    bolt = m3_shcs(10.0, simple=simple)
    hinges = (
        ("rear", P.HINGE_REAR_Y, P.HINGE_REAR_Z),
        ("front", P.HINGE_FRONT_Y, P.HINGE_FRONT_Z),
    )
    sides = (
        ("left", -28.85, bd.Rotation(0.0, -90.0, 0.0)),
        ("right", 38.85, bd.Rotation(0.0, 90.0, 0.0)),
    )
    children: list[bd.Shape] = []
    for h_tag, hy, hz in hinges:
        for s_tag, x_seat, rot in sides:
            b = bolt.moved(bd.Pos(x_seat, hy, hz) * rot)
            b.label = f"hinge_{h_tag}_{s_tag}_m3x10"
            children.append(b)
    return bd.Compound(label="Fasteners_Clamshell_Hinges", children=children)


def build_dovetail_fasteners(simple: bool = True) -> bd.Compound:
    """M3x8 (-X) & M3x12 (+X) SHCS + 2x captive M3 hex nuts locking `base_electronics` to `base_core_front`."""
    nut_centered = m3_hex_nut(simple=simple).moved(bd.Pos(0.0, 0.0, -1.20))
    nut_rot = bd.Rotation(0.0, 90.0, 0.0)
    specs = (
        ("left", 8.0, -21.25, -16.10, 74.60 + P.D_BASE_SHIFT, bd.Rotation(0.0, -90.0, 0.0)),
        ("right", 12.0, 31.35, 21.50, 87.80 + P.D_BASE_SHIFT, bd.Rotation(0.0, 90.0, 0.0)),
    )
    children: list[bd.Shape] = []
    for tag, length, x_seat, x_nut, y, rot in specs:
        b = m3_shcs(length, simple=simple).moved(bd.Pos(x_seat, y, 5.90) * rot)
        b.label = f"dovetail_{tag}_m3x{length:g}"
        n = nut_centered.moved(bd.Pos(x_nut, y, 5.90) * nut_rot)
        n.label = f"dovetail_{tag}_m3_nut"
        children.extend([b, n])
    return bd.Compound(label="Fasteners_Dovetail_SideLock", children=children)


def build_all_metric_fasteners(simple: bool = True) -> bd.Compound:
    """Return a labeled compound of all assembly-positioned metric fastener groups."""
    return bd.Compound(
        label="OTS_Metric_Fasteners",
        children=[
            build_detent_insert_fasteners(simple=simple),
            build_euro_strip_fasteners(simple=simple),
            build_switch_fasteners(simple=simple),
            build_hinge_fasteners(simple=simple),
            build_dovetail_fasteners(simple=simple),
        ],
    )

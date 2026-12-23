"""Native build123d B-Rep models for v8.6 flat-printed switch cartridges & non-conductive Pico keeper bar."""
from __future__ import annotations

from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import clone_solid, export_step_and_stl, hex_prism


def switch_mount_dovetail_profile(sy: float, clr: float = 0.0) -> bd.Solid:
    """20 mm-deep vertical XY-dovetail key (`Z = 11.80..31.80`) locking switch_mount into base_core.

    Prints 100% flat on `+X = -21.25 mm` (`--rotate-y +90`, 0 supports, 24.6-deg outward draft).
    Outer face sits flush with `base_core` at `X = -25.80 mm` (clears `case_rear` inner fillet by 0.43 mm).
    """
    y_ctr = sy * P.SW_MOUNT_LOCK_Y
    x_out = -25.80 - clr
    x_in = -21.25 + clr
    hw_out = 8.60 + clr
    hw_in = 6.40 + clr
    pts = [
        (x_out, y_ctr - hw_out),
        (x_in, y_ctr - hw_in),
        (x_in, y_ctr + hw_in),
        (x_out, y_ctr + hw_out),
    ]
    z0 = 11.80 - clr
    h = 20.00 + 2.0 * clr
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z0)):
            bd.Polygon(pts, align=None)
        bd.extrude(amount=h)
    return bp.part.solid()


@lru_cache(maxsize=2)
def _cached_switch_mount(sy: float) -> bd.Solid:
    """Build flat-printed (`+X = -21.25 mm` on bed via `--rotate-y +90`, `4.55 mm` thick) YZ switch cartridge."""
    # 1. Upper rectangular mounting plate (Z = 31.80..65.20, X = [-25.80..-21.25], flush with base_core, backs both real 7779K62 holes!)
    pts_yz = [
        (sy * 50.50, 31.80),
        (sy * 71.60, 31.80),
        (sy * 71.60, 65.20),
        (sy * 50.50, 65.20),
    ]
    if sy < 0:
        pts_yz = list(reversed(pts_yz))
    with bd.BuildPart() as up_bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-25.80)):
            bd.Polygon(pts_yz, align=None)
        bd.extrude(amount=4.55)
    body = up_bp.part.solid() + switch_mount_dovetail_profile(sy, clr=0.0)

    # 2. 2x M3x14 switch mounting bores + open-upward hex nut recesses (when printed on +X bed -> 0 ceilings!)
    for mhy, mhz in (P.SW_HOLE_LOWER, P.SW_HOLE_UPPER):
        yc = sy * mhy
        body -= bd.Pos(-23.50, yc, mhz) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=1.70, height=7.0)
        # M3 hex pocket (5.68 mm AF -> 6.56 mm circumdiameter, X=[-25.85..-22.95] -> 1.70 mm +X bearing wall)
        body -= (
            bd.Pos(-25.85, yc, mhz)
            * bd.Rotation(0, 90, 0)
            * hex_prism(6.56, 2.90)
        )

    # 3. 1x M3x8 horizontal dovetail lock screw bore + flush counterbore on -X face (Z = 21.80, Y = ±61.00)
    yc_l = sy * P.SW_MOUNT_LOCK_Y
    body -= bd.Pos(-23.50, yc_l, P.SW_MOUNT_LOCK_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=1.70, height=7.0)
    body -= bd.Pos(-24.30, yc_l, P.SW_MOUNT_LOCK_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=3.05, height=3.10)
    return body.solid()


def build_switch_mount_front() -> bd.Solid:
    """Flat-printed front (+Y) YZ switch cartridge with 20 mm vertical dovetail key."""
    return clone_solid(_cached_switch_mount(1.0), label="switch_mount_front")


def build_switch_mount_rear() -> bd.Solid:
    """Flat-printed rear (-Y) YZ switch cartridge with 20 mm vertical dovetail key."""
    return clone_solid(_cached_switch_mount(-1.0), label="switch_mount_rear")


@lru_cache(maxsize=1)
def _cached_pico_keeper() -> bd.Solid:
    """Non-conductive neat PLA/PETG vertical retention bar dropping into base_electronics floor slot + top tab bolt.

    - Bottom rectangular tang (`X = -17.20..-14.60, Y = 106.00..113.60, Z = 7.20..11.80`) seats snugly (`+0.15 mm/side`)
      in a blind floor slot directly in front of (`+X` side of) the Raspberry Pi Pico (zero floor nut needed).
    - Above the Pico top edge (`Z = 31.75..40.30`), the bar steps back flush against `base_electronics`'s raised
      `side_plate` tab (`X = -20.75`) and clamps horizontally with 1x M3x10 SHCS (`+X -> -X`, `Z = 36.5 mm`, `5.0 mm`
      above the Pico) into a captive M3 hex nut recessed in the `-X` back face of the tab (`98%` nut engagement).
    - Prints 100% flat on its `-Y` side (`--rotate-x +90`) with 0 supports!
    """
    y0, sy = 105.10, 9.40  # centered on Y = 109.80 mm (mid-Pico, 1.65 mm = 4-wall M3 cbore rims)
    pts_xz = [
        (-17.20, 7.20),    # rectangular tang seated in tight blind floor slot
        (-14.60, 7.20),
        (-14.60, 41.30),   # straight vertical +X front face (+1.75 mm top rim above M3 cbore)
        (-20.65, 41.30),   # clamps flush against raised side_plate tab (X = -20.75)
        (-20.65, 34.15),   # clears 45-deg self-supporting underside ramp of tab
        (-17.20, 31.75),   # clears Pico top (Z=31.50) & +X face
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ.offset(-(y0 + sy))):
            bd.Polygon(pts_xz, align=None)
        bd.extrude(amount=sy)
    body = bp.part.solid()
    # Horizontal M3x10 clearance bore + 1.0 mm counterbore on +X face (seat at X=-15.60 -> tip X=-25.60, 100% nut!)
    body -= (
        bd.Pos(-17.50, 109.80, 36.50)
        * bd.Rotation(0, 90, 0)
        * bd.Cylinder(radius=1.70, height=7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    body -= (
        bd.Pos(-15.60, 109.80, 36.50)
        * bd.Rotation(0, 90, 0)
        * bd.Cylinder(radius=3.05, height=2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    return body.solid()


def build_pico_keeper() -> bd.Solid:
    """Non-conductive neat PLA/PETG Pi Pico vertical bar (floor slot + horizontal M3x10 into top tab captive nut)."""
    return clone_solid(_cached_pico_keeper(), label="pico_keeper")


if __name__ == "__main__":
    for fn, name in (
        (build_switch_mount_front, "switch_mount_front"),
        (build_switch_mount_rear, "switch_mount_rear"),
        (build_pico_keeper, "pico_keeper"),
    ):
        part = fn()
        step_p, _ = export_step_and_stl(part, name)
        print(f"Built {step_p} | valid={part.is_valid} | vol={part.volume:.2f} mm^3")

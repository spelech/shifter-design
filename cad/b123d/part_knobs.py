"""Native build123d B-Rep models for Part 5: 19 mm Motorsport Barrel Knob & 24 mm Arcade Knob."""
from __future__ import annotations

from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import (
    box_at,
    clone_solid,
    cone_z,
    cylinder_z,
    export_step_and_stl,
    hex_prism,
    metric_thread_bore,
    sequential_bridge_bore_z,
)


def _captive_npt_locknut_cutout() -> bd.Solid:
    """2-stage sequential-bridged -Y side-entry 50785K142 (1/4\" NPSL) locknut chute + Ø14.20 mm pipe bore."""
    z_nut0 = P.CPL_TOP_Z0 - 0.15
    z_nut1 = P.CPL_TOP_Z0 + P.CPL_LEN + 0.45  # +0.45 mm bridge sag clearance (> 0.35 mm gate)
    # 1. Lower pipe guide bore up to top of nut cavity
    cut = cylinder_z(14.20, z_nut1 - (P.KNOB_Z0 - P.EPS), z0=P.KNOB_Z0 - P.EPS)
    # 2. Captive 50785K142 hex pocket (22.35 mm AF = +0.125 mm over 7/8" brass, thumb-push fit) + -Y insertion chute
    cut += bd.Pos(0.0, 0.0, z_nut0) * bd.Rotation(0, 0, 30) * hex_prism(25.81, z_nut1 - z_nut0)
    cut += box_at(-11.175, -22.00, z_nut0, 22.35, 22.00, z_nut1 - z_nut0)
    # 3. <=44-deg self-supporting taper over the outer -Y chute mouth & ±X flanks up to z_bridge
    z_bridge = z_nut1 + 10.60
    with bd.BuildPart() as tap_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z_nut1 - 0.02)):
            with bd.Locations((0.0, -2.50)):
                bd.Rectangle(22.35, 31.60)  # Flush with R=18.25 barrel (0 mid-air islands!)
        with bd.BuildSketch(bd.Plane.XY.offset(z_bridge)):
            with bd.Locations((0.0, -0.50)):
                bd.Rectangle(14.30, 15.20)
        bd.loft(ruled=True)
    cut += tap_bp.part.solid()
    # 4. 2-stage sequential stepped bridge (2x 0.30 mm = 2 layers per stage @ 0.15 mm) into upper Ø14.20 mm wire conduit
    cut += sequential_bridge_bore_z(14.20, z_roof=z_bridge - 0.01, z_top=P.KNOB_Z0 + 78.60, span_x=14.35, layer_h=0.30)
    return cut.solid()


def _attach_knob_joints(solid: bd.Solid, height: float, local: bool) -> bd.Solid:
    z_off = -P.KNOB_Z0 if local else 0.0
    if local:
        solid = solid.moved(bd.Pos(0.0, 0.0, z_off))
    bd.RigidJoint("coupling_seat", to_part=solid, joint_location=bd.Location((0.0, 0.0, P.CPL_TOP_Z0 + z_off)))
    bd.RigidJoint("button_mount", to_part=solid, joint_location=bd.Location((0.0, 0.0, P.KNOB_Z0 + height - 2.8 + z_off)))
    return solid


@lru_cache(maxsize=1)
def _cached_knob() -> bd.Solid:
    bezel_seat_d = P.BTN_MOUNT_D + 3.6
    dish_top_d = max(26.8, bezel_seat_d + 4.2)

    body = (
        cone_z(25.8, 28.4, 14.0, z0=P.KNOB_Z0)
        + cone_z(28.4, 36.5, 16.0, z0=P.KNOB_Z0 + 14.0)
        + cylinder_z(36.5, 65.0, z0=P.KNOB_Z0 + 30.0)
        + cone_z(36.5, 31.5, 12.0, z0=P.KNOB_Z0 + 95.0)
    )
    body -= cone_z(bezel_seat_d, dish_top_d, 2.9, z0=P.KNOB_Z0 + P.KNOB_H - 2.8)
    body -= bd.Pos(0.0, 0.0, P.KNOB_Z0 + P.KNOB_H - 9.8) * metric_thread_bore(
        d_major=P.BTN_MOUNT_D + 0.30, pitch=P.BTN_PITCH, length=7.3
    )
    body -= cylinder_z(23.0, 12.10, z0=P.KNOB_Z0 + 82.75)
    body -= cone_z(23.0, 18.10, 2.60, z0=P.KNOB_Z0 + 94.80)
    body -= cone_z(14.20, 23.0, 4.40, z0=P.KNOB_Z0 + 78.40)
    body -= _captive_npt_locknut_cutout()
    return body.solid()


def build_knob(local: bool = False) -> bd.Solid:
    """Build the 19 mm motorsport barrel knob. `local=True` sets Z=0 at knob base with RigidJoints."""
    solid = _attach_knob_joints(clone_solid(_cached_knob()), P.KNOB_H, local=local)
    solid.label = "knob"
    return solid


@lru_cache(maxsize=1)
def _cached_knob_24mm_arcade() -> bd.Solid:
    knob_h_24 = 116.00

    body = (
        cone_z(25.8, 28.4, 14.0, z0=P.KNOB_Z0)
        + cone_z(28.4, 36.5, 16.0, z0=P.KNOB_Z0 + 14.0)
        + cylinder_z(36.5, 74.0, z0=P.KNOB_Z0 + 30.0)
        + cone_z(36.5, 33.8, 12.0, z0=P.KNOB_Z0 + 104.0)
    )
    body -= cone_z(28.2, 30.2, 2.5, z0=P.KNOB_Z0 + knob_h_24 - 2.4)
    body -= bd.Pos(0.0, 0.0, P.KNOB_Z0 + knob_h_24 - 13.2) * metric_thread_bore(
        d_major=24.35, pitch=2.0, length=11.0
    )
    body -= cylinder_z(25.20, 17.65, z0=P.KNOB_Z0 + 83.90)
    body -= cone_z(25.20, 22.15, 1.75, z0=P.KNOB_Z0 + 101.50)
    body -= cone_z(14.20, 25.20, 5.55, z0=P.KNOB_Z0 + 78.40)
    body -= _captive_npt_locknut_cutout()
    return body.solid()


def build_knob_24mm_arcade(local: bool = False) -> bd.Solid:
    """Build the 24 mm arcade pushbutton barrel knob. `local=True` sets Z=0 at knob base with RigidJoints."""
    solid = _attach_knob_joints(clone_solid(_cached_knob_24mm_arcade()), 116.00, local=local)
    solid.label = "knob_24mm_arcade"
    return solid


if __name__ == "__main__":
    for name, fn in (("knob", build_knob), ("knob_24mm_arcade", build_knob_24mm_arcade)):
        part = fn()
        step_p, _ = export_step_and_stl(part, name)
        print(f"Built {step_p} | valid={part.is_valid} | vol={part.volume:.2f} mm^3")

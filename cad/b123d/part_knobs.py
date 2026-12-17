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
)


def _captive_npt_locknut_cutout() -> bd.Solid:
    """Flat-roofed -Y side-entry captive 50785K142 (1/4\" NPSL) hex locknut chute + Ø14.20 mm pipe bore."""
    z_nut0 = P.CPL_TOP_Z0 - 0.15
    z_nut1 = P.CPL_TOP_Z0 + P.CPL_LEN + 0.30  # 6.80 mm tall (+0.45 mm bridge margin)
    # 50785K142 oriented with flats parallel to Y (X=+-11.05, Y=+-12.59) -> rot=30 deg on hex_prism
    cut = bd.Pos(0.0, 0.0, z_nut0) * bd.Rotation(0, 0, 30) * hex_prism(25.98, z_nut1 - z_nut0)
    cut += box_at(-11.25, -22.00, z_nut0, 22.50, 22.00, z_nut1 - z_nut0)
    # Full-height Ø14.20 mm cylindrical guide bore for 4830K138 pipe + 3x 22 AWG wire conduit
    cut += cylinder_z(14.20, (P.KNOB_Z0 + 78.50) - (P.KNOB_Z0 - P.EPS), z0=P.KNOB_Z0 - P.EPS)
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
        d_major=P.BTN_MOUNT_D + 0.25, pitch=P.BTN_PITCH, length=7.3
    )
    body -= cylinder_z(23.0, 14.65, z0=P.KNOB_Z0 + 82.75)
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
    body -= cylinder_z(25.20, 19.30, z0=P.KNOB_Z0 + 83.90)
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

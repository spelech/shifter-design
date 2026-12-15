"""Native build123d B-Rep models for Part 5: 19 mm Motorsport Barrel Knob & 24 mm Arcade Knob."""
from __future__ import annotations

from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.features import m3_side_nut_pocket_y, subtract_feature
from cad.b123d.helpers import (
    clone_solid,
    cone_z,
    cylinder_z,
    export_step_and_stl,
    hex_prism,
    metric_thread_bore,
)


def _hex_chimney_with_crush_ribs(z_cpl_top: float) -> bd.Solid:
    """Zero-wire-twist multi-lot hex chimney (16.85 mm AF base + 6x 16.02 mm AF tapered crush ribs)."""
    chimney = bd.Pos(0.0, 0.0, P.KNOB_Z0 - P.EPS) * hex_prism(
        corner_diameter=19.46,
        height=(z_cpl_top - P.KNOB_Z0) + P.EPS,
    )
    # Build one tapered crush rib via 2D XZ profile extruded along Y=[-0.70..+0.70]
    z0 = P.CPL_TOP_Z0 + 0.20
    z1 = P.CPL_TOP_Z0 + 0.70
    z2 = P.CPL_TOP_Z0 + 2.50
    z3 = P.CPL_TOP_Z0 + P.CPL_LEN - 0.50
    with bd.BuildPart() as rib_bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(
                [(8.45, z0), (8.87, z0), (8.87, z3), (8.01, z3), (8.01, z2), (8.45, z1)],
                align=None,
            )
        bd.extrude(amount=0.70, both=True)
    rib = rib_bp.part.solid()
    for ang_r in (30.0, 90.0, 150.0, 210.0, 270.0, 330.0):
        chimney -= rib.moved(bd.Rotation(0, 0, ang_r))
    return chimney.solid()


def _rear_m3_lock_cutout() -> bd.Compound:
    """Flush rear M3 SHCS axial lock-screw bore + captive M3 hex nut slot @ Z = 241.40 mm."""
    return m3_side_nut_pocket_y(
        x=0.0,
        y_bore=-13.0,
        y_nut=-11.90,
        z=241.40,
        bore_len=14.0,
        bore_d=3.40,
        nut_w=2.60,
        nut_slot_x=5.70,
        drop_h=9.40,
        cbore_y=-16.8,
        cbore_len=4.4,
        include_hex=False,
        slot_z0=238.00,
    )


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
    z_cpl_top = P.CPL_TOP_Z0 + P.CPL_LEN + 0.10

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
    body -= cylinder_z(23.0, 14.65, z0=259.75)
    body -= cone_z(14.20, 23.0, 4.40, z0=255.40)
    body -= cone_z(19.50, 14.20, 2.75, z0=z_cpl_top - 0.05)
    body -= _hex_chimney_with_crush_ribs(z_cpl_top)
    body = subtract_feature(body, _rear_m3_lock_cutout())
    return body.solid()


def build_knob(local: bool = False) -> bd.Solid:
    """Build the 19 mm motorsport barrel knob. `local=True` sets Z=0 at knob base with RigidJoints."""
    solid = _attach_knob_joints(clone_solid(_cached_knob()), P.KNOB_H, local=local)
    solid.label = "knob"
    return solid


@lru_cache(maxsize=1)
def _cached_knob_24mm_arcade() -> bd.Solid:
    knob_h_24 = 116.00
    z_cpl_top = P.CPL_TOP_Z0 + P.CPL_LEN + 0.10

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
    body -= cylinder_z(25.20, 19.30, z0=260.90)
    body -= cone_z(14.20, 25.20, 5.55, z0=255.40)
    body -= cone_z(19.50, 14.20, 2.75, z0=z_cpl_top - 0.05)
    body -= _hex_chimney_with_crush_ribs(z_cpl_top)
    body = subtract_feature(body, _rear_m3_lock_cutout())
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

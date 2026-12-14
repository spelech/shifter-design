"""Native build123d B-Rep models for Part 5: 19 mm Motorsport Barrel Knob & 24 mm Arcade Knob."""
from __future__ import annotations

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import (
    box_at,
    cone_z,
    cylinder_z,
    export_step_and_stl,
    hex_prism,
    metric_thread_bore,
    teardrop_y,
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
    bore = bd.Pos(0.0, -13.0, 241.40) * teardrop_y(d=3.4, h=14.0)
    cbore = bd.Pos(0.0, -16.8, 241.40) * teardrop_y(d=6.2, h=4.4)
    nut_slot = box_at(-2.85, -13.2, 238.00, 5.70, 2.60, 9.40)
    return bore + cbore + nut_slot


def build_knob() -> bd.Solid:
    """Build the 19 mm motorsport barrel knob matching `part_knob()` in OpenSCAD."""
    bezel_seat_d = P.BTN_MOUNT_D + 3.6
    dish_top_d = max(26.8, bezel_seat_d + 4.2)
    z_cpl_top = P.CPL_TOP_Z0 + P.CPL_LEN + 0.10

    body = (
        cone_z(25.8, 28.4, 14.0, z0=P.KNOB_Z0)
        + cone_z(28.4, 36.5, 16.0, z0=P.KNOB_Z0 + 14.0)
        + cylinder_z(36.5, 65.0, z0=P.KNOB_Z0 + 30.0)
        + cone_z(36.5, 31.5, 12.0, z0=P.KNOB_Z0 + 95.0)
    )
    # Top dish + M19x1.0 internal thread bore
    body -= cone_z(bezel_seat_d, dish_top_d, 2.9, z0=P.KNOB_Z0 + P.KNOB_H - 2.8)
    body -= bd.Pos(0.0, 0.0, P.KNOB_Z0 + P.KNOB_H - 9.8) * metric_thread_bore(
        d_major=P.BTN_MOUNT_D + 0.25, pitch=P.BTN_PITCH, length=7.3
    )
    # Internal button chamber + 45-deg hourglass stop funnel
    body -= cylinder_z(23.0, 14.65, z0=259.75)
    body -= cone_z(14.20, 23.0, 4.40, z0=255.40)
    body -= cone_z(19.50, 14.20, 2.75, z0=z_cpl_top - 0.05)
    # Multi-lot hex chimney + rear M3 lock
    body -= _hex_chimney_with_crush_ribs(z_cpl_top)
    body -= _rear_m3_lock_cutout()

    solid = body.solid()
    solid.label = "knob"
    return solid


def build_knob_24mm_arcade() -> bd.Solid:
    """Build the 24 mm arcade pushbutton barrel knob matching `part_knob_24mm_arcade()` in OpenSCAD."""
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
    body -= _rear_m3_lock_cutout()

    solid = body.solid()
    solid.label = "knob_24mm_arcade"
    return solid


if __name__ == "__main__":
    for name, fn in (("knob", build_knob), ("knob_24mm_arcade", build_knob_24mm_arcade)):
        part = fn()
        step_p, _ = export_step_and_stl(part, name)
        print(f"Built {step_p} | valid={part.is_valid} | vol={part.volume:.2f} mm^3")

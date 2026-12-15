"""Native build123d B-Rep model for Part 2: Top-Drop Bolt-In Curved 3-Washer Detent Insert."""
from __future__ import annotations

from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.features import m3_counterbored_hole_z, subtract_feature
from cad.b123d.helpers import box_at, clone_solid, cylinder_z, export_step_and_stl, rbox


@lru_cache(maxsize=1)
def _cached_detent_insert() -> bd.Solid:
    """Build and cache the curved R=56 mm 3-washer detent insert."""
    # 1. Center keel with bottom corner reliefs around base_core M3 nut bosses
    keel = bd.Pos(-7.00, -20.20, 0.00) * rbox(14.00, 40.40, 7.20, r=1.4)
    for s in (-1.0, 1.0):
        keel -= cylinder_z(d=12.00, h=5.85, z0=-0.50, x=s * P.DET_BOLT_X, y=s * P.DET_BOLT_Y)

    # 2. Side shoulders keying into base pocket + 2x diagonal M3x8 mounting bosses
    #    Flush-clipped at X = ±13.60 mm (0.20 mm/side slip fit in ±13.80 mm base pocket) so the -X cheek
    #    forms a 100% flat bed-contact plane for side-printing (--rotate-y -90, R=56 mm arc in XY plane).
    shoulders = bd.Pos(-13.60, -20.20, 5.25) * rbox(27.20, 40.40, 2.30, r=1.6)
    body = keel + shoulders
    for s in (-1.0, 1.0):
        body += cylinder_z(d=7.80, h=5.95, z0=5.25, x=s * P.DET_BOLT_X, y=s * P.DET_BOLT_Y)
    body = body & box_at(-13.60, -25.00, -1.00, 27.20, 50.00, 20.00)

    # 3. Precision R = 56.00 mm pivot-concentric concave detent track
    arc_cut = bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=P.R_DET, height=16.40)
    body -= arc_cut

    # 4. 3x #10 Grade-8 washer seats + CA-glue relief grooves
    for wa in (-P.POCKET_DEG, 0.0, P.POCKET_DEG):
        frame = bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(-wa, 0, 0) * bd.Pos(0.0, 0.0, -P.R_DET - P.WASHER_T - 0.03)
        seat = cylinder_z(d=P.WASHER_OD + P.FIT_SLIDE, h=P.WASHER_T + 4.00, z0=0.0)
        groove_x = box_at(-4.8, -0.75, -0.50, 9.6, 1.50, 0.60)
        groove_y = box_at(-0.75, -4.8, -0.50, 1.50, 9.6, 0.60)
        body -= (seat + groove_x + groove_y).moved(frame)

    # 5. 2x diagonal M3x8 SHCS through-bores + flush counterbores (via semantic feature wizard)
    for s in (-1.0, 1.0):
        body = subtract_feature(
            body,
            m3_counterbored_hole_z(s * P.DET_BOLT_X, s * P.DET_BOLT_Y, z_bot=4.80, total_h=6.80, cbore_z=8.15, cbore_h=3.30),
        )

    return body.solid()


def build_detent_insert() -> bd.Solid:
    """Return an isolated curved R=56 mm 3-washer detent insert with its `mount_seat` RigidJoint."""
    solid = clone_solid(_cached_detent_insert(), label="detent_insert")
    bd.RigidJoint("mount_seat", to_part=solid, joint_location=bd.Location((0.0, 0.0, 0.0)))
    return solid


if __name__ == "__main__":
    part = build_detent_insert()
    step_p, _ = export_step_and_stl(part, "detent_insert")
    print(f"Built {step_p} | valid={part.is_valid} | vol={part.volume:.2f} mm^3")

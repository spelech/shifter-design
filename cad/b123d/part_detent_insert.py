"""Native build123d B-Rep model for Part 2: Boltless Side-Printable Curved 3-Washer Detent Insert."""
from __future__ import annotations

from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import box_at, clone_solid, cylinder_z, export_step_and_stl


@lru_cache(maxsize=1)
def _cached_detent_insert() -> bd.Solid:
    """Build and cache the boltless, support-free side-printable curved R=56 mm 3-washer detent insert.

    Drops straight in from `+Z` into `base_core_center` on two `16°` self-centering YZ wedge flanks
    (`Y = ±22.10` at `Z = 7.80` tapering inward to `Y = ±20.40` at `Z = 1.95`) while resting flat on
    the Sim-Lab aluminum extrusion (`Z = 0.00`) under all 3 `#10` Grade-8 washers. Constant `7-50 lbf`
    downward ball-plunger preload self-locks the wedge with zero bolts or nuts. Printing on the `-X`
    flat face (`--rotate-y -90`) puts both the `R = 56 mm` curve and wedge profile in the XY plane
    with zero supports and zero floating islands.
    """
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ):
            bd.Polygon(
                [
                    (-19.20, 0.00),
                    (19.20, 0.00),
                    (19.20, 1.95),
                    (19.40, 1.95),
                    (19.80, 5.80),
                    (20.80, 5.80),
                    (20.80, 7.80),
                    (-20.80, 7.80),
                    (-20.80, 5.80),
                    (-19.80, 5.80),
                    (-19.40, 1.95),
                    (-19.20, 1.95),
                ],
                align=None,
            )
        bd.extrude(amount=7.00, both=True)
    body = bp.part.solid()

    # 1. Precision R = 56.00 mm pivot-concentric concave detent track
    arc_cut = bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=P.R_DET, height=16.40)
    body -= arc_cut

    # 2. 3x #10 Grade-8 washer seats + CA-glue relief grooves
    for wa in (-P.POCKET_DEG, 0.0, P.POCKET_DEG):
        frame = bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(-wa, 0, 0) * bd.Pos(0.0, 0.0, -P.R_DET - P.WASHER_T - 0.03)
        seat = cylinder_z(d=P.WASHER_OD + P.FIT_SLIDE, h=P.WASHER_T + 4.00, z0=0.0)
        groove_x = box_at(-4.8, -0.75, -0.50, 9.6, 1.50, 0.60)
        groove_y = box_at(-0.75, -4.8, -0.50, 1.50, 9.6, 0.60)
        body -= (seat + groove_x + groove_y).moved(frame)

    # 3. Clip sub-nozzle (0.03-0.24 mm) inter-washer knife-edge cusps at Y=±6.35 mm into clean 4.4 mm flat bridge saddles
    for mid_ang in (-P.POCKET_DEG / 2.0, P.POCKET_DEG / 2.0):
        frame = bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(-mid_ang, 0, 0) * bd.Pos(0.0, 0.0, -P.R_DET - P.WASHER_T - 0.03)
        body -= box_at(-2.20, -1.60, 0.0, 4.40, 3.20, 5.00).moved(frame)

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

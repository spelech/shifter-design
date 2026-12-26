"""Native build123d B-Rep model for Part 2: Boltless 25.4 mm Wide M3x22 Steel-Pin Speed-Bump Detent Insert (v8.8)."""
from __future__ import annotations

import math
from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import clone_solid, export_step_and_stl

DET_HALF_X = 12.70  # 25.4 mm wide (X=[-12.7..+12.7] -> 4.70 mm solid side walls + fits BOM M3x22 SHCS = 25.0 mm OAL!)
VALLEY_HALF_X = 8.00  # 16.0 mm wide central rolling trough clearing full Ø15.88 mm 5/8"-11 plunger body!
BUMP_DEG = 6.5
R_VALLEY = 56.90
R_PIN_CTR = 57.25  # R_crest = 55.75 mm (+1.15 mm steel-on-steel cam lift above R_VALLEY = 56.90 mm, >=0.56 bore wall fill!)


def _teardrop_cyl_x(d: float, x0: float, x1: float, yc: float, zc: float) -> bd.Solid:
    """Horizontal X-axis bore [x0..x1] at (Y=yc, Z=zc) with +Z-peaked 45-deg self-supporting roof for upright printing."""
    r = d / 2.0
    t = r * math.sqrt(0.5)
    z_apex = r * math.sqrt(2.0)
    pl = bd.Plane(origin=(x0, yc, zc), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0))
    with bd.BuildSketch(pl) as sk:
        with bd.BuildLine():
            bd.CenterArc((0.0, 0.0), r, 135.0, 270.0)
            bd.Line((-t, t), (0.0, z_apex))
            bd.Line((0.0, z_apex), (t, t))
        bd.make_face()
    return bd.extrude(sk.sketch.face(), amount=(x1 - x0)).solid()


@lru_cache(maxsize=1)
def _cached_detent_insert() -> bd.Solid:
    """Build and cache the boltless, support-free 25.4 mm wide M3x22 steel-pin speed-bump detent insert.

    Drops straight in from `+Z` into `base_core` (`X = ±12.85 mm`) on two `16°` self-centering YZ
    wedge flanks while resting flat on the Sim-Lab extrusion (`Z = 0.00`). Two straight horizontal
    `0°` `M3 × 22 mm` SHCS (reuses Euro-strip BOM bolt, OAL `25.0 mm`, 100% captive inside `X = ±12.7 mm`)
    pass through **4.55 mm thick full-height solid side walls** (`Z = 0..7.80 mm`) flanking the
    `16.3 mm` central rolling trough. Prints **upright** on its `975 mm²` `Z = 0` base (`0` supports, `0` overhangs).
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
                    (20.80, 6.80),
                    (20.80, 8.60),
                    (-20.80, 8.60),
                    (-20.80, 6.80),
                    (-19.80, 5.80),
                    (-19.40, 1.95),
                    (-19.20, 1.95),
                ],
                align=None,
            )
        bd.extrude(amount=DET_HALF_X, both=True)
    det = bp.part.solid()

    # 1. Central 16.3 mm wide (X=[-8.15..+8.15], Y=[-18.8..+18.8]) concave valley arc at R = 56.90 mm (>=2.0 mm solid end lips!)
    valley_cyl = bd.Pos(0.0, 0.0, P.PIVOT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=R_VALLEY, height=2.0 * VALLEY_HALF_X)
    det -= valley_cyl & (bd.Pos(0.0, 0.0, 7.5) * bd.Box(2.0 * VALLEY_HALF_X + 2.0, 37.60, 15.0))

    # 2. Two straight horizontal 0-deg M3x22 SHCS bores at ±6.5° through the 4.55 mm solid side walls (+Z teardrop = 0 overhangs!)
    for sgn in (-1.0, 1.0):
        ang = sgn * BUMP_DEG
        yc = R_PIN_CTR * math.sin(math.radians(ang))
        zc = P.PIVOT_Z - R_PIN_CTR * math.cos(math.radians(ang))
        # Full-width Ø3.12 mm through-bore along X (+Z teardrop roof for clean upright printing)
        det -= _teardrop_cyl_x(3.12, -DET_HALF_X - 1.0, DET_HALF_X + 1.0, yc, zc)
        # -X recessed SHCS head counterbore (Ø5.70 mm, X = -12.9 .. -9.72 mm -> 1.72 mm solid bearing wall to -8.00!)
        det -= _teardrop_cyl_x(5.70, -DET_HALF_X - 0.20, -DET_HALF_X + 2.98, yc, zc)

    return det.solid()


def build_detent_insert() -> bd.Solid:
    """Return an isolated curved 25.4 mm wide M3x22 steel-pin speed-bump detent insert."""
    solid = clone_solid(_cached_detent_insert(), label="detent_insert")
    bd.RigidJoint("mount_seat", to_part=solid, joint_location=bd.Location((0.0, 0.0, 0.0)))
    return solid


if __name__ == "__main__":
    part = build_detent_insert()
    step_p, _ = export_step_and_stl(part, "detent_insert")
    print(f"Built {step_p} | valid={part.is_valid} | vol={part.volume:.2f} mm^3")

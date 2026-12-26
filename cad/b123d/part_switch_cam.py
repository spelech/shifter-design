"""Native build123d B-Rep models for v8.8 Bolt-On Lathe-Style Switch Cams (`switch_cam_front` / `switch_cam_rear`)."""
from __future__ import annotations

import math
from functools import lru_cache

import build123d as bd

from cad.b123d import params as P
from cad.b123d.helpers import box_at, clone_solid, export_step_and_stl

SW_CAM_X0 = -18.30  # 4.40 mm wide: X=[-18.30..-13.90], strictly inside 4.80 mm 7779K62 roller wheel [-18.50..-13.70]
SW_CAM_X_WIDTH = 4.40
SW_CAM_R_DWELL = P.SW_CAM_R_DWELL

# Fixed 2-bolt M3x10 45-deg self-centering V-ear coordinates flush on -X = -18.30 mm bed (0 E-clip overlap!)
CAM_BOLT_YS: tuple[float, float] = (25.60, 38.80)
CAM_BOLT_Z = 60.20
CAM_FLANGE_X_OUT = -18.30
CAM_FLANGE_X_IN = -15.05
CAM_POCKET_X_IN = -14.65


def _dwell_cam_profile_yz(sy: float) -> list[tuple[float, float]]:
    """Exact 2D YZ trailing-link lead-in ramp + pivot-concentric R=const circular dwell arc for 7779K62 roller."""
    phi_rc = math.degrees(math.atan2(P.PIVOT_Z - P.SW_ROLLER_Z, P.SW_ROLLER_Y_CTR))
    phi_dwell_lo = phi_rc - 15.0
    phi_dwell_hi = phi_rc - P.SW_DWELL_START_DEG
    phi_ramp_end = phi_rc - 7.30
    r_dwell = P.SW_CAM_R_DWELL
    r_clear = P.SW_CAM_R_FREE - 1.80

    y_d0 = r_dwell * math.cos(math.radians(phi_dwell_lo))
    z_d0 = P.PIVOT_Z - r_dwell * math.sin(math.radians(phi_dwell_lo))
    z_top = max(53.15, z_d0 + 0.80)
    pts: list[tuple[float, float]] = [
        (sy * 24.20, 50.60),
        (sy * 24.20, z_top),
        (sy * min(y_d0, 46.50), z_top),
        (sy * y_d0, z_d0),
    ]

    n_arc = 24
    for i in range(1, n_arc + 1):
        phi = phi_dwell_lo + (phi_dwell_hi - phi_dwell_lo) * (i / n_arc)
        pts.append((sy * r_dwell * math.cos(math.radians(phi)), P.PIVOT_Z - r_dwell * math.sin(math.radians(phi))))

    n_ramp = 14
    for i in range(1, n_ramp + 1):
        t = i / n_ramp
        phi = phi_dwell_hi + (phi_ramp_end - phi_dwell_hi) * t
        r = r_dwell - (r_dwell - r_clear) * t
        pts.append((sy * r * math.cos(math.radians(phi)), P.PIVOT_Z - r * math.sin(math.radians(phi))))

    return list(reversed(pts)) if sy < 0 else pts


@lru_cache(maxsize=2)
def _cached_switch_cam(sy: float) -> bd.Solid:
    """Build 100% flat-bed (`-X = -18.30` via `--rotate-y -90`, `0` supports, `0` pierced ceilings) bolt-on switch cam."""
    # 1. Exact 4.40 mm cam lobe flush on -X=-18.30 bed out to X=-13.90 (clears both 7779K62 E-clips at -19.14 & -13.06!)
    lobe_pts = _dwell_cam_profile_yz(sy)
    with bd.BuildPart() as lobe_bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(CAM_FLANGE_X_OUT)):
            bd.Polygon(lobe_pts, align=None)
        bd.extrude(amount=-13.90 - CAM_FLANGE_X_OUT)
    cam = (lobe_bp.part.solid() & (bd.Pos(-16.0, 0.0, 26.575) * bd.Box(20.0, 140.0, 53.15))).solid()

    # 2. Twin 45-deg self-centering mounting ears (X=[-18.30..-15.05]) + flat counterbore floor at X=-17.10
    for by in CAM_BOLT_YS:
        yc = sy * by
        pts_e = [
            (CAM_FLANGE_X_OUT, yc - sy * 5.60),
            (CAM_FLANGE_X_IN, yc - sy * 2.35),
            (CAM_FLANGE_X_IN, yc + sy * 2.35),
            (CAM_FLANGE_X_OUT, yc + sy * 5.60),
        ]
        if sy < 0:
            pts_e = list(reversed(pts_e))
        with bd.BuildPart() as e_bp:
            with bd.BuildSketch(bd.Plane.XY.offset(52.80)):
                bd.Polygon(pts_e, align=None)
            bd.extrude(amount=65.25 - 52.80)
        cam = (cam + e_bp.part.solid()).solid()

        # M3x10 clearance bore + flat counterbore floor at X = CAM_FLANGE_X_OUT + 1.20 = -17.10 + 2-stage bridge relief
        cam = (cam - (bd.Pos(-16.5, yc, CAM_BOLT_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=1.70, height=6.0))).solid()
        cam = (
            cam
            - (
                bd.Pos(CAM_FLANGE_X_OUT - 0.10, yc, CAM_BOLT_Z)
                * bd.Rotation(0, 90, 0)
                * bd.Cylinder(radius=3.05, height=1.30, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        ).solid()
        cam = (cam - box_at(CAM_FLANGE_X_OUT + 1.19, yc - 1.71, CAM_BOLT_Z - 3.06, 0.36, 3.42, 6.12)).solid()
        cam = (cam - box_at(CAM_FLANGE_X_OUT + 1.54, yc - 1.71, CAM_BOLT_Z - 1.71, 0.36, 3.42, 3.42)).solid()
    return cam.solid()


def build_switch_cam_front() -> bd.Solid:
    """Flat-printed bolt-on front (+Y) lathe-style switch cam."""
    return clone_solid(_cached_switch_cam(1.0), label="switch_cam_front")


def build_switch_cam_rear() -> bd.Solid:
    """Flat-printed bolt-on rear (-Y) lathe-style switch cam."""
    return clone_solid(_cached_switch_cam(-1.0), label="switch_cam_rear")


if __name__ == "__main__":
    for fn, name in ((build_switch_cam_front, "switch_cam_front"), (build_switch_cam_rear, "switch_cam_rear")):
        part = fn()
        step_p, _ = export_step_and_stl(part, name)
        print(f"Built {step_p} | valid={part.is_valid} | vol={part.volume:.2f} mm^3")

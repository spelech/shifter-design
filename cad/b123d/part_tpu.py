"""Native build123d B-Rep models for optional drop-in TPU acoustic dampers.

1. `build_tpu_stop_caps_95a()`: Pair of Black 95A TPU hard-stop cushion caps
   (printed flat upside-down on the bed, zero supports) that snap over the
   2x 1/4"-20 flanged button-head hard-stop screws at Y = ±50.92 mm (`P.STOP_Y`).
2. `build_tpu_spring_shims_85a()`: Pair of Clear 85A TPU annular isolator shims
   that drop into the bottom of the Ø19.80 mm die-spring cups around the 3/8"
   shoulder guide pins.
"""
from __future__ import annotations

import build123d as bd

from cad.b123d.helpers import box_at, cylinder_z

# --- 95A Hard-Stop Cap dimensions ---
CAP_PAD_T = 1.25
CAP_FLANGE_ID = 13.58
CAP_DOME_TOP_ID = 10.60
CAP_CAVITY_H = 3.22
CAP_LIP_ID = 12.60
CAP_LIP_H = 0.36
CAP_OD_X = 15.84
CAP_FLAT_Y = 14.50
CAP_HEX_HOLE_D = 4.80

# --- 85A Die-Spring Shim dimensions (0.20 mm radial drop-in clearance inside Ø19.80 mm cup) ---
SHIM_OD = 19.40
SHIM_ID = 9.90
SHIM_H = 1.20


def _frustum_z(d1: float, d2: float, h: float, z0: float = 0.0) -> bd.Solid:
    return bd.Pos(0.0, 0.0, z0) * bd.Cone(
        bottom_radius=d1 / 2.0,
        top_radius=d2 / 2.0,
        height=h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )


def build_single_stop_cap_95a() -> bd.Solid:
    """Single 95A TPU hard-stop cap oriented upside-down (Z=0 = flat impact face)."""
    total_h = CAP_PAD_T + CAP_CAVITY_H + CAP_LIP_H
    outer = _frustum_z(CAP_OD_X - 0.50, CAP_OD_X, 0.35, 0.0) + cylinder_z(CAP_OD_X, total_h - 0.35, z0=0.35)
    outer = outer & box_at(-CAP_OD_X, -CAP_FLAT_Y / 2.0, -0.1, CAP_OD_X * 2.0, CAP_FLAT_Y, total_h + 0.2)

    body = outer - cylinder_z(CAP_HEX_HOLE_D, total_h + 0.2, z0=-0.1)
    body -= _frustum_z(CAP_DOME_TOP_ID, CAP_FLANGE_ID, 2.30, z0=CAP_PAD_T)
    body -= cylinder_z(CAP_FLANGE_ID, 0.93, z0=CAP_PAD_T + 2.30 - 0.01)
    body -= _frustum_z(CAP_FLANGE_ID, CAP_LIP_ID, 0.18, z0=CAP_PAD_T + CAP_CAVITY_H - 0.01)
    body -= _frustum_z(CAP_LIP_ID, CAP_FLANGE_ID + 0.30, 0.22, z0=CAP_PAD_T + CAP_CAVITY_H + 0.16)
    return body.solid()


def build_tpu_stop_caps_95a() -> bd.Compound:
    """Printable pair of 95A TPU hard-stop cushion caps (X = ±10.5 mm)."""
    cap = build_single_stop_cap_95a()
    return bd.Compound(
        label="tpu_stop_caps_95a",
        children=[cap.moved(bd.Pos(sx * 10.5, 0.0, 0.0)) for sx in (-1.0, 1.0)],
    )


def build_single_spring_shim_85a() -> bd.Solid:
    """Single 85A TPU annular die-spring acoustic isolator shim."""
    outer = (
        _frustum_z(SHIM_OD - 0.30, SHIM_OD, 0.20, 0.0)
        + cylinder_z(SHIM_OD, SHIM_H - 0.40, z0=0.20)
        + _frustum_z(SHIM_OD, SHIM_OD - 0.30, 0.20, SHIM_H - 0.20)
    )
    body = outer - cylinder_z(SHIM_ID, SHIM_H + 0.2, z0=-0.1)
    return body.solid()


def build_tpu_spring_shims_85a() -> bd.Compound:
    """Printable pair of 85A TPU die-spring isolator shims (X = ±12.0 mm)."""
    shim = build_single_spring_shim_85a()
    return bd.Compound(
        label="tpu_spring_shims_85a",
        children=[shim.moved(bd.Pos(sx * 12.0, 0.0, 0.0)) for sx in (-1.0, 1.0)],
    )

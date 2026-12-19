"""Master STEP-verified mechanical parameters and kinematic functions (Single Source of Truth)."""
from __future__ import annotations

import math

# Print tolerances
EPS = 0.01
FIT_PRESS = 0.12
FIT_SLIDE = 0.24

# Side plates & chassis width
RAIL_HALF_X = 20.0
PILLAR_T = 6.0
OUTER_W = RAIL_HALF_X + PILLAR_T  # 26.00 mm -> 52.00 mm flush width
PILLAR_W = 36.0
PILLAR_H = 156.0
PILLAR_HOLE_D = 9.00
PILLAR_TAB_D = 2.10

# Pivot & bronze bushings
PIVOT_Z = 60.0
PIVOT_SH_D = 7.9375
PIVOT_SH_L = 50.80
BUSHING_ID = 7.976
BUSHING_OD = 11.176
BUSHING_L = 9.525
BUSHING_FLG_D = 14.300
BUSHING_FLG_T = 1.5875
LEVER_CHEEK_X = 16.15

# Aluminum spine bar (47065T259)
SPINE_W = 22.225
SPINE_L = 101.60
SPINE_T = 4.775

# Detent arc & #10 Grade-8 washers (98023A114)
WASHER_TOP_Z = 4.00
R_DET = PIVOT_Z - WASHER_TOP_Z  # 56.00 mm
WASHER_ID = 5.588
WASHER_OD = 12.70
WASHER_T = 1.651
POCKET_DEG = math.degrees(2.0 * math.atan((WASHER_OD / 2.0) / R_DET))  # 12.9385 deg
MAX_THROW_DEG = 13.40
GATE_SLOT_DEG = 14.15

# Ball plunger (3408A87 / 3408A125)
BALL_D = 9.525
BALL_R = BALL_D / 2.0

# Shaft & brass 1/4" NPSL hex locknuts (4830K138 & 50785K142)
SHAFT_OD = 13.72
SHAFT_ID = 9.25
SHAFT_LEN = 152.40
CPL_AF = 22.10
CPL_HEX_D = 25.18
CPL_LEN = 6.35
CPL_BORE = 12.70
CPL_BOT_Z0 = 73.70
SHAFT_Z0 = 69.85
CPL_TOP_Z0 = 212.05

# Base, 360-deg circular spring pockets & internal 91259A621 hard-stop shoulder pins
D_BASE_SHIFT = 4.80
CORE_SPLIT_Y = 22.95
SPR_Y = 31.70 + D_BASE_SHIFT  # 36.50 mm (+1.0 mm bar overhang past spring coil + unbroken 360-deg cups)
PIN_Z_BOT = 3.60  # genuine 91259A621 (34.925 mm OAL, chamfered r=3.40 rim) -> tip Z = 38.525 mm = exact 13.40-deg stop
SPR_SEAT_Z = 11.40  # 1.10 mm nominal preload -> >=2.85 mm blue & >=1.33 mm red outer-coil bind margin at SPR_Y=36.50 mm
SPR_TOP0_Z = 48.40

# Detent insert bolts & rig bolts (REAR_BOLT_Y=-82.80 gives 4.25 mm rear wall to Y=-91.30 & clears case_rear @ 100 deg)
REAR_BOLT_Y = -78.00 - D_BASE_SHIFT
FRONT_BOLT_Y = 74.50 + D_BASE_SHIFT

# Omron V-15G5 roller switches (7779K62) & lever striker kinematics
SW_Y = 58.60 + D_BASE_SHIFT  # 63.40 mm
SW_Z_BOT = 12.20
SW_X_OFF = -5.00
SW_LEN = 27.8
SW_H = 15.9
SW_W = 10.3
SW_ROLLER_D = 4.80
SW_ROLLER_ARM = 8.478
SW_ROLLER_X = SW_X_OFF - SW_ROLLER_ARM  # -13.478 mm
SW_ROLLER_Z = SW_Z_BOT + 22.70  # 34.90 mm
SW_ROLLER_Z_TOP = SW_ROLLER_Z + SW_ROLLER_D / 2.0  # 37.30 mm
SW_ROLLER_HINGE_Z = SW_Z_BOT + SW_H  # 28.10 mm
SW_PAD_DEP = 2.30
SW_ENGAGE_DEG = 11.23
SW_FIRE_DEG = 12.74

# Modular base dovetail split planes (switch bays integrated into base_core in v8.2)
MOD_DT_CLR = 0.18
MOD_ELEC_Y = 84.20 + D_BASE_SHIFT
MOD_PICO_Y = 78.80 + D_BASE_SHIFT

# Electronics (Pi Pico R3 & 7618K614 Euro strip)
PICO_X_MID = -20.00
PICO_Y_REAR = 80.65 + D_BASE_SHIFT  # 85.45 mm
PICO_Z_MID = 21.00
PICO_PCB_T = 1.00
PICO_PCB_L = 51.00
PICO_PCB_W = 21.00

# Derived Micro-USB overmold arch in case_front (anchored to PICO_X_MID / PICO_Z_MID)
USB_ARCH_CLR_NEG_X = 5.90  # extends to PICO_X_MID - 5.90 = -25.90 mm
USB_ARCH_CLR_POS_X = 9.65  # extends to PICO_X_MID + 9.65 = -10.35 mm (15.55 mm total width)
USB_ARCH_TOP_CLR_Z = 7.15  # extends to PICO_Z_MID + 7.15 = 28.15 mm
USB_ARCH_X0 = PICO_X_MID - USB_ARCH_CLR_NEG_X
USB_ARCH_W = USB_ARCH_CLR_NEG_X + USB_ARCH_CLR_POS_X
USB_ARCH_Z_TOP = PICO_Z_MID + USB_ARCH_TOP_CLR_Z

TB_XC = 11.50
TB_YC = 96.65 + D_BASE_SHIFT  # 101.45 mm
TB_Z0 = 11.85

# Case & clamshell
GATE_Z0 = 88.00
GATE_H = 8.50
CASE_X_EXTRA_NEG = 3.50
CASE_X_EXTRA = 13.50
CASE_Y_FRONT = 137.75 + D_BASE_SHIFT
CASE_Y_REAR = -73.20 - D_BASE_SHIFT
CLAMSHELL_WALL = 2.40
CLAMSHELL_OUTER_X_NEG = 28.70
CLAMSHELL_OUTER_X_POS = 38.70
CLAMSHELL_INNER_X_NEG = CLAMSHELL_OUTER_X_NEG - CLAMSHELL_WALL  # 26.30 mm
CLAMSHELL_INNER_X_POS = CLAMSHELL_OUTER_X_POS - CLAMSHELL_WALL  # 36.30 mm
CLAMSHELL_ROOF = 4.00
CLAMSHELL_Z_TOP = GATE_Z0 + CLAMSHELL_ROOF
CLAMSHELL_FASTBACK_Y0 = 88.00 + D_BASE_SHIFT
HINGE_REAR_Y = -72.00 - D_BASE_SHIFT
HINGE_REAR_Z = 6.00
HINGE_FRONT_Y = 135.50 + D_BASE_SHIFT
HINGE_FRONT_Z = 5.50
CASE_SPLIT_GAP = 0.15
CASE_MAG_OD = 6.35   # McMaster 5862K103 1/4" OD x 1/8" thick N52 disc magnet
CASE_MAG_T = 3.175
CASE_MAG_D = 6.55    # +0.20 mm press/CA fit (fits 5862K103 1/4"x1/8" or metric Ø6x3 mm)
CASE_MAG_H = 3.30    # +0.125 mm depth clearance
CASE_MAG_POSITIONS: tuple[tuple[float, float], ...] = (
    (-19.50, 86.20),
    (18.00, 86.20),
    (31.00, 86.20),
    (31.00, 38.00),
)

# Knob & swept ROM simulation parameters
KNOB_Z0 = 158.85
KNOB_H = 107.00
KNOB_ARM_MM = 140.0
BTN_MOUNT_D = 19.0
BTN_PITCH = 1.0
SWEEP_ANGLES_DEG: tuple[float, ...] = (
    -MAX_THROW_DEG,
    -MAX_THROW_DEG / 2.0,
    0.0,
    MAX_THROW_DEG / 2.0,
    MAX_THROW_DEG,
)


# Material properties (MPa) shared across HEX8 and TET4 FEA solvers
ALU_6063_T6_MAT: dict[str, str | float] = {"name": "6063-T6 Aluminum", "E": 69000.0, "nu": 0.33, "sy": 145.0}
CF_PLA_MAT: dict[str, str | float] = {"name": "CF-PLA (3D Printed)", "E": 5500.0, "nu": 0.35, "sy": 50.0}


def sim_kinematics_payload() -> dict[str, float]:
    """Export master geometric, kinematic, and electrical-port constants for the WebGL motion simulator."""
    from cad.b123d.electrical import sim_flex_wire_targets

    return {
        "PIVOT_Z": PIVOT_Z,
        "WASHER_TOP_Z": WASHER_TOP_Z,
        "R_DET": R_DET,
        "BALL_R": BALL_R,
        "HOLE_A": WASHER_ID / 2.0,
        "WASHER_R_OUT": WASHER_OD / 2.0,
        "POCKET_DEG": round(POCKET_DEG, 6),
        "MAX_THROW_DEG": MAX_THROW_DEG,
        "SPR_Y": SPR_Y,
        "SPR_SEAT_Z": SPR_SEAT_Z,
        "SPR_TOP0_Z": SPR_TOP0_Z,
        "KNOB_ARM_MM": KNOB_ARM_MM,
        "SW_Y": SW_Y,
        "SW_X_OFF": SW_X_OFF,
        "SW_ROLLER_HINGE_Z": SW_ROLLER_HINGE_Z,
        "SW_ROLLER_ARM": SW_ROLLER_ARM,
        "SW_PAD_DEP": SW_PAD_DEP,
        "SW_ENGAGE_DEG": SW_ENGAGE_DEG,
        "SW_FIRE_DEG": SW_FIRE_DEG,
        "HINGE_REAR_Y": HINGE_REAR_Y,
        "HINGE_REAR_Z": HINGE_REAR_Z,
        "HINGE_FRONT_Y": HINGE_FRONT_Y,
        "HINGE_FRONT_Z": HINGE_FRONT_Z,
        "TB_YC": TB_YC,
        "TB_Z0": TB_Z0,
        **sim_flex_wire_targets(),
    }

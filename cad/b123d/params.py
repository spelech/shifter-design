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
LEVER_CHEEK_X = 18.30

# Aluminum spine bar (47065T259)
SPINE_W = 22.225
SPINE_L = 101.60
SPINE_T = 4.775

# Detent arc & #10 Grade-8 washers (98023A114)
WASHER_TOP_Z = 4.00
R_DET = PIVOT_Z - WASHER_TOP_Z  # 56.00 mm
WASHER_ID = 5.588
WASHER_OD = 12.70
WASHER_T = 0.9144  # exact mcmaster_98023A114.step (#10 SAE Grade-8 washer = 0.036 in)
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

# Base, 6.5-deg canted full-height 360-deg spring pockets & coaxial internal 91259A621 hard-stop shoulder pins
D_BASE_SHIFT = 4.80
CORE_SPLIT_Y = 22.95
SPR_Y = 31.70 + D_BASE_SHIFT  # 36.50 mm (+1.0 mm bar overhang past spring coil + unbroken 360-deg cups)
SPR_CANT_DEG = 6.50  # v8.8: coaxial 6.5-deg inward cant for springs & 91259A621 pins (splits 13.4-deg throw to ±6.5 deg!)
SPR_CANT_PIVOT_Z = 30.00  # pivots cant near cup top so bottom tilts outward into solid base block (>=1.90 mm swing-bay wall!)
PIN_Z_BOT = 3.66  # genuine 91259A621 (34.925 mm OAL, canted 6.5 deg coaxially with springs -> exact 13.40-deg stop!)
SPR_SEAT_Z = 11.40  # 1.10 mm nominal preload -> >=2.85 mm blue & >=1.33 mm red outer-coil bind margin at SPR_Y=36.50 mm
SPR_TOP0_Z = 48.40

# Detent insert bolts & rig bolts (REAR_BOLT_Y=-82.80 gives 4.25 mm rear wall to Y=-91.30 & clears case_rear @ 100 deg)
REAR_BOLT_Y = -78.00 - D_BASE_SHIFT
FRONT_BOLT_Y = 74.50 + D_BASE_SHIFT

# Omron V-15G5 roller switches (7779K62) in proven VERT_TABS_UP YZ shift plane (cos(depress, radial)=+0.981, 0 overtravel!)
# v8.8: raised +2.0 mm from 43.00 to SW_Z_CTR=45.00 (0.000 mm^3 N1 roller-arm overlap, 17.0 mm tall dovetail!)
SW_X_CTR = -16.10
SW_Y = 60.50
SW_Z_CTR = 45.00
SW_LEN = 27.8
SW_H = 15.9
SW_W = 10.3
SW_ROLLER_D = 4.80
SW_ROLLER_Y_FREE = 43.35  # inner tangent face of free roller wheel
SW_ROLLER_Y_CTR = 45.75
SW_ROLLER_Z = SW_Z_CTR - 8.478  # 34.522 mm
SW_ROLLER_HINGE_Y = 54.455
SW_ROLLER_HINGE_Z = SW_Z_CTR  # 43.00 mm
SW_ROLLER_ARM = math.hypot(SW_ROLLER_Y_CTR - SW_ROLLER_HINGE_Y, SW_ROLLER_Z - SW_ROLLER_HINGE_Z)  # 12.152 mm
SW_PAD_DEP = 2.35  # radial dwell depth -> ~1.88 mm plunger-axis (Y) travel (>1.60 mm max pretravel, 0.48 mm spare OT margin)
SW_CAM_R_FREE = math.hypot(SW_ROLLER_Y_CTR, PIVOT_Z - SW_ROLLER_Z) - SW_ROLLER_D / 2.0  # 49.974 mm
SW_CAM_R_DWELL = SW_CAM_R_FREE + SW_PAD_DEP  # 52.324 mm (< 52.64 mm switch-body corner!)
SW_ENGAGE_DEG = 7.15
SW_FIRE_DEG = 9.50
SW_DWELL_START_DEG = 10.20
SW_HOLE_UPPER = (55.35, SW_Z_CTR + 11.10)  # (55.35, 54.10) upper-inner M3x14 bore (verified against 7779K62.step)
SW_HOLE_LOWER = (65.65, SW_Z_CTR - 11.10)  # (65.65, 31.90) lower-outer M3x14 bore (verified against 7779K62.step)
SW_NO_TAB_Z = SW_Z_CTR + 21.60  # 64.60 mm (NO flag top flush with lever_core Z=68.50!)
SW_COM_TAB_Z = SW_Z_CTR + 9.00  # 52.00 mm (COM flag tucked at lever beam height!)
# Switch mounting (v8.8: flat-printed switch_mount_*.stl flush at X=-25.80, 17.0 mm tall dovetail, M3x14 SHCS + M3x8 lock)
SW_BOLT_HEAD_X = -10.95  # M3x14 SHCS inserted from open +X side (tip X=-24.95 -> 2.00 mm / 83% nut engagement!)
SW_NUT_X = -24.15  # M3 hex nut seated in open-back recess of switch_mount X=[-25.80..-21.25] (1.70 mm +X bearing wall)
SW_MOUNT_LOCK_Y = 61.00  # Horizontal M3x8 dovetail lock screw into base_core (0 inner-wall protrusion!)
SW_MOUNT_LOCK_Z = 20.30

# Modular base straight lap-joint split plane (base_core 181.8 mm unified + base_electronics)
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

TB_XC = 6.00  # v8.8: shifted -6.5 mm inward -> 11.16 mm +X wire bend room to case_front & 11.46 mm -X room to pico_keeper!
TB_YC = 110.80 + D_BASE_SHIFT  # 115.60 mm (rotated 90 deg along Y -> X=[-3.14..+15.14], Y=[92.9..138.3])
TB_Z0 = 11.85

# Case & clamshell (v8.6: symmetric 57.6 mm slide-in bolted enclosure — 0 hinges, 0 -X dome, 0 magnets)
GATE_Z0 = 88.00
CASE_Y_FRONT = 137.75 + D_BASE_SHIFT
CASE_Y_REAR = -73.20 - D_BASE_SHIFT
CLAMSHELL_WALL = 2.50
CLAMSHELL_OUTER_X_NEG = 28.80
CLAMSHELL_OUTER_X_POS = 28.80  # symmetric 57.6 mm outer width (2.50 mm solid wall)
CLAMSHELL_INNER_X_NEG = CLAMSHELL_OUTER_X_NEG - CLAMSHELL_WALL  # 26.30 mm
CLAMSHELL_INNER_X_POS = CLAMSHELL_OUTER_X_POS - CLAMSHELL_WALL  # 26.30 mm
CLAMSHELL_ROOF = 4.00
CLAMSHELL_Z_TOP = GATE_Z0 + CLAMSHELL_ROOF
CASE_RAIL_Z0 = 3.20
CASE_RAIL_Z1 = 8.60
CASE_LOCK_REAR_Y = -61.00 - D_BASE_SHIFT  # -65.80 mm (2.90 mm solid rear wall inside base_core y_rear=-71.60)
CASE_LOCK_FRONT_Y = 127.50 + D_BASE_SHIFT  # +132.30 mm (semi-flush M3x10 lock bolt through slide rail, 2.40 mm front wall)
CASE_LOCK_Z = 5.90
CASE_SPLIT_GAP = 0.15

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
        "SPR_CANT_DEG": SPR_CANT_DEG,
        "SPR_CANT_PIVOT_Z": SPR_CANT_PIVOT_Z,
        "SPR_SEAT_Z": SPR_SEAT_Z,
        "SPR_TOP0_Z": SPR_TOP0_Z,
        "KNOB_ARM_MM": KNOB_ARM_MM,
        "SW_X_CTR": SW_X_CTR,
        "SW_Y": SW_Y,
        "SW_Z_CTR": SW_Z_CTR,
        "SW_ROLLER_HINGE_Y": SW_ROLLER_HINGE_Y,
        "SW_ROLLER_HINGE_Z": SW_ROLLER_HINGE_Z,
        "SW_ROLLER_ARM": round(SW_ROLLER_ARM, 4),
        "SW_PAD_DEP": SW_PAD_DEP,
        "SW_CAM_R_DWELL": round(SW_CAM_R_DWELL, 4),
        "SW_ENGAGE_DEG": SW_ENGAGE_DEG,
        "SW_FIRE_DEG": SW_FIRE_DEG,
        "SW_DWELL_START_DEG": SW_DWELL_START_DEG,
        "TB_YC": TB_YC,
        "TB_Z0": TB_Z0,
        **sim_flex_wire_targets(),
    }

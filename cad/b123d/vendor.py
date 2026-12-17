"""Native OpenCASCADE B-Rep loader for all 18 verified vendor .STEP models in cad/vendor/."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import build123d as bd

from cad.b123d import params as P

VENDOR_DIR = Path(__file__).resolve().parent.parent / "vendor"


@lru_cache(maxsize=32)
def load_vendor_step(filename: str) -> bd.Compound:
    """Import a vendor .STEP file natively as exact B-Rep geometry (cached)."""
    path = VENDOR_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing vendor STEP file: {path}")
    shape = bd.import_step(str(path))
    return shape if isinstance(shape, bd.Compound) else bd.Compound(children=[shape])


def load_vendor_solid(filename: str, solid_index: int) -> bd.Solid:
    """Extract a specific B-Rep solid by index from a multi-solid vendor .STEP assembly."""
    solids = load_vendor_step(filename).solids()
    return solids[solid_index]


def vendor_pillars() -> bd.Compound:
    """2x genuine McMaster 5537T951.step aluminum plates (solid #12) in assembly coordinates."""
    plate = load_vendor_solid("mcmaster_5537T951.step", 12)
    rot = bd.Rotation(0, 90, 0) * bd.Rotation(0, 0, 90)
    parts = [plate.moved(bd.Pos(sx * 23.0, 0.0, 0.0) * rot) for sx in (-1.0, 1.0)]
    return bd.Compound(label="OTS_5537T951_Pillars", children=parts)


def vendor_detent_washers() -> bd.Compound:
    """3x genuine McMaster 98023A114.step #10 SAE Grade-8 washers along the R=56 mm arc."""
    w = load_vendor_step("mcmaster_98023A114.step")
    parts = []
    for wa in (-P.POCKET_DEG, 0.0, P.POCKET_DEG):
        loc = (
            bd.Pos(0.0, 0.0, P.PIVOT_Z)
            * bd.Rotation(-wa, 0, 0)
            * bd.Pos(0.0, 0.0, -P.R_DET - 0.4572)
            * bd.Rotation(90, 0, 0)
        )
        parts.append(w.moved(loc))
    return bd.Compound(label="OTS_98023A114_DetentWashers", children=parts)


def vendor_yoke() -> bd.Compound:
    """Genuine McMaster 47065T259.step 7/8 x 4 x 3/16 aluminum spine bar."""
    yoke = load_vendor_step("mcmaster_47065T259.step")
    return bd.Compound(
        label="OTS_47065T259_Yoke",
        children=[yoke.moved(bd.Pos(0.0, 0.0, P.SPR_TOP0_Z + P.SPINE_T / 2.0))],
    )


def vendor_couplings() -> bd.Compound:
    """2x genuine McMaster 50785K142.step machined brass 1/4-inch NPSL hex locknuts (lever_core + knob)."""
    nut = load_vendor_step("mcmaster_50785K142.step")
    parts = [
        # Lower locknut in lever_core (+X entry chute, flats parallel to X -> Y=+-11.05)
        nut.moved(bd.Pos(0.0, 0.0, P.CPL_BOT_Z0 + P.CPL_LEN / 2.0) * bd.Rotation(0, 0, 90)),
        # Upper locknut in knob (-Y entry chute, flats parallel to Y -> X=+-11.05)
        nut.moved(bd.Pos(0.0, 0.0, P.CPL_TOP_Z0 + P.CPL_LEN / 2.0)),
    ]
    return bd.Compound(label="OTS_50785K142_Locknuts", children=parts)


def vendor_stick() -> bd.Compound:
    """Genuine McMaster 4830K138.step 1/4-inch NPT x 6-inch 304SS pipe shaft."""
    pipe = load_vendor_step("mcmaster_4830K138.step")
    loc = bd.Pos(0.0, 0.0, P.SHAFT_Z0 + P.SHAFT_LEN / 2.0) * bd.Rotation(0, 90, 0)
    return bd.Compound(label="OTS_4830K138_Stick", children=[pipe.moved(loc)])


def vendor_bearings() -> bd.Compound:
    """2x genuine McMaster 6338K453.step flanged bronze sleeve bearings."""
    brg = load_vendor_step("mcmaster_6338K453.step")
    parts = []
    for sx in (-1.0, 1.0):
        xc = sx * (P.LEVER_CHEEK_X + 0.02 + P.BUSHING_FLG_T - P.BUSHING_L / 2.0)
        loc = bd.Pos(xc, 0.0, P.PIVOT_Z) * bd.Rotation(0, 90 if sx > 0 else -90, 0)
        parts.append(brg.moved(loc))
    return bd.Compound(label="OTS_6338K453_Bearings", children=parts)


def vendor_spring_pins() -> bd.Compound:
    """2x genuine McMaster 91259A617.step 3/8-inch hardened shoulder screw spring pins."""
    pin = load_vendor_step("mcmaster_91259A617.step")
    rot = bd.Rotation(180, 0, 0)
    parts = [pin.moved(bd.Pos(0.0, sy * P.SPR_Y, P.PIN_Z_BOT + 6.35) * rot) for sy in (-1.0, 1.0)]
    return bd.Compound(label="OTS_91259A617_SpringPins", children=parts)


def vendor_pivot_bolt() -> bd.Compound:
    """Genuine McMaster 91259A591.step 5/16 x 2 shoulder pivot screw + 95615A120 locknut."""
    bolt = load_vendor_step("mcmaster_91259A591.step")
    nut = load_vendor_step("mcmaster_95615A120.step")
    b_loc = bd.Pos(-26.00, 0.0, P.PIVOT_Z) * bd.Rotation(0, -90, 0)
    n_loc = bd.Pos(27.60 + 3.975, 0.0, P.PIVOT_Z) * bd.Rotation(0, 0, 90)
    return bd.Compound(label="OTS_91259A591_PivotAxle", children=[bolt.moved(b_loc), nut.moved(n_loc)])


def vendor_switches(include_roller: bool = True) -> bd.Compound:
    """2x genuine McMaster 7779K62.step Omron V-15G5 switches + 2x 7820K11 NO flags + 2x bottom COM straight spades."""
    sw = load_vendor_step("mcmaster_7779K62.step")
    flag = load_vendor_step("mcmaster_7820K11.step")
    rot = bd.Rotation(90, 0, 0)
    parts: list[bd.Shape] = []
    for sy in (-1.0, 1.0):
        yc = sy * P.SW_Y
        sw_placed = sw.moved(bd.Pos(P.SW_X_OFF, yc, P.SW_Z_BOT + P.SW_H / 2.0) * rot)
        if include_roller:
            parts.append(sw_placed)
        else:
            # Exclude the hinged roller lever & wheel (Z_max > 32 mm) so sw_roller_f/r can animate them
            parts.extend(s for s in sw_placed.solids() if s.bounding_box().max.Z <= 32.0)
        # Lower +X NO tab (Z=16.48, matching electrical.py sw_*_no): 7820K11 90-deg flag, open mouth -X
        flag_rot = bd.Rotation(90.0 * sy, 0.0, -90.0)
        parts.append(flag.moved(bd.Pos(15.80, yc, 16.48) * flag_rot))
        # Bottom COM tab (X=-2.35..+7.65, Z=10.88, matching electrical.py sw_*_com): full 19.5 mm straight .187" insulated QD (7243K128)
        parts.append(bd.Pos(4.15, yc, 10.88) * bd.Box(8.0, 4.6, 6.4))
        parts.append(bd.Pos(8.15, yc, 10.88) * bd.Rotation(0, 90, 0) * bd.Cylinder(2.2, 11.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    return bd.Compound(label="OTS_7779K62_Switches", children=parts)


def vendor_pico() -> bd.Compound:
    """Genuine raspberry_pi_pico_r3.step mounted on-edge with USB facing +Y."""
    pico = load_vendor_step("raspberry_pi_pico_r3.step")
    loc = bd.Pos(P.PICO_X_MID, P.PICO_Y_REAR, P.PICO_Z_MID + 10.50) * bd.Rotation(90, 0, 0) * bd.Rotation(0, 0, -90)
    return bd.Compound(label="OTS_RaspberryPi_Pico_R3", children=[pico.moved(loc)])


def vendor_plunger_and_jam_nut(dual_nut: bool = False) -> bd.Compound:
    """Genuine McMaster 3408A125.step ball plunger + 94846A213.step thin hex jam nut(s)."""
    plunger = load_vendor_step("mcmaster_3408A125.step")
    nut = load_vendor_step("mcmaster_94846A213.step")
    # 3408A125.step: Y=[-12.4968..+14.9352] (ball at +Y), rotate -90 around X puts ball at -Z
    # Match exact assembly Z (body Z=5.35..30.34, ball nose down to Z=2.91)
    p_loc = bd.Pos(0.0, 0.0, 5.35 + 12.4968) * bd.Rotation(-90, 0, 0)
    n_rot = bd.Rotation(0, 0, 90) * bd.Rotation(90, 0, 0)
    children = [
        plunger.moved(p_loc),
        nut.moved(bd.Pos(0.0, 0.0, 17.00 + 4.915) * n_rot),
    ]
    if dual_nut:
        children.append(nut.moved(bd.Pos(0.0, 0.0, 7.00 + 4.915) * n_rot))
    return bd.Compound(label="OTS_3408A125_Plunger", children=children)


def vendor_plunger_body_step() -> bd.Compound:
    """Genuine McMaster 3408A125.step threaded/slotted body (Solid 0) + 94846A213.step thin hex jam nut."""
    body = load_vendor_solid("mcmaster_3408A125.step", 0)
    nut = load_vendor_step("mcmaster_94846A213.step")
    p_loc = bd.Pos(0.0, 0.0, 5.35 + 12.4968) * bd.Rotation(-90, 0, 0)
    n_rot = bd.Rotation(0, 0, 90) * bd.Rotation(90, 0, 0)
    return bd.Compound(
        label="OTS_PlungerBody",
        children=[body.moved(p_loc), nut.moved(bd.Pos(0.0, 0.0, 17.00 + 4.915) * n_rot)],
    )


def vendor_plunger_ball_step() -> bd.Solid:
    """Genuine McMaster 3408A125.step Ø3/8in 440C ball (Solid 1) centered at (0, 0, 0) for WebGL zBallLocal."""
    ball = load_vendor_solid("mcmaster_3408A125.step", 1)
    bb = ball.bounding_box()
    c = bb.center()
    return ball.moved(bd.Rotation(-90, 0, 0) * bd.Pos(-c.X, -c.Y, -c.Z))


def vendor_case_magnets(is_front: bool) -> bd.Compound:
    """4x genuine McMaster 5862K103.step 1/4in x 1/8in N52 disc magnets seated in rear or front clamshell pockets."""
    mag = load_vendor_step("mcmaster_5862K103.step")
    rot = bd.Rotation(90, 0, 0)
    yc = (P.CASE_SPLIT_GAP + P.CASE_MAG_T / 2.0) if is_front else -(P.CASE_SPLIT_GAP + P.CASE_MAG_T / 2.0)
    parts = [mag.moved(bd.Pos(mx, yc, mz) * rot) for mx, mz in P.CASE_MAG_POSITIONS]
    label = "OTS_5862K103_Magnets_Front" if is_front else "OTS_5862K103_Magnets_Rear"
    return bd.Compound(label=label, children=parts)

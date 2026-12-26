"""Native OpenCASCADE B-Rep loader for all 16 verified vendor .STEP models in cad/vendor/."""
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
    """2x straight horizontal ISO 4762 M3x22 SHCS steel detent pins at ±6.5° in 25.4 mm detent_insert (v8.8)."""
    import math
    from cad.b123d.fasteners import m3_shcs
    from cad.b123d.part_detent_insert import BUMP_DEG, DET_HALF_X, R_PIN_CTR

    bolt = m3_shcs(22.0)
    parts = []
    for sgn in (-1.0, 1.0):
        ang = sgn * BUMP_DEG
        yc = R_PIN_CTR * math.sin(math.radians(ang))
        zc = P.PIVOT_Z - R_PIN_CTR * math.cos(math.radians(ang))
        # Head in -X recessed wall [-12.72..-9.72], 22 mm shank spans [-9.72..+12.28] through both 4.70 mm solid side walls!
        parts.append(bolt.moved(bd.Pos(-DET_HALF_X + 2.98, yc, zc) * bd.Rotation(0, -90, 0)))
    return bd.Compound(label="OTS_M3x22_DetentPins", children=parts)


def vendor_yoke() -> bd.Compound:
    """Genuine McMaster 47065T259.step 7/8 x 4 x 3/16 aluminum spine bar."""
    yoke = load_vendor_step("mcmaster_47065T259.step")
    return bd.Compound(
        label="OTS_47065T259_Yoke",
        children=[yoke.moved(bd.Pos(0.0, 0.0, P.SPR_TOP0_Z + P.SPINE_T / 2.0))],
    )


def vendor_couplings() -> bd.Compound:
    """2x genuine McMaster 50785K142.step machined brass 1/4-inch NPSL hex locknuts (lever_core + knob_24mm_arcade)."""
    nut = load_vendor_step("mcmaster_50785K142.step")
    parts = [
        # Lower locknut in lever_core (+X entry chute, flats parallel to X -> Y=+-11.05)
        nut.moved(bd.Pos(0.0, 0.0, P.CPL_BOT_Z0 + P.CPL_LEN / 2.0) * bd.Rotation(0, 0, 90)),
        # Upper locknut in v8.8 flat-printed knob_24mm_arcade (+X entry chute, flats parallel to X -> Y=+-11.05)
        nut.moved(bd.Pos(0.0, 0.0, P.CPL_TOP_Z0 + P.CPL_LEN / 2.0) * bd.Rotation(0, 0, 90)),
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


def spring_cant_location(sy: float) -> bd.Location:
    """Coaxial 6.5-deg inward cant transform around (0, sy*SPR_Y, SPR_CANT_PIVOT_Z) for spring cups, springs & stop pins."""
    return (
        bd.Pos(0.0, sy * P.SPR_Y, P.SPR_CANT_PIVOT_Z)
        * bd.Rotation(sy * P.SPR_CANT_DEG, 0.0, 0.0)
        * bd.Pos(0.0, -sy * P.SPR_Y, -P.SPR_CANT_PIVOT_Z)
    )


def vendor_spring_pins() -> bd.Compound:
    """2x genuine McMaster 91259A621.step (3/8" dia x 5/8" shoulder, 34.925 mm OAL) canted 6.5 deg coaxially with springs."""
    pin = load_vendor_step("mcmaster_91259A621.step")
    parts = [
        pin.moved(
            spring_cant_location(sy)
            * bd.Pos(0.0, sy * P.SPR_Y, P.PIN_Z_BOT + 6.35)
            * (bd.Rotation(0, 0, 180) if sy < 0 else bd.Rotation())
            * bd.Rotation(180, 0, 0)
        )
        for sy in (-1.0, 1.0)
    ]
    return bd.Compound(label="OTS_91259A621_StopPins", children=parts)


def vendor_pivot_bolt() -> bd.Compound:
    """Genuine McMaster 91259A591.step 5/16 x 2 shoulder pivot screw + 1/4" SAE flat washer + 95615A120 locknut (nylon outboard)."""
    bolt = load_vendor_step("mcmaster_91259A591.step")
    nut = load_vendor_step("mcmaster_95615A120.step")
    b_loc = bd.Pos(-26.00, 0.0, P.PIVOT_Z) * bd.Rotation(0, -90, 0)
    # Standard 1/4" SAE flat washer (OD 15.875 mm, ID 7.14 mm, T 1.60 mm) seated flush at X = +26.00..27.60 mm
    washer = (
        bd.Pos(26.80, 0.0, P.PIVOT_Z)
        * bd.Rotation(0, 90, 0)
        * (bd.Cylinder(radius=15.875 / 2.0, height=1.60) - bd.Cylinder(radius=7.14 / 2.0, height=2.00))
    ).solid()
    # Flip 95615A120 180 deg vs prior orientation so nylon locking collar faces outboard (+X = 34.4..35.5 mm)
    n_loc = bd.Pos(27.60 + 3.975, 0.0, P.PIVOT_Z) * bd.Rotation(0, 0, -90)
    return bd.Compound(label="OTS_91259A591_PivotAxle", children=[bolt.moved(b_loc), washer, nut.moved(n_loc)])


def switch_placement(sy: float) -> bd.Location:
    """Return the assembly Location for front (`sy=+1`) or rear (`sy=-1`) VERT_TABS_UP YZ-plane 7779K62 switch."""
    rot_f = bd.Rotation(90, 0, 0) * bd.Rotation(0, 0, 90) * bd.Rotation(90, 0, 0)
    rot = rot_f if sy > 0 else (bd.Rotation(0, 0, 180) * rot_f)
    return bd.Pos(P.SW_X_CTR, sy * P.SW_Y, P.SW_Z_CTR) * rot


def is_switch_roller_solid(solid: bd.Solid) -> bool:
    """Return True if a placed VERT_TABS_UP 7779K62 solid belongs to the hinged roller lever/wheel (`|Y| < 48.5 mm`)."""
    bb = solid.bounding_box()
    return min(abs(bb.min.Y), abs(bb.max.Y)) < 48.5


@lru_cache(maxsize=2)
def placed_switch_flags(sy: float) -> tuple[bd.Shape, bd.Shape]:
    """Auto-mate 7820K11 NO & COM crimp flags directly to placed 7779K62.step blade B-Rep bounding boxes (0 manual offsets!)."""
    sw_f = load_vendor_step("mcmaster_7779K62.step").moved(switch_placement(1.0))
    flag_raw = load_vendor_step("mcmaster_7820K11.step")
    # Blade width along X, thickness along Y, mouth opens -Z down onto upward blade, crimp barrel points +X
    flag_rot = bd.Rotation(180, 0, 0) * bd.Rotation(0, 90, 0) * bd.Rotation(0, 0, -90)
    flag_ori = flag_raw.moved(flag_rot)
    housing_bb = flag_ori.solids()[0].bounding_box()
    clip_bb = flag_ori.solids()[1].bounding_box()  # Internal brass spring clip inside 7820K11 housing

    def _mate_to_blade(blade: bd.Solid) -> bd.Shape:
        bbb = blade.bounding_box()
        tip = blade & (bd.Pos(bbb.center().X, bbb.center().Y, bbb.max.Z - 2.0) * bd.Box(20.0, 20.0, 4.0))
        tip_bb = tip.bounding_box()
        dx = tip_bb.center().X - clip_bb.center().X
        dy = tip_bb.center().Y - clip_bb.center().Y
        # Seat housing skirt 8.20 mm below blade tip (exact physical .187" brass-clip engagement, 0 switch-body overlap!)
        dz = (bbb.max.Z - 8.20) - housing_bb.min.Z
        return flag_ori.moved(bd.Pos(dx, dy, dz))

    no_f = _mate_to_blade(sw_f.solids()[1])
    com_f = _mate_to_blade(sw_f.solids()[2])
    if sy < 0:
        return no_f.mirror(bd.Plane.XZ), com_f.mirror(bd.Plane.XZ)
    return no_f, com_f


def vendor_switches(include_roller: bool = True) -> bd.Compound:
    """2x genuine McMaster 7779K62.step VERT_TABS_UP switches + 4x auto-mated 7820K11 flags pointing +X."""
    sw = load_vendor_step("mcmaster_7779K62.step")
    parts: list[bd.Shape] = []
    for sy in (-1.0, 1.0):
        sw_placed = sw.moved(switch_placement(sy))
        if include_roller:
            parts.append(sw_placed)
        else:
            parts.extend(s for s in sw_placed.solids() if not is_switch_roller_solid(s))
        no_fl, com_fl = placed_switch_flags(sy)
        parts.extend([no_fl, com_fl])
    return bd.Compound(label="OTS_7779K62_Switches", children=parts)


def vendor_pico() -> bd.Compound:
    """Genuine raspberry_pi_pico_r3.step mounted on-edge transversely across X with USB facing -X (Pins 21-40 on top)."""
    pico = load_vendor_step("raspberry_pi_pico_r3.step")
    loc = (
        bd.Pos(P.PICO_X_RIGHT, P.PICO_Y_MID, P.PICO_Z_MID - 10.50)
        * bd.Rotation(0, 180, 0)
        * bd.Rotation(0, 0, -90)
        * bd.Rotation(90, 0, 0)
        * bd.Rotation(0, 0, -90)
    )
    return bd.Compound(label="OTS_RaspberryPi_Pico_R3", children=[pico.moved(loc)])


def vendor_plunger_and_jam_nut() -> bd.Compound:
    """Genuine McMaster 3408A125.step ball plunger + captive 94846A213.step thin hex jam nut."""
    plunger = load_vendor_step("mcmaster_3408A125.step")
    nut = load_vendor_step("mcmaster_94846A213.step")
    # 3408A125.step: Y=[-12.4968..+14.9352] (ball at +Y), rotate -90 around X puts ball at -Z
    # Match exact assembly Z (body Z=5.35..30.34, ball nose down to Z=2.91)
    p_loc = bd.Pos(0.0, 0.0, 5.35 + 12.4968) * bd.Rotation(-90, 0, 0)
    n_rot = bd.Rotation(0, 0, 90) * bd.Rotation(90, 0, 0)
    return bd.Compound(
        label="OTS_3408A125_Plunger",
        children=[
            plunger.moved(p_loc),
            nut.moved(bd.Pos(0.0, 0.0, 17.00 + 4.915) * n_rot),
        ],
    )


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

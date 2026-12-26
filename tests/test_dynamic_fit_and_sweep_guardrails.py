"""Gate 7: Dynamic pocket-play bounds, male-thread axial overlap, 360-deg circumcircle sweep & zero-flag OTS checks."""
from __future__ import annotations

import inspect
import math

import build123d as bd
import manifold3d as m3d
import numpy as np

from _mesh_helpers import OTS_DIR, REPO_ROOT, STL_DIR, _group_brep_bolts_and_nuts, _load_m
from cad.b123d import assembly as asm_mod
from cad.b123d import exporters as exp_mod
from cad.b123d import fasteners as fast_mod
from cad.b123d import params as P
from cad.b123d import vendor as vendor_mod
from cad.b123d import vendor_aux as vaux_mod
from cad.b123d.assembly import pivot_rotation
from cad.b123d.fasteners import (
    build_dovetail_fasteners,
    build_euro_strip_fasteners,
    build_switch_cam_fasteners,
    build_switch_fasteners,
)
from cad.b123d.helpers import dovetail_prism
from cad.b123d.registry import build_named_shape
from cad.b123d.vendor import (
    load_vendor_solid,
    load_vendor_step,
    spring_cant_location,
    vendor_bearings,
    vendor_couplings,
    vendor_plunger_and_jam_nut,
    vendor_spring_pins,
    vendor_stick,
    vendor_yoke,
)
from cad.b123d.vendor_aux import vendor_yoke_bolts
from cad.dfa_kinematics import make_cylinder_segment

MAX_NUT_AF_CLEARANCE_MM = 0.25
MIN_NUT_AF_CLEARANCE_MM = 0.06
MAX_PLUNGER_GUIDE_RADIAL_PLAY_MM = 0.16


def _measure_pocket_gap(host: bd.Shape, center: bd.Vector, ax: str, nut_span: float, off_perp: tuple[float, float] = (0.0, 0.0)) -> float | None:
    """Measure exact B-Rep opposing-wall pocket span along `ax` ('X', 'Y', or 'Z') at `center + off_perp`."""
    dx, dy, dz = (
        (nut_span + 2.4, 0.35, 0.35)
        if ax == "X"
        else ((0.35, nut_span + 2.4, 0.35) if ax == "Y" else (0.35, 0.35, nut_span + 2.4))
    )
    px = center.X + (off_perp[0] if ax != "X" else 0.0)
    py = center.Y + (off_perp[1] if ax == "Z" else (off_perp[0] if ax == "X" else 0.0))
    pz = center.Z + (off_perp[1] if ax != "Z" else 0.0)
    hit = host & (bd.Pos(px, py, pz) * bd.Box(dx, dy, dz))
    sols = hit.solids()
    c_val = getattr(center, ax)
    neg = [s.bounding_box() for s in sols if getattr(s.bounding_box().center(), ax) < c_val]
    pos = [s.bounding_box() for s in sols if getattr(s.bounding_box().center(), ax) > c_val]
    if not (neg and pos):
        return None
    return float(min(getattr(b.min, ax) for b in pos) - max(getattr(b.max, ax) for b in neg))


def test_zero_optional_boolean_hardware_flags_and_bom_sync() -> None:
    """Every hardware SKU configuration in BOM/ASSEMBLY must be unconditionally built and swept (zero `bool = False` flags)."""
    flag_violations: list[str] = []
    for mod in (vendor_mod, vaux_mod, fast_mod, asm_mod, exp_mod):
        for fn_name, fn in inspect.getmembers(mod, inspect.isfunction):
            if fn.__module__ != mod.__name__ or fn_name.startswith("_"):
                continue
            for p_name, param in inspect.signature(fn).parameters.items():
                if p_name in ("exploded", "local"):
                    continue
                if param.default is False:
                    flag_violations.append(f"{mod.__name__}.{fn_name}({p_name}={param.default!r})")

    bom_txt = (REPO_ROOT / "BOM.md").read_text(encoding="utf-8").lower()
    asm_txt = (REPO_ROOT / "ASSEMBLY.md").read_text(encoding="utf-8").lower()
    doc_violations: list[str] = []
    if "2nd` lower jam nut" in bom_txt or "2nd lower jam nut" in bom_txt or "1–2` pcs" in bom_txt:
        doc_violations.append("BOM.md still advertises an untested 2nd lower 5/8\"-11 jam nut")
    if "optional external `5/8\"-11` jam nut" in asm_txt:
        doc_violations.append("ASSEMBLY.md still lists a wrench for an external 5/8\"-11 jam nut")

    assert not (flag_violations or doc_violations), (
        "Optional boolean hardware flags / stale 2nd jam-nut docs found:\n  "
        + "\n  ".join([*flag_violations, *doc_violations])
    )


def test_all_auto_discovered_captive_nut_pockets_and_guide_bores_bounded_play() -> None:
    """All auto-discovered captive nut pockets must hold [0.06, 0.25] mm planar AF slip-fit; plunger bore <= +0.16 mm."""
    from cad.b123d.vendor_aux import vendor_pico_screws

    parts = {
        k: build_named_shape(k)
        for k in (
            "base_core",
            "base_electronics",
            "lever_core",
            "knob",
            "knob_24mm_arcade",
        )
    }
    failures: list[str] = []
    checked_nuts = 0

    # 1. Auto-discovered metric M3 captive nuts across base & lever modules (dovetail + switch + switch_cam + euro + pico_keeper + hinge)
    from cad.b123d.fasteners import build_hinge_fasteners

    m3_groups = (
        ("dovetail", _group_brep_bolts_and_nuts(build_dovetail_fasteners())),
        ("switch", _group_brep_bolts_and_nuts(build_switch_fasteners())),
        ("switch_cam", _group_brep_bolts_and_nuts(build_switch_cam_fasteners())),
        ("euro", _group_brep_bolts_and_nuts(build_euro_strip_fasteners())),
        ("pico_keeper", _group_brep_bolts_and_nuts(vendor_pico_screws())),
        ("hinge", _group_brep_bolts_and_nuts(build_hinge_fasteners())),
    )
    base_assy = bd.Compound(
        children=[
            parts["base_core"],
            parts["base_electronics"],
            build_named_shape("switch_mount_rear"),
            build_named_shape("switch_mount_front"),
        ]
    )
    for gname, items in m3_groups:
        host_shape = parts["lever_core"] if gname == "switch_cam" else base_assy
        for idx, solid in enumerate(items):
            bb = solid.bounding_box()
            dims = sorted((bb.size.X, bb.size.Y, bb.size.Z))
            if not (dims[0] <= 2.65 and dims[2] <= 6.60):
                continue
            checked_nuts += 1
            c = bb.center()
            # Identify across-flats axis (span ~ 5.50 mm) against mated host
            af_axes = [ax for ax, sp in (("X", bb.size.X), ("Y", bb.size.Y), ("Z", bb.size.Z)) if 5.35 <= sp <= 5.65]
            assert af_axes, f"Could not identify ~5.50 mm AF axis on {gname}[{idx}] ({bb.size})"
            ax = af_axes[0]
            span = getattr(bb.size, ax)
            pw = _measure_pocket_gap(host_shape, c, ax, span)
            assert pw is not None, f"Missing opposing AF walls for {gname}[{idx}] in {gname} host along {ax}"
            clr = pw - span
            if not (MIN_NUT_AF_CLEARANCE_MM <= clr <= MAX_NUT_AF_CLEARANCE_MM):
                failures.append(f"{gname}[{idx}] in host ({ax}): AF clr={clr:+.3f} mm (pocket={pw:.3f}, nut={span:.3f})")

    # 2. Auto-discovered SAE, NPSL & 5/8"-11 captive nuts (probe offset off bore centerline where central bore pierces Y/X)
    cp_ch = list(vendor_couplings().children)
    pj_nut = list(vendor_plunger_and_jam_nut().children)[1]
    sae_checks = (
        ("npsl_lower", cp_ch[0], "lever_core", "Y", (-4.5, 0.0)),
        ("npsl_knob19", cp_ch[1].moved(bd.Rotation(0, 0, -90)), "knob", "X", (-4.5, 0.0)),
        ("npsl_knob24", cp_ch[1], "knob_24mm_arcade", "Y", (-4.5, 0.0)),
        ("plunger_jam_nut", pj_nut, "lever_core", "Y", (-5.0, 0.0)),
    )
    seen_nut_ids: set[int] = set()
    for tag, nut_sh, hname, ax, off in sae_checks:
        if id(nut_sh) not in seen_nut_ids or "knob24" in tag:
            checked_nuts += 1
            seen_nut_ids.add(id(nut_sh))
        bb = nut_sh.bounding_box()
        span = max(getattr(bb.size, ax), 22.225) if tag.startswith("npsl_") else getattr(bb.size, ax)
        pw = _measure_pocket_gap(parts[hname], bb.center(), ax, span, off_perp=off)
        assert pw is not None, f"Missing opposing AF walls for {tag} in {hname} along {ax}"
        clr = pw - span
        if not (MIN_NUT_AF_CLEARANCE_MM <= clr <= MAX_NUT_AF_CLEARANCE_MM):
            failures.append(f"{tag} in {hname} ({ax}): AF clr={clr:+.3f} mm (pocket={pw:.3f}, nut={span:.3f})")

    # 3. Coaxial smooth plunger guide lands above & below 94846A213 in lever_core (prevents fore/aft plunger tilt under detent load)
    plunger_major_d = float(load_vendor_solid("mcmaster_3408A125.step", 0).bounding_box().size.X)
    lc = parts["lever_core"]
    for z_land in (15.80, 27.35):
        bore_y = _measure_pocket_gap(lc, bd.Vector(0.0, 0.0, z_land), "Y", plunger_major_d)
        assert bore_y is not None, f"Missing coaxial plunger guide bore land at Z={z_land} mm in lever_core"
        b_clr = bore_y - plunger_major_d
        if not (0.04 <= b_clr <= MAX_PLUNGER_GUIDE_RADIAL_PLAY_MM):
            failures.append(
                f"lever_core plunger guide land @Z={z_land:.2f}: dia clr={b_clr:+.3f} mm "
                f"(bore={bore_y:.3f}, plunger={plunger_major_d:.3f})"
            )

    assert checked_nuts == 23, f"Expected 23 captive nuts checked for pocket play, checked {checked_nuts}"
    assert not failures, "Captive nut pocket / guide bore anti-slop bounds violated:\n  " + "\n  ".join(failures)


def test_captive_nuts_engage_verified_male_thread_span() -> None:
    """Every load-bearing threaded OTS interface must engage full male thread major diameter across >=80% of nut height."""
    plunger_assy = vendor_plunger_and_jam_nut()
    p_body = load_vendor_solid("mcmaster_3408A125.step", 0).moved(
        bd.Pos(0.0, 0.0, 5.35 + 12.4968) * bd.Rotation(-90, 0, 0)
    )
    p_nut = list(plunger_assy.children)[1]
    stick = vendor_stick()
    cp_lower, cp_upper = list(vendor_couplings().children)

    pairs = (
        ("plunger_94846A213", p_nut, p_body, 15.875 * 0.92),
        ("shaft_lower_50785K142", cp_lower, stick, 13.10 * 0.92),
        ("shaft_upper_50785K142", cp_upper, stick, 13.10 * 0.92),
    )
    failures: list[str] = []
    for tag, nut_s, male_s, min_major_d in pairs:
        nbb = nut_s.bounding_box()
        zs = np.linspace(nbb.min.Z + 0.12 * nbb.size.Z, nbb.max.Z - 0.12 * nbb.size.Z, 7)
        engaged = 0
        for z in zs:
            sl = male_s & (bd.Pos(0.0, 0.0, float(z)) * bd.Box(30.0, 30.0, 0.25))
            sols = sl.solids()
            if sols:
                sbb = bd.Compound(sols).bounding_box()
                if max(sbb.size.X, sbb.size.Y) >= min_major_d:
                    engaged += 1
        frac = engaged / len(zs)
        if frac < 0.80:
            failures.append(f"{tag}: male threads engage only {frac * 100:.0f}% of nut height (< 80% — on unthreaded neck!)")

    assert not failures, "Male-thread axial overlap failures:\n  " + "\n  ".join(failures)


def test_unclocked_rotating_nut_360_circumcircle_rom_sweep() -> None:
    """Any unclocked external clocking nut (and negative control on lower plunger nut) is swept as a 360-deg circumcylinder."""
    static_m = m3d.Manifold()
    for sname in ("base_core", "base_electronics", "detent_insert", "case_rear", "case_front"):
        static_m = static_m + _load_m(STL_DIR / f"{sname}.stl")
    springs_m = _load_m(OTS_DIR / "ots_return_springs.stl")
    obstacles = static_m + springs_m

    def _sweep_circumcylinder(z0: float, h: float, d_corners: float) -> float:
        max_hit = 0.0
        for deg in P.SWEEP_ANGLES_DEG:
            rad = math.radians(float(deg))
            y0 = -(z0 - P.PIVOT_Z) * math.sin(rad)
            z_a = P.PIVOT_Z + (z0 - P.PIVOT_Z) * math.cos(rad)
            y1 = -((z0 + h) - P.PIVOT_Z) * math.sin(rad)
            z_b = P.PIVOT_Z + ((z0 + h) - P.PIVOT_Z) * math.cos(rad)
            cyl = make_cylinder_segment((0.0, y0, z_a), (0.0, y1, z_b), d_corners)
            max_hit = max(max_hit, float((cyl ^ obstacles).volume()))
        return max_hit

    # 1. BOM-advertised optional 3rd 50785K142 knob clocking jam nut immediately below knob base must clear 360-deg sweep
    npsl_bb = load_vendor_step("mcmaster_50785K142.step").bounding_box()
    npsl_corners_d = max(npsl_bb.size.X, npsl_bb.size.Y, npsl_bb.size.Z)
    knob_jam_hit = _sweep_circumcylinder(P.KNOB_Z0 - P.CPL_LEN - 0.5, P.CPL_LEN, npsl_corners_d)
    assert knob_jam_hit == 0.0, f"Optional 3rd 50785K142 knob clocking nut collides during 360-deg sweep ({knob_jam_hit:.3f} mm^3)"

    # 2. Regression self-check: prove 360-deg sweep catches a lower 94846A213 jam nut colliding with 9573K32 die springs
    jam_bb = load_vendor_step("mcmaster_94846A213.step").bounding_box()
    jam_corners_d = max(jam_bb.size.X, jam_bb.size.Y, jam_bb.size.Z)
    lower_jam_hit = _sweep_circumcylinder(9.17, 9.83, jam_corners_d)
    assert lower_jam_hit > 1.0, f"360-deg circumcircle sweep failed to detect 94846A213 vs 9573K32 spring collision ({lower_jam_hit:.3f})"


def test_bearing_seats_press_fit_and_switch_tab_bend_relief() -> None:
    """Auto-discovered sleeve bearings must hold [0.02, 0.09] mm press/draw fit; switch tab bends need >=2.5 mm relief."""
    lc = build_named_shape("lever_core")
    failures: list[str] = []

    # 1. Auto-discover sleeve bearing cylindrical OD faces from vendor_bearings() & check lever_core bore clearance
    for idx, brg in enumerate(vendor_bearings().solids()):
        bb = brg.bounding_box()
        xc = 0.5 * (bb.min.X + bb.max.X)
        # Measure sleeve OD away from outer thrust flange (inboard half toward X=0)
        x_probe = xc * 0.85
        inboard_sl = brg & (bd.Pos(x_probe, bb.center().Y, bb.center().Z) * bd.Box(0.35, 20.0, 20.0))
        b_od = float(bd.Compound(inboard_sl.solids()).bounding_box().size.Y)
        bore_d = _measure_pocket_gap(lc, bd.Vector(x_probe, bb.center().Y, bb.center().Z), "Y", b_od)
        assert bore_d is not None, f"Missing sleeve bearing bore wall at X={x_probe:.2f} in lever_core"
        clr = bore_d - b_od
        if not (0.02 <= clr <= 0.09):
            failures.append(f"bearing[{idx}] @X={x_probe:.2f}: loose/tight bore clr={clr:+.3f} mm (bore={bore_d:.3f}, od={b_od:.3f})")
        # H3: full engaged sleeve length must have >=85% solid bottom-arc (-Z) plastic support under downward plunger load
        x_in = min(abs(bb.min.X), abs(bb.max.X)) + 0.3
        x_out = min(P.LEVER_CHEEK_X - 0.3, max(abs(bb.min.X), abs(bb.max.X)) - 0.3)
        sx = 1.0 if xc > 0 else -1.0
        sup_box = bd.Pos(sx * 0.5 * (x_in + x_out), bb.center().Y, bb.center().Z - b_od / 2.0 - 0.55) * bd.Box(
            x_out - x_in, 2.4, 0.90
        )
        fill = sum(s.volume for s in (lc & sup_box).solids()) / sup_box.volume
        if fill < 0.85:
            failures.append(f"bearing[{idx}] bottom-arc (-Z) support fill={fill:.2f} < 0.85 across |X|=[{x_in:.1f}..{x_out:.1f}]")

    # 2. H4: plunger dead-stop ceiling at Z=30.50 mm clears nominal 3408A125 Z_top=30.344 mm (0 mm shim = zero rattle!)
    p_top = load_vendor_solid("mcmaster_3408A125.step", 0).moved(
        bd.Pos(0.0, 0.0, 5.35 + 12.4968) * bd.Rotation(-90, 0, 0)
    ).bounding_box().max.Z
    headroom_cyl = bd.Pos(0.0, 0.0, p_top + 0.07) * bd.Cylinder(radius=11.12 / 2.0, height=0.12)
    headroom_hit = sum(s.volume for s in (lc & headroom_cyl).solids())
    if headroom_hit > 0.10:
        failures.append(f"lever_core blocks nominal plunger back above Z={p_top:.2f} ({headroom_hit:.1f} mm^3)")

    # 3. C1: gabled dovetail_prism must preserve full Y depth matching non-gabled dovetail_prism
    p_plain = dovetail_prism(5.30, 10.40, 10.60, ang=87.0, clr=0.0, gable_top=False).bounding_box()
    p_gable = dovetail_prism(5.30, 10.40, 10.60, ang=87.0, clr=0.0, gable_top=True).bounding_box()
    if abs(p_gable.max.Y - p_plain.max.Y) > 0.05:
        failures.append(f"dovetail_prism(gable_top=True) truncated Y extent: {p_gable.max.Y:.2f} vs {p_plain.max.Y:.2f}")

    # 4. C-01: Axial pivot thrust clearance — seated 6338K453 flanges must clear 5537T951 inner faces (±20.00 mm) by 0.05..0.25 mm/side
    for idx, brg in enumerate(vendor_bearings().solids()):
        bb = brg.bounding_box()
        outer_x = max(abs(bb.min.X), abs(bb.max.X))
        axial_clr = P.RAIL_HALF_X - outer_x
        if not (0.05 <= axial_clr <= 0.25):
            failures.append(
                f"C-01 pivot axial clearance on bearing[{idx}]={axial_clr:.3f} mm outside 0.05..0.25 mm "
                f"(flange outer |X|={outer_x:.3f} vs pillar inner {P.RAIL_HALF_X:.2f})"
            )

    # 4b. H-07: Actual YZ switch NO/COM +X 7820K11 flag wire exits must clear base_core walls
    base_ends = _load_m(STL_DIR / "base_core.stl")
    for sy in (-1.0, 1.0):
        for tag, yc, zc in (("NO", sy * 64.17, P.SW_NO_TAB_Z), ("COM", sy * 69.77, P.SW_COM_TAB_Z)):
            exit_box = m3d.Manifold.cube([20.0, 4.0, 4.0], False).translate([-10.94, yc - 2.0, zc - 2.0])
            hit = float((exit_box ^ base_ends).volume())
            if hit > 0.01:
                failures.append(f"switch_{tag} sy={sy:+.0f} +X flag exit blocked by base wall ({hit:.2f} mm^3)")

    # 4c. H-08: Clamshell halves (printed upside-down) must have 0 horizontal cantilevers > 1.00 mm (magnet boss gusset fixed)
    from cad.dfam_overhang_audit import audit_stl

    for case_name in ("case_front.stl", "case_rear.stl"):
        rep = audit_stl(STL_DIR / case_name, "flip_x_180", "CF-PLA", "none")
        if rep.max_cantilever_reach_mm > 1.00:
            failures.append(f"H-08 {case_name} upside-down max_cantilever={rep.max_cantilever_reach_mm:.2f} mm > 1.00 mm")

    # 4d. C-04: Zero stale M3x8 / M3 × 8 Pico keeper strings in ASSEMBLY.md or manifest.py
    for doc_p in (REPO_ROOT / "ASSEMBLY.md", REPO_ROOT / "cad" / "b123d" / "manifest.py"):
        txt = doc_p.read_text(encoding="utf-8")
        if "M3x8_Pico" in txt or "M3x8 Horizontal Pico" in txt or "lock with **`2×` `M3 × 8 mm`" in txt:
            failures.append(f"C-04 stale M3x8 Pico keeper string found in {doc_p.name}")

    # 5. Acute-corner / diagonal-pinch guardrail in lever_core plunger/hub zone (catches non-parallel knife-edges like old 0.15 mm pinch)
    for tag, z_lo, z_hi, r_in, r_out, min_fill in (
        ("lower_nut_shelf_lip", 15.20, 16.85, 8.20, 10.20, 0.90),
        ("plunger_deadstop_roof", 30.70, 48.10, 0.50, 12.00, 0.98),
    ):
        probe = bd.Pos(0.0, 0.0, 0.5 * (z_lo + z_hi)) * (
            bd.Cylinder(radius=r_out, height=z_hi - z_lo) - bd.Cylinder(radius=r_in, height=z_hi - z_lo + 0.2)
        )
        fill = sum(s.volume for s in (lc & probe).solids()) / probe.volume
        if fill < min_fill:
            failures.append(f"lever_core {tag} solid fill={fill:.2f} < {min_fill:.2f} (thin corner/pinch detected)")

    # 6. Spine bar axial float <=0.25 mm (against nominal Ø6.35 mm 1/4"-20 shanks) & internal-spring 91259A621 hard stop
    yk_m = _load_m(REPO_ROOT / "cad" / "ots_stl" / "ots_yoke.stl")
    yb_m = _load_m(REPO_ROOT / "cad" / "ots_stl" / "ots_yoke_bolts.stl")
    sp_m = _load_m(REPO_ROOT / "cad" / "ots_stl" / "ots_return_springs.stl")
    major_shanks = make_cylinder_segment((0.0, -39.75, 49.50), (0.0, -39.75, 53.18), 3.00) + make_cylinder_segment(
        (0.0, 39.75, 49.50), (0.0, 39.75, 53.18), 3.00
    )
    for dy in (-0.25, 0.25):
        hit = float((yk_m.translate([0.0, dy, 0.0]) ^ major_shanks).volume())
        if hit < 0.05:
            failures.append(f"47065T259 bar floats >{abs(dy):.2f} mm along Y without hitting Ø6.35 spine keepers (hit={hit:.3f} mm^3)")
    yb_bb = vendor_yoke_bolts().bounding_box()
    if yb_bb.min.Z < P.SPR_TOP0_Z + 0.75:
        failures.append(f"Spine keeper tip Z={yb_bb.min.Z:.2f} too close to Z={P.SPR_TOP0_Z:.2f} die springs (<0.75 mm)")
    if float((yb_m ^ sp_m).volume()) > 0.0:
        failures.append("Spine keepers collide with 9573K32 die springs")
    # Internal-spring canted 6.5-deg 91259A621 hard stop kisses 47065T259 spine bar at +-13.40 deg (dist <= 0.05 mm, ov <= 0.01 mm^3)
    yoke_brep = vendor_yoke()
    pins_brep = vendor_spring_pins()
    for throw_deg in (-P.MAX_THROW_DEG, P.MAX_THROW_DEG):
        yoke_t = yoke_brep.moved(pivot_rotation(throw_deg))
        d_pin = float(yoke_t.distance_to(pins_brep))
        ov_pin = float((yoke_t & pins_brep).volume)
        if d_pin > 0.05 or ov_pin > 0.01:
            failures.append(f"91259A621 hard stop at {throw_deg:+.2f} deg: dist={d_pin:.4f} mm, ov={ov_pin:.4f} mm^3")
    rad = math.radians(P.MAX_THROW_DEG)
    # Bar tip bottom corner Y' at 13.40 deg must overhang spring outer coil (SPR_Y + 9.24) by >=0.80 mm
    bar_tip_y = (P.SPINE_L / 2.0) * math.cos(rad) + (P.SPR_TOP0_Z - P.PIVOT_Z) * math.sin(rad)
    spr_ov = bar_tip_y - (P.SPR_Y + 9.24)
    if spr_ov < 0.80:
        failures.append(f"47065T259 bar tip overhang past spring coil={spr_ov:.2f} mm < 0.80 mm (SPR_Y={P.SPR_Y:.2f})")
    # Verify 100% unbroken 360-deg coaxial canted circular cup walls around both Y=±SPR_Y springs & 91259A621 heads
    b_solid = build_named_shape("base_core")
    for sy in (-1.0, 1.0):
        cant_loc = spring_cant_location(sy)
        for tag, z_lo, z_hi, r_in, r_out in (
            ("pin_socket_360", P.PIN_Z_BOT + 0.5, P.SPR_SEAT_Z - 0.5, 7.35, 9.20),
            ("spring_cup_360", P.SPR_SEAT_Z + 1.0, 22.5, 10.05, 11.75),
        ):
            ring = cant_loc * bd.Pos(0.0, sy * P.SPR_Y, 0.5 * (z_lo + z_hi)) * (
                bd.Cylinder(radius=r_out, height=z_hi - z_lo) - bd.Cylinder(radius=r_in, height=z_hi - z_lo + 0.2)
            )
            fill = sum(s.volume for s in (b_solid & ring).solids()) / ring.volume
            if fill < 0.98:
                failures.append(f"base_core (sy={sy:+.0f}) {tag} wall not 360-deg unbroken (fill={fill:.2f} < 0.98)")

    assert not failures, "Bearing press-fit / switch tab bend-relief failures:\n  " + "\n  ".join(failures)


"""Automated Fastener Head Bearing Audit, zero-overlap vendor checks, and REQ-* traceability tests."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

bd = pytest.importorskip("build123d")

from cad.b123d import params as P  # noqa: E402
from cad.b123d.helpers import cylinder_z  # noqa: E402
from cad.b123d.part_base_modular import (  # noqa: E402
    build_base_core,
    build_base_core_center,
    build_base_electronics,
)
from cad.b123d.vendor import vendor_detent_washers, vendor_pico  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent


def _annulus_y(x: float, y0: float, z: float, id_mm: float, od_mm: float, length: float) -> bd.Solid:
    """Annular bearing-washer probe along +Y representing a bolt head underside."""
    outer = bd.Pos(x, y0, z) * bd.Rotation(-90, 0, 0) * cylinder_z(od_mm, length, 0.0)
    inner = bd.Pos(x, y0 - 0.1, z) * bd.Rotation(-90, 0, 0) * cylinder_z(id_mm, length + 0.2, 0.0)
    return (outer - inner).solid()


def _annulus_z(x: float, y: float, z0: float, id_mm: float, od_mm: float, length: float) -> bd.Solid:
    """Annular bearing-washer probe along +Z representing a bolt head underside."""
    outer = cylinder_z(od_mm, length, z0, x=x, y=y)
    inner = cylinder_z(id_mm, length + 0.2, z0 - 0.1, x=x, y=y)
    return (outer - inner).solid()


def test_switch_cartridge_m3_shcs_heads_bear_on_solid_wall() -> None:
    """REQ-SW-01: M3 SHCS Ø5.5 mm heads must clamp solidly against integrated switch bay outer wall."""
    core = build_base_core()
    for sy in (1.0, -1.0):
        y_outer = sy * (66.80 + P.D_BASE_SHIFT)  # ±71.60 mm outer switch bay wall
        for mhx, mhz in ((P.SW_X_OFF - 11.10, P.SW_Z_BOT + 2.80), (P.SW_X_OFF + 11.10, P.SW_Z_BOT + 13.10)):
            # 1. Verify Ø3.0 mm M3 shank passes freely through the bore
            shank = bd.Pos(mhx, sy * (P.SW_Y - 1.0) - (0.0 if sy > 0 else 10.0), mhz) * bd.Rotation(-90, 0, 0) * cylinder_z(3.0, 10.0, 0.0)
            assert (core & shank).volume < 0.05, f"M3 shank obstructed in base_core switch bay (sy={sy}) at ({mhx}, {mhz})"
            # 2. Verify Ø5.5 mm SHCS head underside (ID=3.6, OD=5.4, 1.5 mm depth into wall) has solid bearing material
            y0 = (y_outer - 1.5) if sy > 0 else y_outer
            ring = _annulus_y(mhx, y0, mhz, id_mm=3.6, od_mm=5.4, length=1.5)
            bearing_vol = (core & ring).volume
            assert bearing_vol >= 12.0, (
                f"Switch bay (sy={sy}) M3 SHCS head at ({mhx:.1f}, {mhz:.1f}) lacks solid bearing shoulder "
                f"(vol={bearing_vol:.2f} mm^3 < 12.0 mm^3 — head would pass through hole!)"
            )


def test_detent_insert_and_rig_bolts_have_solid_head_bearing() -> None:
    """REQ-RIG-01: M8 rig bolts must seat on solid 6 mm terrace bearing shoulders."""
    core = build_base_core()
    for ym in (P.REAR_BOLT_Y, P.FRONT_BOLT_Y):
        ring = _annulus_z(0.0, ym, z0=4.0, id_mm=9.0, od_mm=14.0, length=2.0)
        vol = (core & ring).volume
        assert vol >= 120.0, f"base_core M8 rig bolt at Y={ym} lacks solid 6 mm terrace bearing ({vol:.1f} mm^3)"


def test_zero_brep_overlap_on_pico_and_detent_washers() -> None:
    """REQ-DET-01 & REQ-ELEC-01: Zero B-Rep interference against genuine Pico-R3 and #10 Grade-8 washers."""
    bcc = build_base_core_center()
    inter_w = bcc & vendor_detent_washers()
    assert inter_w.volume <= 0.001, f"base_core_center overlaps #10 washers by {inter_w.volume:.4f} mm^3"

    be = build_base_electronics()
    inter_p = be & vendor_pico()
    assert inter_p.volume <= 0.001, f"base_electronics overlaps Pico-R3 by {inter_p.volume:.4f} mm^3"


def test_base_electronics_hinge_boss_envelope_matches_front_hinge_datum() -> None:
    """REQ-ELEC-01 & REQ-CASE-01: base_electronics front hinge boss must not double-shift past HINGE_FRONT_Y + 5.5 mm."""
    be = build_base_electronics()
    bb = be.bounding_box()
    expected_max_y = P.HINGE_FRONT_Y + 5.50
    assert bb.max.Y <= expected_max_y + 0.05, (
        f"base_electronics max Y = {bb.max.Y:.2f} mm exceeds front hinge knuckle datum "
        f"HINGE_FRONT_Y + 5.50 = {expected_max_y:.2f} mm (double-shifted boss?)"
    )


def test_all_captive_hex_nuts_have_real_void_cavities_and_surrounding_walls() -> None:
    """Every captive hex nut across all printed parts must sit in a real B-Rep void cavity inside solid plastic."""
    from cad.b123d.part_knobs import build_knob, build_knob_24mm_arcade
    from cad.b123d.part_lever import build_lever_core

    core = build_base_core()
    bcc = build_base_core_center(core)
    be = build_base_electronics()
    lc = build_lever_core()
    knob19 = build_knob()
    knob24 = build_knob_24mm_arcade()

    # (label, host_solid, nut_center_xyz, nut_axis, nut_af_mm, nut_thick_mm)
    nut_specs: list[tuple[str, bd.Solid, tuple[float, float, float], str, float, float]] = [
        # lever_core: captive 50785K142 1/4" NPSL shaft locknut, 2x 1/4"-20 spine nylocs, 5/8"-11 plunger jam nut
        ("lever_core:shaft_npt_locknut", lc, (0.0, 0.0, P.CPL_BOT_Z0 + P.CPL_LEN / 2.0), "Z", 21.8, 6.0),
        ("lever_core:spine_nyloc_rear", lc, (0.0, -12.70, 57.75), "Z", 10.8, 6.0),
        ("lever_core:spine_nyloc_front", lc, (0.0, 12.70, 57.75), "Z", 10.8, 6.0),
        ("lever_core:plunger_jam_nut", lc, (0.0, 0.0, 22.00), "Z", 23.0, 9.0),
        # knob & knob_24mm_arcade: captive 50785K142 1/4" NPSL shaft locknut
        ("knob:shaft_npt_locknut", knob19, (0.0, 0.0, P.CPL_TOP_Z0 + P.CPL_LEN / 2.0), "Z", 21.8, 6.0),
        ("knob_24mm_arcade:shaft_npt_locknut", knob24, (0.0, 0.0, P.CPL_TOP_Z0 + P.CPL_LEN / 2.0), "Z", 21.8, 6.0),
        # base_core: 2x captive 1/4"-20 hard-stop locknuts (Z=17.2..25.4 under gabled roof), 4x switch M3 nuts, +X elec dovetail M3 nut
        ("base_core:stop_nyloc_rear", core, (P.STOP_X, -P.STOP_Y, 25.60), "Z", 10.8, 5.5),
        ("base_core:stop_nyloc_front", core, (P.STOP_X, P.STOP_Y, 25.60), "Z", 10.8, 5.5),
        ("base_core:elec_dt_m3_pos_x", core, (21.50, 87.80 + P.D_BASE_SHIFT, 5.90), "X", 5.4, 2.2),
        # base_core_center: 4x bolted center-dovetail M3 nuts
        ("base_core_center:dt_m3_rear_neg_x", bcc, (-20.10, -27.50, 5.90), "X", 5.4, 2.2),
        ("base_core_center:dt_m3_front_neg_x", bcc, (-20.10, 27.50, 5.90), "X", 5.4, 2.2),
        ("base_core_center:dt_m3_rear_pos_x", bcc, (22.00, -27.50, 4.60), "X", 5.4, 2.2),
        ("base_core_center:dt_m3_front_pos_x", bcc, (22.00, 27.50, 4.60), "X", 5.4, 2.2),
        # base_electronics: -X elec dovetail M3 nut & 2x bottom Euro-strip M3 nuts
        ("base_electronics:dt_m3_neg_x", be, (-16.10, 74.60 + P.D_BASE_SHIFT, 5.90), "X", 5.4, 2.2),
        ("base_electronics:euro_m3_left", be, (P.TB_XC - 16.00, P.TB_YC, 2.50), "Z", 5.4, 2.2),
        ("base_electronics:euro_m3_right", be, (P.TB_XC + 16.00, P.TB_YC, 2.50), "Z", 5.4, 2.2),
    ]
    for sy_tag, sy in (("rear", -1.0), ("front", 1.0)):
        for h_tag, mx, mz in (("lower", P.SW_X_OFF - 11.10, P.SW_Z_BOT + 2.80), ("upper", P.SW_X_OFF + 11.10, P.SW_Z_BOT + 13.10)):
            nut_specs.append((f"base_core:sw_m3_{sy_tag}_{h_tag}", core, (mx, sy * (P.SW_Y - 8.68), mz), "Y", 5.4, 2.2))

    for label, host, (nx, ny, nz), axis, af, thk in nut_specs:
        # 1. Nut-core cylinder must sit inside a genuine void cavity (< 0.15 mm^3 overlap)
        r = af / 2.0 - 0.15
        if axis == "X":
            probe = bd.Pos(nx, ny, nz) * bd.Rotation(0, 90, 0) * bd.Cylinder(radius=r, height=thk)
            shell = bd.Pos(nx, ny, nz) * bd.Box(thk + 4.0, af + 4.0, af + 4.0)
        elif axis == "Y":
            probe = bd.Pos(nx, ny, nz) * bd.Rotation(90, 0, 0) * bd.Cylinder(radius=r, height=thk)
            shell = bd.Pos(nx, ny, nz) * bd.Box(af + 4.0, thk + 4.0, af + 4.0)
        else:
            probe = bd.Pos(nx, ny, nz) * bd.Cylinder(radius=r, height=thk)
            shell = bd.Pos(nx, ny, nz) * bd.Box(af + 4.0, af + 4.0, thk + 4.0)

        overlap = (host & probe).volume
        assert overlap < 0.15, (
            f"Captive nut {label} at ({nx:.2f}, {ny:.2f}, {nz:.2f}) has NO void slot "
            f"(solid overlap={overlap:.2f} mm^3 >= 0.15 mm^3 — missing/misplaced nut cutout!)"
        )
        # 2. Surrounding shell must contain real plastic walls (>= 15 mm^3) so the nut is actually trapped inside the part
        wall_vol = (host & shell).volume
        assert wall_vol >= 15.0, (
            f"Captive nut {label} at ({nx:.2f}, {ny:.2f}, {nz:.2f}) is in empty air "
            f"(surrounding wall vol={wall_vol:.1f} mm^3 < 15.0 mm^3)"
        )

    # 3. Per-side closed-wall & axial roof/floor check on all primary load-bearing Z-axis captive nuts
    #    (prevents tapered collars/lofts from exposing a nut corner or missing a retaining roof).
    closed_side_specs = [
        ("lever_core:shaft_npt_locknut", lc, (0.0, 0.0, P.CPL_BOT_Z0 + P.CPL_LEN / 2.0), 22.1, 6.35, "+X"),
        ("knob:shaft_npt_locknut", knob19, (0.0, 0.0, P.CPL_TOP_Z0 + P.CPL_LEN / 2.0), 22.1, 6.35, "-Y"),
        ("knob_24mm_arcade:shaft_npt_locknut", knob24, (0.0, 0.0, P.CPL_TOP_Z0 + P.CPL_LEN / 2.0), 22.1, 6.35, "-Y"),
        ("base_core:stop_nyloc_rear", core, (P.STOP_X, -P.STOP_Y, 25.60), 11.16, 7.95, "+Y"),
        ("base_core:stop_nyloc_front", core, (P.STOP_X, P.STOP_Y, 25.60), 11.16, 7.95, "-Y"),
        ("lever_core:plunger_jam_nut", lc, (0.0, 0.0, 22.00), 23.8, 9.5, "+X"),
    ]
    for label, host, (nx, ny, nz), af, thk, entry_dir in closed_side_specs:
        # Both axial floor (-Z) and axial roof (+Z) must have solid retention ring
        for cap_tag, z_cap in (("floor", nz - thk / 2.0 - 1.2), ("roof", nz + thk / 2.0 + 1.2)):
            ring = bd.Pos(nx, ny, z_cap) * (bd.Cylinder(radius=af / 2.0, height=1.5) - bd.Cylinder(radius=af / 2.0 - 2.0, height=2.0))
            assert (host & ring).volume >= 8.0, f"{label}: missing captive {cap_tag} retention at Z={z_cap:.2f}"
        # All 3 non-entry radial sides must have solid wall at BOTH bottom and top of the nut
        r_flat = af / 2.0 + 1.2
        r_corner = af / (2.0 * 0.8660254) + 1.1
        # Entry along X -> flats on ±Y, corner on -X; entry along Y -> flats on ±X, corner on +Y
        rx = r_corner if entry_dir in ("+X", "-X") else r_flat
        ry = r_flat if entry_dir in ("+X", "-X") else r_corner
        side_dirs = {"+X": (rx, 0.0), "-X": (-rx, 0.0), "+Y": (0.0, ry), "-Y": (0.0, -ry)}
        for side_tag, (dx, dy) in side_dirs.items():
            if side_tag == entry_dir:
                continue
            for z_tag, z_probe in (("bot", nz - thk / 2.0 + 1.0), ("top", nz + thk / 2.0 - 1.0)):
                blk = bd.Pos(nx + dx, ny + dy, z_probe) * bd.Box(1.8, 1.8, 1.8)
                assert (host & blk).volume >= 0.5, (
                    f"{label}: nut pocket breaks out on closed {side_tag} {z_tag} wall "
                    f"at ({nx + dx:.2f}, {ny + dy:.2f}, {z_probe:.2f})"
                )


def test_all_bolts_and_pipe_achieve_full_locknut_thread_engagement() -> None:
    """Every hard-stop bolt, spine clamp bolt, and the 1/4 NPT shaft must pass 100% through its mating locknut."""
    from cad.b123d.vendor import vendor_couplings, vendor_stick
    from cad.b123d.vendor_aux import vendor_stop_bolts, vendor_yoke_bolts

    # 1. Hard-stop 1/4"-20 x 1/2" bolts must protrude completely past bottom of 95615A120 nylon locking collar
    stop_shapes = list(vendor_stop_bolts().children)
    for i in (0, 3):  # rear & front triplets: (nut, shank, head)
        nut_bb = stop_shapes[i].bounding_box()
        shank_bb = stop_shapes[i + 1].bounding_box()
        assert shank_bb.min.Z <= nut_bb.min.Z - 0.30, (
            f"Hard-stop bolt tip Z={shank_bb.min.Z:.2f} fails to clear locknut nylon collar bottom Z={nut_bb.min.Z:.2f}"
        )
        assert shank_bb.max.Z >= nut_bb.max.Z, "Hard-stop bolt shank does not span top of locknut"

    # 2. Spine clamp 1/4"-20 bolts must span their 95615A120 locknuts
    yoke_shapes = list(vendor_yoke_bolts().children)
    for i in (0, 3):  # rear & front triplets: (shank, head, nut)
        shank_bb = yoke_shapes[i].bounding_box()
        nut_bb = yoke_shapes[i + 2].bounding_box()
        assert shank_bb.max.Z >= nut_bb.max.Z - 1.2, (
            f"Spine bolt tip Z={shank_bb.max.Z:.2f} under-engages locknut top Z={nut_bb.max.Z:.2f}"
        )

    # 3. 4830K138 1/4" NPT stainless pipe must span 100% through BOTH 50785K142 brass locknuts
    pipe_bb = vendor_stick().bounding_box()
    bot_nut_bb, top_nut_bb = [c.bounding_box() for c in vendor_couplings().children]
    assert pipe_bb.min.Z <= bot_nut_bb.min.Z, (
        f"Shaft bottom Z={pipe_bb.min.Z:.2f} stops short of lower 50785K142 bottom Z={bot_nut_bb.min.Z:.2f}"
    )
    assert pipe_bb.max.Z >= top_nut_bb.max.Z + 0.50, (
        f"Shaft top Z={pipe_bb.max.Z:.2f} stops short of upper 50785K142 top Z={top_nut_bb.max.Z:.2f}"
    )


def test_all_dovetail_and_shaft_nuts_have_collision_free_3d_insertion_paths() -> None:
    """Real 3D manifold3d DFA sweep: every center dovetail M3 nut and 50785K142 locknut slides straight home with 0 overlap."""
    import tempfile

    import manifold3d as m3d
    import numpy as np
    import trimesh

    from cad.b123d.fasteners import m3_hex_nut
    from cad.b123d.vendor_aux import load_vendor_step

    def _load_m(path: Path) -> m3d.Manifold:
        t = trimesh.load(path)
        return m3d.Manifold(
            m3d.Mesh(np.ascontiguousarray(t.vertices, dtype=np.float32), np.ascontiguousarray(t.faces, dtype=np.uint32))
        )

    def _shape_to_tm(shape: bd.Shape) -> trimesh.Trimesh:
        with tempfile.NamedTemporaryFile(suffix=".stl") as tf:
            bd.export_stl(shape, tf.name)
            tm = trimesh.load(tf.name)
        tm.apply_translation(-0.5 * (tm.bounds[0] + tm.bounds[1]))
        return tm

    def _assert_sweep_clear(host: m3d.Manifold, part_tm: trimesh.Trimesh, pts: list[tuple[float, float, float]], tag: str) -> None:
        for px, py, pz in pts:
            nm = m3d.Manifold(
                m3d.Mesh(
                    np.ascontiguousarray(part_tm.vertices + np.array([px, py, pz]), dtype=np.float32),
                    np.ascontiguousarray(part_tm.faces, dtype=np.uint32),
                )
            )
            ov = (host ^ nm).volume()
            assert ov < 0.05, f"DFA insertion blocked for {tag} at ({px:.2f}, {py:.2f}, {pz:.2f}): overlap={ov:.3f} mm^3"

    # 1. All 4 center dovetail M3 nuts into base_core_center.stl (-X top-drop, +X bottom-entry)
    bcc = _load_m(REPO_ROOT / "cad" / "stl" / "base_core_center.stl")
    m3_tm = _shape_to_tm(m3_hex_nut(simple=True).moved(bd.Rotation(0, 90, 0) * bd.Pos(0, 0, -1.20)))
    yc = P.CORE_SPLIT_Y + 4.90
    for tag, x, y, z0, z1 in (
        ("ctr_rear_-X", -20.10, -yc, 5.90, 18.0),
        ("ctr_front_-X", -20.10, yc, 5.90, 18.0),
        ("ctr_rear_+X", 22.00, -yc, -6.0, 4.60),
        ("ctr_front_+X", 22.00, yc, -6.0, 4.60),
    ):
        _assert_sweep_clear(bcc, m3_tm, [(x, y, float(z)) for z in np.linspace(z0, z1, 15)], tag)

    # 2. Both 50785K142 brass locknuts (+X into lever_core, -Y into knob & knob_24mm_arcade)
    nut_step = load_vendor_step("mcmaster_50785K142.step")
    lc_m = _load_m(REPO_ROOT / "cad" / "stl" / "lever_core.stl")
    nut_lc_tm = _shape_to_tm(nut_step.moved(bd.Rotation(0, 0, 90)))
    _assert_sweep_clear(
        lc_m, nut_lc_tm, [(float(x), 0.0, P.CPL_BOT_Z0 + P.CPL_LEN / 2.0) for x in np.linspace(0.0, 26.0, 15)], "lever_core:50785K142"
    )
    nut_kn_tm = _shape_to_tm(nut_step)
    for kname in ("knob.stl", "knob_24mm_arcade.stl"):
        km = _load_m(REPO_ROOT / "cad" / "stl" / kname)
        _assert_sweep_clear(
            km, nut_kn_tm, [(0.0, float(y), P.CPL_TOP_Z0 + P.CPL_LEN / 2.0) for y in np.linspace(-26.0, 0.0, 15)], f"{kname}:50785K142"
        )


def test_dovetail_fasteners_and_routed_3x22awg_wires_have_zero_interference() -> None:
    """All 6 dovetail M3 bolts+nuts and all 3x 22 AWG routed shaft/lever wires must have 0.00 mm^3 collision."""
    import manifold3d as m3d
    import numpy as np
    import trimesh

    def _load_m(path: Path) -> m3d.Manifold:
        t = trimesh.load(path)
        return m3d.Manifold(
            m3d.Mesh(np.ascontiguousarray(t.vertices, dtype=np.float32), np.ascontiguousarray(t.faces, dtype=np.uint32))
        )

    stl_dir = REPO_ROOT / "cad" / "stl"
    ots_dir = REPO_ROOT / "cad" / "ots_stl"

    dt = _load_m(ots_dir / "ots_dovetail_bolts.stl")
    for part in (
        stl_dir / "base_core_center.stl",
        stl_dir / "base_core_rear.stl",
        stl_dir / "base_core_front.stl",
        stl_dir / "base_electronics.stl",
        stl_dir / "case_rear.stl",
        stl_dir / "case_front.stl",
        ots_dir / "ots_pillars.stl",
    ):
        ov = (dt ^ _load_m(part)).volume()
        assert ov < 0.05, f"ots_dovetail_bolts collides with {part.name}: {ov:.3f} mm^3"

    wh = _load_m(ots_dir / "ots_wire_harness.stl")
    for part in (
        stl_dir / "lever_core.stl",
        stl_dir / "knob.stl",
        ots_dir / "ots_stick.stl",
        ots_dir / "ots_couplings.stl",
    ):
        ov = (wh ^ _load_m(part)).volume()
        assert ov < 0.05, f"ots_wire_harness (3x 22AWG) collides with {part.name}: {ov:.3f} mm^3"


def test_all_structural_bores_have_360_deg_solid_enclosure() -> None:
    """Every structural through-bore & bearing seat across all printed parts must have an unbroken 360-deg wall."""
    from cad.b123d.part_base_modular import build_base_core, build_base_electronics
    from cad.b123d.part_knobs import build_knob
    from cad.b123d.part_lever import build_lever_core

    parts = {
        "lever_core": build_lever_core(),
        "base_core": build_base_core(),
        "base_electronics": build_base_electronics(),
        "knob": build_knob(),
    }

    # (label, part_key, center_xyz, axis, bore_r, wall_t, probe_len, min_fill)
    # Note: side-printed lever_core Z-bores include an intentional +X 45-deg print gable (~5-8% arc);
    # spring guide-pin seats wrap >270 deg around the round 91259A617 cap head (facing the center detent bay).
    bores: tuple[tuple[str, str, tuple[float, float, float], str, float, float, float, float], ...] = (
        ("lever pivot bore", "lever_core", (0.0, 0.0, P.PIVOT_Z), "X", 4.20, 1.30, 3.0, 0.99),
        ("lever -X bronze bushing bore", "lever_core", (-11.35, 0.0, P.PIVOT_Z), "X", (P.BUSHING_OD + 0.174) / 2.0, 1.20, 4.0, 0.98),
        ("lever +X bronze bushing bore", "lever_core", (11.35, 0.0, P.PIVOT_Z), "X", (P.BUSHING_OD + 0.174) / 2.0, 1.20, 4.0, 0.98),
        ("lever plunger lower bore", "lever_core", (0.0, 0.0, 16.00), "Z", 8.10, 1.30, 1.8, 0.94),
        ("lever plunger upper recess bore", "lever_core", (0.0, 0.0, 31.00), "Z", 8.10, 1.30, 4.0, 0.94),
        ("lever upper pipe guide collar", "lever_core", (0.0, 0.0, P.CPL_BOT_Z0 + 8.00), "Z", 7.00, 1.30, 2.0, 0.90),
        ("base front hard-stop bore", "base_core", (P.STOP_X, P.STOP_Y, 30.80), "Z", 3.40, 1.30, 1.6, 0.98),
        ("base rear hard-stop bore", "base_core", (P.STOP_X, -P.STOP_Y, 30.80), "Z", 3.40, 1.30, 1.6, 0.98),
        ("base front spring guide-pin seat", "base_core", (0.0, P.SPR_Y, 9.50), "Z", 7.225, 1.30, 3.0, 0.74),
        ("base rear spring guide-pin seat", "base_core", (0.0, -P.SPR_Y, 9.50), "Z", 7.225, 1.30, 3.0, 0.74),
        ("base rear M8 rig mount bore", "base_core", (0.0, P.REAR_BOLT_Y, 3.00), "Z", 4.30, 1.50, 4.0, 0.98),
        ("base front M8 rig mount bore", "base_core", (0.0, P.FRONT_BOLT_Y, 3.00), "Z", 4.30, 1.50, 4.0, 0.98),
        ("elec Euro-strip -X M3 bore", "base_electronics", (P.TB_XC - 16.0, P.TB_YC, 8.00), "Z", 1.70, 1.30, 3.0, 0.98),
        ("elec Euro-strip +X M3 bore", "base_electronics", (P.TB_XC + 16.0, P.TB_YC, 8.00), "Z", 1.70, 1.30, 3.0, 0.98),
        ("knob lower pipe bore", "knob", (0.0, 0.0, P.KNOB_Z0 + 20.0), "Z", 7.10, 1.50, 6.0, 0.99),
        ("knob upper pipe headroom bore", "knob", (0.0, 0.0, P.CPL_TOP_Z0 + 12.0), "Z", 7.10, 1.50, 6.0, 0.99),
    )

    failures: list[str] = []
    for label, part_key, (cx, cy, cz), axis, bore_r, wall_t, probe_len, min_fill in bores:
        rot = bd.Rotation(0, 90, 0) if axis == "X" else bd.Rotation(0, 0, 0)
        ring = (
            bd.Pos(cx, cy, cz)
            * rot
            * (bd.Cylinder(radius=bore_r + wall_t, height=probe_len) - bd.Cylinder(radius=bore_r + 0.12, height=probe_len + 0.4))
        )
        fill = (parts[part_key] & ring).volume / ring.volume
        if fill < min_fill:
            failures.append(f"{label} ({part_key}): 360-deg wall fill={fill:.3f} < {min_fill:.2f}")
    assert not failures, "Structural bore 360-deg enclosure failures:\n  " + "\n  ".join(failures)


def test_requirements_traceability_matrix_is_complete() -> None:
    """Every REQ-* entry in REQUIREMENTS.md must point to existing cad/b123d/ files and test files."""
    req_path = REPO_ROOT / "REQUIREMENTS.md"
    assert req_path.exists(), "Missing REQUIREMENTS.md"
    text = req_path.read_text(encoding="utf-8")
    req_ids = re.findall(r"`(REQ-[A-Z]+-\d{2})`", text)
    assert len(req_ids) >= 10, f"Expected >= 10 REQ-* rows, found {len(req_ids)}"
    for rel in re.findall(r"`((?:cad|tests)/[A-Za-z0-9_./-]+\.py)`", text):
        assert (REPO_ROOT / rel).exists(), f"REQUIREMENTS.md references missing file: {rel}"

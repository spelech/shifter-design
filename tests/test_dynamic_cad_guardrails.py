"""Dynamic B-Rep & 3D mesh discovery guardrails (zero manual per-feature coordinate lists)."""
from __future__ import annotations

import math
import tempfile
from pathlib import Path

import build123d as bd
import manifold3d as m3d
import numpy as np
import trimesh
from OCP.BRepAdaptor import BRepAdaptor_Surface

from cad.b123d import params as P
from cad.b123d.fasteners import (
    build_dovetail_fasteners,
    build_euro_strip_fasteners,
    build_hinge_fasteners,
    build_switch_fasteners,
)
from cad.b123d.manifest import PART_TARGETS
from cad.b123d.registry import build_named_shape
from cad.b123d.vendor import vendor_couplings, vendor_plunger_and_jam_nut
from cad.b123d.vendor_aux import vendor_pico_screws, vendor_stop_bolts, vendor_yoke_bolts
from cad.dfa_kinematics import make_cylinder_segment

REPO_ROOT = Path(__file__).resolve().parent.parent
STL_DIR = REPO_ROOT / "cad" / "stl"
OTS_DIR = REPO_ROOT / "cad" / "ots_stl"


def _to_m(mesh: trimesh.Trimesh, z_off: float = 0.0) -> m3d.Manifold:
    pts = mesh.triangles.reshape(-1, 3).astype(np.float64)
    if abs(z_off) > 1e-6:
        pts[:, 2] += float(z_off)
    q = np.round(pts * 10000.0).astype(np.int64)
    _, uidx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    mm = m3d.Mesh(vert_properties=pts[uidx].astype(np.float32), tri_verts=inv.reshape(-1, 3).astype(np.uint32))
    mm.merge()
    try:
        return m3d.Manifold(mm)
    except m3d.ManifoldError:
        hull = mesh.convex_hull
        v = np.ascontiguousarray(hull.vertices, dtype=np.float32)
        if abs(z_off) > 1e-6:
            v = v.copy()
            v[:, 2] += float(z_off)
        return m3d.Manifold(m3d.Mesh(v, np.ascontiguousarray(hull.faces, dtype=np.uint32)))


def _group_brep_bolts_and_nuts(comp: bd.Shape) -> list[bd.Shape]:
    """Merge adjacent head+shank B-Rep primitives into unified bolt shapes while keeping hex nuts distinct."""
    raw = list(comp.solids())
    is_nut = [sorted((s.bounding_box().size.X, s.bounding_box().size.Y, s.bounding_box().size.Z))[0] <= 2.65
              and sorted((s.bounding_box().size.X, s.bounding_box().size.Y, s.bounding_box().size.Z))[2] <= 6.60 for s in raw]
    used, out = [False] * len(raw), []
    for i, si in enumerate(raw):
        if used[i]:
            continue
        used[i] = True
        if is_nut[i]:
            out.append(si)
            continue
        acc: bd.Shape = si
        for j in range(i + 1, len(raw)):
            if used[j] or is_nut[j]:
                continue
            ba, bb = acc.bounding_box(), raw[j].bounding_box()
            if (ba.max.X + 0.2 >= bb.min.X and bb.max.X + 0.2 >= ba.min.X
                    and ba.max.Y + 0.2 >= bb.min.Y and bb.max.Y + 0.2 >= ba.min.Y
                    and ba.max.Z + 0.2 >= bb.min.Z and bb.max.Z + 0.2 >= ba.min.Z):
                acc = bd.Compound(children=[*acc.solids(), raw[j]])
                used[j] = True
        out.append(acc)
    return out


def _load_m(path: Path, z_off: float = 0.0) -> m3d.Manifold:
    return _to_m(trimesh.load(path, force="mesh"), z_off=z_off)


def _shape_to_m(shape: bd.Shape) -> m3d.Manifold:
    with tempfile.NamedTemporaryFile(suffix=".stl") as tf:
        bd.export_stl(shape, tf.name)
        return _load_m(Path(tf.name))


def _group_fastener_solids(shape: bd.Shape) -> list[m3d.Manifold]:
    """Split a fastener compound into individual physical rigid bodies (fusing multi-part bolt head+shank, keeping nuts separate)."""
    children = list(shape.children) if hasattr(shape, "children") and len(shape.children) > 0 else list(shape.solids())
    # Detect explicit triplets in procedural SAE helpers (shank+head + separate STEP nut)
    manifolds = [_shape_to_m(c) for c in children if len(c.solids()) > 0]
    is_hex_nut = [len([f for f in c.faces() if f.geom_type == bd.GeomType.PLANE]) >= 7 for c in children if len(c.solids()) > 0]
    used = [False] * len(manifolds)
    out: list[m3d.Manifold] = []
    for i, mi in enumerate(manifolds):
        if used[i]:
            continue
        used[i] = True
        if is_hex_nut[i]:
            out.append(mi)
            continue
        acc = mi
        # Merge adjacent non-nut primitives belonging to the same procedural bolt (e.g. cylinder shank + cone/cyl head)
        for j in range(i + 1, len(manifolds)):
            if used[j] or is_hex_nut[j]:
                continue
            bb_a, bb_b = acc.bounding_box(), manifolds[j].bounding_box()
            pad = 0.15
            if (
                bb_a[3] + pad >= bb_b[0] and bb_b[3] + pad >= bb_a[0]
                and bb_a[4] + pad >= bb_b[1] and bb_b[4] + pad >= bb_a[1]
                and bb_a[5] + pad >= bb_b[2] and bb_b[5] + pad >= bb_a[2]
            ):
                acc = acc + manifolds[j]
                used[j] = True
        out.append(acc)
    return out


_CHUTE_DIRS: tuple[tuple[str, tuple[float, float, float]], ...] = (
    ("+X", (1.0, 0.0, 0.0)),
    ("-X", (-1.0, 0.0, 0.0)),
    ("+Y", (0.0, 1.0, 0.0)),
    ("-Y", (0.0, -1.0, 0.0)),
    ("+Z", (0.0, 0.0, 1.0)),
    ("-Z", (0.0, 0.0, -1.0)),
    ("+X/+Yf", (22.0, 0.8, 0.0)),
    ("+X/-Yf", (22.0, -0.8, 0.0)),
    ("+X/+Yf2", (22.0, 1.5, 0.0)),
    ("+X/-Yf2", (22.0, -1.5, 0.0)),
)


def _ray_max_ov(pm: m3d.Manifold, host_m: m3d.Manifold, dvec: tuple[float, float, float], dist: float, steps: int) -> float:
    norm = math.sqrt(dvec[0] ** 2 + dvec[1] ** 2 + dvec[2] ** 2)
    ux, uy, uz = dvec[0] / norm, dvec[1] / norm, dvec[2] / norm
    worst = 0.0
    for s in np.linspace(0.5, dist, steps):
        ov = float((pm.translate([ux * s, uy * s, uz * s]) ^ host_m).volume())
        if ov > worst:
            worst = ov
        if worst > 0.20:
            break
    return worst


def _has_rigid_3d_assembly_path(pm: m3d.Manifold, host_m: m3d.Manifold, max_dist: float = 42.0) -> tuple[bool, str, float]:
    """Universal 1-stage straight OR 2-stage dogleg (slide out of bore/chute into well, then exit) path solver."""
    best_lbl, best_vol = "NONE", 1e9
    # 1. Try 1-stage straight extraction to free space
    for lbl, dvec in _CHUTE_DIRS:
        ov = _ray_max_ov(pm, host_m, dvec, max_dist, 24)
        if ov < best_vol:
            best_vol, best_lbl = ov, lbl
        if ov <= 0.06:
            return True, lbl, ov

    # 2. Try 2-stage dogleg: stage 1 moves d1 along a cardinal/chute axis into an open cup/clevis; stage 2 exits 40 mm
    cardinals = _CHUTE_DIRS[:6]
    for lbl1, d1 in _CHUTE_DIRS:
        n1 = math.sqrt(d1[0] ** 2 + d1[1] ** 2 + d1[2] ** 2)
        u1 = (d1[0] / n1, d1[1] / n1, d1[2] / n1)
        for dist1 in (8.0, 14.0, 18.0):
            ov1 = _ray_max_ov(pm, host_m, d1, dist1, 12)
            if ov1 > 0.06:
                continue
            pm_mid = pm.translate([u1[0] * dist1, u1[1] * dist1, u1[2] * dist1])
            for lbl2, d2 in cardinals:
                if lbl2 == lbl1:
                    continue
                ov2 = _ray_max_ov(pm_mid, host_m, d2, max_dist, 20)
                tot = max(ov1, ov2)
                if tot < best_vol:
                    best_vol, best_lbl = tot, f"{lbl1}({dist1:.0f}mm)->{lbl2}"
                if tot <= 0.06:
                    return True, f"{lbl1}({dist1:.0f}mm)->{lbl2}", tot
    return False, best_lbl, best_vol


def test_all_printed_parts_auto_discovered_bores_have_solid_walls() -> None:
    """Gate 1: Auto-discover every internal cylindrical bore via OCCT B-Rep across all 11 printed parts."""
    failures: list[str] = []
    total_bores = 0

    for spec in PART_TARGETS:
        if not spec.is_printed:
            continue
        solid = build_named_shape(spec.name)
        for f in solid.faces():
            if f.geom_type != bd.GeomType.CYLINDER:
                continue
            r = float(f.radius)
            if r < 1.25 or r > 12.0:
                continue
            surf = BRepAdaptor_Surface(f.wrapped)
            ax = surf.Cylinder().Axis()
            ax_loc = bd.Vector(ax.Location().X(), ax.Location().Y(), ax.Location().Z())
            ax_dir = bd.Vector(ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z())
            pt = f.center()
            nrm = f.normal_at(pt)
            v = pt - ax_loc
            v_rad = v - ax_dir * v.dot(ax_dir)
            if v_rad.length < 1e-4 or nrm.dot(v_rad) >= 0:
                continue
            bb = f.bounding_box()
            h_est = (
                abs(ax_dir.X) * (bb.max.X - bb.min.X)
                + abs(ax_dir.Y) * (bb.max.Y - bb.min.Y)
                + abs(ax_dir.Z) * (bb.max.Z - bb.min.Z)
            )
            if h_est < 1.5:
                continue
            arc_deg = math.degrees(f.area / max(r * h_est, 1e-6))
            if arc_deg < 240.0:
                continue

            total_bores += 1
            c_rel = bb.center() - ax_loc
            c_ax = ax_loc + ax_dir * c_rel.dot(ax_dir)
            probe_h = min(h_est * 0.7, 3.5)
            pl = bd.Plane(origin=c_ax, z_dir=ax_dir)
            # M8 rig anchor bores (r ~ 4.25 mm in base_core*) require >= 3.50 mm radial wall; standard bores >= 1.15 mm
            is_m8_anchor = spec.name.startswith("base_core") and 4.15 <= r <= 4.35 and abs(ax_dir.Z) > 0.95
            wall_t = 3.50 if is_m8_anchor else 1.15
            ring = pl * (bd.Cylinder(r + wall_t, probe_h) - bd.Cylinder(r + 0.12, probe_h + 0.3))
            fill = (solid & ring).volume / ring.volume
            min_fill = 0.88 if is_m8_anchor else (0.90 if arc_deg >= 310.0 else 0.68)
            if fill < min_fill:
                ctr = (round(c_ax.X, 1), round(c_ax.Y, 1), round(c_ax.Z, 1))
                failures.append(
                    f"{spec.name} bore r={r:.2f} h={h_est:.1f} arc={arc_deg:.0f}deg @{ctr}: "
                    f"{wall_t:.2f}mm radial wall fill={fill:.3f} < {min_fill:.2f}"
                )

    assert total_bores >= 80, f"Expected >= 80 auto-discovered bores across 11 parts, found {total_bores}"
    assert not failures, "Auto-discovered cylindrical bore wall failures:\n  " + "\n  ".join(failures)


def test_all_hardware_and_modular_joints_have_3d_assembly_paths() -> None:
    """Gate 4: Every individual fastener/nut/component solid & modular printed joint must have a 3D assembly path."""
    z_offs = {s.name: s.asm_z_offset for s in PART_TARGETS}
    h = {
        name: _load_m(STL_DIR / f"{name}.stl", z_off=z_offs[name])
        for name in (
            "base_core_rear",
            "base_core_center",
            "base_core_front",
            "base_electronics",
            "detent_insert",
            "lever_core",
            "knob",
            "knob_24mm_arcade",
            "case_rear",
            "case_front",
        )
    }

    brep_fastener_groups: tuple[tuple[str, bd.Shape, m3d.Manifold], ...] = (
        ("dovetail_fasteners", build_dovetail_fasteners(simple=True), h["base_core_center"] + h["base_electronics"]),
        ("switch_fasteners", build_switch_fasteners(simple=True), h["base_core_rear"] + h["base_core_front"]),
        ("euro_fasteners", build_euro_strip_fasteners(simple=True), h["base_electronics"]),
        ("pico_screws", vendor_pico_screws(), h["base_electronics"]),
        ("stop_bolts_and_nuts", vendor_stop_bolts(), h["base_core_rear"] + h["base_core_front"]),
        ("yoke_bolts_and_nuts", vendor_yoke_bolts(), h["lever_core"]),
        ("couplings_knob19", vendor_couplings(), h["lever_core"] + h["knob"]),
        ("couplings_knob24", vendor_couplings(), h["lever_core"] + h["knob_24mm_arcade"]),
    )

    trapped: list[str] = []
    for gname, shape, host_m in brep_fastener_groups:
        for idx, sm in enumerate(_group_fastener_solids(shape)):
            ok, axis, vol = _has_rigid_3d_assembly_path(sm, host_m)
            if not ok:
                bb = sm.bounding_box()
                ctr = (round(0.5 * (bb[0] + bb[3]), 1), round(0.5 * (bb[1] + bb[4]), 1), round(0.5 * (bb[2] + bb[5]), 1))
                trapped.append(f"{gname}[{idx}]@{ctr}: best={axis} ({vol:.2f} mm^3)")

    mesh_component_groups: tuple[tuple[Path, m3d.Manifold], ...] = (
        (OTS_DIR / "ots_spring_pins.stl", h["base_core_rear"] + h["base_core_front"]),
        (OTS_DIR / "ots_yoke.stl", h["lever_core"]),
        (OTS_DIR / "ots_bearings.stl", h["lever_core"]),
        (OTS_DIR / "ots_pico.stl", h["base_electronics"]),
        (OTS_DIR / "ots_wagos.stl", h["base_electronics"]),
        (OTS_DIR / "ots_switches.stl", h["base_core_rear"] + h["base_core_front"]),
        (OTS_DIR / "ots_case_magnets_rear.stl", h["case_rear"]),
        (OTS_DIR / "ots_case_magnets_front.stl", h["case_front"]),
        # Modular printed joints (detent top-drop + modular dovetail slides)
        (STL_DIR / "detent_insert.stl", h["base_core_center"]),
        (STL_DIR / "base_core_rear.stl", h["base_core_center"]),
        (STL_DIR / "base_core_front.stl", h["base_core_center"]),
        (STL_DIR / "base_electronics.stl", h["base_core_front"]),
    )
    for stl_path, host_m in mesh_component_groups:
        mesh = trimesh.load(stl_path, force="mesh")
        # OTS switches contain attached QD sleeves that insert with the switch body; split multi-part OTS with repair=False (no networkx)
        if stl_path.parent == STL_DIR or stl_path.name == "ots_switches.stl":
            parts = [mesh]
        else:
            parts = mesh.split(only_watertight=False, repair=False)
        for idx, comp in enumerate(parts):
            if len(comp.faces) < 12 or comp.volume < 5.0:
                continue
            ok, axis, vol = _has_rigid_3d_assembly_path(_to_m(comp), host_m, max_dist=50.0)
            if not ok:
                ctr = tuple(round(float(v), 1) for v in comp.centroid)
                trapped.append(f"{stl_path.name}[{idx}]@{ctr}: best={axis} ({vol:.2f} mm^3)")

    # Knob 24mm arcade parity: 3x 22 AWG wires must clear both knob.stl and knob_24mm_arcade.stl
    wh_m = _load_m(OTS_DIR / "ots_wire_harness.stl")
    for kname in ("knob", "knob_24mm_arcade"):
        ov = float((wh_m ^ h[kname]).volume())
        assert ov < 0.05, f"ots_wire_harness collides with {kname}.stl: {ov:.3f} mm^3"

    assert not trapped, "Trapped hardware/modular solids with no 3D assembly path:\n  " + "\n  ".join(trapped)


def test_all_auto_discovered_bolts_and_nuts_have_bearing_cavities_and_driver_access() -> None:
    """Gate 5: Auto-discover all metric/SAE bolts (bearing + driver sweep) and all captive nuts (void + walls)."""
    bcr, bcc, bcf = _load_m(STL_DIR / "base_core_rear.stl"), _load_m(STL_DIR / "base_core_center.stl"), _load_m(STL_DIR / "base_core_front.stl")
    be, lc = _load_m(STL_DIR / "base_electronics.stl"), _load_m(STL_DIR / "lever_core.stl")
    cr, cf = _load_m(STL_DIR / "case_rear.stl"), _load_m(STL_DIR / "case_front.stl")
    kn19, kn24 = _load_m(STL_DIR / "knob.stl"), _load_m(STL_DIR / "knob_24mm_arcade.stl")
    euro, pico = _load_m(OTS_DIR / "ots_wagos.stl"), _load_m(OTS_DIR / "ots_pico.stl")
    yoke, pillars = _load_m(OTS_DIR / "ots_yoke.stl"), _load_m(OTS_DIR / "ots_pillars.stl")

    base_core_m = bcr + bcc + bcf
    all_base_m = base_core_m + be

    # 1. Auto-discover every metric bolt across all 5 metric groups: verify head bearing shoulder & outward driver access
    # Note: switch bolts tighten before attaching base_electronics (verified by sequencing test)
    metric_groups = (
        ("dovetail", build_dovetail_fasteners(simple=True), all_base_m, all_base_m),
        ("switch", build_switch_fasteners(simple=True), base_core_m, base_core_m),
        ("euro", build_euro_strip_fasteners(simple=True), be + euro, be),
        ("hinge", build_hinge_fasteners(simple=True), all_base_m + cr + cf, all_base_m),
        ("pico", vendor_pico_screws(), be + pico, be),
    )
    bolt_failures: list[str] = []
    nut_failures: list[str] = []
    bolt_count, nut_count = 0, 0
    last_bolt_info: tuple[bd.Vector, bd.Vector, float] | None = None

    for gname, comp, bearing_host, driver_host in metric_groups:
        for idx, solid in enumerate(_group_brep_bolts_and_nuts(comp)):
            bb = solid.bounding_box()
            dims = sorted((bb.size.X, bb.size.Y, bb.size.Z))
            if dims[0] <= 2.65 and dims[2] <= 6.60:
                nut_count += 1
                nm = _shape_to_m(solid)
                ov = float((nm ^ all_base_m).volume())
                shell = _shape_to_m(bd.Pos(bb.center()) * bd.Box(bb.size.X + 3.6, bb.size.Y + 3.6, bb.size.Z + 3.6))
                wall_v = float((shell ^ all_base_m).volume())
                # Axial seating-floor bearing check against bare printed host (facing mating bolt head)
                seat_fill = 1.0
                if last_bolt_info is not None:
                    b_head_c, b_axis, _ = last_bolt_info
                    nc = bb.center()
                    half_t = 0.5 * (abs(b_axis.X) * bb.size.X + abs(b_axis.Y) * bb.size.Y + abs(b_axis.Z) * bb.size.Z)
                    s0 = nc + b_axis * (half_t + 0.08)
                    s1 = nc + b_axis * (half_t + 0.83)
                    ann = make_cylinder_segment((s0.X, s0.Y, s0.Z), (s1.X, s1.Y, s1.Z), dims[1] * 0.95) - make_cylinder_segment(
                        (s0.X, s0.Y, s0.Z), (s1.X, s1.Y, s1.Z), 3.80
                    )
                    seat_fill = float((ann ^ all_base_m).volume()) / max(float(ann.volume()), 1e-6)
                    # Bolted joint must clamp non-zero printed plastic between bolt head underside & nut seat
                    h_under = b_head_c - b_axis * 1.5
                    clamp_cyl = make_cylinder_segment((s0.X, s0.Y, s0.Z), (h_under.X, h_under.Y, h_under.Z), 5.30) - make_cylinder_segment(
                        (s0.X, s0.Y, s0.Z), (h_under.X, h_under.Y, h_under.Z), 3.65
                    )
                    clamp_v = float((clamp_cyl ^ all_base_m).volume())
                    if clamp_v < 4.0:
                        bolt_failures.append(f"{gname}_joint[{idx}] clamps 0 printed plastic ({clamp_v:.2f} mm^3) @{nc}")
                if ov >= 0.15 or wall_v < 12.0 or seat_fill < 0.45:
                    nut_failures.append(f"{gname}_nut[{idx}]@{bb.center()}: ov={ov:.2f} wall={wall_v:.1f} seat_fill={seat_fill:.2f}")
                continue

            cyls: list[tuple[float, bd.Vector, bd.Vector]] = []
            for f in solid.faces():
                if f.geom_type != bd.GeomType.CYLINDER:
                    continue
                surf = BRepAdaptor_Surface(f.wrapped)
                ax = surf.Cylinder().Axis()
                loc = bd.Vector(ax.Location().X(), ax.Location().Y(), ax.Location().Z())
                adir = bd.Vector(ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z())
                c_rel = f.bounding_box().center() - loc
                cyls.append((float(f.radius), loc + adir * c_rel.dot(adir), adir))
            if len(cyls) < 2:
                continue
            bolt_count += 1
            r_head, head_c, axis = max(cyls, key=lambda c: c[0])
            r_shank, shank_c, _ = min(cyls, key=lambda c: c[0])
            if (head_c - shank_c).dot(axis) < 0:
                axis = -axis
            axis = axis.normalized()
            last_bolt_info = (head_c, axis, r_head)

            p0, p1 = head_c + axis * 1.6, head_c + axis * 29.6
            d_ov = float((make_cylinder_segment((p0.X, p0.Y, p0.Z), (p1.X, p1.Y, p1.Z), r_shank * 2.3) ^ driver_host).volume())
            if d_ov > 0.12:
                bolt_failures.append(f"{gname}_bolt[{idx}] driver blocked ({d_ov:.2f} mm^3) @{head_c}")

            b0, b1 = head_c - axis * 1.1, head_c - axis * 2.8
            ring = make_cylinder_segment((b0.X, b0.Y, b0.Z), (b1.X, b1.Y, b1.Z), r_head * 2.0) - make_cylinder_segment(
                (b0.X, b0.Y, b0.Z), (b1.X, b1.Y, b1.Z), r_shank * 2.25
            )
            b_vol = float((ring ^ bearing_host).volume())
            if b_vol < (1.5 if r_shank < 1.2 else 4.5):
                bolt_failures.append(f"{gname}_bolt[{idx}] missing head bearing shoulder ({b_vol:.2f} mm^3) @{head_c}")

    # 2. Auto-discover SAE, NPSL & plunger captive nuts: verify void, walls & >=45% bare-plastic axial seating floor
    sb_ch = list(vendor_stop_bolts().children)
    yb_ch = list(vendor_yoke_bolts().children)
    cp_ch = list(vendor_couplings().children)
    pj_nut = list(vendor_plunger_and_jam_nut().children)[1]
    sae_nut_groups = (
        ("stop_nylocs", [sb_ch[0], sb_ch[3]], base_core_m, 11.15, 7.20, ("-Z", "+Z")),
        ("yoke_nylocs", [yb_ch[2], yb_ch[5]], lc, 11.15, 7.00, ("-Z",)),
        ("npsl_lower", [cp_ch[0]], lc, 22.10, 14.40, ("-Z",)),
        ("npsl_knob19", [cp_ch[1]], kn19, 22.10, 14.60, ("-Z",)),
        ("npsl_knob24", [cp_ch[1]], kn24, 22.10, 14.60, ("-Z",)),
        ("plunger_jam_nut", [pj_nut], lc, 23.80, 16.60, ("-Z",)),
    )
    for gname, shapes, host_m, af_mm, id_mm, seat_faces in sae_nut_groups:
        for idx, sh in enumerate(shapes):
            nut_count += 1
            nm = _shape_to_m(sh)
            ov = float((nm ^ host_m).volume())
            bb = sh.bounding_box()
            cx, cy = bb.center().X, bb.center().Y
            shell = _shape_to_m(bd.Pos(bb.center()) * bd.Box(bb.size.X + 4.5, bb.size.Y + 4.5, bb.size.Z + 4.5))
            wall_v = float((shell ^ host_m).volume())
            min_fill = 1.0
            for sf in seat_faces:
                za, zb = (bb.min.Z - 0.95, bb.min.Z - 0.20) if sf == "-Z" else (bb.max.Z + 0.50, bb.max.Z + 1.25)
                ann = make_cylinder_segment((cx, cy, za), (cx, cy, zb), af_mm * 0.95) - make_cylinder_segment((cx, cy, za), (cx, cy, zb), id_mm)
                min_fill = min(min_fill, float((ann ^ host_m).volume()) / max(float(ann.volume()), 1e-6))
            if ov >= 0.15 or wall_v < 25.0 or min_fill < 0.45:
                nut_failures.append(f"{gname}[{idx}]@({cx:.1f},{cy:.1f},{bb.center().Z:.2f}): ov={ov:.2f} wall={wall_v:.1f} seat_fill={min_fill:.2f}")

    # 3. SAE bolted-joint axial plastic clamping capture (bare printed host between bolt head underside & nut seat)
    for jtag, nut_sh, head_sh, jhost in (
        ("stop_rear_joint", sb_ch[0], sb_ch[2], base_core_m),
        ("stop_front_joint", sb_ch[3], sb_ch[5], base_core_m),
        ("yoke_rear_joint", yb_ch[2], yb_ch[1], lc),
        ("yoke_front_joint", yb_ch[5], yb_ch[4], lc),
    ):
        nbb, hbb = nut_sh.bounding_box(), head_sh.bounding_box()
        zlo, zhi = min(nbb.center().Z, hbb.center().Z), max(nbb.center().Z, hbb.center().Z)
        cx, cy = nbb.center().X, nbb.center().Y
        clamp_ann = make_cylinder_segment((cx, cy, zlo), (cx, cy, zhi), 10.80) - make_cylinder_segment((cx, cy, zlo), (cx, cy, zhi), 7.00)
        c_vol = float((clamp_ann ^ jhost).volume())
        if c_vol < 8.0:
            bolt_failures.append(f"{jtag} clamps 0 printed plastic axially ({c_vol:.2f} mm^3 < 8.0 mm^3)")

    # 4. SAE / M8 bolt driver sweeps
    sae_drivers = (
        ("stop_rear_driver", (P.STOP_X, -P.STOP_Y, P.STOP_HEAD_Z + 0.5), (P.STOP_X, -P.STOP_Y, P.STOP_HEAD_Z + 32.0), 5.0, base_core_m),
        ("stop_front_driver", (P.STOP_X, P.STOP_Y, P.STOP_HEAD_Z + 0.5), (P.STOP_X, P.STOP_Y, P.STOP_HEAD_Z + 32.0), 5.0, base_core_m),
        ("yoke_rear_driver", (0.0, -12.70, 45.0), (0.0, -12.70, 14.0), 5.0, lc + yoke),
        ("yoke_front_driver", (0.0, 12.70, 45.0), (0.0, 12.70, 14.0), 5.0, lc + yoke),
        ("m8_rear_driver", (0.0, P.REAR_BOLT_Y, 14.5), (0.0, P.REAR_BOLT_Y, 85.0), 7.5, all_base_m + pillars),
        ("m8_front_driver", (0.0, P.FRONT_BOLT_Y, 14.5), (0.0, P.FRONT_BOLT_Y, 85.0), 7.5, all_base_m + pillars),
    )
    for dname, p0t, p1t, dia, dhost in sae_drivers:
        ov = float((make_cylinder_segment(p0t, p1t, dia) ^ dhost).volume())
        if ov > 0.12:
            bolt_failures.append(f"{dname} driver blocked ({ov:.2f} mm^3)")

    assert bolt_count == 18, f"Expected all 18 metric bolts, found {bolt_count}"
    assert nut_count == 20, f"Expected 20 captive nut instances evaluated, found {nut_count}"
    assert not (nut_failures or bolt_failures), (
        "Gate 5 captive nut floor / bolted-joint clamping / driver failures:\n  "
        + "\n  ".join([*nut_failures, *bolt_failures])
    )


def test_detent_ball_sweep_and_clamshell_magnet_backing_walls() -> None:
    """Sweeping the Ø3/8-in plunger ball must never rub detent_insert plastic; magnet pockets must have solid backing."""
    ball_m = _load_m(OTS_DIR / "ots_plunger_ball.stl")
    di_m = _load_m(STL_DIR / "detent_insert.stl")
    max_rub = 0.0
    for a in np.linspace(-P.MAX_THROW_DEG, P.MAX_THROW_DEG, 27):
        rad = math.radians(float(a))
        cy = -(P.R_DET - P.BALL_R) * math.sin(rad)
        cz = P.PIVOT_Z - (P.R_DET - P.BALL_R) * math.cos(rad)
        max_rub = max(max_rub, float((ball_m.translate([0.0, cy, cz]) ^ di_m).volume()))
    assert max_rub < 0.01, f"Plunger ball rubs detent_insert plastic during sweep: {max_rub:.4f} mm^3"

    cf_m, cr_m = _load_m(STL_DIR / "case_front.stl"), _load_m(STL_DIR / "case_rear.stl")
    assert float((cf_m ^ cr_m).volume()) < 0.05, "case_front and case_rear interfere at Y=0 seam/alignment cones"
    for name, solid, sy in (("case_front", build_named_shape("case_front"), 1.0), ("case_rear", build_named_shape("case_rear"), -1.0)):
        for mx, mz in P.CASE_MAG_POSITIONS:
            y_back = sy * (P.CASE_SPLIT_GAP + P.CASE_MAG_H + 1.0)
            plug = bd.Pos(mx, y_back, mz) * bd.Rotation(90, 0, 0) * bd.Cylinder(radius=2.6, height=1.4)
            assert (solid & plug).volume / plug.volume >= 0.90, f"{name} magnet ({mx}, {mz}) thin backing wall"

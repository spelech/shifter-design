"""Native build123d B-Rep validity, STL mesh parity, kinematic joint mates, and vendor STEP clearance tests."""
from __future__ import annotations

from pathlib import Path
import pytest

pytestmark = pytest.mark.slow

bd = pytest.importorskip("build123d")
trimesh = pytest.importorskip("trimesh")

from cad.b123d.assembly import pivot_rotation  # noqa: E402
from cad.b123d.helpers import bbox_and_volume, export_step_and_stl, min_brep_distance_mm  # noqa: E402
from cad.b123d.part_base_modular import (  # noqa: E402
    build_base_core,
    build_base_core_center,
    build_base_core_front,
    build_base_core_rear,
    build_base_electronics,
    build_switch_cartridge,
)
from cad.b123d.part_base_common import build_base_mechanical_blank  # noqa: E402
from cad.b123d.part_case import build_case_front, build_case_rear  # noqa: E402
from cad.b123d.part_detent_insert import build_detent_insert  # noqa: E402
from cad.b123d.part_knobs import build_knob, build_knob_24mm_arcade  # noqa: E402
from cad.b123d.part_lever import build_lever_core  # noqa: E402
from cad.b123d.part_tpu import build_tpu_spring_shims_85a, build_tpu_stop_caps_95a  # noqa: E402
from cad.b123d.vendor import (  # noqa: E402
    vendor_bearings,
    vendor_detent_washers,
    vendor_pico,
    vendor_pillars,
    vendor_spring_pins,
    vendor_yoke,
)
from cad.build_colored_assembly import check_manifold  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
STL_DIR = REPO_ROOT / "cad" / "stl"


@pytest.fixture(scope="module")
def built_base_parts() -> dict[str, bd.Solid]:
    blank = build_base_mechanical_blank()
    core = build_base_core(blank)
    return {
        "base_core": core,
        "base_core_center": build_base_core_center(core),
        "base_core_front": build_base_core_front(core),
        "base_core_rear": build_base_core_rear(core),
        "base_electronics": build_base_electronics(),
        "switch_cartridge_front": build_switch_cartridge(1.0, for_print=True, mech_blank=blank),
        "switch_cartridge_rear": build_switch_cartridge(-1.0, for_print=True, mech_blank=blank),
    }


def _assert_part_parity(name: str, part: bd.Solid, max_vol_pct_diff: float, tmp_path: Path) -> None:
    assert part.is_valid, f"{name}: invalid OpenCASCADE B-Rep solid"
    assert len(part.solids()) == 1, f"{name}: expected 1 solid, found {len(part.solids())}"

    bmin, bmax, vol = bbox_and_volume(part)
    ref_stl = STL_DIR / f"{name}.stl"
    ref_mesh = trimesh.load(ref_stl, force="mesh")
    ref_vol = float(ref_mesh.volume)
    pct_diff = abs(vol - ref_vol) / ref_vol * 100.0
    assert pct_diff <= max_vol_pct_diff, (
        f"{name}: B-Rep volume {vol:.1f} mm^3 vs exported STL {ref_vol:.1f} mm^3 ({pct_diff:.2f}% > {max_vol_pct_diff}%)"
    )
    for axis, (a, b) in enumerate(zip(bmin, ref_mesh.bounds[0], strict=True)):
        assert abs(a - float(b)) <= 0.05, f"{name}: bbox min[{axis}] mismatch {a:.3f} vs {b:.3f}"
    for axis, (a, b) in enumerate(zip(bmax, ref_mesh.bounds[1], strict=True)):
        assert abs(a - float(b)) <= 0.05, f"{name}: bbox max[{axis}] mismatch {a:.3f} vs {b:.3f}"

    step_p, stl_p = export_step_and_stl(part, name, step_dir=tmp_path, stl_path=tmp_path / f"{name}.stl")
    assert "ISO-10303-21;" in step_p.read_text(encoding="latin-1")[:512]
    assert stl_p is not None
    tris, bad = check_manifold(stl_p)
    assert tris >= 400 and bad == 0, f"{name}: exported STL has {bad} non-manifold edges ({tris} tris)"


@pytest.mark.parametrize(
    ("name", "max_vol_pct_diff"),
    [
        ("base_core", 0.5),
        ("base_core_center", 0.5),
        ("base_core_front", 0.5),
        ("base_core_rear", 0.5),
        ("base_electronics", 0.5),
        ("switch_cartridge_front", 0.5),
        ("switch_cartridge_rear", 0.5),
    ],
)
def test_build123d_base_family_parity(
    name: str,
    max_vol_pct_diff: float,
    built_base_parts: dict[str, bd.Solid],
    tmp_path: Path,
) -> None:
    _assert_part_parity(name, built_base_parts[name], max_vol_pct_diff, tmp_path)


@pytest.mark.parametrize(
    ("name", "builder", "max_vol_pct_diff"),
    [
        ("detent_insert", build_detent_insert, 1.0),
        ("knob", build_knob, 1.0),
        ("knob_24mm_arcade", build_knob_24mm_arcade, 1.0),
        ("lever_core", build_lever_core, 3.0),
        ("case_rear", build_case_rear, 1.0),
        ("case_front", build_case_front, 1.0),
    ],
)
def test_build123d_part_is_valid_manifold_and_matches_stl_parity(
    name: str,
    builder,
    max_vol_pct_diff: float,
    tmp_path: Path,
) -> None:
    _assert_part_parity(name, builder(), max_vol_pct_diff, tmp_path)


@pytest.mark.parametrize(
    ("name", "builder"),
    [
        ("tpu_stop_caps_95a", build_tpu_stop_caps_95a),
        ("tpu_spring_shims_85a", build_tpu_spring_shims_85a),
    ],
)
def test_build123d_tpu_addons_valid_and_manifold(name: str, builder, tmp_path: Path) -> None:
    comp = builder()
    assert comp.is_valid and len(comp.solids()) == 2
    step_p, stl_p = export_step_and_stl(comp, name, step_dir=tmp_path, stl_path=tmp_path / f"{name}.stl")
    assert "ISO-10303-21;" in step_p.read_text(encoding="latin-1")[:512]
    assert stl_p is not None
    tris, bad = check_manifold(stl_p)
    assert tris >= 400 and bad == 0


def test_build123d_native_brep_clearances_against_vendor_steps() -> None:
    """Exact OpenCASCADE B-Rep boolean clearance directly against genuine McMaster .STEP solids."""
    lever = build_lever_core()
    detent = build_detent_insert()

    for label, shape_a, shape_b in [
        ("lever_vs_6338K453_bearings", lever, vendor_bearings()),
        ("lever_vs_47065T259_yoke", lever, vendor_yoke()),
        ("detent_vs_98023A114_washers", detent, vendor_detent_washers()),
    ]:
        inter = shape_a & shape_b
        vol = float(inter.volume) if inter else 0.0
        assert vol <= 0.01, f"Native B-Rep interference in {label}: {vol:.4f} mm^3"

    pillars = vendor_pillars()
    pins = vendor_spring_pins()
    for ang in (-13.40, 13.40):
        lever_rot = lever.moved(pivot_rotation(ang))
        for label, static_s in [("5537T951_pillars", pillars), ("91259A617_pins", pins)]:
            inter = lever_rot & static_s
            vol = float(inter.volume) if inter else 0.0
            assert vol <= 0.01, f"Native B-Rep ROM interference lever x {label} at {ang:+.2f}°: {vol:.4f} mm^3"


def test_build123d_kinematic_joints_and_local_origins(built_base_parts: dict[str, bd.Solid]) -> None:
    """Verify RigidJoint & RevoluteJoint mates position local-origin parts identically to world-frame poses."""
    core = built_base_parts["base_core"]
    elec = built_base_parts["base_electronics"]

    # 1. Local-origin lever (Z=0 at pivot) + local-origin knob (Z=0 at knob base) mated via RevoluteJoint + RigidJoint
    lever_local = build_lever_core(local=True)
    knob_local = build_knob(local=True)
    assert abs(knob_local.bounding_box().min.Z) < 1e-4, "Local knob must start at Z=0"

    core.joints["main_pivot"].attach(lever_local.joints["pivot"], angle=-13.40)
    lever_local.joints["upper_coupling_seat"].attach(knob_local.joints["coupling_seat"])

    expected_lever = build_lever_core(local=False).moved(pivot_rotation(13.40))
    expected_knob = build_knob(local=False).moved(pivot_rotation(13.40))
    for label, got, exp in [("lever@+13.4°", lever_local, expected_lever), ("knob@+13.4°", knob_local, expected_knob)]:
        gbb, ebb = got.bounding_box(), exp.bounding_box()
        assert abs(gbb.min.X - ebb.min.X) <= 1e-3 and abs(gbb.max.X - ebb.max.X) <= 1e-3, f"{label} X mismatch"
        assert abs(gbb.min.Y - ebb.min.Y) <= 1e-3 and abs(gbb.max.Y - ebb.max.Y) <= 1e-3, f"{label} Y mismatch"
        assert abs(gbb.min.Z - ebb.min.Z) <= 1e-3 and abs(gbb.max.Z - ebb.max.Z) <= 1e-3, f"{label} Z mismatch"

    # 2. Clamshell halves mate closed (0 deg) and hinge cleanly open (90 deg) via RevoluteJoints
    case_r = build_case_rear(local=True)
    case_f = build_case_front(local=True)
    core.joints["rear_hinge"].attach(case_r.joints["hinge"], angle=0.0)
    elec.joints["front_hinge"].attach(case_f.joints["hinge"], angle=0.0)
    for label, got, exp in [("case_rear@0°", case_r, build_case_rear()), ("case_front@0°", case_f, build_case_front())]:
        gbb, ebb = got.bounding_box(), exp.bounding_box()
        assert abs(gbb.min.Y - ebb.min.Y) <= 1e-3 and abs(gbb.max.Z - ebb.max.Z) <= 1e-3, f"{label} closed mismatch"

    # Swing front clamshell 90 deg open and verify zero B-Rep interference with base_electronics
    elec.joints["front_hinge"].attach(case_f.joints["hinge"], angle=-90.0)
    inter = case_f & elec
    vol = float(inter.volume) if inter else 0.0
    assert vol <= 0.01, f"case_front@90° open interferes with base_electronics: {vol:.4f} mm^3"


def test_build123d_minimum_running_clearances() -> None:
    """SolidWorks-style BRepExtrema minimum-clearance floors on critical moving & USB interfaces."""
    lever = build_lever_core()
    pillars = vendor_pillars()
    assert min_brep_distance_mm(lever, pillars) >= 3.50, "lever_core cheek clearance to 5537T951 plates shrunk below 3.50 mm"
    assert min_brep_distance_mm(vendor_bearings(), pillars) >= 2.20, "bronze bushing flange clearance to 5537T951 plates below 2.20 mm"
    assert min_brep_distance_mm(build_case_front(), vendor_pico()) >= 2.50, "case_front clearance to genuine Pico-R3 STEP below 2.50 mm"

"""Anisotropic FDM CF-PLA Z-layer delamination and cyclic fatigue (Goodman / S-N) audit.

Uses real 3D stress tensors from the HEX8 (`cad.fea_solver`) and TET4 (`cad.b123d.fea_tet`)
solvers mapped into each part's actual print-bed orientation, plus analytical Wahl/Goodman
and coil-bind verification for the Chrome-Silicon return die springs (`9573K32`, `9584K32`).
"""
from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import tempfile

import numpy as np

from cad.b123d import params as P
from cad.fea_solver import FEAResult, build_voxel_mesh, hex8_stiffness, solve_hex8_fea, voxelize_stl

REPO_ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = REPO_ROOT / "cad"

# Auto-derive print-bed layer-stacking (+Z_print) unit normal for all 11 printed parts from PRINT_SPECS!
_ORIENT_TO_NORMAL = {"upright": (0.0, 0.0, 1.0), "flip_x_180": (0.0, 0.0, -1.0), "rot_y_neg90": (1.0, 0.0, 0.0), "rot_y_pos90": (-1.0, 0.0, 0.0), "rot_x_pos90": (0.0, 1.0, 0.0)}


def _build_print_normals() -> dict[str, tuple[float, float, float]]:
    from cad.dfam_overhang_audit import PRINT_SPECS
    return {k[:-4]: _ORIENT_TO_NORMAL[v.orientation] for k, v in PRINT_SPECS.items()}


PRINT_BUILD_NORMALS: dict[str, tuple[float, float, float]] = _build_print_normals()


@dataclass(frozen=True)
class CFPlaOrthotropicMaterial:
    """Orthotropic FDM CF-PLA strength & S-N fatigue properties (MPa)."""

    e_mpa: float = float(P.CF_PLA_MAT["E"])
    nu: float = float(P.CF_PLA_MAT["nu"])
    xt_mpa: float = float(P.CF_PLA_MAT["sy"])  # 50.0 MPa in-plane tensile
    xc_mpa: float = 70.0
    zt_mpa: float = 20.0                       # Z-axis interlayer tensile
    zc_mpa: float = 60.0
    s12_mpa: float = 28.0
    s_ils_mpa: float = 15.0                    # interlaminar shear (XZ / YZ)
    endurance_ratio: float = 0.35              # S_e / S_ut at N_e = 10^6 cycles
    n_endurance: float = 1.0e6
    n_low_cycle: float = 1.0e3

    @property
    def se_inplane_mpa(self) -> float:
        return self.endurance_ratio * self.xt_mpa

    @property
    def se_z_mpa(self) -> float:
        return self.endurance_ratio * self.zt_mpa


DEFAULT_CF_PLA = CFPlaOrthotropicMaterial()


@dataclass(frozen=True)
class AnisoAuditResult:
    """Orthotropic Z-layer delamination & 3D Tsai-Wu audit summary for a printed part."""

    part_name: str
    solver: str
    load_case: str
    build_normal: tuple[float, float, float]
    n_elements: int
    rel_residual: float
    p99_von_mises_mpa: float
    max_von_mises_mpa: float
    p99_principal_1_mpa: float
    max_principal_1_mpa: float
    p99_sigma_zz_print_mpa: float
    max_sigma_zz_print_mpa: float
    p99_tau_ils_mpa: float
    max_tau_ils_mpa: float
    sf_z_tensile_p99: float
    sf_ils_p99: float
    sf_delam_p99: float
    sf_delam_min: float
    sf_tsai_wu_p99: float
    sf_tsai_wu_min: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class PolymerFatigueResult:
    """Modified Goodman & Basquin S-N cyclic fatigue assessment for FDM CF-PLA."""

    part_name: str
    load_description: str
    load_scale: float
    stress_ratio_r: float
    sigma_vm_p99_mpa: float
    sigma_mean_mpa: float
    sigma_alt_mpa: float
    goodman_eq_rev_mpa: float
    sf_goodman_inplane: float
    sf_goodman_z_layer: float
    sf_goodman_tsai_wu: float
    estimated_cycles_inplane: float
    estimated_cycles_tsai_wu: float
    meets_1e6_target: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class DieSpringSpec:
    """Chrome-Silicon rectangular-wire compression die spring specification (STEP + catalog)."""

    sku: str
    name: str
    rate_lbf_per_in: float
    free_length_mm: float
    od_mm: float
    id_mm: float
    wire_radial_b_mm: float
    wire_axial_t_mm: float
    solid_height_mm: float
    catalog_max_deflection_pct: float
    s_ut_mpa: float = 1900.0  # ASTM A401 preset shot-peened Chrome-Silicon die-spring wire

    @property
    def rate_n_per_mm(self) -> float:
        return self.rate_lbf_per_in * 4.4482216152605 / 25.4

    @property
    def mean_diameter_mm(self) -> float:
        return 0.5 * (self.od_mm + self.id_mm)


DIE_SPRING_SPECS: tuple[DieSpringSpec, ...] = (
    DieSpringSpec("9573K32", "Blue Medium-Duty Chrome-Silicon Die Spring (GT3)", 200.0, 38.10, 18.48, 10.10, 4.19, 1.91, 22.86, 37.0),
    DieSpringSpec("9584K32", "Red Heavy-Duty Chrome-Silicon Die Spring (Rally)", 320.0, 38.10, 18.54, 10.62, 3.96, 2.36, 24.38, 30.0),
)


@dataclass(frozen=True)
class SpringFatigueResult:
    """Wahl shear stress, Modified Goodman fatigue, and coil-bind audit for a return spring."""

    sku: str
    name: str
    rate_n_per_mm: float
    neutral_height_mm: float
    min_height_mm: float
    solid_height_mm: float
    preload_mm: float
    stroke_mm: float
    min_deflection_mm: float
    max_deflection_mm: float
    pct_free_length_compressed: float
    catalog_max_deflection_pct: float
    coil_bind_margin_mm: float
    within_catalog_stroke: bool
    spring_index_c: float
    wahl_factor_kw: float
    force_min_n: float
    force_max_n: float
    tau_min_mpa: float
    tau_max_mpa: float
    tau_mean_mpa: float
    tau_alt_mpa: float
    sf_static_yield: float
    sf_goodman_fatigue: float
    estimated_cycles: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def build_print_frame_rotation(build_normal: tuple[float, float, float]) -> np.ndarray:
    """Return 3x3 orthonormal rotation R mapping part coords -> print coords with z_print = build_normal."""
    z_axis = np.asarray(build_normal, dtype=np.float64)
    norm = float(np.linalg.norm(z_axis))
    if norm <= 1e-12:
        raise ValueError(f"build_normal must be non-zero, got {build_normal}")
    z_axis /= norm
    ref = np.array([0.0, 1.0, 0.0]) if abs(z_axis[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    x_axis = np.cross(ref, z_axis)
    x_axis /= np.linalg.norm(x_axis)
    return np.vstack([x_axis, np.cross(z_axis, x_axis), z_axis])


def _voigt_to_tensors(sig_voigt: np.ndarray) -> np.ndarray:
    t = np.zeros((len(sig_voigt), 3, 3), dtype=np.float64)
    t[:, 0, 0], t[:, 1, 1], t[:, 2, 2] = sig_voigt[:, 0], sig_voigt[:, 1], sig_voigt[:, 2]
    t[:, 0, 1] = t[:, 1, 0] = sig_voigt[:, 3]
    t[:, 1, 2] = t[:, 2, 1] = sig_voigt[:, 4]
    t[:, 0, 2] = t[:, 2, 0] = sig_voigt[:, 5]
    return t


def rotate_voigt_stresses(sig_voigt: np.ndarray, rot: np.ndarray) -> np.ndarray:
    """Rotate (N, 6) Voigt stress tensors [sxx, syy, szz, txy, tyz, tzx] via R @ sigma @ R.T."""
    tp = np.einsum("ij,njk,lk->nil", rot, _voigt_to_tensors(sig_voigt), rot)
    return np.column_stack([tp[:, 0, 0], tp[:, 1, 1], tp[:, 2, 2], tp[:, 0, 1], tp[:, 1, 2], tp[:, 0, 2]])


def compute_principal_stresses(sig_voigt: np.ndarray) -> np.ndarray:
    """Compute sorted principal stresses (sigma_1 >= sigma_2 >= sigma_3) for (N, 6) Voigt stresses."""
    return np.linalg.eigvalsh(_voigt_to_tensors(sig_voigt))[:, ::-1]


def extract_hex8_stress_tensors(
    res: FEAResult, spacing: tuple[float, float, float],
    e_mpa: float = DEFAULT_CF_PLA.e_mpa, nu: float = DEFAULT_CF_PLA.nu,
) -> np.ndarray:
    """Compute exact (N_elems, 6) HEX8 centroid Cauchy stress tensors [sxx, syy, szz, txy, tyz, tzx]."""
    _, db0 = hex8_stiffness(*spacing, e_mpa, nu)
    elem_dofs = np.empty((len(res.elem_nodes), 24), dtype=np.int32)
    for a in range(8):
        elem_dofs[:, 3 * a : 3 * a + 3] = 3 * res.elem_nodes[:, a : a + 1] + np.arange(3)
    return res.disp.ravel()[elem_dofs] @ db0.T


def extract_tet4_stress_tensors(mesh_data: object, fea: object, e_mpa: float = DEFAULT_CF_PLA.e_mpa, nu: float = DEFAULT_CF_PLA.nu) -> np.ndarray:
    """Compute constant-per-TET4 (N_elems, 6) Cauchy stress tensors from a `TetFeaResult`."""
    from skfem import Basis, ElementTetP1, ElementVector, MeshTet
    from skfem.models.elasticity import lame_parameters

    mesh = MeshTet(mesh_data.points, mesh_data.tets)  # type: ignore[attr-defined]
    basis = Basis(mesh, ElementVector(ElementTetP1()))
    u = np.zeros(basis.N, dtype=np.float64)
    for axis in range(3):
        u[basis.nodal_dofs[axis]] = fea.disp_mm[:, axis]  # type: ignore[attr-defined]
    lam, mu = lame_parameters(e_mpa, nu)
    ug = basis.interpolate(u).grad[:, :, :, 0]
    eps = 0.5 * (ug + np.swapaxes(ug, 0, 1))
    tr = eps[0, 0] + eps[1, 1] + eps[2, 2]
    return np.column_stack([2 * mu * eps[0, 0] + lam * tr, 2 * mu * eps[1, 1] + lam * tr, 2 * mu * eps[2, 2] + lam * tr, 2 * mu * eps[0, 1], 2 * mu * eps[1, 2], 2 * mu * eps[2, 0]])


def evaluate_orthotropic_delamination(
    sig_part_voigt: np.ndarray, *, part_name: str, solver: str, load_case: str,
    build_normal: tuple[float, float, float], rel_residual: float, mat: CFPlaOrthotropicMaterial = DEFAULT_CF_PLA,
) -> AnisoAuditResult:
    """Evaluate print-bed Z-delamination and 3D Tsai-Wu orthotropic safety factors on stress tensors."""
    sig_p = rotate_voigt_stresses(sig_part_voigt, build_print_frame_rotation(build_normal))
    s11, s22, s33, t12, t23, t13 = (sig_p[:, i] for i in range(6))

    vm = np.sqrt(np.maximum(0.5 * ((s11 - s22) ** 2 + (s22 - s33) ** 2 + (s33 - s11) ** 2) + 3.0 * (t12**2 + t23**2 + t13**2), 0.0))
    s1_pos = np.maximum(compute_principal_stresses(sig_p)[:, 0], 0.0)
    s33_tens, tau_ils = np.maximum(s33, 0.0), np.hypot(t13, t23)
    delam_idx = np.sqrt((s33_tens / mat.zt_mpa) ** 2 + (tau_ils / mat.s_ils_mpa) ** 2)

    # Exact 3D Tsai-Wu orthotropic strength ratio R (A R^2 + B R - 1 = 0)
    f1 = 1.0 / mat.xt_mpa - 1.0 / mat.xc_mpa
    f3 = 1.0 / mat.zt_mpa - 1.0 / mat.zc_mpa
    f11 = 1.0 / (mat.xt_mpa * mat.xc_mpa)
    f33 = 1.0 / (mat.zt_mpa * mat.zc_mpa)
    f44, f66 = 1.0 / (mat.s_ils_mpa**2), 1.0 / (mat.s12_mpa**2)
    f12, f13 = -0.5 * f11, -0.5 * math.sqrt(f11 * f33)
    a_c = f11 * (s11**2 + s22**2) + f33 * s33**2 + f44 * (t23**2 + t13**2) + f66 * t12**2 + 2.0 * (f12 * s11 * s22 + f13 * (s11 + s22) * s33)
    b_c = f1 * (s11 + s22) + f3 * s33
    tw_sf = np.where(a_c > 1e-18, (-b_c + np.sqrt(np.maximum(b_c**2 + 4.0 * a_c, 0.0))) / (2.0 * np.maximum(a_c, 1e-18)), np.inf)
    tw_inv = np.where(np.isfinite(tw_sf) & (tw_sf > 0.0), 1.0 / tw_sf, 0.0)

    def _sf(lim: float, val: float) -> float:
        return round(lim / val, 3) if val > 1e-9 else float("inf")

    p99_szz, p99_ils = float(np.percentile(s33_tens, 99.0)), float(np.percentile(tau_ils, 99.0))
    return AnisoAuditResult(
        part_name, solver, load_case, build_normal, int(len(sig_part_voigt)), float(rel_residual),
        round(float(np.percentile(vm, 99.0)), 3), round(float(vm.max()), 3),
        round(float(np.percentile(s1_pos, 99.0)), 3), round(float(s1_pos.max()), 3),
        round(p99_szz, 3), round(float(s33_tens.max()), 3), round(p99_ils, 3), round(float(tau_ils.max()), 3),
        _sf(mat.zt_mpa, p99_szz), _sf(mat.s_ils_mpa, p99_ils),
        _sf(1.0, float(np.percentile(delam_idx, 99.0))), _sf(1.0, float(delam_idx.max())),
        _sf(1.0, float(np.percentile(tw_inv, 99.0))), _sf(1.0, float(tw_inv.max())),
    )


def _basquin_cycles(sigma_eq_rev: float, s_ut: float, s_e: float, n_low: float = 1e3, n_e: float = 1e6) -> float:
    if sigma_eq_rev <= 1e-9:
        return float("inf")
    b = math.log10(s_e / (0.85 * s_ut)) / math.log10(n_e / n_low)
    return float(10.0 ** max(0.0, min(math.log10(n_e) + math.log10(sigma_eq_rev / s_e) / b, 12.0)))

def evaluate_polymer_fatigue(
    aniso: AnisoAuditResult, *, load_description: str, load_scale: float,
    stress_ratio_r: float, mat: CFPlaOrthotropicMaterial = DEFAULT_CF_PLA,
) -> PolymerFatigueResult:
    """Modified Goodman & Basquin S-N fatigue evaluation from an orthotropic FEA result."""
    if not (-1.0 <= stress_ratio_r < 1.0) or load_scale <= 0.0:
        raise ValueError(f"Invalid fatigue params: R={stress_ratio_r}, load_scale={load_scale}")
    def _goodman(s_max: float, s_ut: float, s_e: float) -> tuple[float, float, float]:
        sm, sa = 0.5 * s_max * (1.0 + stress_ratio_r), 0.5 * s_max * (1.0 - stress_ratio_r)
        denom = (sa / s_e) + (max(sm, 0.0) / s_ut)
        sf = (1.0 / denom) if denom > 1e-12 else float("inf")
        eq_rev = sa / max(1.0 - max(sm, 0.0) / s_ut, 1e-6)
        return sf, eq_rev, _basquin_cycles(eq_rev, s_ut, s_e, mat.n_low_cycle, mat.n_endurance)
    vm_peak = aniso.p99_von_mises_mpa * load_scale
    sm_vm, sa_vm = 0.5 * vm_peak * (1.0 + stress_ratio_r), 0.5 * vm_peak * (1.0 - stress_ratio_r)
    sf_ip, eq_rev_ip, n_ip = _goodman(vm_peak, mat.xt_mpa, mat.se_inplane_mpa)
    sf_z, _, _ = _goodman(aniso.p99_sigma_zz_print_mpa * load_scale, mat.zt_mpa, mat.se_z_mpa)
    tw_eq = (mat.xt_mpa / aniso.sf_tsai_wu_p99) * load_scale if math.isfinite(aniso.sf_tsai_wu_p99) else 0.0
    sf_tw, _, n_tw = _goodman(tw_eq, mat.xt_mpa, mat.se_inplane_mpa)
    return PolymerFatigueResult(
        aniso.part_name, load_description, round(load_scale, 4), stress_ratio_r,
        round(vm_peak, 3), round(sm_vm, 3), round(sa_vm, 3), round(eq_rev_ip, 3),
        round(sf_ip, 3), round(sf_z, 3) if math.isfinite(sf_z) else float("inf"), round(sf_tw, 3),
        round(n_ip, 1), round(n_tw, 1), round(sf_ip, 3) >= 1.0 and round(sf_tw, 3) >= 1.0,
    )


def _solve_hex8_aniso(
    stl_name: str, spacing: tuple[float, float, float], part_name: str, load_case: str,
    build_normal: tuple[float, float, float],
    fixed_fn: Callable[[np.ndarray], np.ndarray], load_fn: Callable[[np.ndarray], np.ndarray],
) -> AnisoAuditResult:
    mask, origin = voxelize_stl(CAD_DIR / "stl" / stl_name, spacing)
    coords, elems, centers = build_voxel_mesh(mask, origin, spacing)
    fixed = np.nonzero(fixed_fn(coords))[0]
    fdofs = np.concatenate([3 * fixed, 3 * fixed + 1, 3 * fixed + 2])
    res = solve_hex8_fea(coords, elems, centers, spacing, DEFAULT_CF_PLA.e_mpa, DEFAULT_CF_PLA.nu, fdofs, load_fn(coords))
    return evaluate_orthotropic_delamination(
        extract_hex8_stress_tensors(res, spacing), part_name=part_name, solver="HEX8",
        load_case=load_case, build_normal=build_normal, rel_residual=res.rel_residual,
    )


def audit_lever_core_hex8(
    build_normal: tuple[float, float, float] = PRINT_BUILD_NORMALS["lever_core"],
    spacing: tuple[float, float, float] = (2.2, 2.2, 2.2),
) -> AnisoAuditResult:
    """Run real HEX8 FEA on `lever_core.stl` (15 lbf / 9.8 N*m shaft couple) and audit Z-delamination."""
    def _load(c: np.ndarray) -> np.ndarray:
        top = np.nonzero((c[:, 2] >= P.CPL_BOT_Z0 + 5.5) & (c[:, 2] <= P.CPL_BOT_Z0 + 10.0) & (np.hypot(c[:, 0], c[:, 1]) <= 13.5))[0]
        bot = np.nonzero((c[:, 2] >= P.CPL_BOT_Z0 - 4.0) & (c[:, 2] <= P.CPL_BOT_Z0) & (np.hypot(c[:, 0], c[:, 1]) <= 13.5))[0]
        f = np.zeros(3 * len(c))
        f[3 * top + 1], f[3 * bot + 1] = +(9800.0 / 9.5) / len(top), -(9800.0 / 9.5) / len(bot)
        return f
    return _solve_hex8_aniso(
        "lever_core.stl", spacing, "lever_core", "15 lbf race shift (9.8 N*m collar couple)", build_normal,
        lambda c: ((np.hypot(c[:, 1], c[:, 2] - P.PIVOT_Z) <= 7.8) & (np.abs(c[:, 0]) >= 8.0)) | ((c[:, 2] >= 47.5) & (c[:, 2] <= 54.5) & (np.abs(c[:, 1]) <= 22.0)),
        _load,
    )

def audit_lever_core_tet4(
    mesh_size_mm: float = 3.0, load_n: float = 66.72,
    build_normal: tuple[float, float, float] = PRINT_BUILD_NORMALS["lever_core"],
) -> AnisoAuditResult:
    """Run body-fitted TET4 FEA on build123d `lever_core` STEP (physical 15 lbf = 9.8 N*m collar couple, R=-1)."""
    import build123d as bd
    from cad.b123d.fea_tet import mesh_step_to_tet4, solve_tet4_fea
    from cad.b123d.part_lever import build_lever_core
    with tempfile.TemporaryDirectory(prefix="aniso_lever_tet4_") as tmp_dir:
        step_path = Path(tmp_dir) / "lever_core.step"
        bd.export_step(build_lever_core(), str(step_path))
        mesh_data = mesh_step_to_tet4(step_path, mesh_size_mm=mesh_size_mm)
    x, y, z = mesh_data.points
    r_xy = np.hypot(x, y)
    top_n = np.nonzero((z >= P.CPL_BOT_Z0 + 5.5) & (z <= P.CPL_BOT_Z0 + 10.5) & (r_xy <= 13.5))[0]
    bot_n = np.nonzero((z >= P.CPL_BOT_Z0 - 4.0) & (z <= P.CPL_BOT_Z0 + 0.2) & (r_xy <= 13.5))[0]
    f_couple, nf = (load_n * 147.0) / 9.5, np.zeros((mesh_data.points.shape[1], 3), dtype=np.float64)
    nf[top_n, 1], nf[bot_n, 1] = f_couple / len(top_n), -f_couple / len(bot_n)
    fea = solve_tet4_fea(
        mesh_data, youngs_mpa=DEFAULT_CF_PLA.e_mpa, poisson=DEFAULT_CF_PLA.nu, yield_mpa=DEFAULT_CF_PLA.xt_mpa,
        fixed_predicate=lambda x, y, z: ((np.hypot(y, z - P.PIVOT_Z) <= 7.8) & (np.abs(x) >= 8.25)) | ((z >= 47.5) & (z <= 54.5) & (np.abs(y) <= 22.0)),
        nodal_forces_n=nf,
    )
    sig_pos = extract_tet4_stress_tensors(mesh_data, fea)
    res = evaluate_orthotropic_delamination(
        np.vstack([sig_pos, -sig_pos]), part_name="lever_core", solver="TET4",
        load_case=f"15 lbf ({load_n * 0.147:.1f} N*m) collar couple (R=-1)", build_normal=build_normal, rel_residual=fea.rel_residual,
    )
    return AnisoAuditResult(**{**asdict(res), "n_elements": int(len(sig_pos))})


def audit_base_core_hex8(
    build_normal: tuple[float, float, float] = PRINT_BUILD_NORMALS["base_core"],
    spacing: tuple[float, float, float] = (2.8, 2.8, 2.4),
) -> AnisoAuditResult:
    """Run real HEX8 FEA on unified `base_core.stl` (50 lbf slam + 1.5 kN M8 preload) and audit Z-delamination."""
    def _load(c: np.ndarray) -> np.ndarray:
        f_stop = 2.0 * max(0.0, (50.0 * 4.44822 * P.KNOB_ARM_MM) - 12630.0) / (P.SPR_Y + 3.40)
        stop = np.nonzero((np.hypot(c[:, 0], c[:, 1] - P.SPR_Y) <= 7.5) & (c[:, 2] >= 3.2) & (c[:, 2] <= 7.2))[0]
        spr = np.nonzero((np.hypot(c[:, 0], c[:, 1] - P.SPR_Y) <= 10.5) & (c[:, 2] >= 10.5) & (c[:, 2] <= 15.5))[0]
        m8 = np.nonzero((np.hypot(c[:, 0], c[:, 1] - P.FRONT_BOLT_Y) <= 9.5) & (c[:, 2] >= 3.5) & (c[:, 2] <= 6.0))[0]
        f = np.zeros(3 * len(c))
        f[3 * stop + 2] -= f_stop / len(stop)
        f[3 * spr + 2] -= 346.0 / len(spr)
        if len(m8) > 0:
            f[3 * m8 + 2] -= 1500.0 / len(m8)
        return f

    return _solve_hex8_aniso(
        "base_core.stl", spacing, "base_core", "50 lbf panic slam + 1.5 kN M8 well preload",
        build_normal, lambda c: (c[:, 2] <= 0.8) & (np.abs(c[:, 0]) >= 4.0), _load,
    )


def audit_detent_insert_hex8(
    build_normal: tuple[float, float, float] = PRINT_BUILD_NORMALS["detent_insert"],
    spacing: tuple[float, float, float] = (1.4, 1.4, 1.1),
) -> AnisoAuditResult:
    """Run real HEX8 FEA on `detent_insert.stl` (50 lbf ball-plunger load) and audit Z-delamination."""
    def _load(c: np.ndarray) -> np.ndarray:
        wn = np.nonzero((np.hypot(c[:, 0], c[:, 1] - 12.54) <= 6.5) & (c[:, 2] >= 2.5))[0]
        f = np.zeros(3 * len(c))
        f[3 * wn + 2], f[3 * wn + 1] = -222.4 / len(wn), 45.0 / len(wn)
        return f

    return _solve_hex8_aniso(
        "detent_insert.stl", spacing, "detent_insert", "50 lbf ball-plunger snap (222.4 N normal + 45 N shear)", build_normal,
        lambda c: (c[:, 2] <= 0.6) | ((np.abs(c[:, 1]) >= 20.0) & (c[:, 2] >= 2.0)), _load,
    )


def evaluate_return_spring(spec: DieSpringSpec, *, max_throw_deg: float = P.MAX_THROW_DEG) -> SpringFatigueResult:
    """Compute Wahl shear stress, Modified Goodman fatigue, and coil-bind margin across 0..±throw."""
    neutral_height = P.SPR_TOP0_Z - P.SPR_SEAT_Z
    preload = spec.free_length_mm - neutral_height
    theta = math.radians(max_throw_deg)
    stroke = P.SPR_Y * math.sin(theta) + (P.PIVOT_Z - P.SPR_TOP0_Z) * (1.0 - math.cos(theta))
    d_max, d_min = preload + stroke, max(0.0, preload - stroke)

    dm = spec.mean_diameter_mm
    c_idx = dm / spec.wire_radial_b_mm
    kw = (4.0 * c_idx - 1.0) / (4.0 * c_idx - 4.0) + 0.615 / c_idx
    f_min, f_max = spec.rate_n_per_mm * d_min, spec.rate_n_per_mm * d_max

    # Rectangular wire (b >= t): long-side top/bottom face has Saint-Venant peak eta_2 = 1/(3 + 1.8 t/b),
    # while inner-diameter short side experiences Wahl curvature Kw on Timoshenko ratio gamma(t/b).
    ratio = spec.wire_axial_t_mm / spec.wire_radial_b_mm
    eta_2 = 1.0 / (3.0 + 1.8 * ratio)
    gamma_short = 0.742 + 0.258 * (ratio**1.65)
    tau_per_n_top = dm / (2.0 * eta_2 * spec.wire_radial_b_mm * (spec.wire_axial_t_mm**2))
    tau_per_n = max(tau_per_n_top, kw * gamma_short * tau_per_n_top)
    tau_min, tau_max = f_min * tau_per_n, f_max * tau_per_n
    tau_mean, tau_alt = 0.5 * (tau_max + tau_min), 0.5 * (tau_max - tau_min)

    # ASTM A401 preset & shot-peened Chrome-Silicon die spring (Shigley Table 10-7 & Zimmerli)
    s_su, s_sy = 0.67 * spec.s_ut_mpa, 0.65 * spec.s_ut_mpa
    s_se = 398.0 / (1.0 - 534.0 / s_su)
    eq_rev_tau = tau_alt / max(1.0 - tau_mean / s_su, 1e-6)

    tilt_outer = (spec.od_mm / 2.0) * math.tan(theta)
    outer_d_max = d_max + tilt_outer
    outer_min_h, outer_pct_comp = spec.free_length_mm - outer_d_max, (outer_d_max / spec.free_length_mm) * 100.0
    return SpringFatigueResult(
        spec.sku, spec.name, round(spec.rate_n_per_mm, 3), round(neutral_height, 3), round(outer_min_h, 3),
        spec.solid_height_mm, round(preload, 3), round(stroke, 3), round(d_min, 3), round(d_max, 3),
        round(outer_pct_comp, 2), spec.catalog_max_deflection_pct, round(outer_min_h - spec.solid_height_mm, 3),
        outer_pct_comp <= spec.catalog_max_deflection_pct, round(c_idx, 3), round(kw, 4),
        round(f_min, 2), round(f_max, 2), round(tau_min, 2), round(tau_max, 2), round(tau_mean, 2), round(tau_alt, 2),
        round(s_sy / tau_max, 3), round(1.0 / (tau_alt / s_se + tau_mean / s_su), 3),
        round(_basquin_cycles(eq_rev_tau, s_su, s_se, n_low=1e3, n_e=1e7), 1),
    )


def evaluate_all_return_springs(max_throw_deg: float = P.MAX_THROW_DEG) -> dict[str, SpringFatigueResult]:
    return {spec.sku: evaluate_return_spring(spec, max_throw_deg=max_throw_deg) for spec in DIE_SPRING_SPECS}


def run_full_aniso_and_fatigue_audit(include_tet4: bool = False) -> dict[str, object]:
    """Run complete Z-layer delamination, CF-PLA fatigue, and return-spring fatigue audits."""
    lc, di = audit_lever_core_hex8(), audit_detent_insert_hex8()
    aniso: dict[str, object] = {
        "lever_core_hex8_flat_x": lc.to_dict(),
        "lever_core_hex8_upright_z_reference": audit_lever_core_hex8(build_normal=(0.0, 0.0, 1.0)).to_dict(),
        "base_core_hex8": audit_base_core_hex8().to_dict(),
        "detent_insert_hex8": di.to_dict(),
    }
    if include_tet4:
        aniso["lever_core_tet4_flat_x"] = audit_lever_core_tet4().to_dict()
    return {
        "anisotropic_delamination": aniso,
        "cf_pla_fatigue": {
            "lever_core_normal_8lbf_reversed": evaluate_polymer_fatigue(lc, load_description="8 lbf normal shift (R=-1)", load_scale=8.0 / 15.0, stress_ratio_r=-1.0).to_dict(),
            "lever_core_aggressive_15lbf_reversed": evaluate_polymer_fatigue(lc, load_description="15 lbf aggressive shift (R=-1)", load_scale=1.0, stress_ratio_r=-1.0).to_dict(),
            "detent_insert_normal_20lbf_pulsating": evaluate_polymer_fatigue(di, load_description="20 lbf nominal plunger (R=0)", load_scale=20.0 / 50.0, stress_ratio_r=0.0).to_dict(),
            "detent_insert_max_50lbf_pulsating": evaluate_polymer_fatigue(di, load_description="50 lbf max plunger (R=0)", load_scale=1.0, stress_ratio_r=0.0).to_dict(),
        },
        "return_springs": {sku: res.to_dict() for sku, res in evaluate_all_return_springs().items()},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Anisotropic CF-PLA Z-layer & cyclic fatigue FEA audit.")
    parser.add_argument("--tet4", action="store_true", help="Include body-fitted TET4 lever_core audit.")
    print(json.dumps(run_full_aniso_and_fatigue_audit(include_tet4=parser.parse_args(argv).tet4), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

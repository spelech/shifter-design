"""Body-fitted 3D tetrahedral (TET4) FEA solver using gmsh + scikit-fem on native build123d STEP solids."""
from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
import json
from pathlib import Path
import tempfile
from typing import Literal

import numpy as np

from cad.b123d import params as P

CF_PLA_E_MPA = float(P.CF_PLA_MAT["E"])
CF_PLA_NU = float(P.CF_PLA_MAT["nu"])
CF_PLA_YIELD_MPA = float(P.CF_PLA_MAT["sy"])

NodePredicate = Callable[[np.ndarray, np.ndarray, np.ndarray], np.ndarray]


@dataclass(frozen=True)
class TetMeshData:
    """Compact 0-indexed TET4 volume mesh extracted from gmsh."""

    points: np.ndarray  # shape (3, n_nodes), float64, mm
    tets: np.ndarray  # shape (4, n_elements), int64
    mesh_size_mm: float

    @property
    def n_nodes(self) -> int:
        return int(self.points.shape[1])

    @property
    def n_elements(self) -> int:
        return int(self.tets.shape[1])


@dataclass(frozen=True)
class TetFeaResult:
    """Linear-elastic static 3D TET4 FEA solution summary and fields."""

    n_nodes: int
    n_elements: int
    n_dofs: int
    n_fixed_nodes: int
    n_loaded_nodes: int
    disp_mm: np.ndarray  # shape (n_nodes, 3)
    disp_mag_mm: np.ndarray  # shape (n_nodes,)
    von_mises_mpa: np.ndarray  # shape (n_elements,)
    max_disp_mm: float
    max_von_mises_mpa: float
    p99_von_mises_mpa: float
    yield_mpa: float
    safety_factor: float
    rel_residual: float
    mesh_size_mm: float

    def to_summary_dict(self) -> dict[str, float | int]:
        return {
            "n_nodes": self.n_nodes, "n_elements": self.n_elements, "n_dofs": self.n_dofs,
            "n_fixed_nodes": self.n_fixed_nodes, "n_loaded_nodes": self.n_loaded_nodes,
            "mesh_size_mm": round(self.mesh_size_mm, 4), "max_disp_mm": round(self.max_disp_mm, 6),
            "max_von_mises_mpa": round(self.max_von_mises_mpa, 4),
            "p99_von_mises_mpa": round(self.p99_von_mises_mpa, 4),
            "yield_mpa": round(self.yield_mpa, 2), "safety_factor": round(self.safety_factor, 4),
            "rel_residual": self.rel_residual,
        }


@dataclass(frozen=True)
class CantileverBenchmarkResult:
    """Analytical Euler-Bernoulli vs TET4 FEA cantilever beam validation result."""

    length_mm: float
    width_mm: float
    height_mm: float
    load_n: float
    youngs_mpa: float
    poisson: float
    mesh_size_mm: float
    analytical_tip_mm: float
    fea_tip_mm: float
    rel_error_pct: float
    fea: TetFeaResult

    def to_summary_dict(self) -> dict[str, float | int]:
        return {
            "length_mm": self.length_mm, "width_mm": self.width_mm, "height_mm": self.height_mm,
            "load_n": self.load_n, "mesh_size_mm": self.mesh_size_mm,
            "analytical_tip_mm": round(self.analytical_tip_mm, 6),
            "fea_tip_mm": round(self.fea_tip_mm, 6), "rel_error_pct": round(self.rel_error_pct, 4),
            "n_nodes": self.fea.n_nodes, "n_elements": self.fea.n_elements,
            "rel_residual": self.fea.rel_residual,
        }


def mesh_step_to_tet4(step_path: str | Path, mesh_size_mm: float = 3.0, min_size_factor: float = 0.5) -> TetMeshData:
    """Mesh a B-Rep .STEP solid into a 3D TET4 mesh via headless gmsh."""
    import gmsh

    path = Path(step_path)
    if not path.is_file():
        raise FileNotFoundError(f"STEP file not found: {path}")
    if mesh_size_mm <= 0.0:
        raise ValueError(f"mesh_size_mm must be positive, got {mesh_size_mm}")

    started_here = not gmsh.isInitialized()
    if started_here:
        gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("General.Verbosity", 2)
        gmsh.model.add(path.stem)
        gmsh.model.occ.importShapes(str(path))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.CharacteristicLengthMin", float(mesh_size_mm * min_size_factor))
        gmsh.option.setNumber("Mesh.CharacteristicLengthMax", float(mesh_size_mm))
        gmsh.option.setNumber("Mesh.ElementOrder", 1)
        gmsh.model.mesh.generate(3)
        node_tags, coords_flat, _ = gmsh.model.mesh.getNodes()
        elem_types, _elem_tags, elem_node_tags = gmsh.model.mesh.getElements(3)
    finally:
        if started_here:
            gmsh.finalize()
        else:
            gmsh.model.remove()

    tet_idx = next((i for i, et in enumerate(elem_types) if int(et) == 4), None)
    if tet_idx is None:
        raise RuntimeError(f"gmsh produced no 3D TET4 elements for {path}")

    raw_coords = np.asarray(coords_flat, dtype=np.float64).reshape(-1, 3)
    raw_tets = np.asarray(elem_node_tags[tet_idx], dtype=np.int64).reshape(-1, 4)
    node_tags_arr = np.asarray(node_tags, dtype=np.int64)
    tag_to_idx = np.full(int(node_tags_arr.max()) + 1, -1, dtype=np.int64)
    tag_to_idx[node_tags_arr] = np.arange(len(node_tags_arr), dtype=np.int64)

    used_nodes, inv = np.unique(tag_to_idx[raw_tets], return_inverse=True)
    points = np.ascontiguousarray(raw_coords[used_nodes].T, dtype=np.float64)
    tets = np.ascontiguousarray(inv.reshape(-1, 4).T, dtype=np.int64)
    return TetMeshData(points=points, tets=tets, mesh_size_mm=float(mesh_size_mm))


def _assemble_surface_load(mesh: object, loaded_mask: np.ndarray, load_vector_n: tuple[float, float, float]) -> np.ndarray:
    """Exact P1 consistent nodal forces for uniform traction on selected boundary triangles."""
    bnd_facets = mesh.boundary_facets()  # type: ignore[attr-defined]
    tri_nodes = mesh.facets[:, bnd_facets]  # type: ignore[attr-defined]
    sel_facets = np.all(loaded_mask[tri_nodes], axis=0)
    if not np.any(sel_facets):
        raise ValueError("load_mode='surface' matched zero boundary facets")

    sel_tri = tri_nodes[:, sel_facets]
    pts = mesh.p  # type: ignore[attr-defined]
    areas = 0.5 * np.linalg.norm(np.cross((pts[:, sel_tri[1]] - pts[:, sel_tri[0]]).T, (pts[:, sel_tri[2]] - pts[:, sel_tri[0]]).T), axis=1)
    total_area = float(areas.sum())
    if total_area <= 0.0:
        raise ValueError("Selected boundary facets have zero total area")

    weights = np.zeros(pts.shape[1], dtype=np.float64)
    tri_share = areas / (3.0 * total_area)
    for k in range(3):
        np.add.at(weights, sel_tri[k], tri_share)
    return np.outer(weights, np.asarray(load_vector_n, dtype=np.float64))


def _compute_element_von_mises(basis: object, u: np.ndarray, lam: float, mu: float) -> np.ndarray:
    """Compute constant-per-TET4 Von Mises stress (MPa) from displacement vector u."""
    u_grad = basis.interpolate(u).grad[:, :, :, 0]  # type: ignore[attr-defined]
    eps = 0.5 * (u_grad + np.swapaxes(u_grad, 0, 1))
    tr = eps[0, 0] + eps[1, 1] + eps[2, 2]
    s00, s11, s22 = 2.0 * mu * eps[0, 0] + lam * tr, 2.0 * mu * eps[1, 1] + lam * tr, 2.0 * mu * eps[2, 2] + lam * tr
    s01, s12, s20 = 2.0 * mu * eps[0, 1], 2.0 * mu * eps[1, 2], 2.0 * mu * eps[2, 0]
    vm_sq = 0.5 * ((s00 - s11) ** 2 + (s11 - s22) ** 2 + (s22 - s00) ** 2) + 3.0 * (s01**2 + s12**2 + s20**2)
    return np.sqrt(np.maximum(vm_sq, 0.0))


def solve_tet4_fea(
    mesh_data: TetMeshData,
    *,
    youngs_mpa: float = CF_PLA_E_MPA,
    poisson: float = CF_PLA_NU,
    yield_mpa: float = CF_PLA_YIELD_MPA,
    fixed_predicate: NodePredicate,
    load_predicate: NodePredicate | None = None,
    load_vector_n: tuple[float, float, float] = (0.0, 0.0, 0.0),
    load_mode: Literal["nodal", "surface"] = "nodal",
    nodal_forces_n: np.ndarray | None = None,
) -> TetFeaResult:
    """Solve 3D linear-elastic static FEA on a TET4 mesh with scikit-fem."""
    from skfem import Basis, ElementTetP1, ElementVector, MeshTet, asm, condense, solve
    from skfem.models.elasticity import lame_parameters, linear_elasticity

    mesh = MeshTet(mesh_data.points, mesh_data.tets)
    basis = Basis(mesh, ElementVector(ElementTetP1()))
    x, y, z = mesh.p

    fixed_nodes = np.nonzero(np.asarray(fixed_predicate(x, y, z), dtype=bool))[0]
    if len(fixed_nodes) < 3:
        raise ValueError(f"Dirichlet fixed_predicate selected too few nodes ({len(fixed_nodes)})")

    f = np.zeros(basis.N, dtype=np.float64)
    n_loaded = 0
    if load_predicate is not None:
        loaded_mask = np.asarray(load_predicate(x, y, z), dtype=bool)
        loaded_nodes = np.nonzero(loaded_mask)[0]
        if len(loaded_nodes) == 0:
            raise ValueError("load_predicate selected zero nodes")
        n_loaded = int(len(loaded_nodes))
        if load_mode == "surface":
            surf_nodal = _assemble_surface_load(mesh, loaded_mask, load_vector_n)
            for axis in range(3):
                f[basis.nodal_dofs[axis]] += surf_nodal[:, axis]
        else:
            for axis in range(3):
                if load_vector_n[axis] != 0.0:
                    f[basis.nodal_dofs[axis, loaded_nodes]] += load_vector_n[axis] / len(loaded_nodes)

    if nodal_forces_n is not None:
        nf = np.asarray(nodal_forces_n, dtype=np.float64)
        if nf.shape != (mesh.nvertices, 3):
            raise ValueError(f"nodal_forces_n must have shape ({mesh.nvertices}, 3), got {nf.shape}")
        for axis in range(3):
            f[basis.nodal_dofs[axis]] += nf[:, axis]
        n_loaded = max(n_loaded, int(np.count_nonzero(np.linalg.norm(nf, axis=1) > 0.0)))
    if n_loaded == 0:
        raise ValueError("No load specified: pass load_predicate+load_vector_n or nodal_forces_n")

    lam, mu = lame_parameters(youngs_mpa, poisson)
    stiffness = asm(linear_elasticity(lam, mu), basis)
    k_cond, f_cond, x0, free_dofs = condense(stiffness, f, D=basis.get_dofs(nodes=fixed_nodes))
    u = solve(k_cond, f_cond, x=x0, I=free_dofs)

    rel_residual = float(np.linalg.norm(k_cond @ u[free_dofs] - f_cond) / max(float(np.linalg.norm(f_cond)), 1e-12))
    disp_mm = np.ascontiguousarray(u[basis.nodal_dofs].T, dtype=np.float64)
    disp_mag_mm = np.linalg.norm(disp_mm, axis=1)
    von_mises_mpa = _compute_element_von_mises(basis, u, lam, mu)
    max_vm = float(von_mises_mpa.max())
    p99_vm = float(np.percentile(von_mises_mpa, 99.0))

    return TetFeaResult(
        n_nodes=int(mesh.nvertices), n_elements=int(mesh.nelements), n_dofs=int(basis.N),
        n_fixed_nodes=int(len(fixed_nodes)), n_loaded_nodes=n_loaded,
        disp_mm=disp_mm, disp_mag_mm=disp_mag_mm, von_mises_mpa=von_mises_mpa,
        max_disp_mm=float(disp_mag_mm.max()), max_von_mises_mpa=max_vm,
        p99_von_mises_mpa=p99_vm,
        yield_mpa=float(yield_mpa),
        safety_factor=float(yield_mpa / p99_vm) if p99_vm > 0.0 else float("inf"),
        rel_residual=rel_residual, mesh_size_mm=mesh_data.mesh_size_mm,
    )


def run_cantilever_benchmark(
    length_mm: float = 80.0, width_mm: float = 12.0, height_mm: float = 12.0,
    load_n: float = 100.0, youngs_mpa: float = 69000.0, poisson: float = 0.30, mesh_size_mm: float = 1.5,
) -> CantileverBenchmarkResult:
    """Validate STEP -> gmsh -> scikit-fem TET4 solver against Euler-Bernoulli PL^3 / 3EI."""
    import build123d as bd

    beam = bd.Pos(length_mm / 2.0, 0.0, 0.0) * bd.Box(length_mm, width_mm, height_mm)
    with tempfile.TemporaryDirectory(prefix="fea_cantilever_") as tmp_dir:
        step_path = Path(tmp_dir) / "cantilever.step"
        bd.export_step(beam, str(step_path))
        mesh_data = mesh_step_to_tet4(step_path, mesh_size_mm=mesh_size_mm, min_size_factor=0.7)

    fea = solve_tet4_fea(
        mesh_data, youngs_mpa=youngs_mpa, poisson=poisson, yield_mpa=276.0,
        fixed_predicate=lambda x, _y, _z: x <= 1e-3,
        load_predicate=lambda x, _y, _z: x >= length_mm - 1e-3,
        load_vector_n=(0.0, 0.0, -load_n), load_mode="surface",
    )
    tip_nodes = np.nonzero(mesh_data.points[0] >= length_mm - 1e-3)[0]
    fea_tip_mm = abs(float(fea.disp_mm[tip_nodes, 2].mean()))
    analytical_tip_mm = (load_n * (length_mm**3)) / (3.0 * youngs_mpa * (width_mm * (height_mm**3) / 12.0))
    rel_error_pct = abs(fea_tip_mm - analytical_tip_mm) / analytical_tip_mm * 100.0

    return CantileverBenchmarkResult(
        length_mm=length_mm, width_mm=width_mm, height_mm=height_mm, load_n=load_n,
        youngs_mpa=youngs_mpa, poisson=poisson, mesh_size_mm=mesh_size_mm,
        analytical_tip_mm=analytical_tip_mm, fea_tip_mm=fea_tip_mm, rel_error_pct=rel_error_pct, fea=fea,
    )


def run_lever_core_study(
    mesh_size_mm: float = 3.0, load_n: float = 66.72,
    youngs_mpa: float = CF_PLA_E_MPA, poisson: float = CF_PLA_NU, yield_mpa: float = CF_PLA_YIELD_MPA,
    step_path: str | Path | None = None,
) -> TetFeaResult:
    """Export build_lever_core() to STEP and run physical knob-arm collar-couple TET4 FEA (15 lbf = 9.8 N*m)."""
    import build123d as bd

    from cad.b123d.part_lever import build_lever_core

    solid = build_lever_core()
    if step_path is not None:
        out_path = Path(step_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        bd.export_step(solid, str(out_path))
        mesh_data = mesh_step_to_tet4(out_path, mesh_size_mm=mesh_size_mm)
    else:
        with tempfile.TemporaryDirectory(prefix="fea_lever_core_") as tmp_dir:
            tmp_step = Path(tmp_dir) / "lever_core.step"
            bd.export_step(solid, str(tmp_step))
            mesh_data = mesh_step_to_tet4(tmp_step, mesh_size_mm=mesh_size_mm)

    # Physical 15 lbf (66.72 N) knob-arm moment (M = load_n * 147 mm = 9.8 N*m) as a 9.5 mm collar prying couple
    x, y, z = mesh_data.points
    r_xy = np.hypot(x, y)
    top_n = np.nonzero((z >= P.CPL_BOT_Z0 + 5.5) & (z <= P.CPL_BOT_Z0 + 10.5) & (r_xy <= 13.5))[0]
    bot_n = np.nonzero((z >= P.CPL_BOT_Z0 - 4.0) & (z <= P.CPL_BOT_Z0 + 0.2) & (r_xy <= 13.5))[0]
    f_couple = (load_n * 147.0) / 9.5
    nf = np.zeros((mesh_data.points.shape[1], 3), dtype=np.float64)
    nf[top_n, 1] += f_couple / len(top_n)
    nf[bot_n, 1] -= f_couple / len(bot_n)
    return solve_tet4_fea(
        mesh_data, youngs_mpa=youngs_mpa, poisson=poisson, yield_mpa=yield_mpa,
        fixed_predicate=lambda x, y, z: (
            ((np.hypot(y, z - P.PIVOT_Z) <= 7.8) & (np.abs(x) >= 8.25))
            | ((z >= 47.5) & (z <= 54.5) & (np.abs(y) <= 22.0))
        ),
        nodal_forces_n=nf,
    )


def run_case_front_study(
    mesh_size_mm: float = 2.5, load_n: float = 89.3,
    youngs_mpa: float = CF_PLA_E_MPA, poisson: float = CF_PLA_NU, yield_mpa: float = CF_PLA_YIELD_MPA,
) -> TetFeaResult:
    """Body-fitted TET4 FEA on thin-walled (2.50 mm) case_front.step under 89.3 N lateral load."""
    import build123d as bd

    from cad.b123d.part_case import build_case_front

    with tempfile.TemporaryDirectory(prefix="fea_case_front_") as tmp_dir:
        tmp_step = Path(tmp_dir) / "case_front.step"
        bd.export_step(build_case_front(), str(tmp_step))
        mesh_data = mesh_step_to_tet4(tmp_step, mesh_size_mm=mesh_size_mm)

    return solve_tet4_fea(
        mesh_data, youngs_mpa=youngs_mpa, poisson=poisson, yield_mpa=yield_mpa,
        fixed_predicate=lambda x, y, z: (
            ((z <= P.CASE_LOCK_Z + 4.0) & (np.abs(x) >= 22.0))
            | ((np.abs(y - P.CASE_LOCK_FRONT_Y) <= 7.0) & (z <= 16.0))
            | (z <= 3.5)
        ),
        load_predicate=lambda x, y, z: (np.abs(y - 18.15) <= 5.0) & (z >= 45.0) & (z <= 78.5) & (np.abs(x) >= 22.0),
        load_vector_n=(load_n, 0.0, 0.0),
        load_mode="nodal",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Body-fitted 3D TET4 FEA solver (gmsh + scikit-fem).")
    parser.add_argument("--benchmark", action="store_true", help="Run cantilever Euler-Bernoulli benchmark.")
    parser.add_argument("--lever", action="store_true", help="Run lever_core 60 N shift-slam FEA study.")
    parser.add_argument("--mesh-size", type=float, default=None, help="Override target mesh size (mm).")
    parser.add_argument("--json", action="store_true", help="Output summary results as JSON.")
    args = parser.parse_args(argv)

    run_bench = args.benchmark or not args.lever
    run_lever = args.lever or not args.benchmark
    output: dict[str, dict[str, float | int]] = {}

    if run_bench:
        bench = run_cantilever_benchmark(mesh_size_mm=args.mesh_size or 1.5)
        output["cantilever_benchmark"] = bench.to_summary_dict()
        if not args.json:
            print(
                f"[Cantilever] FEA={bench.fea_tip_mm:.5f} mm | EB={bench.analytical_tip_mm:.5f} mm "
                f"| err={bench.rel_error_pct:.2f}% | nodes={bench.fea.n_nodes} | tets={bench.fea.n_elements}"
            )

    if run_lever:
        lever = run_lever_core_study(mesh_size_mm=args.mesh_size or 3.0)
        output["lever_core_60n"] = lever.to_summary_dict()
        if not args.json:
            print(
                f"[lever_core] max_disp={lever.max_disp_mm:.4f} mm | max_vm={lever.max_von_mises_mpa:.2f} MPa "
                f"| p99_vm={lever.p99_von_mises_mpa:.2f} MPa | SF={lever.safety_factor:.2f} "
                f"| nodes={lever.n_nodes} | tets={lever.n_elements}"
            )

    if args.json:
        print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

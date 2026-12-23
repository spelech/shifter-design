"""Vectorized 3D HEX8 (8-node brick) linear-elastic Finite Element Analysis solver.

Uses exact 2x2x2 Gauss-Legendre integration of the 3D isotropic elasticity tensor D(E, nu),
matrix-free Element-by-Element Jacobi-Preconditioned Conjugate Gradient (EbE-PCG) in pure NumPy,
and ray-cast STL voxelization for direct CAD-to-FEA verification.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# Standard HEX8 local corner coordinates (xi, eta, zeta) in [-1, 1]^3
HEX8_CORNERS = np.array(
    [
        [-1, -1, -1],
        [+1, -1, -1],
        [+1, +1, -1],
        [-1, +1, -1],
        [-1, -1, +1],
        [+1, -1, +1],
        [+1, +1, +1],
        [-1, +1, +1],
    ],
    dtype=np.float64,
)


@dataclass
class FEAResult:
    """Solved 3D displacement and stress fields on a HEX8 mesh."""

    node_coords: np.ndarray      # (N_nodes, 3) mm
    elem_nodes: np.ndarray       # (N_elems, 8) int32
    elem_centers: np.ndarray     # (N_elems, 3) mm
    disp: np.ndarray             # (N_nodes, 3) mm
    von_mises: np.ndarray        # (N_elems,) MPa
    max_vm_mpa: float
    p99_vm_mpa: float
    max_disp_mm: float
    iterations: int
    rel_residual: float


def isotropic_D(E_mpa: float, nu: float) -> np.ndarray:
    """Return 6x6 3D isotropic linear-elastic constitutive matrix D (MPa)."""
    c = E_mpa / ((1.0 + nu) * (1.0 - 2.0 * nu))
    a = 1.0 - nu
    g = (1.0 - 2.0 * nu) / 2.0
    return c * np.array(
        [
            [a, nu, nu, 0, 0, 0],
            [nu, a, nu, 0, 0, 0],
            [nu, nu, a, 0, 0, 0],
            [0, 0, 0, g, 0, 0],
            [0, 0, 0, 0, g, 0],
            [0, 0, 0, 0, 0, g],
        ],
        dtype=np.float64,
    )


def hex8_B_matrix(xi: float, eta: float, zeta: float, dx: float, dy: float, dz: float) -> np.ndarray:
    """Compute 6x24 strain-displacement matrix B at natural point (xi, eta, zeta)."""
    sx, sy, sz = HEX8_CORNERS[:, 0], HEX8_CORNERS[:, 1], HEX8_CORNERS[:, 2]
    dN_dx = 0.125 * sx * (1.0 + sy * eta) * (1.0 + sz * zeta) * (2.0 / dx)
    dN_dy = 0.125 * sy * (1.0 + sx * xi) * (1.0 + sz * zeta) * (2.0 / dy)
    dN_dz = 0.125 * sz * (1.0 + sx * xi) * (1.0 + sy * eta) * (2.0 / dz)

    B = np.zeros((6, 24), dtype=np.float64)
    for a in range(8):
        col = 3 * a
        B[0, col + 0] = dN_dx[a]
        B[1, col + 1] = dN_dy[a]
        B[2, col + 2] = dN_dz[a]
        B[3, col + 0] = dN_dy[a]
        B[3, col + 1] = dN_dx[a]
        B[4, col + 1] = dN_dz[a]
        B[4, col + 2] = dN_dy[a]
        B[5, col + 0] = dN_dz[a]
        B[5, col + 2] = dN_dx[a]
    return B


def hex8_stiffness(dx: float, dy: float, dz: float, E_mpa: float, nu: float) -> tuple[np.ndarray, np.ndarray]:
    """Return exact 24x24 HEX8 stiffness matrix K_e (N/mm) and centroid stress matrix DB0."""
    D = isotropic_D(E_mpa, nu)
    gp = 1.0 / np.sqrt(3.0)
    det_j = (dx * dy * dz) / 8.0
    Ke = np.zeros((24, 24), dtype=np.float64)
    for xi in (-gp, gp):
        for eta in (-gp, gp):
            for zeta in (-gp, gp):
                B = hex8_B_matrix(xi, eta, zeta, dx, dy, dz)
                Ke += (B.T @ D @ B) * det_j
    B0 = hex8_B_matrix(0.0, 0.0, 0.0, dx, dy, dz)
    return Ke, D @ B0


def build_voxel_mesh(
    mask: np.ndarray,
    origin: tuple[float, float, float],
    spacing: tuple[float, float, float],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Convert a 3D boolean voxel occupancy array (nx, ny, nz) into a compact HEX8 mesh."""
    nx, ny, nz = mask.shape
    dx, dy, dz = spacing
    x0, y0, z0 = origin

    ix, iy, iz = np.nonzero(mask)
    n_el = len(ix)
    if n_el == 0:
        raise ValueError("Empty voxel mask")

    # Map active corner grid indices to compact node IDs
    ny1, nz1 = ny + 1, nz + 1
    offsets = np.array(
        [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]],
        dtype=np.int32,
    )
    gx = ix[:, None] + offsets[None, :, 0]
    gy = iy[:, None] + offsets[None, :, 1]
    gz = iz[:, None] + offsets[None, :, 2]
    flat_grid = (gx * ny1 + gy) * nz1 + gz

    uniq_grid, inv = np.unique(flat_grid, return_inverse=True)
    elem_nodes = inv.reshape(n_el, 8).astype(np.int32)

    uz = uniq_grid % nz1
    tmp = uniq_grid // nz1
    uy = tmp % ny1
    ux = tmp // ny1
    node_coords = np.column_stack([x0 + ux * dx, y0 + uy * dy, z0 + uz * dz]).astype(np.float64)
    elem_centers = np.column_stack([x0 + (ix + 0.5) * dx, y0 + (iy + 0.5) * dy, z0 + (iz + 0.5) * dz])
    return node_coords, elem_nodes, elem_centers


def voxelize_stl(
    stl_path: Path,
    spacing: tuple[float, float, float],
    bbox_override: tuple[tuple[float, float], tuple[float, float], tuple[float, float]] | None = None,
) -> tuple[np.ndarray, tuple[float, float, float]]:
    """Ray-cast a watertight binary STL along +Z to produce a 3D boolean voxel mask."""
    data = stl_path.read_bytes()
    tri_count = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
    arr = np.frombuffer(data, dtype=dt, count=tri_count, offset=84)
    v0, v1, v2 = arr["v0"].astype(np.float64), arr["v1"].astype(np.float64), arr["v2"].astype(np.float64)

    all_v = np.vstack([v0, v1, v2])
    if bbox_override is None:
        xmin, ymin, zmin = all_v.min(axis=0)
        xmax, ymax, zmax = all_v.max(axis=0)
    else:
        (xmin, xmax), (ymin, ymax), (zmin, zmax) = bbox_override

    dx, dy, dz = spacing
    nx = max(1, int(np.ceil((xmax - xmin) / dx)))
    ny = max(1, int(np.ceil((ymax - ymin) / dy)))
    nz = max(1, int(np.ceil((zmax - zmin) / dz)))

    # Small irrational jitter avoids rays hitting shared triangle edges
    xc = xmin + (np.arange(nx) + 0.5) * dx + 1.37e-4
    yc = ymin + (np.arange(ny) + 0.5) * dy + 2.19e-4
    zc = zmin + (np.arange(nz) + 0.5) * dz

    # Precompute 2D triangle bounding boxes in XY
    t_xmin = np.minimum(np.minimum(v0[:, 0], v1[:, 0]), v2[:, 0])
    t_xmax = np.maximum(np.maximum(v0[:, 0], v1[:, 0]), v2[:, 0])
    t_ymin = np.minimum(np.minimum(v0[:, 1], v1[:, 1]), v2[:, 1])
    t_ymax = np.maximum(np.maximum(v0[:, 1], v1[:, 1]), v2[:, 1])

    e1x, e1y, e1z = v1[:, 0] - v0[:, 0], v1[:, 1] - v0[:, 1], v1[:, 2] - v0[:, 2]
    e2x, e2y, e2z = v2[:, 0] - v0[:, 0], v2[:, 1] - v0[:, 1], v2[:, 2] - v0[:, 2]
    det = e1x * e2y - e1y * e2x
    valid_tri = np.abs(det) > 1e-10
    inv_det = np.where(valid_tri, 1.0 / np.where(valid_tri, det, 1.0), 0.0)

    mask = np.zeros((nx, ny, nz), dtype=bool)
    for ix_i, px in enumerate(xc):
        cand_x = valid_tri & (t_xmin <= px) & (t_xmax >= px)
        if not np.any(cand_x):
            continue
        for iy_i, py in enumerate(yc):
            idx = np.nonzero(cand_x & (t_ymin <= py) & (t_ymax >= py))[0]
            if len(idx) == 0:
                continue
            rx = px - v0[idx, 0]
            ry = py - v0[idx, 1]
            u = (rx * e2y[idx] - ry * e2x[idx]) * inv_det[idx]
            v = (e1x[idx] * ry - e1y[idx] * rx) * inv_det[idx]
            hit = (u >= 0.0) & (v >= 0.0) & (u + v <= 1.0)
            if not np.any(hit):
                continue
            hi = idx[hit]
            zhit = v0[hi, 2] + u[hit] * e1z[hi] + v[hit] * e2z[hi]
            # Odd-even parity rule along +Z
            inside = (np.sum(zc[:, None] < zhit[None, :], axis=1) % 2) == 1
            mask[ix_i, iy_i, :] = inside
    return mask, (float(xmin), float(ymin), float(zmin))


def solve_hex8_fea(
    node_coords: np.ndarray,
    elem_nodes: np.ndarray,
    elem_centers: np.ndarray,
    spacing: tuple[float, float, float],
    E_mpa: float,
    nu: float,
    fixed_dofs: np.ndarray,
    force_vec: np.ndarray,
    tol: float = 1e-6,
    max_iter: int = 2500,
) -> FEAResult:
    """Solve K u = F via matrix-free Jacobi-PCG and compute element von Mises stress."""
    n_nodes = len(node_coords)
    n_dof = 3 * n_nodes
    dx, dy, dz = spacing
    Ke, DB0 = hex8_stiffness(dx, dy, dz, E_mpa, nu)

    elem_dofs = np.empty((len(elem_nodes), 24), dtype=np.int32)
    for a in range(8):
        elem_dofs[:, 3 * a + 0] = 3 * elem_nodes[:, a] + 0
        elem_dofs[:, 3 * a + 1] = 3 * elem_nodes[:, a] + 1
        elem_dofs[:, 3 * a + 2] = 3 * elem_nodes[:, a] + 2
    elem_dofs_flat = elem_dofs.ravel()

    free_mask = np.ones(n_dof, dtype=bool)
    free_mask[fixed_dofs] = False

    # Assemble diagonal preconditioner M = diag(K)
    ke_diag = np.broadcast_to(np.diag(Ke), elem_dofs.shape).ravel()
    diag_k = np.bincount(elem_dofs_flat, weights=ke_diag, minlength=n_dof)
    inv_diag = np.where(free_mask & (diag_k > 0.0), 1.0 / np.where(diag_k > 0.0, diag_k, 1.0), 0.0)

    def matvec(vec: np.ndarray) -> np.ndarray:
        v_free = vec * free_mask
        y_el = v_free[elem_dofs] @ Ke.T
        out = np.bincount(elem_dofs_flat, weights=y_el.ravel(), minlength=n_dof)
        return out * free_mask

    b = force_vec * free_mask
    b_norm = float(np.linalg.norm(b))
    if b_norm == 0.0:
        raise ValueError("Force vector is zero on free DOFs")

    u = np.zeros(n_dof, dtype=np.float64)
    r = b.copy()
    z = inv_diag * r
    p = z.copy()
    rz_old = float(np.dot(r, z))
    rel_res = 1.0
    iters = 0

    for it in range(1, max_iter + 1):
        iters = it
        Ap = matvec(p)
        pAp = float(np.dot(p, Ap))
        if pAp <= 0.0:
            break
        alpha = rz_old / pAp
        u += alpha * p
        r -= alpha * Ap
        rel_res = float(np.linalg.norm(r)) / b_norm
        if rel_res < tol:
            break
        z = inv_diag * r
        rz_new = float(np.dot(r, z))
        p = z + (rz_new / rz_old) * p
        rz_old = rz_new

    if rel_res > tol:
        raise RuntimeError(f"HEX8 Jacobi-PCG failed to converge after {iters} iters (rel_res={rel_res:.3e} > tol={tol:.1e})")

    # Evaluate centroid stress tensor [sxx, syy, szz, txy, tyz, tzx] and von Mises (MPa)
    u_el = u[elem_dofs]
    sig = u_el @ DB0.T
    sxx, syy, szz = sig[:, 0], sig[:, 1], sig[:, 2]
    txy, tyz, tzx = sig[:, 3], sig[:, 4], sig[:, 5]
    vm = np.sqrt(
        0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2)
        + 3.0 * (txy ** 2 + tyz ** 2 + tzx ** 2)
    )
    disp = u.reshape(n_nodes, 3)
    disp_mag = np.linalg.norm(disp, axis=1)

    return FEAResult(
        node_coords=node_coords,
        elem_nodes=elem_nodes,
        elem_centers=elem_centers,
        disp=disp,
        von_mises=vm,
        max_vm_mpa=float(vm.max()),
        p99_vm_mpa=float(np.percentile(vm, 99.0)),
        max_disp_mm=float(disp_mag.max()),
        iterations=iters,
        rel_residual=rel_res,
    )

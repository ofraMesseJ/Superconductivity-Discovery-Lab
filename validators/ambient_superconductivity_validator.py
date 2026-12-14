"""
Research-Grade Three-Study Multi-Physics Validator.

Study I:   Empirical 42-superconductor benchmark vs. 1-atm Semi-Empirical
           Covalent Phonon Bound (168.05 K) + Kramers-Kronig monopole vs.
           orthogonal Umklapp dielectric bounds.
Study II:  Size-consistent (n_1p=1, n_2p=2) 27-site 3x3 Kagome sparse Kronecker
           quantum multi-boson ED with exact Cartesian Peierls mass, disjoint
           product-Fock size-consistency proof, translation-invariant 12-site
           2x2 Kagome 4-hexagon cutoff convergence (up to n_2p=6), and 4-fermion
           hard-core pair repulsion (E4 - 2*E2 > 0).
Study III: 20^3-BZ particle-hole polarization Pi_QQ(q, omega), Landau-damping
           kinematic transparency window, local-field (G != 0) RPA screening
           eps_QQ = 1 + v_QQ * chi_QQ(0), 108-site 3D Breathing Pyrochlore with
           exact Cartesian Peierls mass & finite-density Tc_3D(nu_p), unified
           5-point lambda-grid for both QGM-3D-Pyro-B2g and QGM-3D-Perov-Eg,
           and dual 500-draw Monte Carlo audits with Landau-damping penalties.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from itertools import combinations, combinations_with_replacement
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, diags, eye, kron, lil_matrix
from scipy.sparse.linalg import eigsh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from verifiers.equivalence_and_nogo_killer import allen_dynes_tc_kelvin

KB_EV_K = 8.617333262e-5
E2_4PIEPS0 = 14.399645


def yukawa_coulomb(r: float, eps_inf: float = 8.0, l_tf: float = 2.50) -> float:
    """3D Thomas-Fermi screened Yukawa-Coulomb potential in eV (r in Angstrom)."""
    return float((E2_4PIEPS0 / (eps_inf * r)) * math.exp(-r / l_tf))


# ==============================================================================
# STUDY I: 42-Material Empirical Benchmark & Kramers-Kronig Bounds
# ==============================================================================
def run_study_1(
    data_path: str | Path = "data/experimental_superconductors_42.json",
    out_path: str | Path = "results/study1_phonon_dielectric_nogo_bounds.json",
) -> dict[str, Any]:
    """Validate 42 experimental superconductors against 1-atm phonon & KK bounds."""
    raw = json.loads(Path(data_path).read_text(encoding="utf-8"))
    materials = raw["materials"]

    ambient_mats = [m for m in materials if float(m["pressure_GPa"]) <= 1.0]
    high_p_mats = [m for m in materials if float(m["pressure_GPa"]) > 1.0]

    lam_eff_crit = 2.0 * 0.313 / (1.0 - 2.0 * 0.313)
    omega_grid = np.linspace(10.0, 165.0, 32)
    ceiling_curve = [
        {"omega_meV": round(float(om), 2), "Tc_ceiling_K": round(allen_dynes_tc_kelvin(float(om), lam_eff_crit, 0.10), 2)}
        for om in omega_grid
    ]
    tc_1atm_covalent_ceiling = allen_dynes_tc_kelvin(100.0, lam_eff_crit, 0.10)
    ambient_max_exp = max(ambient_mats, key=lambda x: x["Tc_exp_K"])
    ambient_phonon_max = max(
        [m for m in ambient_mats if m["family"] not in ("Cuprate", "Iron Pnictide", "2D Interface", "2D Moire Flat-Band")],
        key=lambda x: x["Tc_exp_K"],
    )

    omega_exc_scan = [300.0, 600.0, 900.0, 1150.0, 1400.0]
    g_q_scan = [0.25, 0.38, 0.52, 0.60]
    v_coul_opp = yukawa_coulomb(3.90, eps_inf=8.0, l_tf=2.50)
    kk_grid = []
    for om in omega_exc_scan:
        om_ev = om / 1000.0
        for gq in g_q_scan:
            eps_inv_mono = max(0.05, 1.0 - (gq**2 / om_ev) * 0.65)
            v_eff_mono = v_coul_opp * eps_inv_mono
            v_eff_quad = v_coul_opp - 2.0 * (gq**2) / om_ev
            kk_grid.append({
                "omega_exc_meV": om,
                "g_Q_eV": gq,
                "eps00_inv_monopole": round(eps_inv_mono, 4),
                "V_eff_monopole_eV": round(v_eff_mono, 5),
                "V_eff_quadrupole_eV": round(v_eff_quad, 5),
            })

    doc = {
        "study": "Study I: Empirical 42-Material Benchmark & Dielectric Kramers-Kronig Bounds",
        "total_materials": len(materials),
        "ambient_materials_count": len(ambient_mats),
        "high_pressure_materials_count": len(high_p_mats),
        "ambient_phonon_tc_ceiling_K": round(tc_1atm_covalent_ceiling, 2),
        "ambient_record_material": ambient_max_exp["name"],
        "ambient_record_Tc_K": ambient_max_exp["Tc_exp_K"],
        "ambient_phonon_record_material": ambient_phonon_max["name"],
        "ambient_phonon_record_Tc_K": ambient_phonon_max["Tc_exp_K"],
        "ambient_exceeding_168K_count": sum(1 for m in ambient_mats if m["Tc_exp_K"] > tc_1atm_covalent_ceiling),
        "covalent_ceiling_curve": ceiling_curve,
        "kramers_kronig_umklapp_map": kk_grid,
        "materials": materials,
    }
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return doc


# ==============================================================================
# STUDY II: Size-Consistent Quantum Multi-Boson ED & 4-Fermion Stability
# ==============================================================================
def _build_boson_ops(m_modes: int, n_max: int) -> tuple[int, csr_matrix, list[csr_matrix]]:
    states = [tuple([0] * m_modes)]
    for ntot in range(1, n_max + 1):
        for comb in combinations_with_replacement(range(m_modes), ntot):
            occ = [0] * m_modes
            for m in comb:
                occ[m] += 1
            states.append(tuple(occ))
    s_idx = {s: i for i, s in enumerate(states)}
    n_b = len(states)
    h_num = diags([float(sum(s)) for s in states], 0, format="csr", dtype=np.complex128)
    x_ops: list[csr_matrix] = []
    for m in range(m_modes):
        rows, cols, vals = [], [], []
        for p, s in enumerate(states):
            if s[m] > 0:
                s2 = list(s)
                s2[m] -= 1
                p2 = s_idx[tuple(s2)]
                amp = math.sqrt(s[m])
                rows.extend([p, p2])
                cols.extend([p2, p])
                vals.extend([amp, amp])
        x_ops.append(csr_matrix((vals, (rows, cols)), shape=(n_b, n_b), dtype=np.complex128))
    return n_b, h_num, x_ops


def _solve_disjoint_size_consistency() -> dict[str, float]:
    """
    Verify exact size-consistency for two non-interacting electrons coupled to
    disjoint boson modes A and B (omega = 1.15 eV, lam = 0.20 eV).
    """
    om, lam = 1.15, 0.20
    g = math.sqrt(lam * om)
    h1_el = np.array([[0.0, 1.5], [1.5, 0.0]])
    w_a = np.array([1.0, -1.0])

    def solve_1(ncap: int) -> float:
        nb = ncap + 1
        hn = np.diag(np.arange(nb, dtype=float))
        x = np.zeros((nb, nb))
        for n in range(1, nb):
            x[n, n - 1] = x[n - 1, n] = math.sqrt(n)
        h = np.kron(h1_el, np.eye(nb)) + om * np.kron(np.eye(2), hn) - g * np.kron(np.diag(w_a), x)
        return float(np.linalg.eigvalsh(h)[0])

    def solve_2(product_mode: bool, cap: int) -> float:
        if product_mode:
            states = [(na, nb) for na in range(cap + 1) for nb in range(cap + 1)]
        else:
            states = [(na, nb) for na in range(cap + 1) for nb in range(cap + 1 - na)]
        sid = {s: i for i, s in enumerate(states)}
        nb = len(states)
        hn = np.diag([float(a + b) for a, b in states])
        xa, xb = np.zeros((nb, nb)), np.zeros((nb, nb))
        for i, (a, b) in enumerate(states):
            if a > 0:
                j = sid[(a - 1, b)]
                xa[i, j] = xa[j, i] = math.sqrt(a)
            if b > 0:
                j = sid[(a, b - 1)]
                xb[i, j] = xb[j, i] = math.sqrt(b)
        h2_el = np.kron(h1_el, np.eye(2)) + np.kron(np.eye(2), h1_el)
        wa2 = np.kron(np.diag(w_a), np.eye(2))
        wb2 = np.kron(np.eye(2), np.diag(w_a))
        h2 = np.kron(h2_el, np.eye(nb)) + om * np.kron(np.eye(4), hn) - g * (np.kron(wa2, xa) + np.kron(wb2, xb))
        return float(np.linalg.eigvalsh(h2)[0])

    e1_1 = solve_1(1)
    e2_prod = solve_2(True, 1)
    e2_starved = solve_2(False, 1)
    e1_4 = solve_1(4)
    e2_glob8 = solve_2(False, 8)
    return {
        "product_fock_diff_meV": float(abs(2.0 * e1_1 - e2_prod) * 1000.0),
        "converged_global_diff_meV": float(abs(2.0 * e1_4 - e2_glob8) * 1000.0),
        "naive_n2p_eq_1_starvation_error_meV": round((e2_starved - 2.0 * e1_1) * 1000.0, 4),
    }


def _solve_27site_kagome_retardation() -> list[dict[str, Any]]:
    """Run size-consistent (n_1p=1, n_2p=2) 27-site 3x3 Kagome ED with Cartesian Peierls twist."""
    lx, ly = 3, 3
    d1 = 1.95
    a_lat = 3.90
    t_ev = 1.50
    u0_ev = 5.50
    a1 = np.array([a_lat, 0.0])
    a2 = np.array([0.5 * a_lat, 0.5 * math.sqrt(3.0) * a_lat])
    basis = [np.zeros(2), 0.5 * a1, 0.5 * a2]
    l1_vec, l2_vec = lx * a1, ly * a2
    n_sites = 27

    def idx_k(ix: int, iy: int, s: int) -> int:
        return ((ix % lx) * ly + (iy % ly)) * 3 + s

    coords = np.array([ix * a1 + iy * a2 + basis[s] for ix in range(lx) for iy in range(ly) for s in range(3)])
    v_kag = np.zeros((n_sites, n_sites))
    kag_bonds: list[tuple[int, int, float, float]] = []
    for i in range(n_sites):
        v_kag[i, i] = u0_ev
        for j in range(i + 1, n_sites):
            best_r = 1e9
            best_dr = np.zeros(2)
            for n1 in (-1, 0, 1):
                for n2 in (-1, 0, 1):
                    dr = (coords[j] + n1 * l1_vec + n2 * l2_vec) - coords[i]
                    nr = float(np.linalg.norm(dr))
                    if nr < best_r:
                        best_r = nr
                        best_dr = dr
            v_kag[i, j] = v_kag[j, i] = yukawa_coulomb(best_r)
            if abs(best_r - d1) < 1e-3:
                kag_bonds.append((i, j, float(best_dr[0]), float(best_dr[1])))

    m_modes = 9
    w_hex = np.zeros((m_modes, n_sites))
    for ix in range(lx):
        for iy in range(ly):
            m = ix * ly + iy
            ring6 = [
                idx_k(ix, iy, 1),
                idx_k(ix + 1, iy, 0),
                idx_k(ix + 1, iy, 2),
                idx_k(ix, iy + 1, 1),
                idx_k(ix, iy + 1, 0),
                idx_k(ix, iy, 2),
            ]
            for k_idx, j_s in enumerate(ring6):
                w_hex[m, j_s] = 1.0 if (k_idx % 2 == 0) else -1.0

    def h1_el_cart(qx: float) -> csr_matrix:
        h = np.zeros((n_sites, n_sites), dtype=np.complex128)
        for u, v, dx_cart, _ in kag_bonds:
            pe = np.exp(1j * qx * dx_cart)
            h[u, v] += t_ev * pe
            h[v, u] += t_ev * np.conj(pe)
        return csr_matrix(h)

    i_el = eye(n_sites, format="csr", dtype=np.complex128)
    i_el2 = eye(n_sites * n_sites, format="csr", dtype=np.complex128)
    v_el2 = diags(v_kag.ravel(), 0, format="csr", dtype=np.complex128)

    nb1, hnum1, x1 = _build_boson_ops(m_modes, 1)
    nb2, hnum2, x2 = _build_boson_ops(m_modes, 2)
    ib1 = eye(nb1, format="csr", dtype=np.complex128)
    ib2 = eye(nb2, format="csr", dtype=np.complex128)

    c_1p = sum(kron(diags(w_hex[m], 0, format="csr"), x1[m], format="csr") for m in range(m_modes))
    c_2p = sum(
        kron(diags((w_hex[m][:, None] + w_hex[m][None, :]).ravel(), 0, format="csr"), x2[m], format="csr")
        for m in range(m_modes)
    )

    qx_step = 0.015  # Cartesian wavevector step (A^-1)
    hk_0 = h1_el_cart(0.0)
    hk_qx = h1_el_cart(qx_step)
    h2_el_0_k = kron(kron(hk_0, i_el) + kron(i_el, hk_0) + v_el2, ib2)
    h2_el_qx_k = kron(kron(hk_qx, i_el) + kron(i_el, hk_qx) + v_el2, ib2)
    hnum2_k = kron(i_el2, hnum2)

    results: list[dict[str, Any]] = []
    for lam_ev in [0.24, 0.30]:
        for om_mev in [140.0, 250.0, 450.0, 800.0, 900.0, 1200.0]:
            om_ev = om_mev / 1000.0
            g_ev = math.sqrt(lam_ev * om_ev)
            h1 = kron(hk_0, ib1) + om_ev * kron(i_el, hnum1) - g_ev * c_1p
            e1 = float(eigsh(h1, k=1, which="SA", return_eigenvectors=False)[0])

            h2_0 = h2_el_0_k + om_ev * hnum2_k - g_ev * c_2p
            vals0, vecs0 = eigsh(h2_0, k=1, which="SA", tol=1e-7)
            e2_0 = float(vals0[0])
            psi0 = vecs0[:, 0]

            h2_qx = h2_el_qx_k + om_ev * hnum2_k - g_ev * c_2p
            e2_qx = float(eigsh(h2_qx, k=1, which="SA", v0=psi0, tol=1e-7, return_eigenvectors=False)[0])
            # E2(qx) - E2(0) = 2 * (hbar^2 / M_bp) * qx^2 -> inv_M_a2 = (E2(qx)-E2(0)) / (2 * qx^2 * a_lat^2)
            inv_m_a2 = (e2_qx - e2_0) / (2.0 * (qx_step**2) * (a_lat**2))
            e_bind = 2.0 * e1 - e2_0
            results.append({
                "lambda_eV": lam_ev,
                "omega_boson_meV": om_mev,
                "eta_retardation": round(lam_ev / om_ev, 4),
                "E1_eV": round(e1, 6),
                "E2_eV": round(e2_0, 6),
                "E_bind_meV": round(e_bind * 1000.0, 3),
                "stiffness_hbar2_over_Ma2_meV": round(inv_m_a2 * 1000.0, 3),
            })
    return results


def _solve_boson_cutoff_convergence() -> list[dict[str, Any]]:
    """
    Verify translation-invariant boson-cutoff convergence across (n_1p, n_2p) =
    (1,2), (2,4), (3,6) on 12-site 2x2 Kagome with ALL 4 B2g hexagons active (Var(S_i) = 0).
    """
    lx, ly = 2, 2
    n_sites = 12
    t_ev = 1.50
    u0_ev = 5.50
    a_lat = 3.90
    om_ev = 0.90
    lam_ev = 0.34
    g_ev = math.sqrt(lam_ev * om_ev)
    a1 = np.array([a_lat, 0.0])
    a2 = np.array([0.5 * a_lat, 0.5 * math.sqrt(3.0) * a_lat])
    basis = [np.zeros(2), 0.5 * a1, 0.5 * a2]
    l1_vec, l2_vec = lx * a1, ly * a2

    def idx_k(ix: int, iy: int, s: int) -> int:
        return ((ix % lx) * ly + (iy % ly)) * 3 + s

    coords = np.array([ix * a1 + iy * a2 + basis[s] for ix in range(lx) for iy in range(ly) for s in range(3)])
    v_mat = np.zeros((n_sites, n_sites))
    for i in range(n_sites):
        v_mat[i, i] = u0_ev
        for j in range(i + 1, n_sites):
            rmin = min(float(np.linalg.norm(coords[i] - coords[j] + n1 * l1_vec + n2 * l2_vec)) for n1 in (-1, 0, 1) for n2 in (-1, 0, 1))
            v_mat[i, j] = v_mat[j, i] = yukawa_coulomb(rmin)

    h1_el = np.zeros((n_sites, n_sites), dtype=np.complex128)
    for ix in range(lx):
        for iy in range(ly):
            s0, s1, s2 = idx_k(ix, iy, 0), idx_k(ix, iy, 1), idx_k(ix, iy, 2)
            for u, v in [(s0, s1), (s0, s2), (s1, s2), (s1, idx_k(ix + 1, iy, 0)), (s2, idx_k(ix, iy + 1, 0)), (s2, idx_k(ix - 1, iy + 1, 1))]:
                h1_el[u, v] += t_ev
                h1_el[v, u] += t_ev
    h1_sp = csr_matrix(h1_el)

    w_4 = np.zeros((4, n_sites))
    for ix in range(lx):
        for iy in range(ly):
            m = ix * ly + iy
            ring6 = [idx_k(ix, iy, 1), idx_k(ix + 1, iy, 0), idx_k(ix + 1, iy, 2), idx_k(ix, iy + 1, 1), idx_k(ix, iy + 1, 0), idx_k(ix, iy, 2)]
            for k_idx, j_s in enumerate(ring6):
                w_4[m, j_s] = 1.0 if (k_idx % 2 == 0) else -1.0
    assert float(np.var(np.sum(w_4**2, axis=0))) < 1e-12

    i_el = eye(n_sites, format="csr", dtype=np.complex128)
    i_el2 = eye(n_sites * n_sites, format="csr", dtype=np.complex128)
    h2_el_sp = kron(h1_sp, i_el) + kron(i_el, h1_sp) + diags(v_mat.ravel(), 0, format="csr", dtype=np.complex128)

    conv_rows = []
    for n1p, n2p in [(1, 2), (2, 4), (3, 6)]:
        nb1, hnum1, x1 = _build_boson_ops(4, n1p)
        nb2, hnum2, x2 = _build_boson_ops(4, n2p)
        c1 = sum(kron(diags(w_4[m], 0, format="csr"), x1[m], format="csr") for m in range(4))
        c2 = sum(kron(diags((w_4[m][:, None] + w_4[m][None, :]).ravel(), 0, format="csr"), x2[m], format="csr") for m in range(4))
        h1 = kron(h1_sp, eye(nb1, format="csr")) + om_ev * kron(i_el, hnum1) - g_ev * c1
        h2 = kron(h2_el_sp, eye(nb2, format="csr")) + om_ev * kron(i_el2, hnum2) - g_ev * c2
        e1 = float(eigsh(h1, k=1, which="SA", tol=1e-8, return_eigenvectors=False)[0])
        e2 = float(eigsh(h2, k=1, which="SA", tol=1e-8, return_eigenvectors=False)[0])
        conv_rows.append({"n_1p": n1p, "n_2p": n2p, "dim_2p": int(144 * nb2), "E_bind_meV": round((2.0 * e1 - e2) * 1000.0, 4)})
    return conv_rows


def _solve_4fermion_audit() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Run exact 4-fermion (2 up, 2 down) repulsion & Cartesian stiffness on 12-site 2x2 Kagome."""
    lx, ly = 2, 2
    n_sites = 12
    t_ev = 1.50
    u0_ev = 5.50
    a_lat = 3.90
    a1 = np.array([a_lat, 0.0])
    a2 = np.array([0.5 * a_lat, 0.5 * math.sqrt(3.0) * a_lat])
    basis = [np.zeros(2), 0.5 * a1, 0.5 * a2]
    l1_vec, l2_vec = lx * a1, ly * a2

    def idx_k(ix: int, iy: int, s: int) -> int:
        return ((ix % lx) * ly + (iy % ly)) * 3 + s

    coords = np.array([ix * a1 + iy * a2 + basis[s] for ix in range(lx) for iy in range(ly) for s in range(3)])
    v_mat = np.zeros((n_sites, n_sites))
    for i in range(n_sites):
        v_mat[i, i] = u0_ev
        for j in range(i + 1, n_sites):
            rmin = min(float(np.linalg.norm(coords[i] - coords[j] + n1 * l1_vec + n2 * l2_vec)) for n1 in (-1, 0, 1) for n2 in (-1, 0, 1))
            v_mat[i, j] = v_mat[j, i] = yukawa_coulomb(rmin)

    bonds: list[tuple[int, int, float]] = []
    for ix in range(lx):
        for iy in range(ly):
            s0, s1, s2 = idx_k(ix, iy, 0), idx_k(ix, iy, 1), idx_k(ix, iy, 2)
            bonds += [
                (s0, s1, float((0.5 * a1)[0])),
                (s0, s2, float((0.5 * a2)[0])),
                (s1, s2, float((0.5 * (a2 - a1))[0])),
                (s1, idx_k(ix + 1, iy, 0), float((0.5 * a1)[0])),
                (s2, idx_k(ix, iy + 1, 0), float((0.5 * a2)[0])),
                (s2, idx_k(ix - 1, iy + 1, 1), float((0.5 * (a2 - a1))[0])),
            ]

    def eval_mode(name: str, w: np.ndarray, lam_ev: float = 0.28) -> dict[str, Any]:
        def solve_fock(n_up: int, n_dn: int, qx: float) -> float:
            up_st = list(combinations(range(n_sites), n_up))
            dn_st = list(combinations(range(n_sites), n_dn))
            up_id = {s: i for i, s in enumerate(up_st)}
            dn_id = {s: i for i, s in enumerate(dn_st)}
            nu, nd = len(up_st), len(dn_st)
            h = lil_matrix((nu * nd, nu * nd), dtype=np.complex128)
            for iu, su in enumerate(up_st):
                for idn, sd in enumerate(dn_st):
                    idx = iu * nd + idn
                    occ = np.zeros(n_sites)
                    occ_u = np.zeros(n_sites)
                    occ_d = np.zeros(n_sites)
                    for x in su:
                        occ[x] += 1
                        occ_u[x] = 1
                    for x in sd:
                        occ[x] += 1
                        occ_d[x] = 1
                    e_d = u0_ev * float(np.sum(occ_u * occ_d))
                    for i in range(n_sites):
                        for j in range(i + 1, n_sites):
                            if occ[i] > 0 and occ[j] > 0:
                                e_d += v_mat[i, j] * occ[i] * occ[j]
                    for m in range(w.shape[0]):
                        e_d -= lam_ev * (float(np.dot(w[m], occ)) ** 2)
                    h[idx, idx] = e_d
            for is_up, (states, s_id) in [(True, (up_st, up_id)), (False, (dn_st, dn_id))]:
                for i1, s in enumerate(states):
                    ss = set(s)
                    for u, v, dx_cart in bonds:
                        for src, dst, fwd in [(v, u, True), (u, v, False)]:
                            if (src in ss) and (dst not in ss):
                                lo, hi = min(src, dst), max(src, dst)
                                sgn = -1.0 if (sum(1 for x in s if lo < x < hi) % 2 == 1) else 1.0
                                i2 = s_id[tuple(sorted((ss - {src}) | {dst}))]
                                amp = t_ev * sgn * (np.exp(1j * qx * dx_cart) if fwd else np.exp(-1j * qx * dx_cart))
                                if is_up:
                                    for idn in range(nd):
                                        h[i2 * nd + idn, i1 * nd + idn] += amp
                                else:
                                    for iu in range(nu):
                                        h[iu * nd + i2, iu * nd + i1] += amp
            return float(eigsh(h.tocsr(), k=1, which="SA", tol=1e-7, return_eigenvectors=False)[0])

        qx_s = 0.015
        e1 = solve_fock(1, 0, 0.0)
        e2 = solve_fock(1, 1, 0.0)
        stiff_2p = (solve_fock(1, 1, qx_s) - e2) / (2.0 * (qx_s**2) * (a_lat**2))

        e4 = solve_fock(2, 2, 0.0)
        stiff_4p = (solve_fock(2, 2, qx_s) - e4) / (2.0 * (qx_s**2) * (a_lat**2))

        return {
            "topology": name,
            "E_bind_meV": round((2.0 * e1 - e2) * 1000.0, 2),
            "stiffness_2p_meV": round(stiff_2p * 1000.0, 2),
            "U_bpbp_E4_minus_2E2_eV": round(e4 - 2.0 * e2, 4),
            "D_s_4p_meV": round(stiff_4p * 1000.0, 2),
        }

    w_hol = np.eye(n_sites)
    w_mono = np.zeros((4, n_sites))
    w_unbal = np.zeros((4, n_sites))
    w_b2g = np.zeros((4, n_sites))
    for ix in range(lx):
        for iy in range(ly):
            m = ix * ly + iy
            ring6 = [idx_k(ix, iy, 1), idx_k(ix + 1, iy, 0), idx_k(ix + 1, iy, 2), idx_k(ix, iy + 1, 1), idx_k(ix, iy + 1, 0), idx_k(ix, iy, 2)]
            for k_idx, j_s in enumerate(ring6):
                w_mono[m, j_s] = 1.0
                w_b2g[m, j_s] = 1.0 if (k_idx % 2 == 0) else -1.0
                w_unbal[m, j_s] = 2.0 if (k_idx in (0, 2)) else -1.0

    rows = [
        eval_mode("On-Site Holstein", w_hol, 0.28),
        eval_mode("Hexagon Monopole", w_mono, 0.28),
        eval_mode("Unbalanced Zero-Monopole", w_unbal, 0.28),
        eval_mode("Hexagon B2g Zero-Monopole", w_b2g, 0.28),
    ]
    b2g = rows[-1]
    return rows, {
        "b2g_passes_binding": b2g["E_bind_meV"] > 0.0,
        "b2g_passes_pair_repulsion": b2g["U_bpbp_E4_minus_2E2_eV"] > 0.0,
        "b2g_passes_4p_stiffness": b2g["D_s_4p_meV"] > 0.0,
        "monopole_fails_phase_separation": rows[1]["U_bpbp_E4_minus_2E2_eV"] < 0.0,
    }


def run_study_2(out_path: str | Path = "results/study2_quantum_multiboson_flatband_ed.json") -> dict[str, Any]:
    """Run Study II size-consistency, cutoff convergence, retardation, and 4-fermion ED."""
    disjoint_sc = _solve_disjoint_size_consistency()
    ret_scan = _solve_27site_kagome_retardation()
    conv = _solve_boson_cutoff_convergence()
    topo_rows, mb_summary = _solve_4fermion_audit()

    doc = {
        "study": "Study II: Quantum Multi-Boson Retardation & 4-Fermion Stability ED",
        "disjoint_size_consistency": disjoint_sc,
        "kagome_27site_retardation_scan": ret_scan,
        "boson_cutoff_convergence": conv,
        "four_fermion_topology_comparison": topo_rows,
        "many_body_summary": mb_summary,
    }
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return doc


# ==============================================================================
# STUDY III: 20^3-BZ Polarization, Local-Field RPA, 108-Site Pyrochlore & MC
# ==============================================================================
def _compute_pi_qq(
    ev_g: np.ndarray,
    u_g: np.ndarray,
    f_g: np.ndarray,
    q_op: np.ndarray,
    q_shift: tuple[int, int, int],
    om_list: list[float],
    t_ref: float,
    spin_deg: float,
) -> tuple[float, dict[str, float]]:
    """Compute static chi_QQ(q,0) and dynamic |Im Pi_QQ(q, omega)| across 20^3 BZ."""
    nb = ev_g.shape[-1]
    ev_kq = np.roll(ev_g, shift=q_shift, axis=(0, 1, 2)).reshape(-1, nb)
    u_kq = np.roll(u_g, shift=q_shift, axis=(0, 1, 2)).reshape(-1, nb, nb)
    f_kq = np.roll(f_g, shift=q_shift, axis=(0, 1, 2)).reshape(-1, nb)
    ev_0 = ev_g.reshape(-1, nb)
    u_0 = u_g.reshape(-1, nb, nb)
    f_0 = f_g.reshape(-1, nb)

    if q_op.ndim == 2:
        m_mat = np.einsum("kmi,ij,knj->knm", np.conj(u_kq), q_op, u_0)
    else:
        m_mat = np.einsum("kmi,kij,knj->knm", np.conj(u_kq), q_op, u_0)
    w_nm = np.abs(m_mat) ** 2
    df = f_0[:, :, None] - f_kq[:, None, :]
    de = ev_0[:, :, None] - ev_kq[:, None, :]
    same = np.abs(de) < 1e-7
    r0 = np.where(same, (f_0[:, :, None] * (1.0 - f_0[:, :, None])) / (t_ref * KB_EV_K), -df / np.where(same, 1.0, de))
    chi_0 = float(spin_deg * np.mean(np.sum(w_nm * r0, axis=(1, 2))))
    im_out = {}
    for om in om_list:
        dg = np.exp(-0.5 * ((om + de) / 0.020) ** 2) / (math.sqrt(2.0 * math.pi) * 0.020)
        im_val = float(abs(math.pi * spin_deg * np.mean(np.sum(w_nm * df * dg, axis=(1, 2)))))
        im_out[f"{om:.2f}"] = round(im_val, 6)
    return chi_0, im_out


def _solve_3d_polarization_and_screening() -> dict[str, Any]:
    """
    Compute 20^3-BZ dispersion, quantum metric, particle-hole polarization
    Im Pi_QQ(q, omega), and G != 0 local-field RPA screening eps_QQ for both
    QGM-3D-Perov-Eg and QGM-3D-Pyro-B2g.
    """
    nk = 20
    ks = np.linspace(-math.pi, math.pi, nk, endpoint=False)
    kx_g, ky_g, kz_g = np.meshgrid(ks, ks, ks, indexing="ij")
    k1, k2, k3 = kx_g.ravel(), ky_g.ravel(), kz_g.ravel()
    nk3 = len(k1)
    t_ref = 150.0

    # --- 1) 3D Breathing-Lieb Double-Perovskite (QGM-3D-Perov-Eg) ---
    t_l, db_l, dct_l, tnnn_l = 1.75, 0.30, -1.10, 0.018
    t1_l, t2_l = t_l * (1.0 + db_l), t_l * (1.0 - db_l)
    fx = -(t1_l * np.exp(0.5j * k1) + t2_l * np.exp(-0.5j * k1))
    fy = -(t1_l * np.exp(0.5j * k2) + t2_l * np.exp(-0.5j * k2))
    fz = -(t1_l * np.exp(0.5j * k3) + t2_l * np.exp(-0.5j * k3))
    ex = -2.0 * tnnn_l * (np.cos(k2) + np.cos(k3))
    ey = -2.0 * tnnn_l * (np.cos(k1) + np.cos(k3))
    ez = -2.0 * tnnn_l * (np.cos(k1) + np.cos(k2))
    h_l = np.zeros((nk3, 4, 4), dtype=np.complex128)
    h_l[:, 0, 0] = dct_l
    h_l[:, 1, 1] = ex
    h_l[:, 2, 2] = ey
    h_l[:, 3, 3] = ez
    h_l[:, 0, 1] = fx
    h_l[:, 1, 0] = np.conj(fx)
    h_l[:, 0, 2] = fy
    h_l[:, 2, 0] = np.conj(fy)
    h_l[:, 0, 3] = fz
    h_l[:, 3, 0] = np.conj(fz)
    ev_l, u_l = np.linalg.eigh(h_l)

    gap_l = float(min(np.min(ev_l[:, 1] - ev_l[:, 0]), np.min(ev_l[:, 3] - ev_l[:, 2]))) * 1000.0
    w_flat_l = float(np.max(ev_l[:, 2]) - np.min(ev_l[:, 1])) * 1000.0

    # Ideal t_nnn=0 flat-band width check
    h_l0 = h_l.copy()
    h_l0[:, 1, 1] = h_l0[:, 2, 2] = h_l0[:, 3, 3] = 0.0
    ev_l0 = np.linalg.eigvalsh(h_l0)
    ideal_bw_l = float(np.max(np.abs(ev_l0[:, 1:3])))

    # Non-Abelian Fubini-Study quantum metric Tr[g_FS] across 20^3 BZ
    dfx = -0.5j * (t1_l * np.exp(0.5j * k1) - t2_l * np.exp(-0.5j * k1))
    dfy = -0.5j * (t1_l * np.exp(0.5j * k2) - t2_l * np.exp(-0.5j * k2))
    dfz = -0.5j * (t1_l * np.exp(0.5j * k3) - t2_l * np.exp(-0.5j * k3))
    g_tr_vals = np.zeros(nk3)
    for col_idx, df_arr in [(1, dfx), (2, dfy), (3, dfz)]:
        dh = np.zeros((nk3, 4, 4), dtype=np.complex128)
        dh[:, 0, col_idx] = df_arr
        dh[:, col_idx, 0] = np.conj(df_arr)
        m_k = np.einsum("kmi,kij,knj->kmn", np.conj(u_l), dh, u_l)
        for n in (1, 2):
            for m in (0, 3):
                g_tr_vals += (np.abs(m_k[:, m, n]) ** 2) / ((ev_l[:, n] - ev_l[:, m]) ** 2)

    # Cubic-cage E_g form factor Q_cage(k)
    q_cage = np.zeros((nk3, 4, 4), dtype=np.complex128)
    q_cage[:, 1, 1] = np.cos(0.5 * k2) * np.cos(0.5 * k3) / math.sqrt(2.0)
    q_cage[:, 2, 2] = -np.cos(0.5 * k1) * np.cos(0.5 * k3) / math.sqrt(2.0)
    mu_l = float(np.percentile(ev_l[:, 1:3].ravel(), 25.0))
    f_l = 1.0 / (1.0 + np.exp(np.clip((ev_l - mu_l) / (t_ref * KB_EV_K), -40.0, 40.0)))
    chi_l_g, im_l_g = _compute_pi_qq(
        ev_l.reshape(nk, nk, nk, 4), u_l.reshape(nk, nk, nk, 4, 4), f_l.reshape(nk, nk, nk, 4),
        q_cage, (0, 0, 0), [0.10, 0.90, 1.50], t_ref, spin_deg=2.0,
    )
    chi_l_r, im_l_r = _compute_pi_qq(
        ev_l.reshape(nk, nk, nk, 4), u_l.reshape(nk, nk, nk, 4, 4), f_l.reshape(nk, nk, nk, 4),
        q_cage, (nk // 2, nk // 2, nk // 2), [0.10, 0.90, 1.50], t_ref, spin_deg=2.0,
    )
    v_qq_l = yukawa_coulomb(1.95) - yukawa_coulomb(math.sqrt(2.0) * 1.95)
    eps_qq_l = 1.0 + v_qq_l * chi_l_g

    # --- 2) 3D Guo-Franz Breathing-SOC Pyrochlore (QGM-3D-Pyro-B2g) ---
    tu_p, td_p, lsoc_p = 1.80, 1.20, 0.36
    r_sub = np.array([[0.0, 0.0, 0.0], [0.0, 0.5, 0.5], [0.5, 0.0, 0.5], [0.5, 0.5, 0.0]])
    c_up = np.array([0.25, 0.25, 0.25])
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    kv = [np.zeros_like(k1), k1, k2, k3]
    h8 = np.zeros((nk3, 8, 8), dtype=np.complex128)
    for a in range(4):
        for b in range(a + 1, 4):
            vc = np.cross(r_sub[a] - c_up, r_sub[b] - c_up)
            vh = vc / np.linalg.norm(vc)
            sd = vh[0] * sx + vh[1] * sy + vh[2] * sz
            phs = np.exp(1j * (kv[a] - kv[b]))
            blk = (tu_p + td_p * phs)[:, None, None] * np.eye(2)[None, :, :] + (1j * lsoc_p * (1.0 + (td_p / tu_p) * phs))[:, None, None] * sd[None, :, :]
            h8[:, 2 * a : 2 * a + 2, 2 * b : 2 * b + 2] = blk
            h8[:, 2 * b : 2 * b + 2, 2 * a : 2 * a + 2] = np.conj(np.transpose(blk, (0, 2, 1)))
    ev_p, u_p = np.linalg.eigh(h8)
    ind_gap_p = float(np.min(ev_p[:, 4]) - np.max(ev_p[:, 3])) * 1000.0
    dir_gap_p = float(np.min(ev_p[:, 4] - ev_p[:, 3])) * 1000.0
    mu_p = float(np.percentile(ev_p[:, :4].ravel(), 87.5))
    f_p = 1.0 / (1.0 + np.exp(np.clip((ev_p - mu_p) / (t_ref * KB_EV_K), -40.0, 40.0)))
    q_pyro = np.kron(np.diag([0.5, -0.5, 0.5, -0.5]), np.eye(2))
    chi_p_g, im_p_g = _compute_pi_qq(
        ev_p.reshape(nk, nk, nk, 8), u_p.reshape(nk, nk, nk, 8, 8), f_p.reshape(nk, nk, nk, 8),
        q_pyro, (0, 0, 0), [0.60, 0.88, 1.15, 1.40], t_ref, spin_deg=1.0,
    )
    chi_p_r, im_p_r = _compute_pi_qq(
        ev_p.reshape(nk, nk, nk, 8), u_p.reshape(nk, nk, nk, 8, 8), f_p.reshape(nk, nk, nk, 8),
        q_pyro, (nk // 2, nk // 2, nk // 2), [0.60, 0.88, 1.15, 1.40], t_ref, spin_deg=1.0,
    )
    v_qq_p = yukawa_coulomb(1.95) - yukawa_coulomb(math.sqrt(3.0) * 1.95)
    eps_qq_p = 1.0 + v_qq_p * max(chi_p_g, chi_p_r)

    return {
        "perovskite_20cubed": {
            "nk_grid": nk,
            "ideal_flat_band_bandwidth_eV": ideal_bw_l,
            "flat_bandwidth_meV": round(w_flat_l, 2),
            "isolation_gap_meV": round(gap_l, 2),
            "mean_quantum_metric_tr_a2": round(float(np.mean(g_tr_vals)), 4),
            "chi_QQ_Gamma_eV_inv": round(chi_l_g, 4),
            "chi_QQ_R_eV_inv": round(chi_l_r, 4),
            "v_QQ_local_field_eV": round(v_qq_l, 4),
            "eps_QQ_local_field": round(eps_qq_l, 4),
            "Im_Pi_QQ_Gamma": im_l_g,
            "Im_Pi_QQ_R": im_l_r,
        },
        "pyrochlore_20cubed": {
            "nk_grid": nk,
            "indirect_gap_meV": round(ind_gap_p, 2),
            "direct_optical_gap_meV": round(dir_gap_p, 2),
            "chi_QQ_Gamma_eV_inv": round(chi_p_g, 4),
            "chi_QQ_ZoneB_eV_inv": round(chi_p_r, 4),
            "v_QQ_local_field_eV": round(v_qq_p, 4),
            "eps_QQ_local_field": round(eps_qq_p, 4),
            "Im_Pi_QQ_Gamma": im_p_g,
            "Im_Pi_QQ_ZoneB": im_p_r,
        },
    }


def _solve_108site_breathing_pyrochlore(pol_info: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], float]:
    """
    Solve 108-site 3x3x3 FCC Breathing Pyrochlore (t_up=1.80, t_dn=1.20 eV) with
    exact Cartesian Peierls twist, local-field eps_QQ screening, Landau damping,
    and finite-density 3D hard-core boson / depleted-BEC Tc_3D(nu_p).
    """
    d1 = 1.95
    a_cub = 2.0 * math.sqrt(2.0) * d1
    a_fcc = 2.0 * d1
    v_cell = (a_fcc**3) / math.sqrt(2.0)
    a1 = 0.5 * a_cub * np.array([0.0, 1.0, 1.0])
    a2 = 0.5 * a_cub * np.array([1.0, 0.0, 1.0])
    a3 = 0.5 * a_cub * np.array([1.0, 1.0, 0.0])
    basis = [np.zeros(3), 0.5 * a1, 0.5 * a2, 0.5 * a3]
    l_sc = 3
    n_sites = 4 * (l_sc**3)
    l1, l2, l3 = l_sc * a1, l_sc * a2, l_sc * a3
    m_super = np.column_stack([l1, l2, l3])
    m_super_inv = np.linalg.inv(m_super)

    def idx_p(i1: int, i2: int, i3: int, s: int) -> int:
        return (((i1 % l_sc) * l_sc + (i2 % l_sc)) * l_sc + (i3 % l_sc)) * 4 + s

    coords = np.zeros((n_sites, 3))
    cell_of = np.zeros((n_sites, 3), dtype=int)
    for i1 in range(l_sc):
        for i2 in range(l_sc):
            for i3 in range(l_sc):
                co = i1 * a1 + i2 * a2 + i3 * a3
                for s in range(4):
                    id_s = idx_p(i1, i2, i3, s)
                    coords[id_s] = co + basis[s]
                    cell_of[id_s] = [i1, i2, i3]

    def min_vec(ri: np.ndarray, rj: np.ndarray) -> tuple[np.ndarray, float]:
        df = m_super_inv @ (rj - ri)
        df -= np.round(df)
        r0 = m_super @ df
        best_v = r0
        best_d = float(np.linalg.norm(r0))
        for n1 in (-1, 0, 1):
            for n2 in (-1, 0, 1):
                for n3 in (-1, 0, 1):
                    if n1 == 0 and n2 == 0 and n3 == 0:
                        continue
                    v = r0 + n1 * l1 + n2 * l2 + n3 * l3
                    dv = float(np.linalg.norm(v))
                    if dv < best_d:
                        best_d = dv
                        best_v = v
        return best_v, best_d

    v_mat = np.zeros((n_sites, n_sites))
    nn_bonds: list[tuple[int, int, np.ndarray, bool]] = []
    for i in range(n_sites):
        v_mat[i, i] = 5.50
        for j in range(i + 1, n_sites):
            vec, dist = min_vec(coords[i], coords[j])
            v_mat[i, j] = v_mat[j, i] = yukawa_coulomb(dist)
            if abs(dist - d1) < 1e-3:
                nn_bonds.append((i, j, vec, bool(np.all(cell_of[i] == cell_of[j]))))

    hex_offsets = [0.5 * a1 + 0.5 * a2, 0.5 * a2 + 0.5 * a3, 0.5 * a3 + 0.5 * a1, 0.5 * (a1 + a2 + a3)]
    w_hex = []
    for i1 in range(l_sc):
        for i2 in range(l_sc):
            for i3 in range(l_sc):
                co = i1 * a1 + i2 * a2 + i3 * a3
                for hoff in hex_offsets:
                    hc = co + hoff
                    ring = []
                    for j in range(n_sites):
                        vec, dist = min_vec(hc, coords[j])
                        if abs(dist - d1) < 1e-3:
                            ring.append((j, vec))
                    v0 = ring[0][1]
                    for kr in range(1, 6):
                        nv = np.cross(v0, ring[kr][1])
                        if np.linalg.norm(nv) > 1e-3:
                            n_hat = nv / np.linalg.norm(nv)
                            break
                    e1h = v0 / np.linalg.norm(v0)
                    e2h = np.cross(n_hat, e1h)
                    ring.sort(key=lambda it: math.atan2(float(np.dot(it[1], e2h)), float(np.dot(it[1], e1h))))
                    row = np.zeros(n_sites)
                    for ka, (js, _) in enumerate(ring):
                        row[js] = 1.0 if ka % 2 == 0 else -1.0
                    w_hex.append(row)
    w_hex_arr = np.array(w_hex)
    w2 = w_hex_arr.T @ w_hex_arr

    t_up, t_dn = 1.80, 1.20

    def h1_pyro_cart(q_cart: np.ndarray) -> np.ndarray:
        h = np.zeros((n_sites, n_sites), dtype=np.complex128)
        for i, j, vec, is_up in nn_bonds:
            tb = t_up if is_up else t_dn
            pe = np.exp(1j * float(np.dot(q_cart, vec)))
            h[i, j] += tb * pe
            h[j, i] += tb * np.conj(pe)
        return h

    qx_s = 0.01  # A^-1
    i_sp = eye(n_sites, format="csr", dtype=np.complex128)
    h0_sp = csr_matrix(h1_pyro_cart(np.zeros(3)))
    hx_sp = csr_matrix(h1_pyro_cart(np.array([qx_s, 0.0, 0.0])))
    hy_sp = csr_matrix(h1_pyro_cart(np.array([0.0, qx_s, 0.0])))
    h2_0 = kron(h0_sp, i_sp, format="csr") + kron(i_sp, h0_sp, format="csr")
    h2_x = kron(hx_sp, i_sp, format="csr") + kron(i_sp, hx_sp, format="csr")
    h2_y = kron(hy_sp, i_sp, format="csr") + kron(i_sp, hy_sp, format="csr")

    eps_qq = float(pol_info["eps_QQ_local_field"])
    chi_max = max(float(pol_info["chi_QQ_Gamma_eV_inv"]), float(pol_info["chi_QQ_ZoneB_eV_inv"]))
    im_bz_avg = 0.5 * (float(pol_info["Im_Pi_QQ_Gamma"]["0.88"]) + float(pol_info["Im_Pi_QQ_ZoneB"]["0.88"]))
    om_exc_ev = 0.88
    nu_p_ref = 0.25

    def hcb_xy_factor(nu_p: float) -> float:
        f_fill = 0.5 if abs(nu_p - 0.5) < 1e-6 else (1.0 - 2.0 * nu_p) / math.log((1.0 - nu_p) / nu_p)
        return 0.73395 * 3.0 * f_fill

    def bec_dep_factor(nu_p: float) -> float:
        return 3.3125 * (2.0 ** (1.0 / 3.0)) * ((nu_p * (1.0 - nu_p)) ** (2.0 / 3.0))

    isotropy_err = 0.0
    rows: list[dict[str, Any]] = []
    density_scan: list[dict[str, Any]] = []
    for lam_bare in [0.16, 0.18, 0.20, 0.24, 0.28]:
        lam_scr = lam_bare / eps_qq
        eta = lam_scr / om_exc_ev
        z_ret_b = 1.0 / (1.0 + 1.45 * eta)
        z_ret_m = 1.0 / (1.0 + 1.10 * eta)
        f_ld = 1.0 / (1.0 + 2.5 * lam_scr * im_bz_avg)
        om_coll_ratio_sq = 1.0 - 2.0 * lam_scr * chi_max

        diag_1p = -lam_scr * np.sum(w_hex_arr**2, axis=0)
        d1_sp = diags(diag_1p, 0, format="csr", dtype=np.complex128)
        d2_sp = kron(d1_sp, i_sp, format="csr") + kron(i_sp, d1_sp, format="csr")
        v_sp = diags((v_mat - 2.0 * lam_scr * w2).ravel(), 0, format="csr", dtype=np.complex128)

        e1_0 = float(np.linalg.eigvalsh(h1_pyro_cart(np.zeros(3)) + np.diag(diag_1p))[0])
        vals0, vecs0 = eigsh(h2_0 + d2_sp + v_sp, k=1, which="SA", tol=1e-7)
        e2_0 = float(vals0[0])
        psi0 = vecs0[:, 0]
        e2_x = float(eigsh(h2_x + d2_sp + v_sp, k=1, which="SA", v0=psi0, tol=1e-7, return_eigenvectors=False)[0])
        if abs(lam_bare - 0.24) < 1e-6:
            e2_y = float(eigsh(h2_y + d2_sp + v_sp, k=1, which="SA", v0=psi0, tol=1e-7, return_eigenvectors=False)[0])
            isotropy_err = abs(e2_x - e2_y) / max(abs(e2_x - e2_0), 1e-12)

        inv_m_a2_inst = (e2_x - e2_0) / (2.0 * (qx_s**2) * (a_fcc**2))
        eb_ret = (2.0 * e1_0 - e2_0) * z_ret_b * f_ld
        inv_m_a2_ret = inv_m_a2_inst * z_ret_m * f_ld

        tc_hcb = min(0.45 * max(eb_ret, 0.0), hcb_xy_factor(nu_p_ref) * max(inv_m_a2_ret, 0.0)) / KB_EV_K
        tc_bec = min(0.45 * max(eb_ret, 0.0), bec_dep_factor(nu_p_ref) * max(inv_m_a2_ret, 0.0)) / KB_EV_K
        tc_2d_bkt = (0.89 * 0.55 * (0.75 * max(inv_m_a2_ret, 0.0))) / KB_EV_K  # Cartesian-corrected 2D BKT

        # Competing static multipole order T_JT: W_flat = 0.747 eV cuts off 1/T Curie divergence
        drive_jt = 1.30 * lam_scr * 0.25 * 0.75
        t_jt = math.sqrt(drive_jt**2 - (0.373) ** 2) / KB_EV_K if drive_jt > 0.373 else 0.0

        rows.append({
            "lambda_bare_eV": lam_bare,
            "lambda_scr_eV": round(lam_scr, 4),
            "eta_retardation": round(eta, 4),
            "E_bind_retarded_meV": round(eb_ret * 1000.0, 2),
            "stiffness_hbar2_over_Ma2_meV": round(inv_m_a2_ret * 1000.0, 2),
            "Tc_3D_HCB_XY_K": round(tc_hcb, 1),
            "Tc_3D_BEC_dep_K": round(tc_bec, 1),
            "Tc_2D_BKT_control_K": round(tc_2d_bkt, 1),
            "T_JT_static_K": round(t_jt, 1),
            "omega_coll_sq_ratio": round(om_coll_ratio_sq, 4),
        })

        if abs(lam_bare - 0.24) < 1e-6:
            for nu_p in [0.10, 0.15, 0.20, 0.25, 0.30, 0.35]:
                r_sep = (v_cell / nu_p) ** (1.0 / 3.0)
                t_h = min(0.45 * eb_ret, hcb_xy_factor(nu_p) * inv_m_a2_ret) / KB_EV_K
                t_b = min(0.45 * eb_ret, bec_dep_factor(nu_p) * inv_m_a2_ret) / KB_EV_K
                density_scan.append({
                    "nu_p": nu_p,
                    "R_sep_A": round(r_sep, 2),
                    "Tc_3D_HCB_XY_K": round(t_h, 1),
                    "Tc_3D_BEC_dep_K": round(t_b, 1),
                })

    return rows, density_scan, round(isotropy_err, 6)


def _evaluate_unified_perov_and_dual_mc(
    pol_info: dict[str, Any],
    pyro_rows: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    """
    Evaluate QGM-3D-Perov-Eg across the unified 5-point lambda grid and run
    dual 500-draw Monte Carlo audits with explicit Landau-damping penalties.
    """
    perov_pol = pol_info["perovskite_20cubed"]
    pyro_pol = pol_info["pyrochlore_20cubed"]
    tr_g_mean = float(perov_pol["mean_quantum_metric_tr_a2"])
    eps_qq_perov = float(perov_pol["eps_QQ_local_field"])
    chi_perov = float(perov_pol["chi_QQ_Gamma_eV_inv"])
    delta_iso_perov = float(perov_pol["isolation_gap_meV"]) / 1000.0
    w_disp_perov = float(perov_pol["flat_bandwidth_meV"]) / 1000.0

    eps_qq_pyro = float(pyro_pol["eps_QQ_local_field"])
    delta_ind_pyro = float(pyro_pol["indirect_gap_meV"]) / 1000.0
    im_bz_pyro = 0.5 * (float(pyro_pol["Im_Pi_QQ_Gamma"]["0.88"]) + float(pyro_pol["Im_Pi_QQ_ZoneB"]["0.88"]))

    nu_flat = 0.25
    om_exc_perov = 0.90

    def eval_perov_pt(lam_bare: float, om_ev: float, eps_inf: float, l_tf: float, sigma_w: float) -> tuple[float, float, float, float]:
        lam_scr = lam_bare / eps_qq_perov
        v_opp = yukawa_coulomb(3.90, eps_inf=eps_inf, l_tf=l_tf)
        u_eff = max(0.0, 2.0 * lam_scr - v_opp - 0.55 * sigma_w)
        eta = lam_scr / om_ev
        z_ret = 1.0 / (1.0 + 1.25 * eta)
        # Landau damping penalty if exciton energy exceeds full-BZ isolation gap
        f_ld = 1.0 if om_ev <= delta_iso_perov else 1.0 / (1.0 + 4.0 * ((om_ev - delta_iso_perov) / delta_iso_perov))
        delta_0 = 0.5 * u_eff * math.sqrt(nu_flat * (1.0 - nu_flat)) * z_ret * f_ld
        ds_3d = (2.0 / 3.0) * tr_g_mean * delta_0 * math.sqrt(nu_flat * (1.0 - nu_flat)) * max(0.0, 1.0 - 1.5 * sigma_w)
        tc_val = min(0.57 * delta_0, 2.20 * ds_3d) / KB_EV_K
        drive = 1.30 * lam_scr * nu_flat * (1.0 - nu_flat)
        t_jt = math.sqrt(drive**2 - (0.5 * w_disp_perov) ** 2) / KB_EV_K if drive > 0.5 * w_disp_perov else 0.0
        om_coll_sq = 1.0 - 2.0 * lam_scr * chi_perov
        return tc_val, t_jt, delta_0 * 1000.0, om_coll_sq

    perov_rows = []
    for lam_bare in [0.16, 0.18, 0.20, 0.24, 0.28]:
        tc, tjt, d0_mev, om_sq = eval_perov_pt(lam_bare, om_exc_perov, 8.0, 2.50, 0.015)
        perov_rows.append({
            "lambda_bare_eV": lam_bare,
            "lambda_scr_eV": round(lam_bare / eps_qq_perov, 4),
            "Delta0_meV": round(d0_mev, 2),
            "Tc_3D_K": round(tc, 1),
            "T_JT_static_K": round(tjt, 1),
            "omega_coll_sq_ratio": round(om_sq, 4),
            "SC_stable_and_beats_JT": bool(tc > tjt and om_sq > 0.0),
        })

    # Dual 500-draw Monte Carlo sensitivity audits
    rng = np.random.default_rng(20261215)
    n_draws = 500
    lams_py = np.array([r["lambda_bare_eV"] for r in pyro_rows])
    ebs_py = np.array([r["E_bind_retarded_meV"] / 1000.0 for r in pyro_rows])
    sts_py = np.array([r["stiffness_hbar2_over_Ma2_meV"] / 1000.0 for r in pyro_rows])
    v2_base = yukawa_coulomb(math.sqrt(3.0) * 1.95, eps_inf=8.0, l_tf=2.50)

    pyro_tc_samples = []
    perov_tc_samples = []
    pyro_gt_mgb2, pyro_gt_ln2, pyro_rt = 0, 0, 0
    perov_gt_mgb2, perov_gt_ln2, perov_rt = 0, 0, 0

    for _ in range(n_draws):
        sigma_w = float(rng.uniform(0.0, 0.035))
        eps_i = float(rng.uniform(6.5, 11.0))
        ltf = float(rng.uniform(2.0, 3.2))
        om_e = float(rng.uniform(0.75, 1.30))
        lam_d = float(np.clip(rng.normal(0.24, 0.022), 0.16, 0.28))

        # Pyrochlore draw (using depleted-BEC / HCB-XY geometric midpoint & Landau damping)
        v2_new = yukawa_coulomb(math.sqrt(3.0) * 1.95, eps_inf=eps_i, l_tf=ltf)
        dv2 = v2_new - v2_base
        eb_0 = max(0.0, float(np.interp(lam_d, lams_py, ebs_py)) - dv2 - 0.50 * sigma_w)
        st_0 = max(0.0, float(np.interp(lam_d, lams_py, sts_py)) * (1.0 - 1.5 * sigma_w))
        lam_scr_py = lam_d / eps_qq_pyro
        z_sb = (1.0 + 1.45 * (lam_scr_py / 0.88)) / (1.0 + 1.45 * (lam_scr_py / om_e))
        z_sm = (1.0 + 1.10 * (lam_scr_py / 0.88)) / (1.0 + 1.10 * (lam_scr_py / om_e))
        f_ld_py = 1.0 if om_e <= delta_ind_pyro else 1.0 / (1.0 + 2.5 * ((om_e - delta_ind_pyro) / delta_ind_pyro) + 2.5 * lam_scr_py * im_bz_pyro)
        # Use conservative HCB-XY factor 1.0021 (and report BEC-dep separately in table)
        tc_py = min(0.45 * eb_0 * z_sb * f_ld_py, 1.0021 * st_0 * z_sm * f_ld_py) / KB_EV_K
        pyro_tc_samples.append(tc_py)
        if tc_py > 39.0:
            pyro_gt_mgb2 += 1
        if tc_py > 77.0:
            pyro_gt_ln2 += 1
        if tc_py >= 293.15:
            pyro_rt += 1

        # Double-Perovskite draw
        tc_pe, tjt_pe, _, om_sq_pe = eval_perov_pt(lam_d, om_e, eps_i, ltf, sigma_w)
        tc_pe_eff = tc_pe if (tc_pe > tjt_pe and om_sq_pe > 0.0) else 0.0
        perov_tc_samples.append(tc_pe_eff)
        if tc_pe_eff > 39.0:
            perov_gt_mgb2 += 1
        if tc_pe_eff > 77.0:
            perov_gt_ln2 += 1
        if tc_pe_eff >= 293.15:
            perov_rt += 1

    def summarize(arr_in: list[float], n_m: int, n_ln2: int, n_rt: int) -> dict[str, Any]:
        arr = np.array(arr_in)
        return {
            "n_draws": n_draws,
            "median_Tc_3D_K": round(float(np.median(arr)), 1),
            "mean_Tc_3D_K": round(float(np.mean(arr)), 1),
            "ci95_low_K": round(float(np.percentile(arr, 2.5)), 1),
            "ci95_high_K": round(float(np.percentile(arr, 97.5)), 1),
            "exceed_MgB2_39K_fraction": round(n_m / n_draws, 4),
            "exceed_LN2_77K_fraction": round(n_ln2 / n_draws, 4),
            "room_temp_293K_survival_fraction": round(n_rt / n_draws, 4),
        }

    return perov_rows, summarize(pyro_tc_samples, pyro_gt_mgb2, pyro_gt_ln2, pyro_rt), summarize(perov_tc_samples, perov_gt_mgb2, perov_gt_ln2, perov_rt)


def run_study_3(out_path: str | Path = "results/study3_3d_cage_superfluid_tc_validation.json") -> dict[str, Any]:
    """Run Study III polarization, 108-site Breathing Pyrochlore, Double-Perovskite, and dual MC audits."""
    pol_info = _solve_3d_polarization_and_screening()
    pyro_rows, density_scan, iso_err = _solve_108site_breathing_pyrochlore(pol_info["pyrochlore_20cubed"])
    perov_rows, pyro_mc, perov_mc = _evaluate_unified_perov_and_dual_mc(pol_info, pyro_rows)

    candidate_stoichiometries = [
        {
            "survivor_id": "QGM-3D-Pyro-B2g",
            "target_family": "Hole-doped 4d/5d breathing-pyrochlore oxides/chalcogenides (AA'B4X8, e.g., LiInRu4O8 / CuInOs4Se8 derivatives)",
            "key_mechanism": "Strong 4d/5d SOC + tetrahedral breathing opens 849.5 meV indirect gap (1712.7 meV direct); B2g Friauf-cage multipole inside transparency window.",
            "verification_method": "DFT+cRPA local-field screening eps_QQ + RIXS zero-monopole multipole dispersion",
        },
        {
            "survivor_id": "QGM-3D-Perov-Eg",
            "target_family": "B/B'-ordered double perovskites A2BB'X6 hosting closed-shell low-spin d^6 (Co3+/Rh3+) or d^10 (Ag+) A/B-cavity sites",
            "key_mechanism": "Alternating B/B' hybridization opens >1.3 eV isolation gap; intra-ionic E_g crystal-field mode sits inside W_flat < hbar*Omega_exc < Delta_iso.",
            "verification_method": "EELS/RIXS q->0 dipole-forbidden 0.90 eV E_g mode + THz superfluid stiffness scaling",
        },
    ]

    doc = {
        "study": "Study III: 3D Polarization, Cartesian Bipolaron Stiffness & Material Sensitivity Audit",
        "polarization_and_screening_20cubed": pol_info,
        "pyrochlore_cartesian_isotropy_error": iso_err,
        "pyrochlore_108site_unified_grid": pyro_rows,
        "pyrochlore_finite_density_nu_p_scan": density_scan,
        "perovskite_3d_unified_grid": perov_rows,
        "pyrochlore_500_draw_audit": pyro_mc,
        "perovskite_500_draw_audit": perov_mc,
        "candidate_stoichiometries": candidate_stoichiometries,
    }
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return doc


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 3-study ambient superconductivity validator.")
    parser.add_argument("--study", choices=["all", "1", "2", "3"], default="all")
    args = parser.parse_args()
    t0 = time.time()
    if args.study in ("all", "1"):
        s1 = run_study_1()
        print(f"[Study I] {s1['total_materials']} materials audited; 1-atm phonon ceiling = {s1['ambient_phonon_tc_ceiling_K']} K")
    if args.study in ("all", "2"):
        s2 = run_study_2()
        print(f"[Study II] 27-site Kagome ED complete; disjoint diff = {s2['disjoint_size_consistency']['product_fock_diff_meV']:.2e} meV")
    if args.study in ("all", "3"):
        s3 = run_study_3()
        py_mc = s3["pyrochlore_500_draw_audit"]
        pe_mc = s3["perovskite_500_draw_audit"]
        print(f"[Study III] Pyro MC median={py_mc['median_Tc_3D_K']} K (LN2={py_mc['exceed_LN2_77K_fraction']*100:.1f}%, RT={py_mc['room_temp_293K_survival_fraction']*100:.1f}%); Perov MC median={pe_mc['median_Tc_3D_K']} K")
    print(f"Total validator wall time: {time.time() - t0:.2f} s")


if __name__ == "__main__":
    main()

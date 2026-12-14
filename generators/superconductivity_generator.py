"""
Ambient-Pressure Superconductivity Candidate Generator.

Enumerates 36 distinct ambient-pressure (P = 1 atm = 1e-4 GPa) candidate
mechanisms across three physical frontiers:
  - Frontier I (12 candidates): Dispersive covalent, Bond-SSH, polar Frohlich,
    and depressurized-hydride phonon mechanisms.
  - Frontier II (12 candidates): Electronic boson, plasmon, demon, polariton,
    and longitudinal/Umklapp dielectric mechanisms on dispersive bands.
  - Frontier III (12 candidates): Correlated quantum-geometric flat-band
    architectures in 2D and 3D with full Hubbard U_0 and 3D Yukawa-Coulomb
    repulsion.

Every candidate carries a canonical mathematical signature and deterministic
SHA-256 hash so the falsification engine never re-tests known dead ends.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def _canonical_hash(payload: dict[str, Any]) -> str:
    """Compute a deterministic 16-hex-char SHA-256 signature for a candidate."""
    sig_fields = {
        "frontier": payload["frontier"],
        "lattice_topology": payload["lattice_topology"],
        "dimension": payload["dimension"],
        "mediator_class": payload["mediator_class"],
        "coupling_symmetry": payload["coupling_symmetry"],
        "omega_boson_meV": round(float(payload["omega_boson_meV"]), 4),
        "lambda_eV": round(float(payload["lambda_eV"]), 5),
        "t_eV": round(float(payload["t_eV"]), 4),
        "U0_eV": round(float(payload["U0_eV"]), 4),
        "monopole_sum": round(float(payload["monopole_sum"]), 5),
        "sublattice_weight_variance": round(float(payload["sublattice_weight_variance"]), 5),
        "external_pressure_GPa": round(float(payload["external_pressure_GPa"]), 6),
    }
    blob = json.dumps(sig_fields, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def build_candidate_pool() -> list[dict[str, Any]]:
    """Construct the 36 ambient-pressure candidate superconductivity models."""
    candidates: list[dict[str, Any]] = []

    def add(item: dict[str, Any]) -> None:
        item["signature_hash"] = _canonical_hash(item)
        candidates.append(item)

    # ------------------------------------------------------------------
    # FRONTIER I: Dispersive Phonon & Depressurized Hydride Candidates (12)
    # ------------------------------------------------------------------
    f1_specs = [
        ("F1-PHON-01", "MgB2-like sp2 Sigma Covalent Network (Stable)", "3D", "honeycomb_layered", "phonon_optical", "monopole_E2g", 67.2, 0.34, 2.20, 3.20, 0.45, 0.14, 1.0, 0.0, 0.87, 1.80, 0.0001, "Covalent sigma-band E2g phonon within RPA stability (lambda_0 < 0.5)."),
        ("F1-PHON-02", "Boron-Doped Diamond sp3 Cage", "3D", "diamond_sp3", "phonon_optical", "monopole_T2g", 118.0, 0.24, 2.50, 3.80, 0.42, 0.12, 1.0, 0.0, 0.48, 0.90, 0.0001, "Stiff sp3 carbon optical mode at 1 atm with modest DOS."),
        ("F1-PHON-03", "Hypothetical 1-atm Hyper-Coupled Holstein Metal", "3D", "cubic", "phonon_optical", "monopole_onsite", 85.0, 0.72, 1.50, 4.00, 0.40, 0.12, 1.0, 0.0, 2.85, 2.00, 0.0001, "Naive Allen-Dynes extrapolation pushing bare lambda_0 = 0.72 > 0.50."),
        ("F1-PHON-04", "1-atm Super-Hard B-C-N Clathrate (Over-Softened)", "3D", "sodalite_cage", "phonon_optical", "monopole_breathing", 145.0, 0.64, 1.80, 4.20, 0.41, 0.13, 1.0, 0.0, 2.40, 1.60, 0.0001, "High-frequency covalent cage assuming lambda_0 = 0.64 without RPA softening."),
        ("F1-PHON-05", "Depressurized LaH10 Sodalite Clathrate (1 atm)", "3D", "fcc_clathrate", "phonon_optical", "monopole_H_cage", 124.0, 0.68, 1.65, 3.50, 0.38, 0.11, 1.0, 0.0, 2.68, 1.65, 0.0001, "H3S/LaH10 clathrate quenched to 1 atm without megabar PdV enthalpy."),
        ("F1-PHON-06", "Depressurized H3S Im-3m Cage (1 atm)", "3D", "bcc_hydride", "phonon_optical", "monopole_H_bond", 112.0, 0.61, 1.80, 3.60, 0.39, 0.12, 1.0, 0.0, 2.19, 1.80, 0.0001, "Sulfur hydride network stripped of 155 GPa external stabilization."),
        ("F1-PHON-07", "Ambient Lu-N-H Rocksalt Hydride Claim", "3D", "fcc_rocksalt", "phonon_optical", "monopole_H_oct", 95.0, 0.58, 1.40, 3.90, 0.40, 0.12, 1.0, 0.0, 1.95, 1.30, 0.0001, "Ambient nitrogen-doped lutetium hydride model requiring imaginary-phonon suppression."),
        ("F1-PHON-08", "1-atm CaH6 Sodality Cage (Quenched)", "3D", "bcc_clathrate", "phonon_optical", "monopole_H_cage", 115.0, 0.63, 1.50, 3.70, 0.39, 0.11, 1.0, 0.0, 2.34, 1.50, 0.0001, "Quenched alkaline-earth hydride outside 1 atm convex hull."),
        ("F1-PHON-09", "Dispersive Square Lattice Bond-SSH (Half-Filled)", "2D", "square_bipartite", "phonon_optical", "bond_ssh_monopole", 90.0, 0.48, 1.50, 5.50, 0.42, 0.14, 0.0, 0.0, 1.55, 1.20, 0.0001, "Bipartite nesting at q=(pi,pi) drives Peierls bond-order-wave insulator."),
        ("F1-PHON-10", "Dispersive 3D Cubic Bond-SSH (Strong U0)", "3D", "cubic_bipartite", "phonon_optical", "bond_ssh_monopole", 105.0, 0.44, 1.50, 5.50, 0.42, 0.14, 0.0, 0.0, 1.40, 1.50, 0.0001, "Off-diagonal SSH hopping blocked by O(t^2/U0) doublon intermediate penalty."),
        ("F1-PHON-11", "3D Polar Frohlich LO-Phonon Metal", "3D", "perovskite_dispersive", "phonon_polar_LO", "monopole_long_range", 88.0, 0.52, 1.40, 4.50, 0.42, 0.14, 1.0, 0.0, 1.65, 1.20, 0.0001, "Long-range q->0 Frohlich coupling killed by 3D Thomas-Fermi screening."),
        ("F1-PHON-12", "1-atm Carbon Nanotube / Fulleride Phonon Bundle", "3D", "fcc_fulleride", "phonon_molecular", "intramolecular_Hg", 72.0, 0.31, 0.25, 1.40, 0.35, 0.10, 1.0, 0.0, 0.89, 0.22, 0.0001, "Dynamic Jahn-Teller molecular phonon within stable regime (Tc < 40 K)."),
    ]
    for cid, name, dim, lat, med, sym, om, lam, t_ev, u0, v1, v2, mono, var, l_eff, ef, p_gpa, desc in f1_specs:
        add({
            "id": cid, "name": name, "frontier": "I_Phonon_Ceiling", "dimension": dim,
            "lattice_topology": lat, "mediator_class": med, "coupling_symmetry": sym,
            "omega_boson_meV": om, "lambda_eV": lam, "t_eV": t_ev, "U0_eV": u0,
            "V1_eV": v1, "V2_eV": v2, "monopole_sum": mono, "sublattice_weight_variance": var,
            "lambda_eff_migdal": l_eff, "E_F_eV": ef, "external_pressure_GPa": p_gpa,
            "flat_band_isolated": False, "flat_band_gap_meV": 0.0, "quantum_metric_tr_a2": 0.0,
            "description": desc,
        })

    # ------------------------------------------------------------------
    # FRONTIER II: Electronic Boson, Plasmon & Dielectric Candidates (12)
    # ------------------------------------------------------------------
    f2_specs = [
        ("F2-BOS-01", "Little 1D Organic Spine-Polarizer Exciton", "1D", "chain_polarizable", "exciton_monopole", "monopole_dipole", 1400.0, 0.28, 1.60, 4.80, 0.45, 0.15, 1.0, 0.0, 0.65, 1.20, 0.0001, "1D monopole excitonic chain killed by Mermin-Wagner & Kramers-Kronig."),
        ("F2-BOS-02", "Ginzburg 2D Metal-Semiconductor Sandwich", "2D", "bilayer_interface", "exciton_monopole", "monopole_surface", 1100.0, 0.25, 1.50, 4.50, 0.42, 0.14, 1.0, 0.0, 0.55, 1.10, 0.0001, "Monopole surface exciton fails causal longitudinal dielectric bound eps^{-1} > 0."),
        ("F2-BOS-03", "3D Isotropic Monopole Charge-Transfer Exciton", "3D", "cubic_multiband", "exciton_monopole", "monopole_A1g", 1200.0, 0.30, 1.50, 5.00, 0.42, 0.14, 1.0, 0.0, 0.70, 1.50, 0.0001, "q->0 longitudinal monopole coupling forbidden by positive compressibility."),
        ("F2-BOS-04", "3D Overscreened Negative-Dielectric Jellium", "3D", "jellium", "plasmon_longitudinal", "monopole_G0", 900.0, 0.35, 2.00, 3.50, 0.40, 0.12, 1.0, 0.0, 0.85, 2.50, 0.0001, "Assumes eps_00^{-1}(q,0) < 0, violating causal Kramers-Kronig sum rule."),
        ("F2-BOS-05", "3D Acoustic Two-Band Plasmon Mediator", "3D", "two_band_metal", "plasmon_acoustic", "monopole_outofphase", 450.0, 0.22, 1.50, 4.50, 0.40, 0.13, 0.5, 0.1, 0.48, 1.10, 0.0001, "Landau-damped acoustic plasmon on dispersive bands; weak net pairing."),
        ("F2-BOS-06", "Pines Neutral Demon-Mode Dispersive Metal", "3D", "multiband_metal", "demon_mode", "monopole_neutral", 320.0, 0.19, 1.40, 4.50, 0.40, 0.13, 0.2, 0.05, 0.38, 1.00, 0.0001, "Charge-neutral demon vanishes in coupling strength at q->0."),
        ("F2-BOS-07", "3D Magnon-Spin-Fluctuation Dispersive Cuprate", "2D", "square_cuo2", "spin_fluctuation", "d_wave_monopole", 160.0, 0.24, 0.45, 3.80, 0.42, 0.14, 0.0, 0.0, 1.45, 0.42, 0.0001, "d-wave spin fluctuation saturates near 133-150 K due to 2D phase stiffness."),
        ("F2-BOS-08", "Optical-Cavity Polariton Vacuum Condensate", "2D", "cavity_2deg", "cavity_polariton", "monopole_cavity", 800.0, 0.12, 1.50, 4.50, 0.42, 0.14, 1.0, 0.0, 0.25, 0.50, 0.0001, "Coupling per unit cell scales as 1/N_modes in macroscopic cavity volume."),
        ("F2-BOS-09", "Dispersive 3D Simple Cubic + B1g Quadrupole Exciton", "3D", "cubic_dispersive", "exciton_multipole", "quadrupole_G_umklapp", 1100.0, 0.24, 1.80, 5.50, 0.423, 0.138, 0.0, 0.0, 0.28, 3.20, 0.0001, "Passes Kramers-Kronig via G!=0 Umklapp, but low dispersive DOS caps Tc < 45 K."),
        ("F2-BOS-10", "Dispersive 2D Square + E2g Quadrupole Exciton", "2D", "square_dispersive", "exciton_multipole", "quadrupole_G_umklapp", 1100.0, 0.24, 1.80, 5.50, 0.423, 0.138, 0.0, 0.0, 0.26, 2.80, 0.0001, "Passes Kramers-Kronig, but dispersive bandwidth W=7.2 eV suppresses pairing."),
        ("F2-BOS-11", "3D Acoustic-Phonon-Assisted Exciton Hybrid", "3D", "cubic_dispersive", "hybrid_phonon_exciton", "monopole_mixed", 550.0, 0.27, 1.50, 5.00, 0.42, 0.14, 0.6, 0.0, 0.52, 1.60, 0.0001, "Monopole hybrid screened by Thomas-Fermi plasmon; Tc < 85 K."),
        ("F2-BOS-12", "3D Heavy-Fermion Kondo-Plasmon Dispersive", "3D", "kondo_lattice", "kondo_boson", "monopole_local", 180.0, 0.21, 0.30, 6.00, 0.42, 0.14, 0.5, 0.0, 0.60, 0.15, 0.0001, "Narrow Kondo scale EF ~ 0.15 eV limits Tc << 30 K."),
    ]
    for cid, name, dim, lat, med, sym, om, lam, t_ev, u0, v1, v2, mono, var, l_eff, ef, p_gpa, desc in f2_specs:
        add({
            "id": cid, "name": name, "frontier": "II_Dielectric_KramersKronig", "dimension": dim,
            "lattice_topology": lat, "mediator_class": med, "coupling_symmetry": sym,
            "omega_boson_meV": om, "lambda_eV": lam, "t_eV": t_ev, "U0_eV": u0,
            "V1_eV": v1, "V2_eV": v2, "monopole_sum": mono, "sublattice_weight_variance": var,
            "lambda_eff_migdal": l_eff, "E_F_eV": ef, "external_pressure_GPa": p_gpa,
            "flat_band_isolated": False, "flat_band_gap_meV": 0.0, "quantum_metric_tr_a2": 0.0,
            "description": desc,
        })

    # ------------------------------------------------------------------
    # FRONTIER III: Correlated Quantum-Geometric Flat-Band Architectures (12)
    # ------------------------------------------------------------------
    f3_specs = [
        ("F3-QGM-01", "2D Lieb Flat-Band + On-Site Holstein Phonon", "2D", "lieb_2d", "phonon_optical", "holstein_onsite", 120.0, 0.25, 1.50, 5.50, 0.423, 0.138, 1.0, 0.0, True, 500.0, 0.31, "On-site Hubbard U0 = 5.50 eV + Lang-Firsov collapses pairing."),
        ("F3-QGM-02", "3D Pyrochlore Flat-Band + On-Site Holstein Phonon", "3D", "pyrochlore_3d", "phonon_optical", "holstein_onsite", 120.0, 0.25, 1.50, 5.50, 0.423, 0.138, 1.0, 0.0, True, 350.0, 0.29, "Killed by on-site U0 = 5.50 eV and bipolaron localization."),
        ("F3-QGM-03", "Sawtooth Flat-Band + Single-Bond Optical SSH Phonon", "1D", "sawtooth", "phonon_optical", "bond_ssh", 120.0, 0.25, 1.50, 5.50, 0.423, 0.097, 0.0, 0.0, True, 450.0, 0.18, "Exact doublon intermediate blockade suppresses binding at U0 = 5.50 eV."),
        ("F3-QGM-04", "Mirror-Odd Incipient-Band Buckling Phonon (110 meV)", "2D", "sawtooth_bilayer", "phonon_optical", "mirror_odd_interband", 110.0, 0.25, 1.50, 5.50, 0.423, 0.138, 0.0, 0.0, True, 100.0, 0.20, "Inter-orbital U_FD = 1.20 eV + U0 prevents 110 meV buckling pairing (E_bind = -104.7 meV)."),
        ("F3-QGM-05", "Flat-Band Nearest-Neighbor Triangle Monopole Breathing", "2D", "sawtooth", "phonon_optical", "triangle_monopole", 140.0, 0.25, 1.50, 5.50, 0.423, 0.097, 3.0, 0.0, True, 450.0, 0.18, "Killed by NN Yukawa-Coulomb V1 = 0.423 eV and q->0 monopole screening."),
        ("F3-QGM-06", "Unbalanced Zero-Monopole [+1,+1,-2] Sawtooth Quadrupole", "2D", "buckled_sawtooth", "exciton_multipole", "unbalanced_quadrupole", 1100.0, 0.24, 1.50, 5.50, 0.423, 0.097, 0.0, 2.25, True, 450.0, 0.18, "Unequal squared sublattice weight w_A^2=4 != w_B^2=1 pulls 1e polaron out of flat band (E_bind = -378.9 meV)."),
        ("F3-QGM-07", "2D Kagome + Zero-Monopole B2g Hexagon Optical Phonon (140 meV)", "2D", "kagome_2d", "phonon_optical", "B2g_zero_monopole_uniform", 140.0, 0.24, 1.50, 5.50, 0.423, 0.138, 0.0, 0.0, True, 420.0, 0.24, "Passes static symmetry, but quantum retardation eta = 1.71 > 1 kills pair binding (E_bind = -25.1 meV)."),
        ("F3-QGM-08", "3D Pyrochlore + Zero-Monopole B2g Hexagon Optical Phonon (140 meV)", "3D", "pyrochlore_3d", "phonon_optical", "B2g_zero_monopole_uniform", 140.0, 0.24, 1.50, 5.50, 0.423, 0.138, 0.0, 0.0, True, 350.0, 0.29, "Killed by quantum multi-phonon retardation eta = 1.71 > 1 and Lang-Firsov stiffness collapse."),
        ("F3-QGM-09", "2D Kagome + Zero-Monopole B2g Electronic Multipole Exciton", "2D", "kagome_2d", "exciton_multipole", "B2g_zero_monopole_uniform", 1200.0, 0.26, 1.50, 5.50, 0.423, 0.138, 0.0, 0.0, True, 420.0, 0.24, "2D BKT Control Benchmark: binds pairs strongly (+32 meV), but 2D BKT vortex unbinding caps Tc_2D = 21.4-35.1 K << 3D survivors."),
        ("F3-QGM-10", "3D Pyrochlore + Monopole Cage Exciton (Unbalanced Screening)", "3D", "pyrochlore_3d", "exciton_monopole", "A1g_cage_monopole", 1100.0, 0.24, 1.50, 5.50, 0.423, 0.138, 6.0, 0.0, True, 350.0, 0.29, "Non-zero monopole sum = 6 violates Kramers-Kronig & suffers Thomas-Fermi screening."),
        ("F3-QGM-11", "QGM-3D-Pyro-B2g: Breathing-SOC 3D Pyrochlore + B2g Friauf-Hexagon Multipole", "3D", "pyrochlore_3d_breathing_soc", "exciton_multipole", "B2g_zero_monopole_uniform", 880.0, 0.24, 1.50, 5.50, 0.423, 0.138, 0.0, 0.0, True, 849.5, 0.29, "SURVIVOR 1: Hole-doped 4d/5d Breathing-SOC 3D Pyrochlore (AA'B4X8, t_up=1.80, t_dn=1.20, lam_SOC=0.36 eV) + B2g Friauf-cage multipole inside optical transparency window."),
        ("F3-QGM-12", "QGM-3D-Perov-Eg: 3D Breathing-Lieb Double-Perovskite + Eg Cage Multipole", "3D", "breathing_lieb_3d", "exciton_multipole", "Eg_zero_monopole_uniform", 900.0, 0.24, 1.75, 5.50, 0.423, 0.097, 0.0, 0.0, True, 1324.7, 0.1364, "SURVIVOR 2: B/B'-ordered 3D Breathing-Lieb A2BB'X6 (d_breath=0.30, 1324.7 meV isolation gap, Tr[g]=0.1364 a^2) + closed-shell d^6/d^10 intra-ionic Eg multipole inside transparency window."),
    ]
    for cid, name, dim, lat, med, sym, om, lam, t_ev, u0, v1, v2, mono, var, iso, gap, qm, desc in f3_specs:
        add({
            "id": cid, "name": name, "frontier": "III_Quantum_Geometric_FlatBand", "dimension": dim,
            "lattice_topology": lat, "mediator_class": med, "coupling_symmetry": sym,
            "omega_boson_meV": om, "lambda_eV": lam, "t_eV": t_ev, "U0_eV": u0,
            "V1_eV": v1, "V2_eV": v2, "monopole_sum": mono, "sublattice_weight_variance": var,
            "lambda_eff_migdal": lam * 4.0, "E_F_eV": 0.40, "external_pressure_GPa": 0.0001,
            "flat_band_isolated": iso, "flat_band_gap_meV": gap, "quantum_metric_tr_a2": qm,
            "description": desc,
        })

    return candidates


def generate_candidates(out_path: str | Path) -> dict[str, Any]:
    """Generate and persist the 36-candidate JSON artifact."""
    pool = build_candidate_pool()
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = {
        "schema_version": "1.0.0",
        "ambient_pressure_GPa": 0.0001,
        "total_candidates": len(pool),
        "frontier_counts": {
            "I_Phonon_Ceiling": sum(1 for c in pool if c["frontier"] == "I_Phonon_Ceiling"),
            "II_Dielectric_KramersKronig": sum(1 for c in pool if c["frontier"] == "II_Dielectric_KramersKronig"),
            "III_Quantum_Geometric_FlatBand": sum(1 for c in pool if c["frontier"] == "III_Quantum_Geometric_FlatBand"),
        },
        "candidates": pool,
    }
    out.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return doc


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ambient-pressure superconductivity candidates.")
    parser.add_argument("--out", default="experiments/candidates.json", help="Output JSON path")
    args = parser.parse_args()
    doc = generate_candidates(args.out)
    print(f"Generated {doc['total_candidates']} candidates -> {args.out}")


if __name__ == "__main__":
    main()

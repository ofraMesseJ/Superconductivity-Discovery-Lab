"""
Master End-to-End Verification Harness for Superconductivity-Discovery-Lab.

Executes:
  1. Candidate generation (36 candidates across Frontiers I-III).
  2. 5-gate symbolic-numerical falsification + literature deduplication.
  3. 3-study multi-physics validation (42-material benchmark, disjoint
     product-Fock size consistency, translation-invariant 2x2 Kagome cutoff
     convergence, 27-site Kagome quantum multi-boson ED with Cartesian Peierls
     mass, 12-site 4-fermion repulsion, 20^3-BZ Landau damping & local-field
     RPA screening, 108-site 3D Breathing Pyrochlore, 3D Breathing-Lieb, and
     dual 500-draw Monte Carlo audits).
  4. Publication figure generation (3 PDF + 3 PNG files).
  5. Hard physics & reproducibility assertions (20 quantitative checks).
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from generators.superconductivity_generator import generate_candidates
from verifiers.equivalence_and_nogo_killer import run_falsification_audit
from validators.ambient_superconductivity_validator import run_study_1, run_study_2, run_study_3
from validators.generate_figures import generate_all_figures


def main() -> None:
    t0 = time.time()

    # 1. Generate 36 candidates
    cand_doc = generate_candidates(ROOT / "experiments" / "candidates.json")
    assert cand_doc["total_candidates"] == 36

    # 2. Falsification audit & Propositions 1-3
    surv_doc = run_falsification_audit(
        in_path=ROOT / "experiments" / "candidates.json",
        out_path=ROOT / "experiments" / "survivors.json",
        dead_ends_path=ROOT / "DEAD_ENDS.md",
        survivors_md_path=ROOT / "SURVIVORS.md",
    )
    assert surv_doc["total_evaluated"] == 36
    assert surv_doc["total_killed"] == 34
    assert surv_doc["total_survivors"] == 2
    assert surv_doc["literature_deduplication"]["exact_prior_collisions"] == 0
    th = surv_doc["symbolic_theorems"]
    assert th["theorem_1_migdal_rpa"]["passed"] is True
    assert th["theorem_2_kramers_kronig_umklapp"]["passed"] is True
    assert th["theorem_3_doublon_uniform_quadrupole"]["passed"] is True
    assert (ROOT / "DEAD_ENDS.md").exists()
    assert (ROOT / "SURVIVORS.md").exists()

    # 3. Study I
    s1 = run_study_1(
        data_path=ROOT / "data" / "experimental_superconductors_42.json",
        out_path=ROOT / "results" / "study1_phonon_dielectric_nogo_bounds.json",
    )
    assert s1["total_materials"] == 42
    assert s1["ambient_exceeding_168K_count"] == 0
    assert 160.0 < s1["ambient_phonon_tc_ceiling_K"] < 175.0

    # 4. Study II
    s2 = run_study_2(out_path=ROOT / "results" / "study2_quantum_multiboson_flatband_ed.json")
    dsc = s2["disjoint_size_consistency"]
    assert dsc["product_fock_diff_meV"] < 1e-6
    assert dsc["naive_n2p_eq_1_starvation_error_meV"] > 1.0

    scan = s2["kagome_27site_retardation_scan"]
    eb_140 = next(r["E_bind_meV"] for r in scan if r["lambda_eV"] == 0.24 and r["omega_boson_meV"] == 140.0)
    eb_1200 = next(r["E_bind_meV"] for r in scan if r["lambda_eV"] == 0.24 and r["omega_boson_meV"] == 1200.0)
    assert eb_140 < 0.0
    assert eb_1200 > 20.0

    conv = s2["boson_cutoff_convergence"]
    assert all(r["E_bind_meV"] > 20.0 for r in conv)
    assert abs(conv[-1]["E_bind_meV"] - conv[-2]["E_bind_meV"]) < 4.0

    assert s2["many_body_summary"]["b2g_passes_binding"] is True
    assert s2["many_body_summary"]["b2g_passes_pair_repulsion"] is True
    assert s2["many_body_summary"]["b2g_passes_4p_stiffness"] is True
    assert s2["many_body_summary"]["monopole_fails_phase_separation"] is True

    # 5. Study III
    s3 = run_study_3(out_path=ROOT / "results" / "study3_3d_cage_superfluid_tc_validation.json")
    assert s3["pyrochlore_cartesian_isotropy_error"] < 1e-3

    pyro = s3["pyrochlore_108site_unified_grid"]
    perov = s3["perovskite_3d_unified_grid"]
    assert len(pyro) == 5 and len(perov) == 5
    assert pyro[-1]["Tc_3D_HCB_XY_K"] > 2.5 * pyro[-1]["Tc_2D_BKT_control_K"]

    pol = s3["polarization_and_screening_20cubed"]
    assert pol["perovskite_20cubed"]["ideal_flat_band_bandwidth_eV"] < 1e-12
    assert pol["perovskite_20cubed"]["isolation_gap_meV"] > 1200.0
    assert pol["perovskite_20cubed"]["Im_Pi_QQ_Gamma"]["0.90"] == 0.0
    assert pol["perovskite_20cubed"]["eps_QQ_local_field"] > 1.0
    assert pol["pyrochlore_20cubed"]["eps_QQ_local_field"] > 1.0

    assert s3["pyrochlore_500_draw_audit"]["exceed_MgB2_39K_fraction"] > 0.80
    assert s3["pyrochlore_500_draw_audit"]["room_temp_293K_survival_fraction"] == 0.0
    assert s3["perovskite_500_draw_audit"]["room_temp_293K_survival_fraction"] == 0.0

    # 6. Figures
    fig_paths = generate_all_figures(results_dir=ROOT / "results", figures_dir=ROOT / "figures")
    assert len(fig_paths) == 6
    for fp in fig_paths:
        assert Path(fp).stat().st_size > 10_000

    elapsed = time.time() - t0
    print(f"ALL 20 PHYSICS & REPRODUCIBILITY INVARIANTS PASSED in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()

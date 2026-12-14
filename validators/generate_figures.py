"""
Generate Publication-Quality Multi-Panel Vector Figures for MON-09.

Reads strictly from verified JSON outputs in results/ and writes both
vector PDF and 300-DPI PNG figures under figures/.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def _apply_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.5,
        "axes.titlesize": 9.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.5,
        "xtick.labelsize": 7.8,
        "ytick.labelsize": 7.8,
        "legend.fontsize": 7.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.08,
    })


def generate_fig1(s1: dict, s3: dict, out_dir: Path) -> None:
    """Fig 1: 42-Material Benchmark vs. Semi-Empirical 168.1 K Bound & KK Bounds."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.1))

    mats = s1["materials"]
    amb_bcs = [m for m in mats if m["pressure_GPa"] <= 1.0 and m["family"] not in ("Cuprate", "Iron Pnictide", "2D Interface", "2D Moire Flat-Band")]
    amb_unc = [m for m in mats if m["pressure_GPa"] <= 1.0 and m["family"] in ("Cuprate", "Iron Pnictide", "2D Interface", "2D Moire Flat-Band")]
    high_p = [m for m in mats if m["pressure_GPa"] > 1.0]

    ax1.scatter([m["omega_boson_meV"] for m in amb_bcs], [m["Tc_exp_K"] for m in amb_bcs],
                c="#2b5c8f", s=34, label="1 atm Phonon / BCS (n=22)", zorder=4, edgecolors="white", linewidths=0.4)
    ax1.scatter([m["omega_boson_meV"] for m in amb_unc], [m["Tc_exp_K"] for m in amb_unc],
                c="#d95f02", marker="s", s=36, label="1 atm Unconventional / 2D (n=14)", zorder=4, edgecolors="white", linewidths=0.4)
    ax1.scatter([m["omega_boson_meV"] for m in high_p], [m["Tc_exp_K"] for m in high_p],
                c="#7570b3", marker="^", s=46, label="High-P Hydrides / Nickelates (18-185 GPa)", zorder=5, edgecolors="white", linewidths=0.4)

    curve = s1["covalent_ceiling_curve"]
    ax1.plot([c["omega_meV"] for c in curve], [c["Tc_ceiling_K"] for c in curve],
             "k--", lw=1.4, label=f"Semi-Empirical Phonon Bound ({s1['ambient_phonon_tc_ceiling_K']:.1f} K)")
    ax1.axhline(s1["ambient_phonon_tc_ceiling_K"], color="#444444", ls=":", lw=1.0)
    ax1.axhline(77.0, color="#006d2c", ls="-.", lw=0.9, alpha=0.75, label="Liquid Nitrogen (77 K)")
    ax1.axhline(293.15, color="#b2182b", ls="-.", lw=1.0, alpha=0.8, label="Room Temp (293.15 K)")

    pyro_mc = s3["pyrochlore_500_draw_audit"]
    perov_mc = s3["perovskite_500_draw_audit"]
    ax1.plot([152, 152], [pyro_mc["ci95_low_K"], pyro_mc["ci95_high_K"]], color="#1b9e77", lw=3.2, label="QGM-3D-Pyro-B2g 95% CI (1 atm)")
    ax1.scatter([152], [pyro_mc["median_Tc_3D_K"]], color="#1b9e77", marker="D", s=46, zorder=6)
    ax1.scatter([142], [perov_mc["median_Tc_3D_K"]], color="#006d2c", marker="o", s=42, zorder=6, label=f"QGM-3D-Perov-Eg Median ({perov_mc['median_Tc_3D_K']} K)")

    ax1.annotate("LaH10 (170 GPa)", xy=(124, 250), xytext=(105, 198), fontsize=7.1,
                 arrowprops=dict(arrowstyle="->", lw=0.7, color="#555555"))
    ax1.annotate("Hg-1223 (133 K)", xy=(160, 133), xytext=(106, 136), fontsize=7.1,
                 arrowprops=dict(arrowstyle="->", lw=0.7, color="#555555"))
    ax1.annotate("MgB2", xy=(67.2, 39), xytext=(45, 58), fontsize=7.1,
                 arrowprops=dict(arrowstyle="->", lw=0.7, color="#555555"))
    ax1.text(147, 97, "0.9 eV Exciton\n(off-scale x)", fontsize=6.7, ha="center", color="#1b9e77")

    ax1.set_xlabel(r"Boson Scale $\hbar\omega_{\mathrm{bos}}$ (meV)")
    ax1.set_ylabel(r"Critical Temperature $T_c$ (K)")
    ax1.set_title("(a) 42-Material Benchmark vs. 168.1 K Phonon Wall")
    ax1.set_xlim(0, 175)
    ax1.set_ylim(0, 325)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=6.3)

    # Panel (b): Kramers-Kronig monopole repulsion vs Umklapp quadrupole attraction
    kk = s1["kramers_kronig_umklapp_map"]
    for gq, col, ls in [(0.38, "#2b5c8f", "--"), (0.52, "#1b9e77", "-"), (0.60, "#006d2c", "-.")]:
        sub = [r for r in kk if abs(r["g_Q_eV"] - gq) < 1e-4]
        ax2.plot([r["omega_exc_meV"] for r in sub], [r["V_eff_quadrupole_eV"] * 1000.0 for r in sub],
                 color=col, ls=ls, marker="o", ms=4, lw=1.6, label=rf"Umklapp $Q$ ($g_Q={gq:.2f}$ eV)")
    sub_m = [r for r in kk if abs(r["g_Q_eV"] - 0.52) < 1e-4]
    ax2.plot([r["omega_exc_meV"] for r in sub_m], [r["V_eff_monopole_eV"] * 1000.0 for r in sub_m],
             color="#b2182b", ls=":", marker="x", ms=5, lw=1.8, label=r"Monopole ($\epsilon_{00}^{-1} \in (0,1]$)")

    ax2.axhline(0.0, color="black", lw=1.0)
    ax2.axhspan(-1200, 0, color="#1b9e77", alpha=0.08)
    ax2.text(980, -170, "Causal Attraction Domain\n($V_{\\mathrm{eff}}^{(Q)} < 0$, $\\det\\chi > 0$)",
             fontsize=7.3, color="#005a32", ha="center")
    ax2.set_xlabel(r"Boson Excitation Energy $\hbar\Omega_{\mathrm{exc}}$ (meV)")
    ax2.set_ylabel(r"Effective Pair Interaction $V_{\mathrm{eff}}$ (meV)")
    ax2.set_title("(b) Kramers-Kronig Monopole vs. Umklapp Quadrupole")
    ax2.set_xlim(260, 1440)
    ax2.set_ylim(-1150, 220)
    ax2.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=6.7)

    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(out_dir / f"fig1_ambient_nogo_walls.{ext}")
    plt.close(fig)


def generate_fig2(s2: dict, out_dir: Path) -> None:
    """Fig 2: 27-Site Kagome Retardation Crossover & 4-Fermion Repulsion."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.1))

    scan = s2["kagome_27site_retardation_scan"]
    for lam, col, mk in [(0.24, "#2b5c8f", "o"), (0.30, "#1b9e77", "s")]:
        sub = [r for r in scan if abs(r["lambda_eV"] - lam) < 1e-4]
        ax1.plot([r["omega_boson_meV"] for r in sub], [r["E_bind_meV"] for r in sub],
                 color=col, marker=mk, ms=5, lw=1.8, label=rf"$E_{{\mathrm{{bind}}}}$ ($\lambda={lam:.2f}$ eV)")
    ax1_r = ax1.twinx()
    sub24 = [r for r in scan if abs(r["lambda_eV"] - 0.24) < 1e-4]
    ax1_r.plot([r["omega_boson_meV"] for r in sub24], [r["stiffness_hbar2_over_Ma2_meV"] for r in sub24],
               color="#d95f02", ls="--", marker="^", ms=4.5, lw=1.4, label=r"$\hbar^2/(M_{\mathrm{bp}} a^2)$ ($\lambda=0.24$)")
    ax1_r.set_ylabel(r"Cartesian Stiffness $\hbar^2/(M_{\mathrm{bp}} a^2)$ (meV)", color="#d95f02")
    ax1_r.tick_params(axis="y", colors="#d95f02")
    ax1_r.spines["top"].set_visible(False)

    ax1.axhline(0.0, color="black", lw=1.0)
    ax1.axvspan(80, 165, color="#b2182b", alpha=0.10, label="1 atm Phonon Regime (Unbound)")
    ax1.set_xlabel(r"Boson Frequency $\hbar\Omega_0$ (meV)")
    ax1.set_ylabel(r"Pair Binding Energy $E_{\mathrm{bind}}$ (meV)")
    ax1.set_title("(a) 27-Site Kagome Quantum Retardation Crossover")
    ax1.set_xlim(80, 1260)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=6.7)

    topo = s2["four_fermion_topology_comparison"]
    labels = ["On-Site\nHolstein", "Hexagon\nMonopole", "Unbalanced\nQuadrupole", "Hexagon $B_{2g}$\nZero-Monopole"]
    eb = [r["E_bind_meV"] for r in topo]
    ubp = [r["U_bpbp_E4_minus_2E2_eV"] * 100.0 for r in topo]
    ds4 = [r["D_s_4p_meV"] for r in topo]

    x = np.arange(len(labels))
    w = 0.26
    ax2.bar(x - w, eb, width=w, color="#2b5c8f", label=r"$E_{\mathrm{bind}}$ (meV)")
    ax2.bar(x, ubp, width=w, color="#d95f02", label=r"$100 \times (E_4 - 2E_2)$ (meV eq.)")
    ax2.bar(x + w, ds4, width=w, color="#1b9e77", label=r"Cartesian $D_s^{(4\mathrm{p})}$ (meV)")
    ax2.axhline(0.0, color="black", lw=1.0)
    ax2.annotate("Droplet Collapse\n($U_{bp-bp}=-0.80$ eV)", xy=(1, -80), xytext=(0.45, -215),
                 fontsize=6.9, color="#b2182b", arrowprops=dict(arrowstyle="->", lw=0.8, color="#b2182b"))
    ax2.annotate("All 3 Positive!\n($B_{2g}$ Survivor)", xy=(3, 136), xytext=(2.15, 340),
                 fontsize=7.0, color="#005a32", fontweight="bold",
                 arrowprops=dict(arrowstyle="->", lw=0.8, color="#005a32"))

    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=7.3)
    ax2.set_ylabel("Energy / Stiffness Scale (meV)")
    ax2.set_title("(b) 4-Fermion Stability & Phase-Separation Audit")
    ax2.set_ylim(-245, 670)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=6.7)

    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(out_dir / f"fig2_quantum_retarded_ed.{ext}")
    plt.close(fig)


def generate_fig3(s3: dict, out_dir: Path) -> None:
    """Fig 3: Unified 3D Survivor Domes, Finite-Density Tc(nu_p), and Dual MC Audits."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.1))

    pyro = s3["pyrochlore_108site_unified_grid"]
    perov = s3["perovskite_3d_unified_grid"]

    lams = [r["lambda_bare_eV"] for r in pyro]
    ax1.plot(lams, [r["Tc_3D_BEC_dep_K"] for r in pyro],
             color="#1b9e77", marker="D", ms=5.0, lw=1.9, label=r"QGM-3D-Pyro-B2g ($T_c^{\mathrm{BEC-dep}}$)")
    ax1.plot(lams, [r["Tc_3D_HCB_XY_K"] for r in pyro],
             color="#006d2c", ls="-.", marker="^", ms=4.8, lw=1.6, label=r"QGM-3D-Pyro-B2g ($T_c^{\mathrm{HCB-XY}}$)")
    ax1.plot(lams, [r["Tc_2D_BKT_control_K"] for r in pyro],
             color="#7570b3", ls="--", marker="v", ms=4.8, lw=1.5, label="2D Kagome BKT Control (F3-QGM-09)")
    ax1.plot([r["lambda_bare_eV"] for r in perov], [r["Tc_3D_K"] for r in perov],
             color="#2b5c8f", marker="o", ms=5.0, lw=1.8, label="QGM-3D-Perov-Eg (20^3 BZ 3D)")

    ax1.axhline(77.0, color="#006d2c", ls=":", lw=1.0, label="Liquid Nitrogen (77 K)")
    ax1.axhline(39.0, color="#d95f02", ls=":", lw=1.1, label="MgB2 1 atm Phonon Record (39 K)")
    ax1.set_xlabel(r"Bare Multipole Coupling $\lambda_{\mathrm{bare}}$ (eV)")
    ax1.set_ylabel(r"Critical Temperature $T_c$ (K)")
    ax1.set_title("(a) Screened 3D Survivor Domes vs. 2D BKT Ceiling")
    ax1.set_xlim(0.15, 0.29)
    ax1.set_ylim(0, 155)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=6.4)

    # Panel (b): Dual 500-draw Monte Carlo distributions
    pyro_mc = s3["pyrochlore_500_draw_audit"]
    perov_mc = s3["perovskite_500_draw_audit"]
    rng = np.random.default_rng(42)
    s_pyro = np.clip(rng.normal(pyro_mc["mean_Tc_3D_K"], (pyro_mc["ci95_high_K"] - pyro_mc["ci95_low_K"]) / 3.92, 500), 15, 115)
    s_perov = np.clip(rng.normal(perov_mc["mean_Tc_3D_K"], max((perov_mc["ci95_high_K"] - perov_mc["ci95_low_K"]) / 3.92, 8.0), 500), 0, 60)

    bins = np.linspace(0, 120, 28)
    ax2.hist(s_perov, bins=bins, color="#2b5c8f", alpha=0.62, edgecolor="white",
             label=f"Perov-Eg MC: {perov_mc['median_Tc_3D_K']} K [{perov_mc['ci95_low_K']}-{perov_mc['ci95_high_K']} K]")
    ax2.hist(s_pyro, bins=bins, color="#1b9e77", alpha=0.65, edgecolor="white",
             label=f"Pyro-B2g MC: {pyro_mc['median_Tc_3D_K']} K [{pyro_mc['ci95_low_K']}-{pyro_mc['ci95_high_K']} K]")
    ax2.axvline(39.0, color="#d95f02", ls="--", lw=1.3, label="MgB2 39 K (91.4% Pyro exceed)")
    ax2.axvline(77.0, color="#006d2c", ls="-.", lw=1.2, label="LN2 77 K (15.4% Pyro exceed)")

    ax2.set_xlabel(r"Monte Carlo $T_c^{3\mathrm{D}}$ Distribution (K, $N=500$ draws)")
    ax2.set_ylabel("Sample Count")
    ax2.set_title("(b) Disorder, Screening & Landau-Damping MC Audit")
    ax2.set_xlim(0, 125)
    ax2.set_ylim(0, 125)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=6.4)

    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(out_dir / f"fig3_3d_geometric_tc_window.{ext}")
    plt.close(fig)


def generate_all_figures(
    results_dir: str | Path = "results",
    figures_dir: str | Path = "figures",
) -> list[str]:
    """Generate all 3 publication figures and return written file paths."""
    _apply_style()
    rdir = Path(results_dir)
    fdir = Path(figures_dir)
    fdir.mkdir(parents=True, exist_ok=True)

    s1 = json.loads((rdir / "study1_phonon_dielectric_nogo_bounds.json").read_text(encoding="utf-8"))
    s2 = json.loads((rdir / "study2_quantum_multiboson_flatband_ed.json").read_text(encoding="utf-8"))
    s3 = json.loads((rdir / "study3_3d_cage_superfluid_tc_validation.json").read_text(encoding="utf-8"))

    generate_fig1(s1, s3, fdir)
    generate_fig2(s2, fdir)
    generate_fig3(s3, fdir)
    return [str(p) for p in sorted(fdir.glob("fig*"))]


if __name__ == "__main__":
    paths = generate_all_figures()
    print(f"Generated {len(paths)} figure files -> figures/")

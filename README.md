# Superconductivity Discovery Lab (`MON-09`)

**Ambient-Pressure High-$T_c$ Superconductivity Frontiers: The 168 K Phonon-Stability Wall, Kramers–Kronig Dielectric Bounds, and 3D Quantum-Geometric Zero-Monopole Multipole Pairing**

Authored by **ofraMesseJ — FMPR & Neuro-Symbolic Physics Division** · [Monograph Page](https://oframessej.com/monographs/superconductivity-discovery-lab.html) · [Compiled PDF](dist/ofraMesseJ-MON-09-Ambient-Superconductivity-Frontiers.pdf) · Contact: https://oframessej.com/#contact

[![Verify Superconductivity Discovery Lab](https://github.com/ofraMesseJ/Superconductivity-Discovery-Lab/actions/workflows/verify.yml/badge.svg)](https://github.com/ofraMesseJ/Superconductivity-Discovery-Lab/actions/workflows/verify.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25191035.svg)](https://doi.org/10.5281/zenodo.25191035)

## Overview

`Superconductivity-Discovery-Lab` is an automated symbolic-numerical falsification and multi-physics validation suite auditing **36 ambient-pressure ($P = 1\;\mathrm{atm}$) superconductivity candidates** across three physical frontiers against:
1. **Proposition 1 (Algebraic RPA Instability & Semi-Empirical 168.05 K Covalent Phonon Bound):** Exact SymPy proof that $\Omega_{\mathrm{ren}}^2(\mathbf{q}) > 0 \implies \lambda_0 < 1/2$, combined with empirical anharmonic limits ($\lambda_{0,\max}=0.313, \lambda_{\mathrm{eff,crit}}=1.6738$) and $\hbar\omega_{\ln} \le 100\;\mathrm{meV}$ to bound $1\;\mathrm{atm}$ covalent phonons at $168.05\;\mathrm{K}$ ($0/36$ ambient materials in the 42-material benchmark exceed this bound).
2. **Proposition 2 (Causal Kramers–Kronig Dielectric Bound & $\mathbf{G}\neq\mathbf{0}$ Local-Field Screening):** Exact proof that $0 < \epsilon_{00}^{-1}(\mathbf{q},0) \le 1$ forbids monopole attraction, while zero-monopole ($\sum_i w_{m,i} = 0$) Umklapp multipole modes decouple from $\mathbf{G}=\mathbf{0}$ plasmon screening and renormalize via $\epsilon_{QQ} = 1 + v_{QQ}\chi_{QQ}(0)$.
3. **Proposition 3 (Hubbard Doublon Blockade & Uniform Sublattice Selection):** Exact Fock-algebra proof of $O(t^2/U_0)$ bond-SSH suppression at $U_0 = 5.50\;\mathrm{eV}$ and zero sublattice-weight variance ($\mathrm{Var}(\sum_m w_{m,i}^2) = 0$) for flat-band preservation.
4. **Size-Consistent Quantum Multi-Boson ED & 4-Fermion Stability:** Disjoint product-Fock size consistency (`0.00e+00 meV` error), translationally invariant 12-site $2\times 2$ Kagome 4-hexagon cutoff convergence (`+36.32 -> +29.41 -> +25.68 meV`), 27-site Kagome retardation crossover with Cartesian Peierls mass extraction ($140\;\mathrm{meV}$ phonons unbound at $-25.08\;\mathrm{meV}$ vs. $1200\;\mathrm{meV}$ multipoles bound at $+25.37$ to $+51.94\;\mathrm{meV}$), and 12-site 4-fermion hard-core pair repulsion ($E_4 - 2E_2 = +1.3597\;\mathrm{eV}$, $D_s^{(4\mathrm{p})} = +81.66\;\mathrm{meV}$).
5. **3D Survivors, Landau Damping & Dual 500-Draw Monte Carlo Audits:** Live arXiv + INSPIRE-HEP REST API deduplication (`0` collisions) isolates two 3D survivors:
   - **`QGM-3D-Pyro-B2g` (`F3-QGM-11`, Breathing-SOC 3D Pyrochlore $AA'B_4X_8$):** $849.49\;\mathrm{meV}$ indirect gap ($1712.69\;\mathrm{meV}$ direct), $\epsilon_{QQ} = 1.1038$, finite-density $T_c^{\mathrm{HCB\text{-}XY}} = 58.5\text{--}95.9\;\mathrm{K}$ ($T_c^{\mathrm{BEC\text{-}dep}} = 79.8\text{--}130.8\;\mathrm{K}$), 500-draw MC median **$55.5\;\mathrm{K}$** ($95\%$ CI $[34.8, 88.6]\;\mathrm{K}$, `91.4%` exceeding $\mathrm{MgB}_2$ $39.0\;\mathrm{K}$, `15.4%` exceeding $\mathrm{LN}_2$ $77.0\;\mathrm{K}$, `0.0%` at $293.15\;\mathrm{K}$).
   - **`QGM-3D-Perov-Eg` (`F3-QGM-12`, $B/B'$-Ordered 3D Breathing-Lieb $A_2BB'X_6$):** $1324.73\;\mathrm{meV}$ full 3D isolation gap, $|\mathrm{Im}\,\Pi_{QQ}(0.90\;\mathrm{eV})| = 0.0$, $\epsilon_{QQ} = 1.6008$, $T_c^{3\mathrm{D}} = 17.7\text{--}34.3\;\mathrm{K}$, 500-draw MC median **$33.9\;\mathrm{K}$** ($95\%$ CI $[0.0, 45.4]\;\mathrm{K}$, `0.0%` at $293.15\;\mathrm{K}$).

## Reproduction

```bash
pip install -r requirements-lock.txt
python -u verify_all.py
```

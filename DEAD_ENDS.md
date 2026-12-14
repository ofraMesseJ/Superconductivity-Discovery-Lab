# Falsified Ambient-Pressure Superconductivity Candidates (`DEAD_ENDS.md`)

Every candidate theory below failed one or more non-negotiable physics gates (RPA lattice stability, causal Kramers-Kronig dielectric bounds, Hubbard $U_0 = 5.50\;\mathrm{eV}$ + 3D Yukawa-Coulomb pairing, quantum retardation, or 3D phase-stiffness survival). Signature hashes are permanently recorded to prevent re-testing.

| ID | Frontier | Signature Hash | Failure Gate | Quantitative Reason |
|---|---|---|---|---|
| `F1-PHON-01` | `I_Phonon_Ceiling` | `56ef5f79f745bbe1` | Gate 1 (Theorem 1 Tc Ceiling) | Stable 1-atm phonon Tc = 45.4 K <= 168.05 K ambient phonon wall. |
| `F1-PHON-02` | `I_Phonon_Ceiling` | `2bdd49c347d2b0c3` | Gate 1 (Theorem 1 Tc Ceiling) | Stable 1-atm phonon Tc = 14.4 K <= 168.05 K ambient phonon wall. |
| `F1-PHON-03` | `I_Phonon_Ceiling` | `1c65ac67604825bd` | Gate 1 (Theorem 1 Tc Ceiling) | Stable 1-atm phonon Tc = 227.9 K <= 168.05 K ambient phonon wall. |
| `F1-PHON-04` | `I_Phonon_Ceiling` | `e45e83719193b78a` | Gate 1 (Theorem 1 Tc Ceiling) | Stable 1-atm phonon Tc = 339.1 K <= 168.05 K ambient phonon wall. |
| `F1-PHON-05` | `I_Phonon_Ceiling` | `c0edab13aca52947` | Gate 1 (1-atm Enthalpy & Acoustic Stability) | Depressurized hydride/clathrate decomposes or develops imaginary acoustic modes at 1 atm. |
| `F1-PHON-06` | `I_Phonon_Ceiling` | `5d672fd2677b5603` | Gate 1 (1-atm Enthalpy & Acoustic Stability) | Depressurized hydride/clathrate decomposes or develops imaginary acoustic modes at 1 atm. |
| `F1-PHON-07` | `I_Phonon_Ceiling` | `7059e2f9741da7ca` | Gate 1 (1-atm Enthalpy & Acoustic Stability) | Depressurized hydride/clathrate decomposes or develops imaginary acoustic modes at 1 atm. |
| `F1-PHON-08` | `I_Phonon_Ceiling` | `ac232488b3d76ca3` | Gate 1 (1-atm Enthalpy & Acoustic Stability) | Depressurized hydride/clathrate decomposes or develops imaginary acoustic modes at 1 atm. |
| `F1-PHON-09` | `I_Phonon_Ceiling` | `dc0aed67f5954a2e` | Gate 1 (Peierls Nesting Instability) | Half-filled bipartite 2D square nesting at q=(pi,pi) collapses into a Peierls bond-order-wave insulator. |
| `F1-PHON-10` | `I_Phonon_Ceiling` | `d8406306d098cea4` | Gate 3 (Doublon Blockade) | 3D Bond-SSH pairing suppressed as O(t^2/U0) by Theorem 3 doublon intermediate penalty. |
| `F1-PHON-11` | `I_Phonon_Ceiling` | `643833f3606ae0a1` | Gate 2 (Thomas-Fermi Screening) | Long-range q->0 polar Frohlich coupling screened out in 3D metallic density. |
| `F1-PHON-12` | `I_Phonon_Ceiling` | `01081820fe50ee64` | Gate 1 (Theorem 1 Tc Ceiling) | Stable 1-atm phonon Tc = 50.8 K <= 168.05 K ambient phonon wall. |
| `F2-BOS-01` | `II_Dielectric_KramersKronig` | `d442d416a67fcc86` | Gate 2 (Theorem 2 Kramers-Kronig Bound) | Longitudinal monopole coupling (monopole_sum=1.00) bounded by 0 < eps_00^{-1}(0) <= 1; no net attraction. |
| `F2-BOS-02` | `II_Dielectric_KramersKronig` | `49772a3bb0e31ecd` | Gate 2 (Theorem 2 Kramers-Kronig Bound) | Longitudinal monopole coupling (monopole_sum=1.00) bounded by 0 < eps_00^{-1}(0) <= 1; no net attraction. |
| `F2-BOS-03` | `II_Dielectric_KramersKronig` | `e4f4503831cca5a9` | Gate 2 (Theorem 2 Kramers-Kronig Bound) | Longitudinal monopole coupling (monopole_sum=1.00) bounded by 0 < eps_00^{-1}(0) <= 1; no net attraction. |
| `F2-BOS-04` | `II_Dielectric_KramersKronig` | `06766178fab153a4` | Gate 2 (Theorem 2 Kramers-Kronig Bound) | Longitudinal monopole coupling (monopole_sum=1.00) bounded by 0 < eps_00^{-1}(0) <= 1; no net attraction. |
| `F2-BOS-05` | `II_Dielectric_KramersKronig` | `b1107d42127e46a0` | Gate 2 (Theorem 2 Kramers-Kronig Bound) | Longitudinal monopole coupling (monopole_sum=0.50) bounded by 0 < eps_00^{-1}(0) <= 1; no net attraction. |
| `F2-BOS-06` | `II_Dielectric_KramersKronig` | `4d8684a3f3e075de` | Gate 2 (Theorem 2 Kramers-Kronig Bound) | Longitudinal monopole coupling (monopole_sum=0.20) bounded by 0 < eps_00^{-1}(0) <= 1; no net attraction. |
| `F2-BOS-07` | `II_Dielectric_KramersKronig` | `c25b86a024bb9f50` | Gate 4 (2D Phase-Stiffness Saturation) | Quasi-2D cuprate d-wave spin fluctuation saturates near 133-150 K < 293 K. |
| `F2-BOS-08` | `II_Dielectric_KramersKronig` | `5bb117f191284840` | Gate 2 (Theorem 2 Kramers-Kronig Bound) | Longitudinal monopole coupling (monopole_sum=1.00) bounded by 0 < eps_00^{-1}(0) <= 1; no net attraction. |
| `F2-BOS-09` | `II_Dielectric_KramersKronig` | `7196e8942e600a78` | Gate 4 (Dispersive DOS Ceiling) | Passes Kramers-Kronig via G!=0 Umklapp, but large bandwidth W=7.2 eV caps Tc ~ 27.8 K << 293 K. |
| `F2-BOS-10` | `II_Dielectric_KramersKronig` | `bf5ed1feedebab7c` | Gate 4 (Dispersive DOS Ceiling) | Passes Kramers-Kronig via G!=0 Umklapp, but large bandwidth W=7.2 eV caps Tc ~ 11.4 K << 293 K. |
| `F2-BOS-11` | `II_Dielectric_KramersKronig` | `240b94ffe9eef55a` | Gate 2 (Theorem 2 Kramers-Kronig Bound) | Longitudinal monopole coupling (monopole_sum=0.60) bounded by 0 < eps_00^{-1}(0) <= 1; no net attraction. |
| `F2-BOS-12` | `II_Dielectric_KramersKronig` | `99f61a87c0d75364` | Gate 2 (Theorem 2 Kramers-Kronig Bound) | Longitudinal monopole coupling (monopole_sum=0.50) bounded by 0 < eps_00^{-1}(0) <= 1; no net attraction. |
| `F3-QGM-01` | `III_Quantum_Geometric_FlatBand` | `03f552442354aa0d` | Gate 3 (Hubbard U0 Collapse) | On-site Holstein attraction overcome by U0 = 5.50 eV and Lang-Firsov exponential mass. |
| `F3-QGM-02` | `III_Quantum_Geometric_FlatBand` | `c484df92adb3eaa5` | Gate 3 (Hubbard U0 Collapse) | On-site Holstein attraction overcome by U0 = 5.50 eV and Lang-Firsov exponential mass. |
| `F3-QGM-03` | `III_Quantum_Geometric_FlatBand` | `fd4cc3df99f8b476` | Gate 3 (Theorem 3 Doublon Blockade) | Single-bond SSH intermediate doublon state incurs U0 = 5.50 eV penalty (E_bind < 0). |
| `F3-QGM-04` | `III_Quantum_Geometric_FlatBand` | `82d5ec1eee002f52` | Gate 3 (Inter-Orbital Coulomb U_FD) | Inter-orbital repulsion U_FD = 1.20 eV + U0 = 5.50 eV leaves 110 meV buckling unbound (E_bind = -104.7 meV). |
| `F3-QGM-05` | `III_Quantum_Geometric_FlatBand` | `a0388494f6c9c32e` | Gate 2 (Theorem 2 Monopole + V1 Screening) | Non-zero monopole sum = 3.0 violates Kramers-Kronig & suffers V1 = 0.423 eV NN Coulomb. |
| `F3-QGM-06` | `III_Quantum_Geometric_FlatBand` | `d6fc30d019ecb3bd` | Gate 3 (Theorem 3 Sublattice Non-Uniformity) | Non-zero sublattice weight variance (2.25) pulls 1e polaron out of flat band (E_bind = -378.9 meV). |
| `F3-QGM-07` | `III_Quantum_Geometric_FlatBand` | `ae8f73a8bac24806` | Gate 4 (Quantum Multi-Boson Retardation) | Retardation ratio eta = 1.71 > 0.60 at hbar*Omega_0 = 140 meV destroys pair binding (E_bind < 0). |
| `F3-QGM-08` | `III_Quantum_Geometric_FlatBand` | `3fa0e69701ee8073` | Gate 4 (Quantum Multi-Boson Retardation) | Retardation ratio eta = 1.71 > 0.60 at hbar*Omega_0 = 140 meV destroys pair binding (E_bind < 0). |
| `F3-QGM-09` | `III_Quantum_Geometric_FlatBand` | `194810f1fe940896` | Gate 4 (2D BKT Vortex Unbinding Ceiling) | 2D Control Benchmark: binds pairs strongly, but 2D BKT vortex unbinding caps Tc_2D = 21.4-35.1 K << 3D survivors. |
| `F3-QGM-10` | `III_Quantum_Geometric_FlatBand` | `aab5df07286cfecf` | Gate 2 (Theorem 2 Monopole + V1 Screening) | Non-zero monopole sum = 6.0 violates Kramers-Kronig & suffers V1 = 0.423 eV NN Coulomb. |

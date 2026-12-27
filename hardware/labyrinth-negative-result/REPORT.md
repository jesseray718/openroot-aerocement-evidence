<!--
SPDX-FileCopyrightText: 2026 Jesse Ray McMillen (GitHub: jesseray718)
SPDX-License-Identifier: CC-BY-SA-4.0 OR CERN-OHL-W-2.0
-->
# Buried wet labyrinth — negative feasibility result (Section D)

**Result: ZERO of 240 swept geometries are feasible** at the design airflow (0.18 m³/s [M]) under
the permeability values the project's own configuration file assumes (K ∈ {1e-9, 1e-8, 1e-7} m²,
one decade either side of the yaml's 1e-8 [M-form assumption flagged "replace with measured data"]).

| Extreme | Fan power demand | Stack-equivalent height | Verdict |
|---|---|---|---|
| Best case (L=1 m, 0.5 mm pores, 0.5 m² face, K=1e-7) | 5.4 kW | — | 54× over the declared 100 W credibility cap [A] |
| Worst case (L=10 m, 0.5 mm pores, 0.05 m² face, K=1e-9) | 7.8 MW | 2.3×10⁷ m | physically absurd |

All 240 failures are pressure-drop-only: none failed condensation or ice constraints (verified by
`sim9_verification.py` F-6d/F-6e equivalence checks). This independently corroborates the round-1
SIM2 sensitivity conclusion and Section C's flow finding, from the geometry-optimization direction.

## What would reopen this family

1. **Measured permeability** far above 1e-8 m² (the gating experiment; same one Section B's E-list
   ranks first for the packing question).
2. Massively larger flow areas (face ≫ 0.5 m²) — but then it stops being "buried labyrinth" and
   becomes a duct network, i.e., a different design.
3. Fan power beyond any credible residential budget — explicitly rejected here, not unresolved.

Until (1) exists, publications should carry this negative result rather than omit it: a design
family that cannot be driven at its own stated airflow is exactly the kind of claim the upstream
corpus makes without testing. Reproduce: `sim/sim7_shape_optimization.py` (labyrinth family rows),
verification via `sim/sim9_verification.py`.

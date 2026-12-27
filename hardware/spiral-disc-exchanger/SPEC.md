<!--
SPDX-FileCopyrightText: 2026 Jesse Ray McMillen (GitHub: jesseray718)
SPDX-License-Identifier: CC-BY-SA-4.0 OR CERN-OHL-W-2.0
-->
# Spiral-disc exchanger — model-optimal candidate specification (Section D selection)

**Evidence class: THEORETICAL/DERIVED.** Produced by `sim/sim7_shape_optimization.py` over a
396-row geometry grid; verified structurally by `sim/sim9_verification.py` (checks F-6a…F-6e).
Not measured. Not build-recommendation-ready until the coupon program
(`../coupons/E1-E6-program.md`) reports film-thickness and pressure-drop reality checks.

## Selected geometry

| Parameter | Value | Source of value | Label |
|---|---|---|---|
| Family | multi-start spiral (corrugated-channel abstraction) | Section D scope decisions | [A] |
| Channel/hydraulic diameter D | 12 mm | sim7 sweep winner | [D-derived] |
| Wall thickness w | 3 mm → open-area fraction φ = 0.464 | computed; calibrated to docs' locked "~0.45 open area" anchor (3% mismatch documented, not hidden) | [S]/[M-anchor] |
| Axial length L | 0.19 m | sim7 sweep winner | [D-derived] |
| Design airflow Q | 0.18 m³/s | upstream aero-disc docs (locked) | [M] |
| Face area | 0.478 m² | upstream aero-disc docs (locked) | [M] |
| Helix pitch b | pitch/2π geometry per project tooling form | `porous_exchanger_design.py` v2.2 convention | [L following project script] |

## Performance envelope (model output, labeled conditions)

At the SE-Missouri corridor inlet (ambient 35 °C/55 %RH adiabatically desiccant-dried to r_dry = 5 %,
giving T_in = 64.74 °C, T_dp,in = 10.23 °C) against a 13 °C ground sink [M anchor]:

| Quantity | Value | Note |
|---|---|---|
| NTU | 3.887 | effectiveness model [S-form screening] |
| ΔT_db delivered | 50.68 K = 97.95 % of the ground-limited ceiling (51.74 K) | Section D decision rule: cheapest design ≥95 % of ceiling |
| Supply temperature | 14.06 °C | above dew-point margin (no condensation) and above ice floor (2 °C) |
| Required stack height H_req | 3.40 m at ΔT_stack = 25 K → PASSIVE (≤6 m envelope) | no fan watts |
| Aerocement mass | 27.1 kg (ρ_dry = 600 kg/m³ assumed mid-band) | [A] |
| Materials cost | $34 retail basis / ≈$17 bulk basis | both bases named; they differ ~7× (Section B/D pricing findings) |
| Water moved (companion stream) | ≈213 kg/day at design flow | Section E ledger; disposal/recovery undocumented upstream |

## Correlations this spec rests on (named, per Section D.2)

Dean-number spiral treatment: Ito friction ratio + Dravid–Greif Nu **exactly as implemented in
the project's own `porous_exchanger_design.py` v2.2** [L — coefficients unsourced even inside
that script]; NTU-effectiveness exponential approach [S-form]; entrance losses 1.5 velocity heads
[L per script]. Hand-recomputation of the front row matched script output to displayed precision
(Section D.3 note).

## Promotion criteria (what would turn this into a build recommendation)

Per maintainer decision 2026-12-27, in this order:

0. **Reconcile `porous_exchanger_design.py` v2.2 defaults against the locked Path-A disc geometry**
   (`V22-geometry-xcheck.md`) and resolve the divergence set by decision BEFORE any build spec is
   cut. sim7's fronts follow the locked-doc anchors, not the script defaults; both cannot govern.
1. Coupon film-thickness measurement settles whether δ ≈ 8–15 µm liquid films actually form at
   the swept open areas (E1); otherwise the wetted-area physics is wrong at the top of the front.
   **E1 is the GATING bench test: no `sim7` geometry — including this one — may be promoted above
   candidate status until E1 passes.**
2. Measured ΔP across a printed/spun coupon vs the 3–4 Pa-scale model prediction (E2).
3. Permeability K measurement if any porous-medium variant is ever revisited (Section D F-D1).

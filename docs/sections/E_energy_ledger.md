# Round 2 — Section E: Energy ledger

Per `aero_prompt2.txt` §E: desiccant regeneration heat, fan energy, latent vs sensible cooling,
net cooling per unit input energy — **every denominator defined; no ratio called COP or efficiency
without one** (ledger rulings AC-T-011/012 honored). Implementation:
`/data/out/round2/sim/sim8_energy_ledger.py` (stdlib Python; exit 0). Outputs:
`sim/sim8_output.json`, `sim/sim8_output.txt`, figure `figures/figE1_energy_ledger.svg`.
The selected exchanger design is read programmatically from `sim7_output.json` (single source of
truth): spiral D12/w3/L0.19, NTU 3.887, passive (fan 0 W), $34 retail.

Labels as in prior sections: **[M]** doc-quoted; **[S]** standard/exact-form; **[L]** literature-order;
**[A]** assumption declared here. Nothing measured exists in the corpus for any of this.

---

## E.1 Boundaries and every denominator used

**Process-air side** (what a conditioned space sees), per kg dry air:
in = ambient (T_amb, W_amb); out = supply after desiccant + tunnel (T_s, W_s).
Service = dh = h_amb − h_s with h = 1.006·T + W·(2501 + 1.86·T) [S — identical to the project's own
yaml enthalpy equation]. Decomposed exactly (identity, no hidden residual — check C3 closes at 0.00):

```
dh = 1.006·(T_amb − T_s)   sensible (dry-air term)
   + 2501·(W_amb − W_s)    latent (moisture removed)
   + 1.86·(T_amb·W_amb − T_s·W_s)   cross term
```

**Regen side**, per kg process dry air: q_regen_floor = ΔW_captured × 2450 kJ/kg-water **[L: latent
heat near process temperatures; LOWER BOUND]**. Explicitly excluded and listed as
additive-unquantified: binding-energy excess beyond free-water latent, rotor/bed sensible cycling,
purge airflow, leakage, desiccant degradation. None is quantifiable from the corpus; all would push
the true regen cost UP, so every R_th below is an upper bound on the true ratio.

**Fan/electric**: w_fan = W_fan/ṁ (kJ/kg). For the selected passive design w_fan = 0 by construction;
the cheapest fan-assisted front row (spiral D8 w3 L0.19, 2.5 W) gives w_fan = 2.5/0.2088/1000 =
**0.012 kJ/kg** — three orders of magnitude below the regen floor (check C4). Fan energy is
real but negligible at these scales; it never rescues a bad geometry, and it never dooms a good one.

**Defined ratios** (definition string travels with each number wherever printed):
- R_th ≡ dh_service / q_regen_floor — *enthalpy reduction delivered per kJ of regeneration-heat
  lower bound*. Dimensionless. NOT a COP (no electric-work denominator exists here); NOT an
  efficiency (N14 practice in `thermo_books.md` forbids % styling); an UPPER BOUND because the
  denominator omits the additive terms above. **CONDITIONAL ON WASTE/EXHAUST HEAT**: every R_th
  value in this document assumes the regeneration heat is genuinely waste/exhaust heat that would
  otherwise be discarded; under PURCHASED regen heat the honest figure collapses toward the parity
  regime (R_th→~1.01, cf. S2/S2b) and must be flagged as such separately — never netted silently
  into the waste-heat headline (maintainer decision 2026-12-27).
- R_tot ≡ dh / (q_regen_floor + w_fan) — same with the electric term added where nonzero.

**Refused denominators** (per prompt and ledger discipline): no primary-energy normalization (no
thermal↔electric conversion factor exists anywhere in the corpus; inventing one would violate
"invent no numbers"); no reuse of the docs' "220% service multiplier" or "COP 8,544–21,972" class
figures — AC-T-011/012 already ruled those service-substitution/transport-ratio artifacts, not
performance quantities.

## E.2 Ledger table (all values from sim8_output; ṁ = ρ·Q = 1.16·0.18 = 0.2088 kg/s [M/S constants])

| Case | T_in °C | T_sup °C | dh | sens | lat | cross | q_reg floor kJ/kg | q_reg kW @design | collector m² @931 W/m² [M] | ground reject kW | w_fan kJ/kg | R_th | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 SE-Mo design day, r_dry 5% | 35.0 | 14.06 | 51.71 | 21.06 | 29.58 | 1.07 | 29.0 | 6.05 | 6.5 | 10.80 | 0 | **1.785** | deliverable |
| S1b same, r_dry 10% | 35.0 | 13.90 | 44.12 | 21.23 | 21.90 | 0.99 | 21.5 | 4.48 | 4.8 | 9.21 | 0 | 2.057 | **CONDENSE-flagged: not deliverable** |
| S1c same, r_dry 20% | 35.0 | 13.72 | 35.66 | 21.40 | 13.35 | 0.91 | 13.1 | 2.73 | 2.9 | 7.45 | 0 | 2.728 | **CONDENSE-flagged: not deliverable** |
| S2 whitepaper geothermal, r 5% | 13.0 | 13.32 | 15.40 | −0.32 | 15.57 | 0.15 | 15.3 | 3.19 | 3.4 | 3.22 | 0 | **1.010** | deliverable |
| S2b geothermal, r 20% | 13.0 | 13.20 | 9.85 | −0.20 | 9.96 | 0.09 | 9.8 | 2.04 | 2.2 | 2.06 | 0 | **1.010** | deliverable |
| S3 yaml environment 35 °C/20%, r 5% | 35.0 | 13.66 | 31.84 | 21.47 | 9.99 | 0.38 | 9.8 | 2.04 | 2.2 | 6.65 | 0 | **3.253** | deliverable |
| S3b yaml env, r 15% | 35.0 | 13.50 | 24.40 | 21.63 | 2.47 | 0.30 | 2.4 | 0.50 | 0.5 | 5.09 | 0 | **10.093** | deliverable |

Latent-vs-sensible reading (the prompt's third item): in the hot-humid corridor the service is
~57% latent / ~41% sensible at deep drying (S1: 29.58 of 51.71 kJ/kg is moisture removal) — the
machine is primarily a dehumidifier that cools as a side effect of the adiabatic cycle, and the
latent share grows as drying deepens. In the cool geothermal case (S2) the sensible term goes
slightly NEGATIVE (−0.32 kJ/kg: supply ends up marginally warmer than the 13 °C inlet because the
desiccant's adsorption superheat outruns the shallow tunnel approach) — the entire "service" there
is dehumidification. That is why S2's R_th sits at 1.010: you pay one kJ of regen-floor heat to
remove one kJ-equivalent of moisture enthalpy, with essentially no net temperature lift. The
geothermal leg adds nothing thermodynamically at this inlet; consistent with Section C finding F-C2.

Water ledger companion number (S1): ΔW captured = 0.01182 kg/kg → **213 kg of water moved per day**
at design flow — the condensate/regen-moisture stream a real install must dispose of or recover.
No document in either share mentions water handling for this chain. [finding F-E3]

## E.3 Closure checks (printed by the run; reused by Section F)

| Check | Result | Reading |
|---|---|---|
| C1 adiabatic desiccant enthalpy residual | 0.0 (machine precision) | state solve conserves h exactly |
| C2 superheat-vs-latent identity | 3.68% residual | cp·(T_D−T_amb) ≈ ΔW·2501: the "hot dry air" at 64.7 °C IS the cycle's borrowed adsorption heat made visible — not a free input, not waste either; it returns to the ground circuit downstream (q_ground = 10.8 kW at design flow, S1) |
| C3 service decomposition sum | residual 0.00 | dh = sens + lat + cross exactly |
| C4 fan vs regen separation | w_fan(passive)=0; w_fan(fan-assisted)=0.012 vs q_regen=29.0 kJ/kg | electric term is ~0.04% of the thermal floor at these flows; fan choice is a materials/geometry question, not an energy question |

Hand-verification independent of the script (skill step ⑦): W_amb=0.01956, h_amb=85.41, T_D=64.74,
W_D=0.00774, dh=51.71 (21.06+29.58+1.07), q_reg=29.0 kJ/kg → 6.05 kW → 6.5 m² collector at 931 W/m²
[M constant from thermo_books.md], water 213 kg/day, fan-assisted w=0.01197 kJ/kg — all match the
script output to displayed precision. One units bug was caught and fixed during verification
(fan W/(kg/s) mislabeled kJ/kg → corrected by /1000 before delivery).

## E.4 Net cooling per unit input energy — what can and cannot honestly be said

**Standing label (maintainer decision 2026-12-27):** all R_th outputs below are strictly
**conditional on waste/exhaust-heat regeneration** — upper-bound floors, no COP/% claims — and the
purchased-heat parity outcome is flagged separately, never merged into the headline.

For the one fully deliverable hot-humid case (S1): **R_th = 1.785** (waste-heat-conditional) —
every kJ of regeneration-heat lower bound is accompanied by 1.785 kJ of delivered enthalpy
reduction per kg of air processed, of which 21.06 kJ/kg is genuine sensible cooling and 29.58
kJ/kg is dehumidification. Stated plainly and without % styling: the chain buys ~52 kJ/kg of
air-side enthalpy reduction for ≥29 kJ/kg of low-grade regen heat plus zero fan work — *provided*
the regen heat is truly waste heat (the docs'
claim, `AEROCEMENT_WHITEPAPER_FINAL.md`/"waste heat regenerates desiccant") and provided condensation
stays out of the tunnel (only satisfied at r_dry ≤ 5% for this design at T_g=13 °C; S1b/S1c show
why deeper-or-shallower choices break the deliverability constraint, matching Section D's F-D3).

What is NOT claimable: any efficiency percentage, any COP, any ">100%" performance language, any
primary-energy comparison. If regen heat must be actively supplied (not waste), the honest ratio
collapses toward S2's 1.01 regime — dehumidification at parity, no cooling miracle. The distinction
between "waste-heat-driven" and "purchased-heat-driven" operation is the single most important
label this ledger forces, and no document in either share makes it. [finding F-E1]

## E.5 Findings register (this section)

- **F-E1:** Whether desiccant regeneration runs on waste heat decides everything; the corpus asserts
  waste-heat regen in prose (`Whitepaper_Blackbody_Solar_Tower.md`, `AEROCEMENT_WHITEPAPER_FINAL.md`)
  but never closes the energy balance for it. Until instrumented, R_th values are conditional.
- **F-E2:** Fan electricity is negligible (0.012 kJ/kg vs 29 kJ/kg regen floor) at design flows —
  the "zero-electricity" branding survives contact with the arithmetic, but only because flows are
  small; at labyrinth-scale flows (Section D's infeasible family) fan power exploded to kW–MW, which
  is the same arithmetic viewed from the other side.
- **F-E3:** Water handling (213 kg/day moved at S1 design flow) is unmentioned in every document;
  a real installation needs condensate management or a dry-climate justification.
- **F-E4:** S2's negative sensible term formalizes Section C's F-C2: at cool inlets the chain is a
  dehumidifier with R_th ≈ 1.01 — thermodynamically pointless as a "cooling" system, mildly useful
  as humidity control. The whitepapers' geothermal-precool ordering remains unrewarded by physics.
- **F-E5:** Latent share dominance (57% at S1) means coupon-scale evaporation measurements
  (Section C measurement plan T4) matter more than sensible-capacity claims for credibility.

## E.6 Assumptions & sensitivities

1. q_regen uses 2450 kJ/kg [L]; with the 2501 reference convention R_th(S1) becomes 1.749 (−2.0%).
2. Additive regen terms (binding, cycling, purge) unquantified [flagged]: true R_th strictly lower;
   silica-gel vs zeolite choice could move the floor tens of percent [L, unresolved in corpus].
3. ṁ from ρ=1.16 [M/S]; moist-air density correction <2% [A] — propagates <2% into all kW columns.
4. Collector sizing uses 931 W/m² net-to-air [M: thermo_books locked constant]; incident-basis
   sizing (1000 W/m²) would give 6.1 m² instead of 6.5 — basis named, both available.
5. Sensible-only tunnel boundary (dry-wall idealization) declared; the wet branch would humidify the
   supply and shift dh decomposition toward latent — Section C handles that branch separately.
6. Ground-rejection column assumes steady sink at T_g=13 °C; transient ground build-up (the real
   limiter per the project's own yaml assumptions list) is out of scope here and flagged in C.5 #6.

## E.7 Verification status

Script exit 0; seven cases + four closure checks written to JSON; every table value pulled
programmatically from `sim8_output.json`; S1 row hand-recomputed independently end-to-end (match);
units bug found-and-fixed pre-delivery; figure XML-validated (3 data circles incl. two hollow
condense-flagged markers, 1 polyline, zero out-of-canvas elements).

---

*Section E complete. Stopping per instruction; awaiting "continue" for Section F (verification test
table).* 

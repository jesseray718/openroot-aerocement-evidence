# Round 2 — Section D: Shape optimization with Pareto front

Per `aero_prompt2.txt` §D. Implementation: `/data/out/round2/sim/sim7_shape_optimization.py`
(stdlib Python; ran clean, exit 0; imports the psychrometric core from sim6 so the inlet state
has a single source of truth). Outputs: `sim/sim7_output.json` (396 rows, full grid),
`sim/sim7_output.txt`, figures `figures/figD1_pareto_front.svg` and
`figures/figD2_sensitivity.svg`. Nothing outside `/data/out/round2/` was modified.

Label key as in Sections A–C: **[M]** share-doc quoted; **[S]** standard; **[L]** literature /
project-script-following; **[A]** assumption declared here. **Nothing in this section is
measured**, and every correlation below is screening-grade.

---

## D.1 Scope decisions

Designs that survived Section A were optimized here:

1. **Aero-Disc** — two channel families: straight channels (Path-A-style rectangular-to-circular
   abstraction) and multi-start spiral (Path-B corrugation logic), using the geometry variables
   the prompt names: channel/hydraulic diameter D ∈ {4…16 mm}, wall thickness w ∈ {2…6 mm}
   (which sets open-area fraction φ = (πD²/4)/(D+w)² [A]; calibrated to the docs' locked
   "~0.45 open area" at D=10/w=3, giving 0.464 [M anchor] — 3% mismatch noted, not hidden),
   axial length L ∈ {0.19…3 m}, face area fixed at the docs' locked 0.478 m² [M].
2. **Buried wet labyrinth** — porous-medium limit: length L ∈ {1…10 m}, pore size
   d_p ∈ {0.5…4 mm}, face area ∈ {0.05…0.5 m²}, permeability K ∈ {1e-9, 1e-8, 1e-7} m²
   (yaml anchors 1e-8 [M-form assumption], swept one decade each way [A]).
3. **Black-locust RMH leg: scoped OUT** of this objective. It is a *heat source* (combustion →
   radiant heat → storage), not an air-side cooler; "cooling per kg of air" shape optimization
   does not apply to it. Its own shape questions (batch size, chimney effect, mass tonnage)
   belong to the heating-side ledger, and Section A ranked its FIRST_DELTA_T measurement as the
   portfolio's cheapest next step regardless. [scope decision, stated per prompt "each design
   that survives A"]
4. **Node Zero panel**: folded into disc coupons per Section A.5 — same material system, and the
   disc supersedes the flat-panel geometry as the exchanger primitive.

Stack height enters as the *passive-feasibility currency*: required stack height
H_req = ΔP·T_ref/(ρ·g·ΔT_stack) at ΔT_stack = 25 K [S-form, mirroring the project's own
`stack_pa()`], with PASSIVE := H_req ≤ 6 m [A residential envelope; docs feature a 2.44 m (8 ft)
stack and unsupported 30 m claims]. Optional fan per prompt: FAN-ASSISTED := H_req > 6 m with
W_fan = Q·ΔP/η_fan, η_fan = 0.5 [M: project script FAN_ETA], admissible only up to
**100 W [A declared credibility cap]** so absurd geometries cannot buy their way onto fronts.

## D.2 Constraints (per prompt) and objective

- **Maximize cooling per kg of dry air**: dT_db = T_in − T_out [K]; q_sens = c_p,moist·dT_db
  [kJ/kg_da] reported alongside.
- **Pressure drop**: the passive/fan split above; ΔP itself reported per row.
- **No condensation**: T_out ≥ T_dp(inlet post-desiccant air) + 0.5 K margin [A]. (Sensible branch
  only; the wet-wall evaporative endpoint humidifies and is handled in Section C, not blended here.)
- **No ice**: T_out ≥ 2.0 °C [A margin over freezing].
- **Aerocement mass & cost (reuse sim4)**: mass = V_solid·ρ_dry, ρ_dry = 600 kg/m³ [A mid of the
  BUILD-001 M-band 500–700]; cost_retail = mass·$0.70/kg + $15 overhead [derived: $0.70/kg comes
  from round-1 sim4's arithmetic on the START-HERE BOM line items ($32–57 per ~0.10 m³ batch at
  ~460 kg/m³ wet); $15 overhead [A] cardboard+acetone/silicone since docs list no prices];
  cost_bulk = mass·$0.10/kg [M: dome cost-sheet "Concrete mix: 120,000kg @ $0.10/kg"]. Both cost
  bases are carried per row because they differ ~7× — any "cheap design" verdict is rate-dependent.

Inlet: SE-Missouri corridor from sim6 at r_dry = 5% — T_in = 64.74 °C, T_dp,in = 10.23 °C
[M-anchored scenario, itself inheriting Section C's strict-adiabatic idealization; see D.4].
Sink: wet-matrix/ground T_m = T_G = 13 °C [M anchor "55 °F at 10 ft"; sim6 sweep range].

## D.3 Correlations used (named, labeled — per prompt requirement)

| Domain | Correlation | Label |
|---|---|---|
| Straight channels, laminar (Re<2300) | Nu = 3.66 (const wall T, circular tube); ΔP = 32μLu/D² + 1.5·(ρu²/2) entrance | [S] + entrance term [L per project script] |
| Straight channels, turbulent | Blasius f = 0.316·Re^−0.25; Dittus–Boelter Nu = 0.023·Re^0.8·Pr^0.4 (cooling) | [S/L] |
| Spiral (curved duct) | Dean number De = Re√(D/2r_c); **Ito friction ratio and Dravid–Greif Nu exactly as implemented in the project's own `porous_exchanger_design.py` v2.2**; helix stretch √(1+(2πR/pitch)²); r_c = R + b²/R, b = pitch/2π | [L following project script — coefficients unsourced even there] |
| Porous medium | Darcy–Forchheimer ΔP/L = (μ/K)u + βρu², K/β per `thermal_cascade_v1.yaml` (itself flagged "replace with measured data"); standard Ergun computed per row as cross-check (`extras.ergun_dp`) but not used for pass/fail | [M-form assumptions] + [S] cross-check |
| Pore-scale transfer | Nu = 2.0 + 1.1·Re_p^0.6·Pr^⅓; a_v = 6(1−ε)/d_p; ε = 0.75 | [L following project script forms]; ε [A] |
| Effectiveness | NTU method: eff = 1−exp(−NTU); T_out = T_m + (T_in−T_m)·exp(−NTU) | [S-form screening, as in project script `report()`] |
| Air properties | ρ=1.16, μ=1.85e-5, c_p=1005, k=0.026, Pr=0.71 | [M/S: project script constants] |
| Design flow | Q = 0.18 m³/s | [M: aero-disc docs] |

Hand-verification (skill step ⑦): the top-performing labyrinth row (L1.0, 0.5 mm pores, 0.05 m²
face, K=1e-9 — the row that briefly appeared on the pre-cap Pareto front) was recomputed
independently: u = 3.6 m/s, ΔP ≈ 1.57 MPa → H_req ≈ 1.68×10⁶ m, fan ≈ 565 kW (violates the
100 W cap, hence infeasible); NTU ≈ 1568 → T_out → 13.00 °C, dT_db = 51.74 K. All values match
the script output exactly.

## D.4 Results

**Grid:** 396 rows (120 straight + 36 spiral + 240 labyrinth). **Feasible: 155** — 119 straight,
36 spiral, **0 labyrinth**. Passive-feasible: 41. Fan-assisted (≤100 W): 114.

**Ceilings.** Once NTU ≳ 4 the outlet saturates at the sink temperature: the ground-limited
ceiling is dT_db ≤ T_in − T_G = **51.74 K**; the absolute ceiling is dew-point-margin limited at
**54.01 K** (not binding, since T_G = 13 °C > T_dp,in + 0.5 = 10.73 °C). Consequence: **shape
optimization inside the feasible set is nearly degenerate in dT** — dozens of geometries hit
51.5–51.74 K. The real decision variables become cost, mass, stack requirement, and fan watts.
This mirrors the project's own sizing-tool rule, quoted verbatim from `porous_exchanger_design.py`:
*"NTU past ~5 buys almost nothing but extra ΔP. Soil interface is the real capacity limit."*

**Pareto front (max dT_db vs retail cost, all feasible):**

| Design | dT_db (K) | T_out (°C) | cost_retail | mass (kg) | H_req (m) | mode |
|---|---|---|---|---|---|---|
| spiral D12 w3 L0.19 | 50.68 | 14.06 | $34 | 27.1 | 3.40 | PASSIVE |
| spiral D10 w3 L0.19 | 51.27 | 13.47 | $35 | 29.2 | 4.79 | PASSIVE |
| spiral D8 w3 L0.19 | 51.59 | 13.15 | $37 | 31.9 | 7.51 | FAN 2.5 W |
| spiral D6 w3 L0.19 | 51.72 | 13.02 | $40 | 35.5 | 14.17 | FAN 4.8 W |
| spiral D12 w3 L0.5 | 51.74 | 13.00 | $65 | 71.3 | 8.10 | FAN 2.7 W |

Passive-only front continues: D10 w2 L1.0 ($106, 51.28 K), D12 w2 L1.5 ($142, 51.46 K),
D16 w2 L3.0 ($244, 51.65 K) — i.e., going fully passive costs ~3–7× the material of the
cheapest fan-topped spiral, for ≤1 K more cooling.

**Decision-grade selection** (cheapest design reaching ≥95% of the ground ceiling):
**spiral D12, w3, L0.19 — $34 retail materials, 27.1 kg aerocement, H_req 3.4 m (fits the
docs' own 8-ft-stack family), dT_db 50.68 K = 97.95% of ceiling, NTU 3.89, fully passive.**
Under bulk pricing the same unit is ~$17 materials + overhead. Caveat that must travel with this
number: it is the best point *of a screening model whose curved-duct correlations are unsourced
even inside the project's own tool*; treat it as "model-optimal geometry candidate", not
"build this". [finding F-D2]

**The labyrinth family produced ZERO feasible designs.** Every one of the 240 rows needs either
an impossibly tall stack or more fan power than the 100 W credibility cap admits — the swept
extremes run from **5.4 kW** (best case: L=1 m, 0.5 mm pores, 0.5 m² face, K=1e-7) to
**7.8 MW** (worst case: L=10 m, 0.5 mm pores, 0.05 m² face, K=1e-9, whose stack-equivalent is
2.3×10⁷ m). Even at the most optimistic swept permeability the loss exceeds the fan budget by
~54×. None of the 240 rows failed on condensation or ice — they fail purely on pressure drop.
This independently confirms round-1 SIM2 and Section C's flow finding from the *geometry-
optimization* direction: **under the project's own assumed permeability, the buried wet labyrinth
as specified cannot be driven at design airflow by any passive stack ≤6 m or ≤100 W fan in the
swept shape space.** Either measured K is far higher than 1e-8 m² (the yaml's own "replace with
measured data" flag), or flow areas must grow massively, or the concept needs fan power beyond
the credibility cap, or the labyrinth shrinks in scope (shorter, wider, lower-resistance paths).
This is the single strongest quantitative result of Section D. [finding F-D1]

**Inlet sensitivity (drying depth couples ceiling to the condensation boundary).** Re-running the
same geometry grid at shallower desiccant dryness:

| r_dry | T_in (°C) | T_dp,in (°C) | ceiling (K) | feasible rows | passive feasible | cheapest passive ≥95% ceiling |
|---|---|---|---|---|---|---|
| 5% | 64.74 | 10.23 | 51.74 | 155 | 41 | spiral D12 w3 L0.19 ($34, 50.68 K) |
| 10% | 56.90 | 15.26 | 43.90 | 24 | 20 | **none exists** |
| 20% | 48.26 | 19.52 | 35.26 | 9 | 9 | **none exists** |

Mechanism: shallower drying raises the inlet dew point above what a 95%-of-ceiling outlet would
require (e.g., at r=10%: need T_out ≤ 15.2 °C, but condensation forbids < 15.76 °C). **Deep
drying is not a comfort choice — it is what buys cooling headroom without condensation.** The
Section-C corridor (r ≤ 10% at hot inlets) is therefore load-bearing for the whole chain, and the
regeneration-energy bill (≥21.5–29 kJ/kg air at 5–10% drying, Section C) is the price of that
headroom. [finding F-D3]

**Figures.** `figD1_pareto_front.svg`: feasible designs scattered (x = retail cost log, y = dT_db;
circle = passive, square = fan-assisted; color = family; black polyline = Pareto front; the
ground ceiling annotated). `figD2_sensitivity.svg`: all 396 rows (x = required stack height, log;
y = dT_db; green-shaded region = passive zone ≤6 m) showing visually how the labyrinth cloud sits
far right of the passive zone. Both SVGs XML-validated, zero out-of-canvas elements.

## D.5 Findings register (this section)

- **F-D1:** Buried wet labyrinth infeasible in the entire swept shape space under yaml permeability
  (0/240 feasible; fan demand spans 5.4 kW at the best-case row to 7.8 MW at the worst — both far
  beyond the 100 W credibility cap). Permeability measurement is the gating experiment
  (agrees with round-1 SIM2 sensitivity conclusion and Section C assumption #6).
- **F-D2:** Model-optimal passive candidate = compact 12-start spiral, D12/w3/L0.19, $34/27 kg/
  H_req 3.4 m at 97.95% of the theoretical ceiling — but built on unsourced Ito/Dravid coefficients;
  promotion to "recommended build" requires the coupon program (Section B E1/E2) first.
- **F-D3:** Drying depth trades ceiling against condensation margin nonlinearly; at r_dry ≥ 10%
  with this sink temperature, no swept geometry reaches 95% of ceiling without condensing.
- **F-D4:** Above NTU≈4, shape stops mattering for dT and starts mattering only for cost/mass/
  stack/fan — optimization effort belongs on pressure-loss reduction and material minimization,
  not on chasing more surface area. (Consistent with the rule stated in the project's own sizing
  script: past NTU ~5 buys almost nothing but extra ΔP.)
- **F-D5:** Retail-vs-bulk cement pricing spans ~7× ($0.70 vs $0.10/kg); every cost claim must name
  its basis, mirroring Section B's carbon-dose normalization finding.

## D.6 Assumptions & sensitivities (complete list)

1. ρ_dry = 600 kg/m³ [A]: ±100 kg/m³ moves masses ∓17% and costs proportionally; does not change
   front membership ordering materially (fronts are cost-ordered, densities scale all rows alike).
2. Overhead $15 [A] disc-only; labyrinth excavation/formwork EXCLUDED [A] — the labyrinth's true
   installed cost is far higher than its material line, reinforcing F-D1's negative verdict rather
   than weakening it.
3. FAN_MAX_W = 100 W [A]: raising it to 1 kW would admit some labyrinth rows at D8-class pores but
   they still burn ~100× the disc's fan assist for ≤1 K; verdict robust across 100 W–10 kW.
4. H_PASSIVE_MAX = 6 m [A]: the docs' own 8-ft (2.44 m) stack family and the corrected-model 2.44 m
   geometry sit inside it; a 30 m tower policy would admit more rows but rests on the unsupported
   131.8 kW lineage (significance.md §3) — deliberately not used.
5. Correlation fidelity: Ito/Dravid and the pore-scale Nu form are followed from the project script
   without independent validation [L]; Ergun cross-check agrees in order of magnitude where both
   computed. A CFD or coupon validation (Section B E1, Section C measurement T3/T4) is the only
   promotion path.
6. Strict-adiabatic inlet (F-C1 inheritance): all ceilings scale with T_in; the D.4 sensitivity
   table quantifies this instead of hiding it.
7. Constant properties at design conditions [M/S project constants]; entrance losses fixed at 1.5
   velocity heads [L per script].

## D.7 Verification status

Script exit 0; 396 rows written; fronts and selections recomputed from the JSON after the run;
one labyrinth row and the ceiling arithmetic hand-verified independently (matches to displayed
precision); both figures structurally validated. Quoted numbers in this report were taken from
`sim7_output.json`/`.txt` programmatically, not from memory of the console log.

---

*Section D complete. Stopping per instruction; awaiting "continue" for Section E (energy ledger).*

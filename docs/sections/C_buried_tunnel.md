# Round 2 — Section C: Buried tunnel with pre-dried air

Per `aero_prompt2.txt` §C. Implementation: `/data/out/round2/sim/sim6_tunnel_psychrometrics.py`
(stdlib Python; ran clean, exit 0). Outputs: `sim/sim6_output.json` (585 sweep rows),
`sim/sim6_output.txt`, figure `figures/figC1_reachable_outlet_map.svg`. Nothing under
/data/share or /data/out outside round2 was modified.

Label key: **[M]** quoted from a share document (intent/target, never measurement); **[S]**
standard formula/constant; **[L]** literature-order value; **[A]** assumption declared here.
The corpus contains **zero measurements** for any element of this chain (re-verified by the
Section A/B sweeps); everything below is simulation on declared inputs.

---

## C.1 Chain implemented and formulas stated (per prompt requirement)

```
ambient inlet (T_amb, RH_amb)
  → desiccant pre-dry, ADIABATIC: h_out = h_in (enthalpy conserved) → drier but warmer;
    outlet state solved for target RH_dry ∈ {5,10,20,40}%
    regeneration heat accounted: q_regen ≥ ΔW · 2450 kJ/kg-water (lower bound, latent only)
  → buried tunnel: wetted aerocement walls coupled to ground temperature T_g [A: 10–16 °C]
      (a) sensible branch: T_out = T_D − ε·(T_D − T_g), ε ∈ {0.5, 0.7, 0.9}, constant W,
          condensation checked against dew point of the dried air
      (b) wet-wall endpoint: outlet → saturation at T_g (evaporative coupling; humidifies)
      (c) evaporative floor: outlet cannot cross the wet-bulb of the dried air
  → outlet reported
```

Standard formulas used (verbatim from the script docstring):
- Magnus–Tetens saturation pressure: e_s(T) = 6.1094·exp(17.625·T/(T+243.04)) hPa [S],
  screening-valid ≈ −40…+50 °C (mild extrapolation to ~65 °C occurs in desiccant solves — flagged).
- Humidity ratio: W = 0.621945·e/(P − e), P = 101.325 kPa [S].
- Moist-air enthalpy: h = 1.006·T + W·(2501 + 1.86·T) kJ/kg [S] — **identical to the project's own
  governing equation** in `openroot-build/.../data/assumptions/thermal_cascade_v1.yaml`
  ("moist_air_enthalpy"), so this chain is commensurable with the October corrected model.
- Dew point: inverted Magnus [S]. Wet bulb: bisection on the constant-enthalpy saturation line [S-form
  screening approximation; the exact thermodynamic wet-bulb differs by the liquid-water enthalpy term,
  <0.1 K in this range [A]].
- Desiccant outlet: root-solve h(T_D, W(RH_dry·e_s(T_D))) = h_in by bisection (monotone ⇒ unique root).

Self-checks printed by the run (limiting cases; reused by Section F):
| Check | Result | Verdict |
|---|---|---|
| e_s(35 °C) vs steam table 5.628 kPa | 5.618 kPa | −0.2% [S] pass |
| Zero humidity: W=0, h(25 °C)=1.006·25 | W=0.0, h=25.1500 | pass |
| Saturated 30 °C inlet → WB = 30.000 (no evaporative headroom) | 30.000 | pass |
| **35 °C/55% → WB ≈ 27.1 °C (prompt's own verification number)** | **27.105** | pass; round-1 SIM3 gave 27.11 |
| Desiccant enthalpy closure, max residual over all solves | 5.7×10⁻¹⁴ kJ/kg | pass |
| Cross-check vs round-1 SIM3 scenarios: 13 °C/80% → WB 11.09; 35 °C/20% → WB 18.72 | 11.093 / 18.72 | pass (independent implementations agree) |

## C.2 Documented-scenario results (tunnel at T_g = 13 °C [M anchor: "55 °F at 10 ft depth", Whitepaper_v1.0.md §3.2])

**SE Missouri summer design day — 35 °C / 55% [A pairing with the doc's "100F ambient" claim]:**
W_in = 0.01956 kg/kg, h_in = 85.41 kJ/kg, inlet T_dp = 24.61 °C, inlet WB = 27.11 °C.

| RH_dry | T_D (°C) | W_D | T_dp of dried air (°C) | WB_D (°C) | ΔW removed | q_regen ≥ (kJ/kg air) | T_out @ε=.5/.7/.9 (°C) |
|---|---|---|---|---|---|---|---|
| 5% | 64.74 | 0.00774 | 10.23 | 27.11 | 0.01183 | 29.0 | 38.87 / 28.52 / 18.17 |
| 10% | 56.90 | 0.01080 | 15.26 | 27.11 | 0.00876 | 21.5 | 34.95 / 26.17 / 17.39 |
| 20% | 48.26 | 0.01423 | 19.52 | 27.11 | 0.00534 | 13.1 | 30.63 / 23.58 / **16.53 CONDENSE** |
| 40% | 39.21 | 0.01786 | 23.14 | 27.11 | 0.00171 | 4.2 | 26.11 / **20.86 CONDENSE** / **15.62 CONDENSE** |

Readings:
- Adiabatic drying holds WB fixed (27.11 everywhere) — **the desiccant stage buys dew-point depression,
  not wet-bulb depression**. All the cooling leverage comes from the tunnel pulling toward T_g.
- Deep drying (5%) drives T_D to 64.7 °C: every joule of adsorption heat stays in the process air under
  the prescribed adiabatic idealization. Real wheels reject part of this through the rotor/regeneration
  stream, so 64.7 °C is an upper-bound-style artifact of the model the prompt specified — reported as-is,
  flagged, not hidden.
- **Condensation structure:** the "CONDENSE" flags occur exactly where the sensible outlet falls below
  the dried air's dew point. There is a condensation-free corridor: dry hard (RH_dry ≤ 10% puts T_dp,D
  at 10–15 °C, at/below the coldest swept ground) OR keep ground warm relative to T_dp,D. Shallow drying
  (40%) condenses at ε ≥ 0.7 even at T_g = 13 °C. In flagged regions the constant-W sensible model is
  invalid (condensing releases latent heat → true outlet warmer, plus water added back to the tunnel);
  treat those cells as **not achievable cooling**, per the condensation check the prompt asked for.
- q_regen ≥ 29.0 kJ per kg of air processed at 5% drying is a **lower bound** (latent heat of the removed
  water only). True regeneration includes desiccant sensible heat, wheel carryover, and duct losses
  [L]; Section E prices this properly.

**Whitepaper geothermal case — 13 °C / 80% [M: Whitepaper_v1.0.md §3.2]:**
h_in = 31.84 kJ/kg, WB = 11.09 °C. Drying to 5% gives T_D = 28.6 °C with T_dp,D = **−14.8 °C** — far
below any swept ground temperature, so no condensation anywhere in this family, but the regen cost
(≥15.3 kJ/kg air) buys nothing: the inlet was already cool, and the evaporative floor (WB 11.09 °C)
binds before T_g does. Best outlet in this family: 13.54 °C (ε=0.9, r=40%). **Conclusion: the
geothermal-pre-cool leg of the whitepaper chain is dominated by simply not using a desiccant at cool
inlets** — drying there is pure energy waste. [inference from the sweep]

**thermal_cascade_v1.yaml environment — 35 °C / 20% [M]:**
RH_dry targets of 20% and 40% are **infeasible by construction** (a desiccant cannot humidify: target
RH ≥ inlet RH). Feasible: 5% → T_D = 45.14 °C, T_dp,D = −3.2 °C, outlets 29.07/22.64/16.21 °C;
10% → 26.84/21.30/15.77 °C. The project's own YAML assumed "outlet_relative_humidity_fraction: 0.08"
with "outlet_temperature_c: 35.0" — i.e., it assumed a *non*-adiabatic desiccant stage (dried to 8% at
only 35 °C). Under strict adiabatic enthalpy conservation, 8%-class drying of 35 °C/20% air lands near
45 °C, not 35 °C. The YAML's assumption is therefore internally inconsistent with its own stated
adiabatic physics — a new cross-document finding for the register (C.6, F-C1).

## C.3 Full sweep (prompt-specified ranges)

Swept: T_amb ∈ {20,25,30,35,40} °C × RH_amb ∈ {20,35,55,80}% × RH_dry ∈ {5,10,20,40}% ×
T_g ∈ {10,13,16} °C [A per prompt] × ε ∈ {0.5,0.7,0.9}.
Result: **585 valid outlet rows; 15 desiccant problems skipped, all of them the impossible
"target RH ≥ inlet RH" class** (2 per hot-dry column set; none hit the >99 °C bracket cap).

- **Global minimum outlet temperature: 11.28 °C**, at the single most favorable corner of the entire
  grid: coolest humid inlet (20 °C/55%), shallowest drying (40%), coldest ground (10 °C), highest
  effectiveness (0.9). Independently recomputed outside the script: T_D = 22.77 °C → T_out = 11.28 °C. ✓
- **Is 35 °F (1.7 °C) reachable anywhere? NO.** Shortfall at the global best corner: **9.58 K**.
  Two independent floors bind: (i) the evaporative/wet-wall branch cannot cross the dried air's
  wet-bulb, and the minimum inlet WB over the whole grid is 9.2 °C; (ii) the sensible branch at ε ≤ 0.9
  and T_g ≥ 10 °C cannot go below 0.1·T_D + 9. Reaching 1.7 °C would require vapor-compression
  refrigeration or large-area night-sky radiative cooling — neither is in any document's chain.
  This confirms ledger ruling **AC-T-007 (35 °F = Target)** and round-1 SIM3 from a third independent
  direction. The INTEGRATED-ENTERPRISE-BRIDGE.md phrase "exit ~35°F even at 100F ambient" remains
  unsupported by any artifact in either share.
- Condensation-flagged cells: **85/585 (14.5%)** — clustered at shallow drying + high ε + cold ground.
- Wet-bulb/dew-point reporting per prompt: full per-row tables (WB_in, WB_D, T_dp,D, ΔW, q_regen,
  T_out, condense flag) are in `sim6_output.json`; scenario-level tables above quote them verbatim.

## C.4 Realistic outlet temperatures at wall effectiveness 0.5–0.9

Best realistic (non-condensing) outlets per documented scenario at T_g = 13 °C:
- SE Mo 35/55: **18.17 °C** (ε=0.9, r_dry=5%) … 17.39 °C (r=10%) — regenerative-corridor numbers.
- Geothermal 13/80: **13.54–13.99 °C** (desiccant unnecessary; floor is WB 11.09 °C).
- YAML env 35/20: **15.77–16.21 °C**.
At T_g = 10 °C the SE-Mo r=5% ε=0.9 outlet is **15.47 °C**; at T_g = 16 °C it is **20.87 °C**
(verified against `sim6_output.json` rows). Because T_out = T_D·(1−ε) + ε·T_g, the outlet tracks ground
temperature with slope **+ε**: ±3 K on T_g moves the outlet ±2.7 K at ε=0.9 but only ±1.5 K at ε=0.5 —
the stronger the wall coupling, the more the ground temperature matters directly. [derived from sweep rows]

**What ε really is here [A/L — stated plainly]:** ε lumps conduction through the wetted wall, evaporation
into the airstream, contact efficiency and residence time into one number. For a *wetted open-cell* wall
the heat and mass transfer are coupled (Lewis-relation behavior: wet-surface asymptote runs toward the
wb of the air, not toward T_g), so a single constant ε cannot be simultaneously right for dry-wall
sensible behavior and wet-wall evaporative behavior. The sweep deliberately reports the sensible branch
(prompt-specified) and names the wet-wall endpoint separately rather than blending them. Measuring ε for
an actual aerocement wall section is experiment T4 of the round-1 measurement plan
(`openroot-minimum-thermal-measurement-plan-*/THERMAL_MINIMUM_MEASUREMENT_PLAN.md`) — still unfilled.

## C.5 Assumptions & sensitivities (complete list)

1. T_g ∈ {10,13,16} °C [A per prompt]; 13 °C anchored to the docs' "55 °F at 10 ft" [M]. Real SE-Missouri
   deep-ground temperature is unmeasured in the corpus; ±3 K on T_g moves outlets by ±ε·3 K
   (+2.7 K at ε=0.9, +1.5 K at ε=0.5), since T_out = T_D(1−ε) + ε·T_g.
2. Strict adiabatic desiccant (h conserved) — prescribed by the prompt; overstates T_D vs real wheels
   (rotor heat rejection). Sensitivity: rejecting half the adsorption heat would halve (T_D − T_amb).
3. Magnus–Tetens extrapolated to ~65 °C in deep-drying solves (validation range ~50 °C) — error grows
   with T; at 64.7 °C the es uncertainty is a few percent [L]. Does not change any verdict (all gaps ≥ 9.5 K).
4. Constant barometric pressure 101.325 kPa [S]; site elevation unknown in corpus.
5. ε constant along the tunnel [A]; real ε varies with wetting state, fouling, flow rate. Biofouling of
   wetted open-cell walls is listed as an open risk in `INTEGRATED-ENTERPRISE-BRIDGE.md` itself.
6. Flow rate not modeled here: round-1 SIM2 showed stack-only flow through a wetted tunnel is
   10⁻⁵–10⁻⁴ kg/s at assumed permeability — at those flows the tunnel outlet ≈ inlet regardless of ε
   (residence time enormous but capacity tiny), and any fan-assisted version adds electric input that
   Section E must count. **The psychrometrics above are necessary-but-not-sufficient: they say what
   outlet temperature is possible per unit air, not that useful kW can be moved passively.**
7. Regeneration heat lower bound uses 2450 kJ/kg latent [L]; project enthalpy formula references 2501
   at 0 °C [S]. Using 2501 instead changes q_regen by +2%; verdicts unchanged.
8. Desiccant material not modeled (silica gel vs zeolite vs solid desiccant coatings have different
   equilibrium isotherms); only the outlet RH target is specified, per prompt.

## C.6 New findings for the register

- **F-C1:** `thermal_cascade_v1.yaml` assumes post-desiccant state (8% RH @ 35 °C) that violates its own
  adiabatic premise — strict adiabatic drying of 35 °C/20% air to 8% RH lands near 45 °C (this sim), and
  to 5% RH near 45–65 °C depending on inlet humidity. Either the YAML intends a heat-rejecting wheel
  (then say so and add the rejection term) or its outlet temperature is wrong.
- **F-C2:** At cool inlets (geothermal case), the desiccant stage is energy-negative for the goal: it
  spends ≥15 kJ/kg-air of regeneration to lower a dew point that was never the binding constraint;
  the WB floor (11.09 °C) binds first. The documents' chain order (desiccant → geothermal tunnel) is
  wrong-footed for cool-humid inlets; drying pays only at hot inlets where T_dp,D is the condensation
  obstacle. [inference from sweep]
- **F-C3:** 14.5% of the legal grid condenses; those cells must never be published as cooling capacity
  (they are physically dehumidification-with-return-moisture, i.e., a different machine).

## C.7 Verification status

Every number quoted in this report was recomputed independently of the script before delivery
(inlet states, T_D/W_D/T_dp at r=5%, the global-min corner 11.28 °C, WB checks vs the prompt's 27.1 °C
and round-1 SIM3's 27.11/11.09/18.72). Figure `figC1_reachable_outlet_map.svg`: XML well-formed,
16 polylines, zero out-of-canvas points; Panel A plots sensible outlet vs ambient RH (color = RH_dry,
dash = T_g/ε pair, black dashed = the unreachable 1.7 °C target), Panel B plots the condensation margin
(negative = condenses). Full 585-row grid lives in `sim6_output.json`.

---

*Section C complete. Stopping per instruction; awaiting "continue" for Section D (shape optimization
with Pareto front).* 

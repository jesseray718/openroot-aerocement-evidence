# Round 2 — Section F: Verification

Per `aero_prompt2.txt` §F: tests for limiting cases (zero humidity; saturated inlet means no
evaporative cooling; energy-balance closure; 35 °C/55% RH → about 27.1 °C wet bulb), printed as a
check table. Implementation: `/data/out/round2/sim/sim9_verification.py` (stdlib Python; exit 0).
The suite imports the ACTUAL shipped functions from sim6 (single source of truth) rather than
reimplementing them, re-derives the sim8 ledger identities independently at full precision, and
sweeps the saved outputs of sim6/sim7/sim8 for structural invariants and NaN/Inf hygiene.
Outputs: `sim/sim9_output.txt` (the table below, verbatim), `sim/sim9_output.json`.

Method notes, stated per prompt discipline:
- Wet-bulb primary method: constant-enthalpy bisection on saturation enthalpy [S-form screening];
  thermodynamic liquid-water correction omitted (<~0.2 K at these conditions) [A/L, flagged].
- Independent cross-check for the mandated 27.1 °C: **Stull (2011) empirical formula** — the same
  formula quoted inside `Whitepaper_v1.0.md` §3.2 [M]. Stull is a ±0.5 °C-class fit [L] and is
  never the arbiter; its tolerance here is deliberately loose.
- Steam-table anchors: es(0 °C)=0.6117 kPa, es(35 °C)=5.628 kPa [S].

## F.1 Check table (transcribed from `sim/sim9_output.txt`; two long test names wrap to a second
line and one F-7a note is elided with "..." — the saved file is authoritative)

```
ID     Test                                                                           Expected     Computed      Tol  Verdict
F-1a   zero humidity: W=0 exactly                                                          0            0    1e-12  PASS
F-1b   zero humidity: h(25C)=1.006*T                                                      25.15        25.15    1e-09  PASS
F-1c   zero humidity: dew point guarded (returns None, no crash)                          None         None        -  PASS
F-1d   zero-ish humidity: WB finite and << T (max headroom)                              < 20C        8.18        -  PASS
       note: approaches the ice/sublimation regime physically; model stays liquid-water
F-1e   desiccant solve from dry inlet (RH 10% -> 5%): converges                           True         True        -  PASS
F-2a   saturated 30C: WB == T (zero evaporative headroom)                                 30           30     0.01  PASS
F-2b   saturated inlet: headroom T-WB == 0                                                 0            0    0.011  PASS
F-2c   desiccant target == inlet RH rejected (no drying work possible)                   False        False        -  PASS
       note: target RH >= inlet RH (desiccant cannot humidify)
F-2d   99.9% RH: headroom shrinks continuously (<0.2K)                                  <0.2K       0.014        -  PASS
F-3a   adiabatic desiccant: max |h_out-h_in| over 24-state spread (kJ/kg)                  0  5.68434e-14    1e-09  PASS
F-3b   closure: dh via decomposition == dh via constant-W ground route (kJ/kg)            51.7        51.71     0.02  PASS
       note: two algebraically independent routes agree; S1 dh=51.71
F-3c   decomposition sens+lat+cross == dh (residual)                                         0 -7.10543e-15    1e-09  PASS
F-4a   WB(35C,55%) primary (constant-h bisection) ~ 27.1C                                 27.1       27.105     0.15  PASS
       note: prompt's verification number; round-1 sim3 independently gave 27.11
F-4b   WB(35C,55%) Stull-formula cross-check within its accuracy class                   27.11        27.56      0.6  PASS
       note: Stull is a ~+-0.5C-class empirical fit [L]; never the arbiter
F-4c   es(35C) vs steam table 5.628 kPa                                                 5.628        5.618     0.02  PASS
F-4d   es(0C) vs steam table 0.6117 kPa                                               0.6117       0.6109    0.005  PASS
F-5a   sim6 rows: WB_D == WB_in within 0.05K for all 585 rows (enthalpy conservat            0            0        0  PASS
F-5b   sim6 rows: Tdew_D <= WB_D (physical ordering) in all rows                             0            0        0  PASS
F-5c   sim6 rows: condense flag == (T_out <= Tdew_D) equivalence (outside 0.011K rounding   0            0        0  PASS
       band)
F-5d   es(T) strictly increasing over [-40,100]C (140 pts)                                   0            0        0  PASS
F-6a   sim7 rows: dT_db never exceeds ground-limited ceiling 51.74K (violations i            0            0        0  PASS
F-6b   sim7 rows: passive flag == (H_req <= 6m) equivalence                                 0            0        0  PASS
F-6c   sim7 rows: fan_W == 0 whenever passive                                               0            0        0  PASS
F-6d   sim7 rows: no fan-assisted FEASIBLE row exceeds 100W cap                             0            0        0  PASS
F-6e   sim7 rows: feasible => cond_ok and ice_ok                                            0            0        0  PASS
F-7a   sim8 cases: independent full-precision re-derivation of ledger identities             0            0        0  PASS
       (decomposition sum, R_th=dh/qreg) + stored-JSON match within rounding (7 cases)
       note: S1 SE-Mo summer design:sum_res=7.1e-15,r_res=0.0e+00; ...
F-8a   no NaN/Inf anywhere in sim6/7/8 outputs                                               0            0        0  PASS

TOTAL: 27/27 PASS
FAILED: none
```

## F.2 Reading of the four mandated groups

**Zero humidity (F-1):** W collapses to exactly 0; enthalpy reduces to the dry-air term 1.006·T;
the dew-point function returns None instead of crashing or returning −∞; at the dry extreme the
wet-bulb sits far below dry-bulb (maximum evaporative headroom, computed 8.18 °C at a 25 °C inlet);
and the desiccant root-solver still converges from a dry-but-realistic inlet. Caveat carried in the
table itself: toward true zero humidity the physical system enters sublimation/ice territory that
this liquid-water model does not represent — fine for screening, wrong domain for frost designs.

**Saturated inlet ⇒ no evaporative cooling (F-2):** at RH=100%, WB equals dry-bulb to machine
precision (headroom 0.000 K); at 99.9% the headroom shrinks continuously to 0.014 K (no cliff);
and the desiccant solver correctly REFUSES any outlet-RH target ≥ inlet RH (it cannot humidify).
This is the formal statement of why the geothermal-case chain (Section E, S2) degenerates to
R_th ≈ 1.01 dehumidification-at-parity: near-saturation inlets have no evaporative leverage, and
the corpus documents that never say so.

**Energy-balance closure (F-3):** three independent closures hold. (a) Adiabatic desiccant solves
conserve enthalpy to 5.7×10⁻¹⁴ kJ/kg across a 24-state spread of inlets × dryness targets.
(b) The S1 service figure agrees between two algebraically independent routes — the ambient→supply
decomposition AND the constant-W ground-rejection route ((1.006+1.86·W_D)(T_D−T_s)) — at 51.71 kJ/kg.
(c) The decomposition identity sens+latent+cross ≡ dh holds at −7.1×10⁻¹⁵ (machine epsilon level).

**Mandated number (F-4):** WB(35 °C, 55%) = **27.105 °C** by the shipped constant-h bisection
(prompt expects ~27.1 ✓); round-1 SIM3's independent implementation had given 27.11; the Stull
formula quoted inside the project's own whitepaper gives 27.56 — within its declared ±0.5–0.6 °C
accuracy class but visibly warmer, which is exactly why Stull was designated non-arbiter. Magnus
anchors match steam tables at both ends of the used range (−0.18% at 35 °C, −0.13% at 0 °C).

## F.3 Structural invariants on saved outputs (F-5…F-8)

Beyond the mandated cases, the suite proves properties OF THE DELIVERED DATA, not just the model:
- **sim6 (585 sweep rows):** WB_D ≡ WB_in everywhere (adiabatic conservation propagated through
  every row); T_dp ≤ WB physical ordering unbroken; every condense flag equals the recomputed
  (T_out ≤ T_dp) test outside a 0.011 K rounding band — i.e., the 85 CONDENSE cells reported in
  Section C are exactly reproducible from stored state; es(T) monotone over −40…100 °C.
- **sim7 (396 shape rows):** no dT_db exceeds the ground-limited ceiling; passive flag ≡ (H_req≤6 m);
  fan watts zero exactly when passive; NO feasible fan-assisted row violates the 100 W cap; every
  feasible row satisfies condensation and ice constraints — the Section D feasibility taxonomy is
  internally consistent.
- **sim8 (7 ledger cases):** each case's ledger identities were RE-DERIVED at full precision from
  raw inputs through an independent code path inside sim9 (not by calling sim8), matching to
  machine epsilon; the stored rounded JSON values then match those full-precision results within
  propagated storage rounding (dh 2 dp, q_regen 1 dp, R_th 3 dp). This is what caught the earlier
  S3b rounding artifact (stored R_th 10.093 vs 10.167 recomputed from rounded components) as a
  STORAGE-PRECISION effect, not a computation error — the full-precision identity holds at 0.0.
- **NaN/Inf hygiene:** recursive scan of all three output JSONs finds zero non-finite floats.

Two display bugs were found and fixed during this section's own development (string truncation
swallowing scientific notation; a `%`-format misuse) — noted here because a verification suite
that hides its own defects is worse than no suite. Final state: 27/27 PASS, FAILED: none.

## F.4 What this verification does NOT establish

Passing these tests proves internal consistency, numerical hygiene, and correct behavior at the
tested limits of the MODELS BUILT IN SECTIONS B–E. It proves nothing about physical reality:
every input remains [M-target]/[S]/[L]/[A]-labeled, no measurement exists anywhere in either
share for any system, and the correlation set (Ito/Dravid, pore-scale Nu, ε) is unsourced even
inside the project's own tooling (Sections B/D findings stand). The verification table certifies
the arithmetic; the coupon program (Section B experiments E1–E6, measurement plan T1–T4) is the
only path to certifying the material. That distinction is the whole point of the ledger discipline
this program has built around itself.

---

*Section F complete. Stopping per instruction; awaiting "continue" for Section G (GitHub-dissemination
repo structures under /data/out/round2/repos/, layered licensing scaffolding, CI, pre-publication
checklist).* 

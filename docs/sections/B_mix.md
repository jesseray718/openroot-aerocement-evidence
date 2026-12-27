# Round 2 — Section B: Mix analysis (stator + AR glass fiber + closest-packing logic)

Scope per `aero_prompt2.txt` §B: inspect the stator-driven mix with alkali-resistant (AR) glass
fiber and the closest-packing-of-spheres reasoning; test the packing logic quantitatively against
the 70–85% porosity target; derive implied cell shape/film thickness; register where the notes
are consistent or inconsistent; estimate how high-shear stator mixing could affect fiber length,
dispersion, foam stability and cell-size distribution; write the experiments that would test it.

Quantitative work: `/data/out/round2/sim/sim5_packing.py` (stdlib Python, run clean) with outputs
`sim5_output.json/.txt` beside it and figure `/data/out/round2/figures/figB1_porosity_density_conflicts.svg`.
Label key: **[M]** quoted from a share document (design intent/target, never measurement);
**[S]** standard/physical constant or exact formula; **[L]** literature-order value, nothing in the
corpus measures it; **[A]** assumption declared here. Nothing in this section is measured — the
corpus contains zero physical measurements for any mix (verified round 1 §7 and re-verified by
this section's sweeps).

Documents inspected for this section (all deduped; canonical paths):
- `aerocement/home/jesse/aerocement/docs/MATERIAL_SCIENCE_NOTES.md` (round-1 read; re-used)
- `aerocement/home/jesse/openroot/docs/AEROCEMENT_COMMONS.md` (working draft, committed 2026-11-28;
  self-declared "not sealed… no performance figure in this text has been measured")
- `aerocement/home/jesse/repo_audit_workspace/wisdom-scaffold/AEROCEMENT_SPECIFICATION.md`
- `aerocement/home/jesse/src/aerocement-calc/bin/cpf_blend.py` (+ its calibration-card output format)
- `aerocement/home/jesse/workareas/aerocement-overhaul-20260927_233818/mixes/MIXES.md`
- `alt/home/jesse/Desktop/openroot/volumetric/aero-disc/path_b/SCIENTIFIC_OUTLINE.md` and
  `docs/WHITE_PAPER.md` (round-2 Section A reads)
- `aerocement/home/jesse/code/core/openroot/skills/openroot-aerocement/references/thermo_books.md`
  ("MODEL until H-003" governance note; public base mix)
- `aerocement/home/jesse/kai-sandbox/aerocement/Whitepaper_v1.0.md` composition table (round-1 read)

---

## B.1 What the documents actually claim about the stator mix

| Claim | Source | Class |
|---|---|---|
| Rotor-stator high-shear mixing "can drive bubble diameters progressively smaller"; S/V ∝ 1/r; finer pores → stronger capillary action, better permeability; "an optimization target, not a requirement" | MATERIAL_SCIENCE_NOTES.md §Bubble Size Optimization | mechanism [L-direction], magnitudes absent |
| Hypothesis framing: stator mixing changes pore-size distribution vs drill mixing — "a hypothesis to be tested, not a claim" | RESEARCH_BRIEF_AEROCEMENT.md §Our hypothesis | honest hypothesis [M] |
| Stator regime yields "near-monodisperse population of stabilized voids approaching the random close packing limit (~64% volume fraction)… the single most decisive process variable" | AEROCEMENT_COMMONS.md §3.1 | assertion, unmeasured [M] |
| Cell-wall rupture (closed→open) is "a percolation transition… sharp"; a line marked on the mixing container is "a complete and sufficient process controller"; CPF tunable by stop-line placement | AEROCEMENT_COMMONS.md §3.1 | mechanism assertion [M]; operationalized by cpf_blend.py |
| Thixotropic gel: shear-thinning under stator, immediate yield-stress recovery on casting, "preventing micro-bubble coalescence and phase separation during curing" | wisdom-scaffold AEROCEMENT_SPECIFICATION.md §1 | rheology assertion [M], no rheometry anywhere |
| High shear reduces mean bubble diameter; "practical floor currently tens of microns with mechanical foaming"; gel yield stress holds the bubble network while matrix sets; allows controlled interior wall rupture with closed outer skin | aero-disc path_b/SCIENTIFIC_OUTLINE.md | targets [M]: skin 800–1200 kg/m³ ≥5–8 MPa; core 400–900 kg/m³ ≥2–3 MPa |
| AR glass: ≥20% ZrO₂ required; E-glass degrades at pH >12.5; "converting a 5-year material into a 50-year material" | AEROCEMENT_COMMONS.md §3.1; SPECIFICATION §3; Whitepaper composition table (20–30 g/kg cement) | chemistry direction [L], durability multiplier rhetorical [M] |
| Mix registry: "OpenCell 0.3mm / stator-mixer micro-bubble / AR glass fiber" graded **B = bench-tested**, status "calc verified" | MIXES.md | **contradicted by absence**: no bench data, photos, or logs for this mix exist in either share [finding F6] |

## B.2 Packing logic tested quantitatively (sim5)

Limits used: FCC/HCP ordered packing = π/(3√2) = **74.05% solid fraction** [S exact]; random close
packing (RCP) **63–68%** [L, source-variance noted]; random loose packing 55–60% [L]; simple cubic
52.4% [S]. Careful with conventions: these are *solid* fractions; void fraction = 1 − solid.

Findings, in order of load-bearing importance:

1. **The 70–85% porosity target is above every monodisperse-sphere packing limit.** Void fraction
   ≥74.05% cannot arise from packing rigid identical spheres in any regime (ordered or random).
   Only the 70–74% sliver is arguable via slight cell deformation; 74–85% requires coalesced /
   non-spherical cells, a bimodal distribution filling interstices, or counting paste
   microporosity as "porosity". No document states any of these mechanisms. The whitepaper itself
   hedges ("Target porosity: 70-85% (pending validation)" [M]) — but pending validation is not the
   same as knowing the number is geometrically strained at its top end.
2. **AEROCEMENT_COMMONS's "~64% near-monodisperse" stator claim and the 70–85% material target are
   different numbers describing the same material.** They reconcile only if post-packing cell
   deformation/coalescence adds void volume beyond packing — which no document says. As written,
   the platform paper's headline process claim (64%) undershoots the material papers' target
   (70–85%) by 6–21 points. [finding F1]
3. **BUILD-001's density band maps inside the porosity band, one-sidedly.** 500–700 kg/m³ at the
   6:12 cement:sand blend solids (2798 kg/m³ [derived from M quantities + S densities]) = 75.0–82.1%
   porosity. A sample hitting the whitepaper's low end (70% → ~839 kg/m³) would FAIL BUILD-001's
   ≤700 ceiling; both target sets are mutually satisfiable only for porosity ≥ ~75%. [finding F2]
4. **The Phase-0 slab recipe as written lands outside every band**: recomputed here (not copied
   from round 1): ~87% implied void fraction, ~370 kg/m³ dry-as-poured. Either the slab is meant
   lighter than any stated target, or the solids-per-volume are short. [finding F3; matches round-1 SIM1]
5. **"Apollonian packing theory minimizes interstitial voids between cement grains"**
   (SPECIFICATION §2) is conceptually muddled: Apollonian packings are fractal constructions whose
   limit has vanishing voids by infinite recursion; granular interstitial optimization in concrete
   is Fuller-type gradation territory. The sentence also promises "maximum compressive strength for
   a given density" from *closed-cell* micro-spheres — while the whole thermal program needs
   *open* cells. Two documents, two opposite cell-topology goals, no reconciliation stated.
   [finding F4]
6. **S/V formula in MATERIAL_SCIENCE_NOTES verifies exactly**: 3φ/r gives 2,250 m²/m³ (φ=0.75,
   r=1 mm) and 4,500 (r=0.5 mm) — both MATCH the notes' printed values (sim5 §3). The notes are
   arithmetically sound where they do arithmetic.
7. **Implied film thickness** (concentric space-filling-cell model [A]: δ = r(φ^(−1/3) − 1)):
   at the "OpenCell 0.3mm" cell size (r=0.15 mm), φ=0.75 → δ ≈ 15 µm — a plausible
   surfactant-film scale, so the cell-level target is geometrically self-consistent; φ=0.85 →
   δ ≈ 8 µm, thinner than drainage-stable films under cement self-weight would plausibly remain
   [L/A]. Reading: very high porosity at small cells demands gelled (yield-stress) films, not just
   soap — which is exactly the xanthan's job, and the reason the gel rheology (B.3/E4) is the
   pivot measurement.
8. **cpf_blend.py's calibration card mixes conventions**: its "φ (void fraction)" column lists
   SC = π/6 ≈ 0.5236, RCP ≈ 0.64, CPF = π/(3√2) ≈ 0.7405 — these are the classic *solid* packing
   fractions, not void fractions (void at RCP would be ~0.36). Taken literally as the header says,
   the stop lines encode the wrong expansion factors. [finding F5] Compounding it: the CLI imports
   `aerocement_calc.cpf_blender` (line_ml, v0_max_ml, calibration_card, take_record) and **that
   module exists nowhere in either share** — the tool cannot run as delivered; only the wrapper
   survived. The stop-line-as-instrumentation idea is worth keeping; the code and the card's
   convention both need reconstruction. [finding F7]

Figure `figB1_porosity_density_conflicts.svg` plots ρ_dry = 2798·(1−φ) against the two target
bands, the packing-limit verticals (RLP/RCP/FCC-HCP), and the Phase-0 point.

## B.3 Estimated effects of high-shear stator mixing (every effect labeled)

No effect below is measured. Order-of-magnitude anchors only.

| Effect | Estimate | Label |
|---|---|---|
| **Cell-size distribution shifts smaller & narrows** | Kolmogorov–Hinze breakup scale d_max = 0.72(σ/ρ)^{3/5}ε^{−2/5}: ≈228 µm at ε=50 W/kg down to ≈36 µm at ε=5,000 (σ=0.03 N/m [L], ρ_mix=1500 kg/m³ [A], ε bracket [A]). Same order as SCIENTIFIC_OUTLINE's "practical floor tens of microns" [M]. Direction agrees with MATERIAL_SCIENCE_NOTES; magnitudes unmeasured. | [S-form] + [L]/[A] inputs |
| **Fiber length decreases with stator passes** | Mechanism standard in composite processing [L]. Commercial chopped AR-glass staples commonly ~12–25 mm [L — off-corpus general knowledge; the corpus never states a fiber length]. Residual mean length after repeated high-shear passes plausibly single-digit mm [A]. **Consequence: the FOUR_WAY_COMPARISON_PLAN's "hold constant: fiber type, length, mass" cannot hold across mixing-route arms unless post-mix fiber length is measured — high shear is itself a length-changing variable. Experiment-confounder, see E3.** | [L]+[A]; confounder flagged [finding F8] |
| **Dispersion improves then degrades** | Better wet-out/fewer tangles up to an optimum; over-shear rolls fibers into balls and strips adsorbed surfactant layers [L qualitative]. Optimum window unknown [A]. Pre-mix decision sheet already lists "fiber clumping" as a stop condition [M] — consistent with this being a real failure mode the author has seen. | [L]/[A] |
| **Foam stability vs drainage** | Smaller cells → higher Laplace pressure (r=0.15 mm → 667–933 Pa for γ=0.025–0.035 N/m [L]) → faster disproportionation (gas diffusion large→small cells) unless films are immobilized. Buoyant-immobilization yield-stress threshold τ_y ≳ (2/3)Δρgr ≈ 1 Pa (r=0.15 mm) to 6.5 Pa (r=1 mm) [S-form, Δρ≈water-air]. Xanthan 15 g/L gel [M composition] must supply that τ_y plus resist cement-particle Loading; no rheometry exists in corpus. The gel's real job is kinetic: hold bubbles through the 1–2 h set window [M]. | [S-form]/[L]/[A] |
| **Closed-skin/open-core duality (Path B)** | Controlled interior wall rupture with intact exterior skin requires a shear/stability gradient through the part depth — asserted, mechanism unstated beyond "yield stress holds network while matrix sets" [M]. Untestable as written; E6 below makes it testable at coupon scale. | [M] assertion |
| **Carbon interaction** | MATERIAL_SCIENCE_NOTES's revised understanding (carbon disperses in paste as bulk absorber; does NOT nucleate or anchor bubbles) is consistent with everything above and removes a spurious coupling. Absorptivity remains an assumed 0.90–0.98 per ledger AC-T-002. | [M] + ledger |

## B.4 Consistency verdict summary

Consistent: S/V arithmetic (exact match); carbon-revision coherence; thixotrop-yield-stress logic
direction; stator-smaller-cells direction vs Hinze scale; pre-mix stop-conditions matching known
failure modes; geochemistry direction for AR-glass/ZrO₂.

Inconsistent / unsupported (register F1–F8 above): 70–85% vs packing geometry; commons-64% vs
material-target 70–85%; BUILD-001 one-sided conflict; Phase-0 recipe outside all bands;
Apollonian-packing mislabel + closed-vs-open goal contradiction; cpf card convention error;
missing cpf_blender module; MIXES.md "bench-tested" grade with no bench data; fiber-length
confounder in the four-way plan; carbon doses stated on four non-normalized bases (2.7 vs 6.25 wt%
dry solids = 2.3× spread; sim5 §5); five mutually inconsistent strength targets (5–10, 10–20,
~3.4, ≥15-OPEN, 5–8/2–3 MPa) with thermo_books.md explicitly withholding a number pending test
C39 — the newest governance artifact is the only one refusing to print one.

## B.5 Experiments that would test all of this (cheapest first; all coupon-scale per the existing safety boundary)

| # | Experiment | Tests | Kit & cost | Pass signal |
|---|---|---|---|---|
| E1 | **Three-regime coupon set**: one base formula (thermo_books public base: 15 g xanthan + splash alcohol + 60 ml Dawn + 1 L water, sit 5–10 min; 1 vol gel : 2 vol Portland [M]), split into hand-stir / paddle-drill / stator arms; pour identical molds; section, photograph with scale ruler, count cells | stator hypothesis (#249); commons ~64% claim; cell-size distribution shift | molds from cardboard + plastic (Phase-0 pattern), phone camera, kitchen scale; ~$20 beyond materials | measurable d_mean and distribution-width difference between arms; if none → stator claim falsified at coupon scale |
| E2 | **Stop-line / expansion metrology**: reconstruct cpf_blender (formula is 3 lines once convention fixed: φ_void = 1 − V₀/V_foam); mark jar lines; film blend rise by phone; compare predicted vs observed expansion per arm | "line = complete process controller"; percolation-sharpness claim; F5/F7 fixes | jar, marker, phone video; $0 | stop-line position predicts open/closed classification reproducibly across ≥3 batches |
| E3 | **Fiber-length retention**: sieve/photograph AR-glass fiber length distribution in mix BEFORE and AFTER stator passes (N≥50 fibers per condition, image measure); repeat at 2 shear levels | F8 confounder; fiber-breakage magnitude [A→measured] | printer/scanner for images, free imageJ-class counting; $0 | quantified L̄(passes); four-way plan amended to record post-mix length per arm |
| E4 | **Gel rheology minimum**: yield stress of the 15 g/L xanthan gel by inverted-cylinder slump (fill, lift, time to flow) or fall-ball viscometer; compare against sim5 thresholds (≈1–6.5 Pa immobilization band) | "non-slumping gel" claim [M]; stability budget in B.3 | cylinders/tube, stopwatch, steel balls; <$15 | τ_y estimate ≥ threshold for chosen cell size, or recipe adjusted |
| E5 | **Film drainage race**: bubble-column half-life in gel vs plain soap water, photo timelapse | xanthan's pore-stabilization role (the actual mechanism credit) | two clear containers, phone; $0 | gel columns persist orders of magnitude longer → mechanism confirmed at demo scale |
| E6 | **Skin/core duality coupon**: one pour with delayed surface shear (torch-pass on top only) vs uniform mix; section and classify cells at face vs interior | Path B dual-structure assertion (B.3 row 5) | as E1 + heat gun; ~$10 | closed skin band + open core visible in section, or claim downgraded |

Each experiment outputs raw data first (photos/counts/times), calculations second, and every
resulting number gets an evidence class per the standing ledger rule. E1–E5 together cost less
than $50 beyond materials already planned in the Phase-0 work order, and E1 is the experiment
AEROCEMENT_COMMONS.md itself calls "minimal decisive… in one afternoon" — the corpus has been
proposing it since July and never running it.

---

*Section B complete. Stopping here per instruction; awaiting "continue" for Section C.*

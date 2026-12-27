# Round 2 — Section A: Alternatives inventory & comparison

Scope: the **Aero-Disc** design and the **black locust RMH (thermal labyrinth)** material, both
newly present under `/data/share/alt` (added 2026-12-27 04:25), compared against the round-1
**Node Zero panel** system. Written per `aero_prompt2.txt` §A. Nothing under /data/share or
/data/out (round 1) was modified. Credential-like files found by name screen are listed in
`SECRET_PATHS.txt` (paths only; contents never read or quoted).

Pre-read pass (per prompt rules): `alt/` enumerated (3,560 files, 33 MB), every file
SHA-256 hashed (`_work/sha256_alt.txt`, `_work/filelist_alt.tsv`); 181 unique contents in alt,
of which 148 are new versus the round-1 share. Reading limited to aero-disc / black-locust-rmh /
RMH-labyrinth scope, newest-first, clone fleets skipped.

Canonical paths used below (all under `/data/share/alt/home/jesse/` unless noted):
- Aero-Disc repo: `Desktop/openroot/volumetric/aero-disc/` (byte-identical copy at
  `src/openroot/volumetric/aero-disc/`; ~50 further copies under dossier/archive trees).
- Black-locust-rmh repo: `src/black-locust-rmh/`.
- RMH handbook/spec/cost/model/reports: copies under
  `pods/_phone_dump_20261225/home/openroot/data/attic/friction-salvage-20261103T120725Z/salvage/20260912-134943/repo-root/`
  and `pods/_phone_dump_20261225/shared/openroot-BACKUP-1788650115/` (many duplicates).
- Panel system: round-1 share paths, summarized in `/data/out/inventory.md` §3.

---

## A.1 What each design is

### Aero-Disc (`Desktop/openroot/volumetric/aero-disc/`)
A short, multi-start helical **wet-media disc** — a volumetric passive heat/mass exchanger sized
to run entirely on chimney buoyancy. White paper v0.1 (2026-07-25, `docs/WHITE_PAPER.md`):
"pressure drop remains below the buoyancy head of a modest residential solar chimney (≈5–6 Pa)";
Dean vortices claimed to give "2–4× heat- and mass-transfer enhancement"; design target
0.18 m³/s, NTU ≥ 3, sensible capacity "1.7–3.8 kW depending on approach temperature".
Locked Path-A geometry (`design/FLAT_CARDBOARD_DESIGN_GUIDE.md`): OD 780 mm, axial 190 mm,
face area 0.478 m², 7 starts, 10 mm channel hydraulic diameter, 25 mm coil radius, 80 mm pitch,
25–35 mm greenhouse air gap; flat cardboard snap-fit pieces joined with acetone+silicone membrane,
filled with open-cell black aerocement. Path B (`path_b/SCIENTIFIC_OUTLINE.md`): high-shear
stator + thixotropic gel producing a dual-structure material — closed-cell skin
(800–1200 kg/m³, ≥5–8 MPa, near-zero permeability) around an open-cell core
(400–900 kg/m³, ≥2–3 MPa, high permeability) — intended as feedstock for an open-source
cement 3D printer (`path_b/3D_PRINTER_ROADMAP.md`). Sizing tool: `scripts/porous_exchanger_design.py`
v2.2 (stdlib Python, Termux-safe), using Dean-number geometry plus Ito friction and Dravid Nusselt
correlations for the spiral, laminar/turbulent duct formulas for straight channels, and Ergun
equations for an open-bed alternative. License: CC-BY-SA 4.0 (hardware/docs) + GPL-3.0 (software),
no patents (`LICENSE`).

### Black locust RMH + thermal labyrinth (`src/black-locust-rmh/`, specs in salvage copies)
A **rocket-mass-heater-based heat system** fed by annually coppiced black locust
(*Robinia pseudoacacia*), integrated with the H-003 cascade: RMH → primary radiant heat;
secondary underground labyrinth for storage; tertiary Stirling electricity; exhaust to
greenhouse/water warming (handbook `DV.GEN.BL.RMH.001.md`; full spec
`docs/specs/black-locust-carbon-negative-energy-v1.md`, v1.0 2026-07-10, CC-BY-SA 4.0).
Spec-sheet figures (all quoted, none sourced inside the document): RMH combustion efficiency
"90–95%", heat retention "12–24 hour storage", thermal mass "4–8 tons (stone, concrete, cob)",
growth "12–15 ft/year", heat content "26M BTU/cord" vs pine 16M, sequestration
"20–30 tons C/hectare/year", net claim "−15 tons C/hectare/year". Cooling-side modeling lives in
`rmh_labyrinth_model.py` (energy-matching: heat demand served by RMH, cooling demand by labyrinth,
electrical fallback priced at heat-pump COPs — delivery efficiencies are fields of the model, i.e.
inputs, not results). A dome-package cost sheet
(`.../black-locust-rmh/docs/construction/materials/single_dome_pneumatic_costs.md`) totals
"$18,677" materials, including "$12,000" for 120,000 kg of labyrinth concrete.

### Node Zero panel (round 1, for comparison)
1.5 m² volumetric solar air heater, wet open-cell aerocement over a copper coil, stack-driven;
BOM and procedure in
`/data/share/aerocement/home/jesse/src/openroot/library/kai-sandbox/github-repos/openroot/projects/aerocement/START-HERE.md`;
graded claims in `/data/share/aerocement/home/jesse/aerocement-panel-v0/CLAIMS.md`; round-1
analysis in `/data/out/inventory.md` and `/data/out/significance.md`.

---

## A.2 Comparison on the required axes

| Axis | Panel (Node Zero) | Aero-Disc | Black locust RMH labyrinth |
|---|---|---|---|
| **Thermal function** | Solar-to-air heat capture (absorber); feeds hot battery | Compact wet-media exchanger inside a stack flow; replaces the long labyrinth's pressure resistance so the cascade can run fan-free; optional greenhouse-gap boost | Fuel-to-heat conversion (dispatchable, night/cloud-independent) + ground/mass storage; cooling side served by labyrinth as sink in the integration docs |
| **Mass** | ~68 kg wet mix per 1.5 m² panel [derived: round-1 SIM1 from quoted 150 lb] | Disc block ≈ 0.09 m³ from locked geometry (0.478 m² × 0.19 m); at Path-B core densities 400–900 kg/m³ → ~36–82 kg aerocement + cardboard frame [derived arithmetic from quoted values; no BOM exists in repo] | RMH mass "4–8 tons" [M:spec table]; labyrinth concrete 120,000 kg in dome package [M:cost sheet] |
| **Cost** | $347–$407 recomputed from its own BOM, overlapping the claimed $360–$480 (round-1 SIM4) | No BOM/pricing anywhere in the repo — cardboard, acetone/silicone, cement quantities unpriced [absence verified by search] | Dome+tool package $18,677 materials excl. labor [M:cost sheet]; RMH itself unpriced |
| **Buildability** | Medium: formwork, pour discipline, 21-day cure non-negotiable | High on Path A (flat cardboard, snap-fit tabs, no metalwork); Low on Path B (stator rheology control, printable gel, dual-cell structure) | Low-medium: ton-scale mass construction, combustion tuning/emissions, plus agronomy (coppice establishment, multi-year) |
| **Evidence level** | Simulated + target only. Corrected screening model theoretical; no physical measurement (round-1 inventory §7) | Simulated + target only. `porous_exchanger_design.py` is a sizing tool with literature correlations; white paper §7: "Measured ΔP of the first physical disc is still required"; ACRE-0001 `next_physical`: "Build first cardboard Aero-Disc and measure real ΔP at 0.18 m³/s" | Simulated + literature-assertion only. Comparison report header self-grades: "STATUS: MODEL — trial.A1.sample … Do not publish as a hang" (`RMH_LABYRINTH_COMPARISON_BOX.md`); `FIRST_DELTA_T.md` exists precisely because "one measured joule number that is not simulated" did not yet exist; no `first_measured_joules.jsonl` found anywhere in the share |
| **Risk** | Permeability unknown dominates whether stack flow exists at all (round-1 SIM2); 35 °F outlet unreachable evaporatively (SIM3); recipe/volume inconsistencies (SIM1) | ΔP budget extremely tight (≈5.6 Pa available vs losses); wet-media + cardboard membrane durability "unproven" under cyclic loading (white paper §7); NTU correlations validated for dry channels — wetted/misted transfer differs [inference]; doc-vs-script geometry drift (see A.4) | Combustion efficiency/emissions claims unsourced in-doc; carbon-negative accounting rests on root-sequestration rates that are contested literature values presented without citation [inference]; 4–8 t mass is a structural/laborscale project; "wealth pathway" ledger entries (`ledger/transmutation_ledger.jsonl`, 20 entries) are governance records, not physics |
| **Fastest convincing demo** | Coupon pour + 30-second water-absorption test (~$15, round-1 explain_demo) | Build Path-A cardboard disc and measure ΔP at design flow — the repo's own declared next step. Caution: 5.6 Pa ≈ 0.6 mm water column [standard conversion: 1 mm H₂O = 9.81 Pa], so a plain water manometer cannot resolve it; needs a digital micro-manometer or inclined manometer [inference on instrument choice] | `FIRST_DELTA_T.md` protocol verbatim: one thermometer + one thermal mass + sun/warm surface + timer → first measured joule (~$0–20). Demonstrates the RMH/storage leg only, not the labyrinth cooling leg |

## A.3 Which evidence is actually measured, and for which system

**None of the three systems has any physical measurement in this share.** Specifically:

1. The only files carrying a "measured" label are `data/rmh_labyrinth_inputs.csv` /
   `results.csv` (rows: `confidence=measured, evidence_reference=trial.A1.sample`) — and the
   corpus itself retracts them twice: the companion report is headed "STATUS: MODEL —
   trial.A1.sample / NOT FOR ACRE/FIELD CLAIMS — needs logged mass + dT + minutes / CSV
   trial.A1.sample is a 3-row fixture. Do not publish as a hang." Their `cop_like` values
   (up to 15.4) are an "apparent efficiency wrt fallback electrical input avoided" defined in
   `rmh_labyrinth_model.py`, not a COP — consistent with ledger rulings AC-T-011/012.
2. Round-1's panel CLAIMS.md grades claim #3 ("Thermal labyrinth measured 35F drop from 120F
   inlet") as MEASURED citing the "black-locust-rmh corpus". With the black-locust-rmh corpus
   now present under `alt/`, **no such measurement data exists in it** — searched
   `src/black-locust-rmh/`, `Desktop/openroot/black-locust-rmh/`, `openroot/data/` and the
   salvage/backup trees for 35 °F-drop / 120 °F-inlet records; nothing found. The grade is
   unsupported by anything in this share. [finding]
3. `RMH_LABYRINTH_COMPARISON.md` aggregates report `samples: 0` — the pipeline that would
   consume real trials has consumed none.
4. Everything else across all three systems is simulation, design target, prototype
   specification, or unsourced literature assertion, per the source documents' own wording.

So the honest answer to the prompt's question: **measured evidence exists for no system**; the
two places that appear otherwise are self-labeled fixtures/mislabels, documented above.

## A.4 Consistency findings within the new material

- **Aero-Disc geometry drift:** the white paper and design guide lock "7 starts, coil radius
  25 mm, face area 0.478 m²", but `porous_exchanger_design.py` v2.2 defaults are `N_START = 5`,
  `R_HELIX = 0.020` (20 mm), `FACE_SP = 0.36`. The script predates or postdates the locked
  geometry; neither file flags the other as stale. Until reconciled, script outputs do not
  describe the locked disc. [finding — both values quoted verbatim from the two files]
- **Input CSV physics oddity (fixture, retracted):** rows show 38 °C/20% RH in → 24 °C/70% RH
  out at 0.40 m³/s with 85 W fan + 30 W pump — an actively fan-driven evaporative step, not the
  passive stack concept; irrelevant as evidence given the MODEL header, but it shows why the
  "measured" tag on those rows must not survive into any public document.
- **Black-locust spec numbers are citation-free:** every table value (growth rate, BTU/cord,
  sequestration, efficiency) lacks a reference inside the document, unlike the aerocement
  whitepapers which at least cite NightHawkInLight/US-prior-art/Hsu et al. Treat all as
  historical-source assertions (ledger class) until sourced.
- **Licensing is cleanest here:** aero-disc carries an explicit split LICENSE (CC-BY-SA 4.0
  hardware/docs, GPL-3.0 software, no patents) and the BL-RMH spec is marked CC-BY-SA 4.0 /
  "Copyright: One Human Family" — feeding round-1 licensing.md §3 items 1–2 (unlicensed
  governance bundle) by contrast.

## A.5 Which survives Section A, and why

All three survive as *research objects*, but they rank differently for what the program needs
now (per round-1 explain_demo logic — cheapest first credible evidence):

1. **Black locust RMH leg** — cheapest path to a real measured number in the entire portfolio
   (FIRST_DELTA_T protocol, ~$0–20, same day). It also de-risks the heating side that the
   cooling-heavy documents ignore.
2. **Aero-Disc Path A** — cheapest path to falsifying or confirming the *passive-flow* premise
   that round-1 SIM2 showed is the weakest link (cardboard + micro-manometer; days). Its
   white paper already invites exactly this falsification.
3. **Panel** — still the material-level entry point (coupon + absorption test), unchanged from
   round 1; the disc essentially supersedes the long labyrinth as the exchanger geometry, so
   panel work should fold into disc coupons rather than continue separately. [inference]

Sections B–G will use these conclusions as scoped by the owner's "continue" decisions.

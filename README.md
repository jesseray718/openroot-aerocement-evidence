<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# openroot-aerocement-evidence

Round-2 theoretical analysis chain for aerocement / volumetric thermal-design systems
(Sections A–F), with a runnable, dependency-free simulation set and a verification suite.

**Status: pre-publication scaffold under HOLD-RELEASE.** Nothing here has been pushed or published;
no external service has been contacted. Per maintainer decisions of **2026-12-27**: copyright/maintainer
string locked to **Jesse Ray McMillen (GitHub: `jesseray718`)**; docs layer **CC-BY-SA-4.0** and software
layer **GPL-3.0-or-later** CONFIRMED (explicit no-patents posture); hardware-layer license election
**HELD** pending a separate decision record (CERN-OHL-W-2.0 candidate only if reciprocal design-file
sharing is desired; no royalty license auto-adopted). Remaining `[PENDING]` fields are deliberate hold
markers — see `docs/PREPUBLICATION_CHECKLIST.md` for the gate sequence.

## What this repository is (and is not)

It IS: six linked analysis sections (alternatives comparison; mixing/packing physics limits;
buried-tunnel psychrometric reachability; shape optimization with Pareto fronts; an energy ledger
where every denominator is defined; a 27-check verification suite), each reproducible offline by
running committed pure-stdlib Python scripts. Every quantitative claim carries a label:
**[M]** quoted-from-source-file, **[S]** standard, **[L]** literature-order, **[A]** declared
assumption.

It is NOT: a source of measured data. **Zero physical measurements exist anywhere in the
underlying corpus** — all "measured"-sounding upstream figures trace to simulated targets,
self-retracted fixture files, or unsupported grant-pitch numbers (the ledger findings name them;
Section F explains what passing verification does and does not establish). Read the section
reports with that in mind, and see `hardware/coupons/E1-E6-program.md` for the cheap experiments
that would change the conclusions.

## Repository layout

```
docs/
  sections/        A–F analysis reports (verbatim copies of the round-2 deliverables)
  figures/         5 SVG figures (B: porosity conflicts; C: reachable-outlet map;
                   D: Pareto front + drying sensitivity; E: energy ledger flows)
  PATH_MAP.md      old-file → repo map + exclusion register summary
  PREPUBLICATION_CHECKLIST.md   mandatory gates before push/deposit
hardware/          design layer (license election PENDING: CC-BY-SA-4.0 OR CERN-OHL-W-2.0)
  spiral-disc-exchanger/SPEC.md          model-optimal candidate geometry (NOT build-ready)
  labyrinth-negative-result/REPORT.md    0/240 feasible under assumed permeability
  coupons/E1-E6-program.md               the measurement program that would promote either
sim/               sim5–sim9 (packing → psychrometrics → shapes → ledger → verification)
scripts/           ci_run_sims.sh — canonical offline test runner
LICENSES/          three-layer licensing scaffold + hardware DECISION-PENDING record
.github/           CODEOWNERS, issue templates (simulation-bug, measurement-offer), CI workflow
SECURITY.md        secret-handling policy (quarantine-class rules for this corpus)
CONTRIBUTING.md    evidence discipline as contribution rules
CITATION.cff       deposition scaffold (PENDING fields block use until resolved)
.zenodo.json       Zenodo metadata scaffold (same blocking rule)
.reuse/dep5        REUSE machine-readable copyright/license mapping
```

## Monorepo vs several repos — decision and why

**One monorepo, three license layers.** The hardware spec, the simulations, and the prose
cross-reference each other continuously (SPEC.md quotes sim7 rows; Section D prose explains both).
Splitting into three repos would fracture citation integrity — a reader following a number from
prose to script to spec would cross repository boundaries mid-argument — while buying nothing:
REUSE/SPDX headers plus `.reuse/dep5` give per-layer licenses inside one tree, and the hardware
layer is deliberately import-free so `hardware/**` can lift out wholesale into its own repo later
if a CAD-vendor-friendly split ever becomes necessary. The rejected alternative and its trigger
conditions are recorded in `docs/PATH_MAP.md` ("Within-repo layout rationale").

## Reproduce everything offline

```bash
bash scripts/ci_run_sims.sh
```

Pure stdlib Python ≥3.8, no network access, no third-party packages. Runs sim5→sim9 in dependency
order; sim9 is the verification gate (non-zero exit if any check fails). Expected terminal line:
`TOTAL: 27/27 PASS` / `FAILED: none`.

## Provenance & exclusions (short form — full register in docs/PATH_MAP.md and SECURITY.md)

- Upstream corpora under `/data/share` were read-only sources, cited by path+line, never vendored
  (mixed or unclear licenses; heavy duplication).
- Credential-like files found during intake were handled by **name screen only**: contents never
  opened beyond hashing for dedupe; paths recorded in an internal register deliberately kept
  OUTSIDE this public tree; excluded from every artifact here. `.gitignore` blocks the file
  classes (`ssh/`, `id_*`, `*.pem`, `.env`, …) and CI runs a secret-pattern guard as backstop.
- Round-1 outputs remain untouched at their original locations; this repo contains only newly
  authored round-2 material plus verbatim copies of the round-2 section reports/figures.

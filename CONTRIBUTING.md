<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Contributing

## Ground rules (non-negotiable, inherited from the project's evidence discipline)

1. **Invent no numbers.** Every quantitative value is either quoted from a cited source file
   (path + line), computed by a committed simulation script, or explicitly marked `[A]`
   (assumption) with a stated rationale. Fabricated-looking output is a reject-on-sight.
2. **Label every input**: `[M]` measured-source-file (and say which file — remembering that
   *no file in the examined corpus actually contains physical measurements*), `[S]` standard,
   `[L]` literature-order, `[A]` assumed-declared.
3. **Define every denominator** before calling any ratio a performance quantity. No COP, no
   efficiency percentages without a written definition string attached (ledger rulings
   AC-T-011/AC-T-012).
4. **Offline by construction**: simulations use pure stdlib Python ≥3.8, no network. New
   dependencies require justification in review and a matching CI change.
5. **Secrets**: never commit credential-shaped files; quote paths only, never contents.
   Full policy in `SECURITY.md`.

## Workflow

```bash
bash scripts/ci_run_sims.sh        # runs sim5..sim9 + verification gate, offline
```

All five scripts are dependency-ordered (sim7 imports sim6; sim8 imports sim6 and reads sim7's
JSON; sim9 verifies everything and gates on non-zero exit when any check fails). Outputs land in
`$AERO_SIM_OUT` / `$AERO_FIG_OUT` (default `sim/out`, `sim/figs`, both gitignored). When you
change a simulation, regenerate and inspect the diffs — do not hand-edit outputs.

## Pull requests

- One logical change per PR; update the affected `docs/sections/*.md` prose if a number moved.
- Add/extend a sim9 check whenever you introduce a new invariant or fix a bug class — the
  verification suite grows with the evidence chain.
- Licensing-sensitive edits (`LICENSES/`, `.reuse/`, hardware headers) require the recorded
  decision in `LICENSES/DECISION-hardware.md`; docs (CC-BY-SA-4.0) and software (GPL-3.0-or-later)
  layers were CONFIRMED 2026-12-27, while the hardware election is HELD pending a separate decision
  record — hardware files therefore keep the dual OR-expression untouched.
- CI must be green: simulation tests, REUSE lint (informational until elections land), and the
  secret-pattern guard.

## Issue templates

Use them: `simulation-bug` (wrong result, with label-integrity checkboxes) and
`measurement-offer` (you can measure something currently assumed — the most valuable issue
type this project can receive, given it contains zero measured values).

<!--
SPDX-FileCopyrightText: 2026 Jesse Ray McMillen (GitHub: jesseray718)
SPDX-License-Identifier: CC-BY-SA-4.0 OR CERN-OHL-W-2.0
-->
# Hardware designs layer

Design specifications derived from the round-2 evidence chain. **License election PENDING**
between CC-BY-SA-4.0 and CERN-OHL-W-2.0 — see `../LICENSES/DECISION-hardware.md`. Until then
every file here carries the dual OR-expression above, letting downstream users elect either.

## Contents

| File | What it is | Evidence class |
|---|---|---|
| `spiral-disc-exchanger/SPEC.md` | Model-optimal candidate geometry (Section D selection): compact 12-start spiral, D12/w3/L0.19 | Theoretical/derived — correlations unsourced even inside the project's own tooling; promotion to "build this" requires the coupon program first |
| `spiral-disc-exchanger/V22-geometry-xcheck.md` | Reconciliation of `porous_exchanger_design.py` v2.2 defaults vs the locked Path-A disc geometry (required BEFORE any build spec, per 2026-12-27 decision) | Verbatim-quoted constants from both sources; divergence set stated |
| `labyrinth-negative-result/REPORT.md` | Buried wet-labyrinth feasibility sweep result: 0/240 rows feasible under assumed permeability | Theoretical/derived; gating experiment named (permeability K measurement) |
| `coupons/E1-E6-program.md` | Coupon-scale measurement program (from Section B experiments E1–E6) — **E1 is the GATING bench test before promoting ANY sim7 geometry** (per 2026-12-27 decision) | Protocol definitions, not results |

## Standing caveat (applies to every file in this directory)

Nothing here is measured. The upstream corpus contains design targets and simulated projections
only; the strongest honest statement this layer can make is "model-optimal candidate, pending
the cheap measurements listed in `coupons/E1-E6-program.md`". Documents that phrase candidates
as achievements are exactly the failure mode this repository exists to prevent.

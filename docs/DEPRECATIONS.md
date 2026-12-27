<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Deprecated & retired figures (clean-deprecation register)

Per maintainer decision 2026-12-27: unsupported numbers are RETIRED from public/release documents
with clean deprecation notes here — **no public correction blast**. Round-1 artifacts remain
untouched outside this repository; this repo never vendored them (`docs/PATH_MAP.md`).

| Retired figure | Where it appeared upstream | Status here | Note |
|---|---|---|---|
| **131.8 kW** "sensible capacity" claim | pitch-deck/grant-letter lineage in the upstream corpus (audited in round-1 `significance.md` §3) | NEVER vendored; appears in this tree only as a named removal target (checklist item 4, Section D assumption text) | Unsupported by any simulation in either share; retired |
| "COP 8,544–21,972"-class ratios | upstream prose | never vendored | Transport/service ratios mislabeled as performance; ledger rulings AC-T-011/012 |
| ">220% service multiplier" / "134% efficient sunlight" | upstream pitch material | never vendored | Same ruling class; N14 forbidden-label practice |
| "MEASURED 35 °F drop" (round-1 CLAIM #3) | claimed against the black-locust corpus | corrected inside this chain | No such measured data exists in the corpus (Section A verdict) |
| v2.2 script defaults as authoritative geometry | `porous_exchanger_design.py` v2.2 (FACE 0.36 m², R_HELIX 20 mm, N_START 5, T_MATRIX 16 °C) | superseded FOR THIS REPO by the locked doc anchors used in sim7 | Full divergence table in `hardware/spiral-disc-exchanger/V22-geometry-xcheck.md`; resolution required before any build spec |

Rule: any future document in this repo quoting a retired number must name it as retired in the
same sentence. The pre-publication gate (checklist item 4) greps for these strings and fails on
non-deprecation-context hits.

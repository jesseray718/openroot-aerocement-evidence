# LICENSES — three-layer licensing scaffold

This repository mixes three layers with **different pending license decisions**. Every file
carries an SPDX header or is covered by `.reuse/dep5`. Nothing here is legally operative until
the maintainers complete the decisions below (tracked in `docs/PREPUBLICATION_CHECKLIST.md`).

| Layer | Paths | License | Status |
|---|---|---|---|
| Hardware designs | `hardware/**` | `CC-BY-SA-4.0` **OR** `CERN-OHL-W-2.0` | **ELECTION HELD** per maintainer decision 2026-12-27: CERN-OHL-W-2.0 remains candidate ONLY IF reciprocal design-file sharing is desired; otherwise the election stays pending a separate decision record. No royalty license is adopted in the public bundle. See `LICENSES/DECISION-hardware.md` |
| Documentation | `docs/**`, `README.md`, `CITATION.cff`, `.zenodo.json` | `CC-BY-SA-4.0` | **CONFIRMED 2026-12-27** (explicit no-patents posture: licenses confer only rights stated in their texts) |
| Software | `sim/**`, `scripts/**`, `.github/**` | `GPL-3.0-or-later` | **CONFIRMED 2026-12-27** (same no-patents posture) |

Copyright/maintainer string for all new repo metadata (per 2026-12-27 decision):
**Jesse Ray McMillen (GitHub: `jesseray718`)** — single holder. Conflicting collective or
royalty headers must be quarantined/archived, never mixed into this tree (none were present
at adoption time; if one surfaces, quarantine per `SECURITY.md`).

## Stub policy

The stub files in this directory contain the SPDX identifier block, the official source URL, and
a **vendor-the-official-text-at-decision-time** instruction. Full license texts are deliberately
NOT pasted from memory — a stale or mistyped legal text is worse than an explicit TODO. Whoever
completes a license decision must vendor the verbatim official text from the URL given in the
stub, record the fetch date, and update `.reuse/dep5` to collapse the hardware OR-expression to
the single chosen identifier.

## Upstream attribution note

Corpus sources examined in `/data/share` (read-only) were NOT vendored into this repository.
Their licenses vary (`CC-BY-SA 4.0` docs, `GPL-3.0` code in the aero-disc material; unclear or
absent elsewhere) and several trees are quarantined for other reasons. This repo contains only
newly-authored round-2 artifacts. See `docs/PATH_MAP.md` for the provenance map and
`docs/PREPUBLICATION_CHECKLIST.md` for what was held out.

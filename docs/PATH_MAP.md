<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Path map — old files → this repository

Rule followed throughout: **nothing was moved, renamed, or deleted in place.** `/data/share` is a
read-only mount; round-1 outputs in `/data/out` are untouched by contract ("do not modify them").
This repository contains only *new* trees. The map below says where each class of source material
lives and what (if anything) here derives from it.

## Source classes and their disposition

| Class | Old location(s) | Disposition in this repo |
|---|---|---|
| Round-2 analysis reports (Sections A–F) | `/data/out/round2/{A_alternatives,B_mix,C_buried_tunnel,D_shape_optimization,E_energy_ledger,F_verification}.md` | Copied verbatim to `docs/sections/` (byte-identical; SPDX comment headers prepended in-repo copies only) |
| Round-2 figures (5 SVG) | `/data/out/round2/figures/*.svg` | Copied to `docs/figures/` with SPDX comment headers; XML re-validated after header insertion |
| Simulation chain sim5–sim9 | `/data/out/round2/sim/sim{5..9}*.py` + outputs/logs | Scripts copied to `sim/` with portability patches ONLY (env-var output dirs; vestigial round-1 path insert removed in sim9; sim9 exits non-zero on FAIL for CI gating). Logic byte-identical otherwise. Generated outputs (`sim/out`, `sim/figs`) are gitignored artifacts, never vendored |
| Quarantined credential-like files (72 paths, 3 unique contents) | inside `/data/share/alt/**` trees | **Excluded entirely.** Paths listed only in the internal register `/data/out/round2/SECRET_PATHS.txt` (outside this repo). Contents never opened beyond hashing for dedupe. See `SECURITY.md` |
| Upstream design corpus (aero-disc docs/code, black-locust-rmh, aerocement archives, skills-library references) | `/data/share/aerocement/**`, `/data/share/alt/home/jesse/**` | **Not vendored** (licenses mixed/unclear; several trees duplicate hundreds of times). This repo cites them by path+line in prose and re-implements their physics forms independently in `sim/`. Provenance for every quoted constant is named inline ([M]/[S]/[L]/[A] labels) |
| Round-1 evidence chain | `/data/out/{inventory,significance,explain_demo,licensing}.md`, `/data/out/sim/*`, `/data/out/figures/*` | Untouched originals remain at those paths; referenced by name in section reports. Not copied here (different licensing decision pending; avoids duplicating unvetted content) |
| Secret screen working data | `/data/out/round2/_work/*` (filelists, hashes, suspects) | Internal audit trail; stays outside the repo. Hash lists enable re-verification of exclusion without publishing suspect names |

## Within-repo layout rationale (monorepo vs several)

Decision: **one monorepo, three license layers** (hardware / documentation / software), because
the three layers cross-reference constantly (SPEC ↔ sim7 rows ↔ Section D prose) and splitting
would fracture citation integrity for zero licensing benefit — REUSE/SPDX handles per-layer
licenses inside one tree cleanly. The alternative (3 repos) is documented as rejected in
`LICENSES/README.md`; if hardware ever needs a CAD-vendor-friendly split, `hardware/**` is
designed to lift out wholesale (no imports into it from other layers).

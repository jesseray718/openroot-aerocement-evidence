<!--
SPDX-FileCopyrightText: 2026 Jesse Ray McMillen (GitHub: jesseray718)
SPDX-License-Identifier: CC-BY-SA-4.0 OR CERN-OHL-W-2.0
-->
# Coupon measurement program (E1–E6, from Section B experiments)

The single most valuable contribution an outside reader can make to this project: physical
measurements at coupon scale. Full derivations and stop-lines live in
`../../docs/sections/B_mix.md` (experiments E1–E6) and `C_buried_tunnel.md` (measurements T1–T4).
**Per maintainer decision 2026-12-27, E1 is the GATING bench test before promoting ANY `sim7`
geometry** (see `../spiral-disc-exchanger/SPEC.md` promotion criteria and
`../spiral-disc-exchanger/V22-geometry-xcheck.md`). Summary, cheapest-first:

| ID | Question it settles | Method sketch | Cost class |
|---|---|---|---|
| E1 | Does an 8–15 µm liquid film actually form and persist on aerocement at the swept open areas? (Everything downstream — NTU, Pareto front, SPEC.md — assumes yes.) | Gravity-cell + dyed glycerin/water on cured coupons of varying porosity; video-fringe thickness at tilt | <$50 beyond Phase-0 materials |
| E2 | Is predicted ΔP (3–4 Pa class for the selected spiral; ≤5.6 Pa upstream target) real? | Low-speed wind tunnel or household fan + manometer array on coupon stacks | <$100 (micro-manometer needed for the low end) |
| E3 | Do AR-glass fibers retain length after stator shear? | Batch mix → shear loop → sieve/ashless analysis | moderate |
| E4 | Gel yield stress vs claimed thixotropy window | Vane geometry + rheometer borrow | moderate |
| E5 | Film-drainage race: drainage vs evaporation timescale at 30–40 % RH | Weighing kinetics on inclined coupons | low |
| T3/T4 (Sec C) | Evaporative capacity & wet-bulb approach of real wetted walls | Psychrometer traverse through a wetted-channel mockup | low |

**Reporting standard for offers:** raw method + uncertainty budget + photo/raw-data archive link.
Numbers entered into this repo from measurements must carry the `[M]` label with the source file
path recorded in the PR description; simulation outputs stay separately labeled and are never
re-labeled as measured to "clean up" a table.

Open the `measurement-offer` issue template to propose or report one.

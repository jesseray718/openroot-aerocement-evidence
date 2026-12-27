<!--
SPDX-FileCopyrightText: 2026 Jesse Ray McMillen (GitHub: jesseray718)
SPDX-License-Identifier: CC-BY-SA-4.0 OR CERN-OHL-W-2.0
-->
# Geometry cross-check: `porous_exchanger_design.py` v2.2 defaults vs locked Path-A disc geometry

Per maintainer decision 2026-12-27 (closeout item 5): reconcile the project tooling's defaults
against the locked documentation geometry BEFORE any build spec is cut, and treat **E1 (liquid-film
persistence/drainage on aerocement coupons) as the gating bench test before promoting ANY `sim7`
geometry** — including the spiral D12/w3/L0.19 candidate in `SPEC.md`.

All values below copied verbatim from the two source files (paths quoted; read-only originals).

## Source A — locked documentation (`aero-disc/docs/WHITE_PAPER.md`, upstream aero-disc tree)

| Locked value | Quoted line |
|---|---|
| Stack pressure ΔP ≈ 5.6 Pa for H=6 m, ΔT=25 K | "Stack pressure: ΔP = ρ g H (ΔT / T) ≈ 5.6 Pa for H=6 m, ΔT=25 K." |
| Design target 0.18 m³/s, NTU ≥ 3, ΔP ≤ 5.6 Pa → fully passive | "Design target: 0.18 m³/s, NTU ≥ 3, ΔP ≤ 5.6 Pa → fully passive." |
| Sensible capacity 1.7–3.8 kW (SIMULATED target class, not measured) | "Sensible capacity 1.7–3.8 kW depending on approach temperature." |
| Outer diameter 780 mm | "- Outer diameter: 780 mm" |
| Face area 0.478 m² | "- Face area: 0.478 m²" |
| 7 starts | "- 7 starts" |
| Coil radius 25 mm | "- Coil radius: 25 mm" |

## Source B — `porous_exchanger_design.py` v2.2 EDITABLE CONSTANTS (upstream scripts dir)

| Constant | Value | Verdict vs Source A |
|---|---|---|
| `Q_AIR` | 0.18 m³/s | MATCHES locked target |
| `NTU_MIN` | 3.0 | MATCHES locked target |
| `H_STACK` / `DT_STACK` | 6.0 m / 25.0 K | CONSISTENT with the 5.6 Pa stack-pressure line |
| `T_IN` | 35.0 °C | corridor inlet [A-consistent with sim6 chain] |
| `T_MATRIX` | 16.0 °C | **DIVERGES**: sim6/7/8 use the docs' ground anchor T_g = 13 °C ("55 °F at 10 ft"); 16 °C is the script's own wet-matrix default |
| `FACE_CH` / `FACE_SP` | 0.36 m² | **DIVERGES**: locked face area is 0.478 m² (used by sim7) |
| `D_CH` / `D_SP` | 0.010 m | straight-channel default; sim7 sweeps D ∈ {4…16 mm} independently |
| `PHI` / `PHI_SP` | 0.50 / 0.45 | script constant PHI_SP=0.45 aligns with the "~ 0.45 target open-area fraction" anchor in `design/FLAT_CARDBOARD_DESIGN_GUIDE.md:15`; sim7 calibrates φ via wall thickness w instead (gives 0.464 at D12/w3) — consistent in spirit, different mechanism |
| `R_HELIX` | 0.020 m (20 mm) | **DIVERGES**: locked coil radius is 25 mm |
| `N_START` | 5 | **DIVERGES**: locked geometry is 7 starts |
| `PITCH` | 0.080 m | no locked counterpart; carried into sim7 helix geometry unchanged |
| Open bed `EPS`/`DP` | 0.30 / 0.005 m | labyrinth family inputs; permeability question untouched by this cross-check (Section D F-D1 stands) |

## Consequences (stated, not hidden)

1. **sim7's fronts follow Source A (locked docs), NOT the script defaults.** Face area 0.478 m²,
   open-area calibration to ~0.45, and the 13 °C sink come from the documentation anchors; the
   v2.2 script's 0.36 m² faces, 20 mm coil radius, and 5 starts would produce DIFFERENT fronts.
   Anyone re-running the upstream script expecting to reproduce `SPEC.md` numbers will not; this
   file is the reconciliation record.
2. **No build spec may be cut until**: (a) this divergence set is resolved by maintainer decision
   (which geometry family is authoritative: locked docs vs script defaults), AND (b) **E1 passes**
   — films of the assumed 8–24 µm thickness actually form and persist on cured aerocement at the
   swept porosities. E1 is gating for every `sim7` geometry, per the 2026-12-27 decision.
3. The Dean/Ito/Dravid correlation forms shared by both sources remain unsourced even inside the
   project tooling [L]; coupon ΔP measurement (E2) is the independent check on them.

Reproduce side: `sim/sim7_shape_optimization.py` (fronts + ceilings) and
`sim/sim9_verification.py` (structural invariants F-6a…F-6e).

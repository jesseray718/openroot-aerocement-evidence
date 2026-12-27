# REPOSITORY COPY of /data/out/round2/sim/sim5_packing.py (round-2 evidence chain, Sections B-F).
# Provenance: verbatim logic; portability patches only:
#   - SIM_DIR/FIG_DIR honor AERO_SIM_OUT / AERO_FIG_OUT env overrides (default: <this dir>/out, /figs)

# SPDX-License-Identifier: GPL-3.0-or-later   [CONFIRMED 2026-12-27 — maintainer decision; see LICENSES/README.md]
#!/usr/bin/env python3
"""Sim 5 (Round 2, Section B) — Packing logic vs porosity targets, film thickness,
Laplace/Stokes/yield-stress estimates, carbon-dose normalization, strength-target register.

Pure stdlib. Every numeric input carries a label:
  [M:<file>]     quoted from a share document (design intent/target, not measurement)
  [S]            standard textbook value or exact formula
  [L]            literature range (single-source variance noted; nothing in-corpus measures it)
  [A]            assumption declared by this script
Outputs: /data/out/round2/sim/sim5_output.json / .txt and figures in /data/out/round2/figures/.
"""
import json, math, os

SIM_DIR = os.environ.get("AERO_SIM_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
FIG_DIR = os.environ.get("AERO_FIG_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs"))
os.makedirs(SIM_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

# ---------------- constants ----------------
G = 9.81                      # [S] m/s2
RHO_AIR = 1.2                 # [S] kg/m3 approx
RHO_WATER = 1000.0            # [S] kg/m3

# packing fractions
PHI_FCC_HCP = math.pi / (3 * math.sqrt(2))          # [S] exact = 0.74048
PHI_RCP_LO, PHI_RCP_HI = 0.63, 0.68                  # [L] monodisperse random close packing, commonly cited 0.64; spread reflects simulation/definition variance
PHI_RLP_LO, PHI_RLP_HI = 0.55, 0.60                  # [L] random loose packing
PHI_CUBIC = math.pi / 6                              # [S] simple cubic = 0.5236 (lower bound context)

# solid densities
RHO_CEMENT = 3150.0             # [S] kg/m3 particle
RHO_SAND = 2650.0               # [S] kg/m3 particle

# surfactant film
GAMMA_LO, GAMMA_HI = 0.025, 0.035   # [L] N/m aqueous surfactant (dish-soap) solutions; common range

def rho_solids_blend(cement_kg, sand_kg):
    tot = cement_kg + sand_kg
    return tot / (cement_kg / RHO_CEMENT + sand_kg / RHO_SAND)

def main():
    res = {"meta": {"script": "sim5_packing.py", "section": "B",
                    "claim_class": "theoretical_derived",
                    "note": "All comparisons are arithmetic on quoted targets and standard constants. Nothing measured exists in the corpus for any of these systems (verified round 1 + round 2 sweeps)."}}

    # ---------- 1. packing limits vs porosity target ----------
    targets = {
        "whitepaper_porosity_target": (0.70, 0.85, "[M:Whitepaper_v1.0.md sec 2.3 'Target porosity: 70-85% (pending validation)']"),
        "commons_rcp_claim": (0.64, 0.64, "[M:AEROCEMENT_COMMONS.md sec 3.1 'approaching the random close packing limit (~64% volume fraction)']"),
        "BUILD001_density_band_as_porosity": None,  # filled below
    }
    packing_limits = {
        "FCC_HCP_ordered": PHI_FCC_HCP,
        "RCP_range": (PHI_RCP_LO, PHI_RCP_HI),
        "RLP_range": (PHI_RLP_LO, PHI_RLP_HI),
        "simple_cubic": PHI_CUBIC,
    }
    res["packing_limits"] = {k: (v if isinstance(v, float) else list(v)) for k, v in packing_limits.items()}

    # BUILD-001 density band -> implied porosity for the cement:sand blend used in Phase-0 style mixes
    blend = rho_solids_blend(6, 12)   # [M:WORK_ORDER_TEST_SLAB.md quantities] 6kg cement : 12kg sand
    band_lo, band_hi = 500.0, 700.0   # [M:BUILD-001-test-tile.md, marked [THEORETICAL] there]
    # dry density = rho_solids * (1 - phi)  ->  phi = 1 - rho_dry/rho_solids
    phi_from_band = (1 - band_hi / blend, 1 - band_lo / blend)
    targets["BUILD001_density_band_as_porosity"] = (*phi_from_band,
        f"[derived from M:BUILD-001 band {band_lo:.0f}-{band_hi:.0f} kg/m3 at blend solids {blend:.0f} kg/m3]")

    # phase-0 slab as written (round-1 SIM1 recomputed here, not copied)
    slab_vol = 1.0 * 0.05
    slab_dry_kg = 6 + 12 + 0.5      # cement+sand+carbon [M:WORK_ORDER_TEST_SLAB.md]
    rho_dry_slab = slab_dry_kg / slab_vol
    phi_slab = 1 - rho_dry_slab / blend   # carbon excluded from grain blend (small); conservative
    res["phase0_slab_check"] = {
        "rho_dry_as_poured": round(rho_dry_slab, 1),
        "implied_porosity_vs_blend": round(phi_slab, 3),
        "finding": "Phase-0 recipe as written implies ~87% void fraction: above the whitepaper 70-85% band and far above RCP/FCC limits."}

    consistency = []
    lo_wp, hi_wp = 0.70, 0.85
    consistency.append(("whitepaper band vs RCP",
        f"The 70-85% void-fraction target sits ABOVE every monodisperse-sphere packing limit: RCP {PHI_RCP_LO*100:.0f}-{PHI_RCP_HI*100:.0f}% [L], FCC/HCP {PHI_FCC_HCP*100:.2f}% [S exact]. Only the bottom sliver (70-74%) is arguably reachable by near-ordered packing with slight cell deformation; 74-85% requires coalesced/non-spherical cells, a bimodal size distribution filling interstices, or counting paste microporosity as 'porosity' - none of which any document states. A true >=74% void fraction of rigid identical spheres is geometrically impossible."))
    consistency.append(("BUILD-001 band vs whitepaper band",
        f"BUILD-001's {band_lo:.0f}-{band_hi:.0f} kg/m3 maps to porosity {phi_from_band[0]*100:.1f}-{phi_from_band[1]*100:.1f}% at blend solids {blend:.0f} kg/m3, i.e. it sits INSIDE the whitepaper 70-85% band on its high-porosity side. The conflict is one-sided: a sample hitting the whitepaper's LOW end (70% porosity -> ~{blend*0.30:.0f} kg/m3) would FAIL BUILD-001's <=700 kg/m3 ceiling, while samples at BUILD-001's loose end (500 kg/m3 -> ~{phi_from_band[0]*100:.0f}%) pass both. The two target sets are only mutually satisfiable for porosity >= ~{phi_from_band[0]*100:.0f}%."))
    consistency.append(("phase-0 recipe vs both bands",
        f"as-written recipe -> ~{phi_slab*100:.0f}% porosity / {rho_dry_slab:.0f} kg/m3: outside ALL stated targets."))
    consistency.append(("commons RCP vs whitepaper",
        "AEROCEMENT_COMMONS claims stator mixing yields 'near-monodisperse ... (~64%)' while every material doc targets 70-85% voids. These are different claims (cell-population uniformity at ~64% vs final porosity 70-85%) and are only reconcilable if post-packing cell deformation/coalescence or paste-microporosity contributes the excess - which no document states. FLAGGED as cross-document inconsistency."))
    res["consistency_findings"] = consistency

    # ---------- 2. film thickness implied by porosity + cell size ----------
    # Model [A]: each bubble of radius r occupies a concentric space-filling cell;
    # solid shell volume per bubble = (1-phi)/n with n = phi/((4/3)pi r^3)
    # => R_cell = r / phi^(1/3); film/gap thickness delta = R_cell - r = r*(phi^(-1/3) - 1)
    def film_thickness(r_mm, phi):
        return r_mm * (phi ** (-1 / 3) - 1)  # in mm
    ft = []
    for r_mm in (0.15, 0.5, 1.0):   # [M/MIXES.md 'OpenCell 0.3mm' -> r=0.15mm; notes use 0.5 & 1.0mm examples]
        for phi in (0.64, 0.74, 0.85):
            ft.append({"cell_radius_mm": r_mm, "porosity": phi,
                       "delta_um": round(film_thickness(r_mm, phi) * 1000, 1)})
    res["film_thickness_model"] = {
        "model": "[A] concentric space-filling cells: delta = r*(phi^(-1/3)-1). Order-of-magnitude only; real foams have Plateau borders and drained films.",
        "table": ft,
        "sanity": "For the 'OpenCell 0.3mm' mix target at phi=0.75: delta ~ %.0f um - plausible surfactant-film scale, i.e. the target is geometrically self-consistent at cell level even though 0.75 as a FINAL porosity exceeds packing limits (see finding 1)." % (film_thickness(0.15, 0.75) * 1000)}

    # ---------- 3. S/V formula verification against MATERIAL_SCIENCE_NOTES ----------
    def sv(phi, r_mm):
        return 3 * phi / (r_mm / 1000)   # m2/m3 ; notes formula S/V ~ 3*phi/r [M:MATERIAL_SCIENCE_NOTES.md]
    checks = [(0.75, 1.0, 2250), (0.75, 0.5, 4500)]  # [M:notes state 2,250 and 4,500 m2/m3]
    res["sv_formula_check"] = [{"phi": p, "r_mm": r, "computed": round(sv(p, r), 0),
                                 "notes_value": v, "match": abs(sv(p, r) - v) < 1}
                                for p, r, v in checks]

    # ---------- 4. Laplace pressure & stability scales ----------
    lap = []
    for r_mm in (0.15, 0.5, 1.0):
        r = r_mm / 1000
        lap.append({"cell_radius_mm": r_mm,
                    "laplace_pa_lo": round(4 * GAMMA_LO / r, 0),
                    "laplace_pa_hi": round(4 * GAMMA_HI / r, 0),   # [S-form] soap-bubble DeltaP = 4*gamma/r
                    "stokes_rise_m_s_at_0.1Pa_s": round(2 * RHO_WATER * G * r * r / (9 * 0.1), 7),  # [A] mu=0.1 Pa.s placeholder gel viscosity
                    "yield_stress_needed_pa": round(2 / 3 * RHO_WATER * G * r, 3)})  # [A/S-form] bubble immobilized if tau_y >~ (2/3)*dRho*g*r
    res["stability_scales"] = {
        "gamma_N_m_range": (GAMMA_LO, GAMMA_HI),
        "table": lap,
        "note": ("Smaller cells -> higher Laplace pressure -> faster disproportionation (gas diffuses big->small). "
                 "Stokes rise at 0.15mm is sub-mm/min scale; xanthan 15 g/L [M:Whitepaper sec 2.1] must supply "
                 "yield stress of order the computed tau_y to hold bubbles through the 1-2 h set window [M:Whitepaper sec 2.2]. "
                 "No rheometer measurement exists anywhere in the corpus - all of this is estimate.")}

    # ---------- 5. carbon dose normalization ----------
    doses = [
        ("Whitepaper_v1.0.md sec 2.1", "20-30 g/L", "per liter of gel/water phase (basis ambiguous in doc)", None),
        ("aerocement-formula.md ingredients", "10-15 g per batch", "batch ~ 2 vol cement + ~2 cups water + 15g xanthan + 1 cup IPA + 1/4 cup Dawn", None),
        ("WORK_ORDER_TEST_SLAB.md", "0.5 kg carbon per batch", "with 6 kg cement + 12 kg sand + ~4-5 L water", "wt_pct_of_dry_solids"),
        ("START-HERE.md BOM", "5 lb carbon optional", "with ~80 lb dry mix", "wt_pct_of_dry_solids"),
    ]
    wo_wt = 0.5 / 18.5 * 100
    sh_wt = 5 / 80 * 100
    # formula-doc batch: assume 2 vol cement ~ 2*3150*... too speculative; instead express per water liter using '~2 cups water' = 0.473 L [A conversion]
    fg_per_L_water = (12.5 / 0.473)   # midpoint 10-15 g over ~0.473 L
    res["carbon_dose_normalization"] = {
        "work_order_wt_pct_of_dry_solids": round(wo_wt, 2),
        "start_here_wt_pct_of_dry_solids": round(sh_wt, 2),
        "formula_doc_g_per_L_water_midpoint": round(fg_per_L_water, 1),
        "whitepaper_g_per_L_basis_ambiguous": "20-30 g/L as printed; 'per liter of what' is not defined in the doc",
        "finding": ("Four documents state carbon loading on four different, non-normalized bases "
                    "(wt% dry solids 2.7 vs 6.25; g/L water ~26 midpoint; g/L undefined 20-30). "
                    "Spread is ~2.3x between the two wt% figures alone. Any absorptivity or strength "
                    "result must state its basis. FLAGGED.")}

    # ---------- 6. strength-target register (all conflicting, none measured) ----------
    res["strength_register"] = [
        {"value": "5-10 MPa", "src": "[M:Whitepaper_v1.0.md sec 5 pending-validation list]"},
        {"value": "10-20 MPa", "src": "[M:BUILD-001-test-tile.md, marked [THEORETICAL]]"},
        {"value": "~3.4 MPa (500 PSI day 28)", "src": "[M:21-day-wet-cure-protocol.md]"},
        {"value": ">=15 MPa 'OPEN until C39'; bans 2500-4000 psi band", "src": "[M:thermo_books.md forbidden-labels section]"},
        {"value": "closed skin >=5-8 MPa; open core >=2-3 MPa", "src": "[M:aero-disc path_b/SCIENTIFIC_OUTLINE.md target properties]"},
        {"note": "Five mutually inconsistent strength targets, zero measurements. thermo_books.md is the newest governance artifact and explicitly withholds a number pending test C39."},
    ]

    # ---------- 7. Hinze maximum-stable-bubble estimate for stator shear ----------
    # d_max = C * (sigma/rho_mix)^(3/5) * eps^(-2/5)   [S-form: Kolmogorov-Hinze breakup scale]
    # C=0.72 [L standard constant]; sigma=0.03 N/m [L surfactant gel order]; rho_mix=1500 kg/m3 [A fresh grout];
    # eps = turbulent energy dissipation W/kg [A range bracketing a benchtop rotor-stator zone]
    def hinze_d_max(sigma, rho_mix, eps, C=0.72):
        return C * (sigma / rho_mix) ** 0.6 * eps ** (-0.4)
    hinze = []
    for eps in (50, 100, 500, 1000, 5000):
        d_um = hinze_d_max(0.03, 1500.0, float(eps)) * 1e6
        hinze.append({"eps_W_kg": eps, "d_max_um": round(d_um, 0)})
    res["hinze_breakup_estimate"] = {
        "formula": "d_max = 0.72*(sigma/rho_mix)^(3/5)*eps^(-2/5) [S-form]",
        "inputs_labels": {"sigma_N_m": "[L] 0.03 surfactant gel", "rho_mix_kg_m3": "[A] 1500 fresh grout",
                          "eps_W_kg": "[A] 50-5000 bracketing benchtop rotor-stator dissipation; NOT measured"},
        "table": hinze,
        "cross_check": ("SCIENTIFIC_OUTLINE.md states 'practical floor currently tens of microns with mechanical "
                        "foaming' [M]; this estimate gives ~50-170 um for eps 100-1000 W/kg - same order. "
                        "Consistent, but both unmeasured.")}

    # ---------- 8. fiber-length effect register (all estimates, none measured) ----------
    res["fiber_effect_register"] = [
        {"effect": "mean fiber length decreases under repeated stator passes",
         "label": "[L] fiber breakage in high-shear zones is standard composite-processing knowledge; [A] magnitude: commercial chopped AR-glass staples commonly ~12-25 mm [L]; residual after stator plausibly single-digit mm [A] - NO measurement in corpus"},
        {"effect": "dispersion improves (fewer tangles/balls) until over-shear causes fiber-ball formation",
         "label": "[L] qualitative rheology/dispersion behavior; [A] optimum window unknown"},
        {"effect": "fiber bridging across cell walls raises tensile toughness (inter-matrix bridging)",
         "label": "[M:MATERIAL_SCIENCE_NOTES.md 'Glass Fiber as Inter-Matrix Bridging'] mechanism claim; magnitude unsourced there except an MDPI 2024 GFRFC pointer [L]"},
        {"effect": "alkali resistance requires >=20% ZrO2 AR-glass; E-glass degrades at pH>12.5",
         "label": "[M:AEROCEMENT_COMMONS.md sec 3.1 + wisdom-scaffold AEROCEMENT_SPECIFICATION.md sec 3]; chemistry direction [L], passivation-layer description simplified [finding]"},
    ]

    with open(f"{SIM_DIR}/sim5_output.json", "w") as f:
        json.dump(res, f, indent=1)

    # ---------- text report ----------
    lines = ["SIM 5 (Section B) — packing logic vs targets (theoretical screening)", "=" * 72,
             f"Packing limits: FCC/HCP {PHI_FCC_HCP*100:.2f}% [S exact]; RCP {PHI_RCP_LO*100:.0f}-{PHI_RCP_HI*100:.0f}% [L]; RLP {PHI_RLP_LO*100:.0f}-{PHI_RLP_HI*100:.0f}% [L]; cubic {PHI_CUBIC*100:.1f}% [S]",
             f"Whitepaper porosity target: 70-85% [M] | commons stator claim: ~64% near-monodisperse [M] | BUILD-001 density band 500-700 kg/m3 [M, THEORETICAL]",
             f"Cement:sand(6:12kg) blend solids: {blend:.0f} kg/m3 [derived from M quantities + S particle densities]",
             ""]
    for name, txt in consistency:
        lines.append(f"* {name}: {txt}")
    lines.append("")
    lines.append("Film thickness (concentric-cell model [A], micrometers):")
    for row in ft:
        lines.append(f"  r={row['cell_radius_mm']}mm phi={row['porosity']}: delta={row['delta_um']} um")
    lines.append(res["film_thickness_model"]["sanity"])
    lines.append("")
    lines.append("S/V formula check vs MATERIAL_SCIENCE_NOTES:")
    for c in res["sv_formula_check"]:
        lines.append(f"  phi={c['phi']} r={c['r_mm']}mm -> computed {c['computed']:.0f} vs notes {c['notes_value']} : {'MATCH' if c['match'] else 'MISMATCH'}")
    lines.append("")
    lines.append("Stability scales (gamma 0.025-0.035 N/m [L]; mu=0.1 Pa.s [A]):")
    for row in lap:
        lines.append(f"  r={row['cell_radius_mm']}mm: Laplace {row['laplace_pa_lo']:.0f}-{row['laplace_pa_hi']:.0f} Pa; Stokes rise {row['stokes_rise_m_s_at_0.1Pa_s']:.2e} m/s; tau_y needed ~{row['yield_stress_needed_pa']:.2f} Pa")
    lines.append("")
    cd = res["carbon_dose_normalization"]
    lines.append(f"Carbon dose normalization: work-order {cd['work_order_wt_pct_of_dry_solids']} wt% vs START-HERE {cd['start_here_wt_pct_of_dry_solids']} wt% of dry solids; formula doc ~{cd['formula_doc_g_per_L_water_midpoint']} g/L-water; whitepaper 20-30 g/L (basis undefined). {cd['finding']}")
    lines.append("")
    lines.append("Strength targets register:")
    for s in res["strength_register"]:
        lines.append(f"  {s.get('value', s.get('note'))}  {s.get('src','')}")
    txt = "\n".join(lines)
    with open(f"{SIM_DIR}/sim5_output.txt", "w") as f:
        f.write(txt + "\n")
    print(txt)

    # ---------- figure: porosity-vs-density conflict map ----------
    W, H = 760, 480
    L, R, T, B = 80, 30, 40, 55
    xmin, xmax = 0.50, 0.95
    def X(p): return L + ((p - xmin) / (xmax - xmin)) * (W - L - R)
    def Y(rho): return H - B - ((rho - 300) / (1000 - 300)) * (H - T - B)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="12">',
           f'<rect width="{W}" height="{H}" fill="white"/>',
           f'<text x="{W/2}" y="20" text-anchor="middle" font-size="14">Section B: porosity targets vs dry density (blend solids {blend:.0f} kg/m3)</text>']
    for gy in range(300, 1001, 100):
        svg.append(f'<line x1="{X(xmin)}" y1="{Y(gy)}" x2="{X(xmax)}" y2="{Y(gy)}" stroke="#eee"/>')
        svg.append(f'<text x="{L-8}" y="{Y(gy)+4}" text-anchor="end">{gy}</text>')
    for gx in range(50, 96, 5):
        svg.append(f'<line x1="{X(gx/100)}" y1="{Y(300)}" x2="{X(gx/100)}" y2="{Y(1000)}" stroke="#eee"/>')
        svg.append(f'<text x="{X(gx/100)}" y="{H-B+16}" text-anchor="middle">{gx}%</text>')
    svg.append(f'<text x="{W/2}" y="{H-14}" text-anchor="middle">total void fraction (porosity)</text>')
    svg.append(f'<text x="20" y="{H/2}" text-anchor="middle" transform="rotate(-90 20 {H/2})">dry density (kg/m3)</text>')
    # density line
    pts = " ".join(f"{X(p):.1f},{Y(blend*(1-p)):.1f}" for p in [xmin + i*(xmax-xmin)/100 for i in range(101)])
    svg.append(f'<polyline points="{pts}" fill="none" stroke="#333" stroke-width="2"/>')
    svg.append(f'<text x="{X(0.93)}" y="{Y(blend*0.07)-8}" text-anchor="end" fill="#333">rho_dry = {blend:.0f}*(1-phi)</text>')
    # bands
    svg.append(f'<rect x="{X(0.70)}" y="{Y(1000)}" width="{X(0.85)-X(0.70)}" height="{Y(300)-Y(1000)}" fill="#ccdbee" opacity="0.5"/>')
    svg.append(f'<text x="{X(0.775)}" y="{T+14}" text-anchor="middle" fill="#2a5a8a">whitepaper 70-85%</text>')
    svg.append(f'<rect x="{X(phi_from_band[0])}" y="{Y(band_hi)}" width="{X(phi_from_band[1])-X(phi_from_band[0])}" height="{Y(band_lo)-Y(band_hi)}" fill="#cce5cc" opacity="0.8"/>')
    svg.append(f'<text x="{X((phi_from_band[0]+phi_from_band[1])/2)}" y="{Y(band_hi)-6}" text-anchor="middle" fill="#256d25">BUILD-001 500-700 kg/m3</text>')
    # packing limit verticals
    for p, lbl, c in [(PHI_RLP_LO, "RLP", "#999"), (PHI_RCP_LO, "RCP", "#c80"), (PHI_FCC_HCP, "FCC/HCP", "#c44")]:
        svg.append(f'<line x1="{X(p)}" y1="{Y(300)}" x2="{X(p)}" y2="{Y(1000)}" stroke="{c}" stroke-dasharray="6 3"/>')
        svg.append(f'<text x="{X(p)}" y="{Y(980)}" text-anchor="middle" fill="{c}">{lbl} {p*100:.1f}%</text>')
    # phase-0 point
    px, py = X(min(phi_slab, xmax - 0.005)), Y(rho_dry_slab)
    svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="#000"/>')
    svg.append(f'<text x="{px+8:.1f}" y="{py-6:.1f}">Phase-0 slab as written ({rho_dry_slab:.0f} kg/m3 @ ~{phi_slab*100:.0f}%)</text>')
    svg.append('</svg>')
    with open(f"{FIG_DIR}/figB1_porosity_density_conflicts.svg", "w") as f:
        f.write("\n".join(svg))
    print("\nwrote figB1_porosity_density_conflicts.svg + sim5_output.json/txt")

if __name__ == "__main__":
    main()

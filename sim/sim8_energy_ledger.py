# REPOSITORY COPY of /data/out/round2/sim/sim8_energy_ledger.py (round-2 evidence chain, Sections B-F).
# Provenance: verbatim logic; portability patches only:
#   - SIM_DIR/FIG_DIR honor AERO_SIM_OUT / AERO_FIG_OUT env overrides (default: <this dir>/out, /figs)

# SPDX-License-Identifier: GPL-3.0-or-later   [CONFIRMED 2026-12-27 — maintainer decision; see LICENSES/README.md]
#!/usr/bin/env python3
"""Sim 8 (Round 2, Section E) — Energy ledger for the cooling chain.

Boundaries (declared, per prompt "define every denominator"):
  PROCESS-AIR SIDE (what a conditioned space sees), per kg dry air:
    in : ambient air (T_amb, W_amb, h_amb)
    out: supply air after desiccant + tunnel (T_s, W_s, h_s)
    service: dh = h_amb - h_s, decomposed EXACTLY as
        dh = 1.006*(T_amb-T_s)                      [sensible, dry-air term]
           + 2501*(W_amb-W_s)                       [latent, moisture term]
           + 1.86*(T_amb*W_amb - T_s*W_s)           [cross term]
    (identity with h = 1.006T + W(2501+1.86T); terms printed, no hidden residuals)
  REGEN LOOP (who pays for the captured moisture), per kg process dry air:
    q_regen_floor = dW_captured * 2450 kJ/kg-water   [L: latent heat near process temps;
      LOWER BOUND — excludes binding-energy excess, bed/rotor sensible cycling, purge and
      leakage losses; none quantifiable from the corpus, all listed as additive-unquantified]
  ELECTRIC: w_fan = W_fan/mdot [kJ/kg]; taken from the Section-D selected PASSIVE design
    (read programmatically from sim7_output.json — single source of truth), so w_fan = 0;
    fan-assisted variant value carried for contrast.

Defined ratios (each with a mandatory definition string whenever printed):
  R_th  = dh_service / q_regen_floor       — dimensionless enthalpy-reduction per unit
        regeneration-heat LOWER BOUND. Not a COP (denominator is thermal, not electric work);
        not an efficiency (see N14 forbidden-label practice, thermo_books.md); an UPPER BOUND
        on the true ratio because the denominator omits the additive-unquantified terms.
  R_tot = dh_service / (q_regen_floor + w_fan) — same, with the (near-zero) electric term added.
REFUSED: any primary-energy normalization (no thermal<->electric conversion factor exists in
the corpus or is invented here), any "%" styling of these ratios (N14), any reuse of the docs'
"220% service multiplier" or "COP 21972"-class numbers (ledger AC-T-011/012 rulings).

Closure checks printed:
  C1 adiabatic desiccant enthalpy residual;
  C2 superheat-vs-latent identity: cp*(T_D-T_amb) ~ dW*2501 (adsorption heat appears as the
     process air's own sensible superheat under the prescribed adiabatic idealization);
  C3 service decomposition sums to dh exactly (algebraic identity, shown);
  C4 fan-vs-regen order separation.

Labels: [M] share-doc quoted; [S] standard/exact-form; [L] literature-order; [A] assumption here.
NOTHING MEASURED EXISTS IN THE CORPUS FOR ANY OF THIS.

Outputs: sim/sim8_output.json, sim/sim8_output.txt, figures/figE1_energy_ledger.svg
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sim6_tunnel_psychrometrics import es_kpa, W_from_e, dew_point_C, desiccant_outlet

SIM_DIR = os.environ.get("AERO_SIM_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
FIG_DIR = os.environ.get("AERO_FIG_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs"))

P = 101.325             # [S] kPa
H_FG_REF = 2501.0       # [S] kJ/kg, reference consistent with the project enthalpy formula
H_FG_REGEN = 2450.0     # [L] kJ/kg, regen-floor latent near process temps
RHO_A = 1.16            # [M/S] project-script constant kg/m3
Q_DESIGN = 0.18         # [M] aero-disc design airflow m3/s
MDOT = RHO_A * Q_DESIGN # kg dry air/s (approx; moist-air density differs <2% [A])
T_G = 13.0              # [M anchor] ground/wet-matrix temp C
COLLECTOR_W_M2 = 931.0  # [M] thermo_books.md locked constant "Net to air 931 W"
COND_MARGIN = 0.5       # [A] K (as Section C/D)
SEC_PER_DAY = 86400.0

def enthalpy(T, W):
    return 1.006 * T + W * (2501.0 + 1.86 * T)

def select_design():
    """Pull the Section-D decision-grade passive selection from sim7 output (single source)."""
    with open(f"{SIM_DIR}/sim7_output.json") as f:
        d7 = json.load(f)
    sel = d7["summary"]["decision_grade_selections"]["cheapest_passive_ge_95pct_ceiling"]
    label = sel["label"]
    row = None
    for fam in ("disc_straight", "disc_spiral", "labyrinth"):
        for r in d7[fam]:
            if r["label"] == label:
                row = r
                break
        if row:
            break
    assert row is not None, f"design {label} not found in sim7 rows"
    # fan-assisted contrast: cheapest fan row on the overall front
    fan_row = None
    for r in d7["pareto"]["all_feasible_cost_retail"]:
        if not r["passive"]:
            fan_row = r
            break
    return sel, row, fan_row

def ledger_case(name, T_amb, RH_amb, r_dry, design, fan_contrast=None):
    W_amb = W_from_e(RH_amb * es_kpa(T_amb))
    h_amb = enthalpy(T_amb, W_amb)
    T_D, W_D, ok, why = desiccant_outlet(h_amb, r_dry, RH_amb)
    case = {"scenario": name, "T_amb_C": T_amb, "RH_amb": RH_amb, "r_dry": r_dry}
    if not ok:
        case["status"] = f"infeasible: {why}"
        return case
    e_D = P * W_D / (0.621945 + W_D)
    Tdp_D = dew_point_C(e_D)
    # tunnel outlet via the selected design's NTU (geometry fixed; psychrometrics vary)
    ntu = design["ntu"]
    T_s = T_G + (T_D - T_G) * math.exp(-ntu)
    W_s = W_D  # sensible-only boundary declared (dry-wall idealization; wet branch would humidify)
    h_s = enthalpy(T_s, W_s)
    dh = h_amb - h_s
    t_sens = 1.006 * (T_amb - T_s)
    t_lat = H_FG_REF * (W_amb - W_s)
    t_cross = 1.86 * (T_amb * W_amb - T_s * W_s)
    dW_cap = W_amb - W_D                      # moisture captured by desiccant, kg/kg air
    q_regen_floor = dW_cap * H_FG_REGEN       # kJ/kg process air
    cond_ok = T_s >= Tdp_D + COND_MARGIN
    ice_ok = T_s >= 2.0
    q_ground = (1.006 + 1.86 * W_D) * (T_D - T_s)   # kJ/kg rejected to ground circuit (sensible branch)
    w_fan = (design["fan_W"] / MDOT / 1000.0) if design["fan_W"] else 0.0   # W/(kg/s)=J/kg -> kJ/kg
    r_th = dh / q_regen_floor if q_regen_floor > 0 else None
    r_tot = dh / (q_regen_floor + w_fan) if (q_regen_floor + w_fan) > 0 else None
    case.update({
        "status": "ok" if (cond_ok and ice_ok) else "FLAGGED-condense/ice-not-deliverable",
        "h_amb_kJ_kg": round(h_amb, 2), "W_amb": round(W_amb, 5),
        "T_D_C": round(T_D, 2), "W_D": round(W_D, 5), "Tdp_D_C": round(Tdp_D, 2),
        "T_supply_C": round(T_s, 2), "h_supply_kJ_kg": round(h_s, 2),
        "service_dh_kJ_kg": round(dh, 2),
        "decomp_sensible": round(t_sens, 2), "decomp_latent": round(t_lat, 2),
        "decomp_cross": round(t_cross, 2), "decomp_sum_check": round(t_sens + t_lat + t_cross, 2),
        "dW_captured_kg_kg": round(dW_cap, 5),
        "q_regen_floor_kJ_kg": round(q_regen_floor, 1),
        "q_regen_kW_at_design_flow": round(q_regen_floor * MDOT / 1.0, 2),
        "collector_area_m2_for_regen": round(q_regen_floor * MDOT * 1000.0 / COLLECTOR_W_M2, 1),
        "q_ground_reject_kJ_kg": round(q_ground, 1),
        "q_ground_kW_at_design_flow": round(q_ground * MDOT, 2),
        "w_fan_kJ_kg": round(w_fan, 4),
        "fan_mode": "passive (Section-D selection)" if design["fan_W"] == 0 else f"fan {design['fan_W']} W",
        "R_th_defined_ratio": round(r_th, 3) if r_th else None,
        "R_tot_defined_ratio": round(r_tot, 3) if r_tot else None,
        "water_moved_kg_per_day": round(dW_cap * MDOT * SEC_PER_DAY, 1),
        "cond_ok": cond_ok, "ice_ok": ice_ok,
        "closure_C2_superheat_vs_latent_kJ_kg": {
            "sensible_superheat": round((1.006 + 1.86 * 0.5 * (W_amb + W_D)) * (T_D - T_amb), 2),
            "latent_of_captured": round(dW_cap * H_FG_REF, 2)},
    })
    if fan_contrast:
        case["fan_assisted_contrast"] = {"label": fan_contrast["label"],
                                         "fan_W": fan_contrast["fan_W"],
                                         "w_fan_kJ_kg": round(fan_contrast["fan_W"] / MDOT / 1000.0, 5)}
    return case

def main():
    sel, design, fan_row = select_design()
    res = {"meta": {"script": "sim8_energy_ledger.py", "section": "E",
                    "claim_class": "theoretical_derived",
                    "boundary_process_side": "ambient intake -> desiccant (adiabatic) -> tunnel (sensible-only, dry-wall idealization) -> supply air",
                    "boundary_regen_side": "q_regen_floor = dW_captured*2450 kJ/kg [L], LOWER BOUND; additives listed unquantified",
                    "selected_design_from_sim7": sel,
                    "ratios_refused": ["primary-energy normalization (no conversion factor in corpus)",
                                        "% styling (N14)", "COP label (electric denominator absent)",
                                        "reuse of 220%/COP-21972-class doc numbers (AC-T-011/012)"]},
           "cases": [], "checks": []}

    cases = [
        ("S1 SE-Mo summer design day", 35.0, 0.55, 0.05),
        ("S1b same, shallower drying", 35.0, 0.55, 0.10),
        ("S1c same, shallow (condense-flag expected)", 35.0, 0.55, 0.20),
        ("S2 whitepaper geothermal case", 13.0, 0.80, 0.05),
        ("S2b geothermal, deeper", 13.0, 0.80, 0.20),
        ("S3 thermal_cascade_v1.yaml environment", 35.0, 0.20, 0.05),
        ("S3b yaml env, mid drying", 35.0, 0.20, 0.15),
    ]
    for name, T, RH, r in cases:
        res["cases"].append(ledger_case(name, T, RH, r, design, fan_row))

    # ---- closure checks ----
    c1 = res["cases"][0]
    # C1: adiabatic residual (recompute directly)
    W_amb = W_from_e(0.55 * es_kpa(35.0)); h_amb = enthalpy(35.0, W_amb)
    T_D, W_D, _, _ = desiccant_outlet(h_amb, 0.05, 0.55)
    res["checks"].append({"check": "C1 adiabatic desiccant enthalpy residual (kJ/kg)",
                          "value": float(f"{abs(enthalpy(T_D, W_D) - h_amb):.2e}")})
    sup = c1["closure_C2_superheat_vs_latent_kJ_kg"]
    resid_pct = abs(sup["sensible_superheat"] - sup["latent_of_captured"]) / sup["latent_of_captured"] * 100
    res["checks"].append({"check": "C2 superheat-vs-latent identity residual (%)",
                          "value": round(resid_pct, 2),
                          "interpretation": "adsorption heat ~= captured-moisture latent; the 'hot dry air' "
                                            "is the cycle's own borrowed heat, not a free input"})
    dec = c1["decomp_sum_check"]; svc = c1["service_dh_kJ_kg"]
    res["checks"].append({"check": "C3 service decomposition sum vs dh (kJ/kg)",
                          "sum": dec, "dh": svc, "residual": round(dec - svc, 6)})
    res["checks"].append({"check": "C4 fan-vs-regen separation (kJ/kg)",
                          "w_fan_passive": c1["w_fan_kJ_kg"],
                          "w_fan_fan_assisted": c1.get("fan_assisted_contrast", {}).get("w_fan_kJ_kg"),
                          "q_regen_floor": c1["q_regen_floor_kJ_kg"]})

    with open(f"{SIM_DIR}/sim8_output.json", "w") as f:
        json.dump(res, f, indent=1)

    # ---- text report ----
    lines = ["SIM 8 (Section E) — energy ledger (theoretical; every denominator defined in-module)", "=" * 84,
             f"Selected design (from sim7 JSON): {sel['label']} — dT {sel['dT_db']} K, cost ${sel['cost_retail']:.0f}, "
             f"H_req {sel['stack_H_req_m']} m, NTU {sel['ntu']}, passive={design['passive']}"]
    hdr = ("case", "T_in", "T_sup", "dh", "sens", "lat", "cross", "qreg", "qregkW", "coll m2", "qgrnd kW", "wfan", "R_th", "flag")
    lines.append("{:38s} {:>5s} {:>6s} {:>6s} {:>6s} {:>6s} {:>6s} {:>6s} {:>7s} {:>7s} {:>8s} {:>7s} {:>6s}  {}".format(*hdr))
    for c in res["cases"]:
        st = c.get("status", "")
        if st.startswith("infeasible"):
            lines.append(f"{c['scenario']:38s} {st}")
            continue
        flag = "" if st == "ok" else "CONDENSE-NOT-DELIVERABLE"
        lines.append("{:38s} {:5.1f} {:6.2f} {:6.2f} {:6.2f} {:6.2f} {:6.2f} {:6.1f} {:7.2f} {:7.1f} {:8.2f} {:7.4f} {:6.3f}  {}".format(
            c["scenario"], c["T_amb_C"], c["T_supply_C"], c["service_dh_kJ_kg"], c["decomp_sensible"],
            c["decomp_latent"], c["decomp_cross"], c["q_regen_floor_kJ_kg"], c["q_regen_kW_at_design_flow"],
            c["collector_area_m2_for_regen"], c["q_ground_kW_at_design_flow"], c["w_fan_kJ_kg"],
            c["R_th_defined_ratio"] or 0.0, flag))
    lines.append("")
    lines.append("Closure checks:")
    for chk in res["checks"]:
        lines.append(f"  {chk['check']}: { {k:v for k,v in chk.items() if k!='check'} }")
    txt = "\n".join(lines)
    with open(f"{SIM_DIR}/sim8_output.txt", "w") as f:
        f.write(txt + "\n")
    print(txt)

    # ---- figure: two panels ----
    # A) stacked bars per kg dry air for S1: service decomposition | inputs (regen floor, fan)
    # B) R_th vs r_dry for S1 family with definition note
    W_, H_ = 960, 480
    PAD_L, TOP, BOT = 90, 50, 70
    pwA = 420; gap = 60
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" font-family="sans-serif" font-size="11">',
           f'<rect width="{W_}" height="{H_}" fill="white"/>',
           f'<text x="{W_/2}" y="22" text-anchor="middle" font-size="14">Section E: energy ledger per kg dry air — SE-Mo corridor, selected passive spiral design (SIM8)</text>']
    # Panel A geometry
    baseY = TOP + 300
    maxV = 60.0
    def Yv(v): return baseY - (v / maxV) * 280
    s1 = res["cases"][0]
    barsA = [("Service delivered (dh)", [("sensible", s1["decomp_sensible"], "#37c"),
                                          ("cross term", s1["decomp_cross"], "#9bd"),
                                          ("latent (moisture removed)", s1["decomp_latent"], "#2a5")]),
             ("Inputs (defined)", [("regen heat floor [L]", s1["q_regen_floor_kJ_kg"], "#c80"),
                                    ("fan (passive design)", max(s1["w_fan_kJ_kg"], 0.001), "#c44")])]
    bx = PAD_L + 30
    for title, segs in barsA:
        acc = 0.0
        for lbl, v, col in segs:
            y0, y1 = Yv(acc), Yv(acc + v)
            svg.append(f'<rect x="{bx}" y="{min(y0,y1):.1f}" width="90" height="{abs(y0-y1):.1f}" fill="{col}" opacity="0.85"/>')
            if v > 3:
                svg.append(f'<text x="{bx+95}" y="{(y0+y1)/2+4:.1f}" fill="#333">{lbl}: {v:.1f} kJ/kg</text>')
            else:
                svg.append(f'<text x="{bx+95}" y="{(y0+y1)/2+4:.1f}" fill="#333">{lbl}: {v:.3f} kJ/kg</text>')
            acc += v
        svg.append(f'<text x="{bx+45}" y="{baseY+18}" text-anchor="middle">{title}</text>')
        bx += 190
    for gy in range(0, 61, 10):
        svg.append(f'<line x1="{PAD_L}" y1="{Yv(gy)}" x2="{PAD_L+430}" y2="{Yv(gy)}" stroke="#eee"/>')
        svg.append(f'<text x="{PAD_L-8}" y="{Yv(gy)+4}" text-anchor="end">{gy}</text>')
    svg.append(f'<text x="{PAD_L-40}" y="{TOP+160}" transform="rotate(-90 {PAD_L-40} {TOP+160})" text-anchor="middle">kJ per kg dry air</text>')
    svg.append(f'<text x="{PAD_L}" y="{TOP+4}" fill="#555">A) flows — service identity closes exactly (C3); regen floor is a LOWER bound (additives unquantified)</text>')
    # Panel B: R_th vs r_dry (S1 family: 5/10/20; condense-flagged rows shown hollow/red-marked)
    px = PAD_L + pwA + gap
    rs = [c for c in res["cases"] if c["scenario"].startswith("S1") and c.get("R_th_defined_ratio")]
    svg.append(f'<text x="{px+150}" y="{TOP+4}" text-anchor="middle" fill="#555">B) R_th = dh / q_regen_floor — defined ratio, upper bound; NOT a COP, NOT an efficiency</text>')
    if rs:
        rmin, rmax = 0.0, max(c["R_th_defined_ratio"] for c in rs) * 1.25
        def XB(i): return px + 30 + i * 110
        def YB(v): return TOP + 280 - (v / rmax) * 240
        for gv in [x * rmax / 4 for x in range(5)]:
            svg.append(f'<line x1="{px+20}" y1="{YB(gv)}" x2="{px+330}" y2="{YB(gv)}" stroke="#eee"/>')
            svg.append(f'<text x="{px+14}" y="{YB(gv)+4}" text-anchor="end">{gv:.2f}</text>')
        pts = []
        for i, c in enumerate(rs):
            x, y = XB(i), YB(c["R_th_defined_ratio"])
            deliverable = c.get("status") == "ok"
            fill = "#2a5" if deliverable else "white"
            svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{fill}" stroke="#2a5" stroke-width="2"/>')
            svg.append(f'<text x="{x:.1f}" y="{y-10:.1f}" text-anchor="middle">{c["R_th_defined_ratio"]:.2f}</text>')
            svg.append(f'<text x="{x:.1f}" y="{TOP+300}" text-anchor="middle">r_dry={int(c["r_dry"]*100)}%</text>')
            svg.append(f'<text x="{x:.1f}" y="{TOP+314}" text-anchor="middle" fill="#c44">{"CONDENSE: not deliverable" if not deliverable else ""}</text>')
            pts.append((x, y))
        svg.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="none" stroke="#2a5" stroke-width="2"/>')
    svg.append('</svg>')
    with open(f"{FIG_DIR}/figE1_energy_ledger.svg", "w") as f:
        f.write("\n".join(svg))
    print("\nwrote figE1_energy_ledger.svg + sim8_output.json/txt")

if __name__ == "__main__":
    main()

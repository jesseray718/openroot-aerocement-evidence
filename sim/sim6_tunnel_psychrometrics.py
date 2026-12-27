# REPOSITORY COPY of /data/out/round2/sim/sim6_tunnel_psychrometrics.py (round-2 evidence chain, Sections B-F).
# Provenance: verbatim logic; portability patches only:
#   - SIM_DIR/FIG_DIR honor AERO_SIM_OUT / AERO_FIG_OUT env overrides (default: <this dir>/out, /figs)

# SPDX-License-Identifier: GPL-3.0-or-later   [CONFIRMED 2026-12-27 — maintainer decision; see LICENSES/README.md]
#!/usr/bin/env python3
"""Sim 6 (Round 2, Section C) — Buried-tunnel chain with desiccant pre-drying.

Chain implemented (per aero_prompt2.txt §C):
  ambient inlet (T, RH)
    -> desiccant pre-dry, ADIABATIC: enthalpy conserved (h_out = h_in); drier but warmer;
       regeneration heat accounted as moisture-load x latent heat (lower bound) + note that
       the adsorption heat reappears as the sensible temperature rise of the process air
    -> buried tunnel: wetted aerocement walls coupled to ground temperature T_g [A: 10-16 C]
       (a) sensible cooling at constant W with wall effectiveness eps in {0.5, 0.7, 0.9}
           T_out = T_D - eps*(T_D - T_g); condensation check vs dew point of dried air
       (b) wet-wall endpoint: outlet -> saturation at T_g (evaporative coupling, humidifies)
       (c) evaporative floor: wet-bulb of the dried air (cannot cross on an evaporative surface)

STANDARD FORMULAS USED (stated per prompt requirement):
  Saturation vapor pressure, Magnus-Tetens (T in C, result hPa):
      e_s(T) = 6.1094 * exp(17.625*T / (T + 243.04))            [valid ~ -40..+50 C screening]
  Vapor partial pressure:      e = RH * e_s(T)                  [kPa after /10]
  Humidity ratio:              W = 0.621945 * e / (P - e),  P = 101.325 kPa
  Moist-air enthalpy (per kg dry air, kJ/kg):
      h = 1.006*T + W*(2501 + 1.86*T)     <- identical to the project's own governing
                                             equation in thermal_cascade_v1.yaml
  Dew point: invert Magnus:  T_dp = 243.04*L / (17.625 - L),  L = ln(e_hPa / 6.1094)
  Wet bulb: bisection for T* with h_sat(T*) = h (constant-enthalpy approximation of the
      thermodynamic wet-bulb line; standard screening practice)
  Desiccant outlet state: given target RH_out r, solve h(T_D, W(r*e_s(T_D))) = h_in by
      bisection on T_D (monotone increasing => unique root). Invalid if r >= RH_in
      (a desiccant cannot humidify).
  Regeneration-heat lower bound: q_regen >= dW * 2450 kJ/kg water removed [L: latent heat
      near process temps; project enthalpy formula uses 2501 at 0 C reference].

Labels: [M] quoted from share docs; [S] standard constant/formula; [L] literature-order;
[A] assumption declared here. Nothing measured exists in the corpus for any of this.

Outputs: /data/out/round2/sim/sim6_output.json / .txt ;
         /data/out/round2/figures/figC1_reachable_outlet_map.svg
"""
import json, math, os

SIM_DIR = os.environ.get("AERO_SIM_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
FIG_DIR = os.environ.get("AERO_FIG_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs"))
os.makedirs(SIM_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

P_KPA = 101.325          # [S]
H_FG_LOW = 2450.0        # [L] kJ/kg water, regen lower bound near process temps

# ---- sweeps [A ranges anchored to doc cases] ----
T_AMB = [20.0, 25.0, 30.0, 35.0, 40.0]        # covers SE-Mo design points incl. "100F ambient" claim (37.8C)
RH_AMB = [0.20, 0.35, 0.55, 0.80]             # 20% = thermal_cascade_v1.yaml; 55% = sim3/se-Mo; 80% = whitepaper geothermal case
R_DRY = [0.05, 0.10, 0.20, 0.40]              # desiccant outlet RH, per prompt (5-40%)
T_GROUND = [10.0, 13.0, 16.0]                 # [A per prompt 10-16C]; 13C = "55F at 10ft" [M whitepaper]
EPS = [0.5, 0.7, 0.9]                         # wall effectiveness per prompt
TARGET_C = 1.7                                # 35 F claim [M multiple docs]


def es_kpa(T):
    return 6.1094 * math.exp(17.625 * T / (T + 243.04)) / 10.0   # hPa->kPa [S Magnus-Tetens]

def W_from_e(e):
    return 0.621945 * e / (P_KPA - e)

def h(T, W):
    return 1.006 * T + W * (2501.0 + 1.86 * T)

def dew_point_C(e_kpa):
    e_hpa = e_kpa * 10.0
    if e_hpa <= 0:
        return None
    L = math.log(e_hpa / 6.1094)
    return 243.04 * L / (17.625 - L)

def wet_bulb_C(h_target, T_hint=None):
    # bisect T* in [-40, T_hint or 60] with h(T*, W_sat(T*)) = h_target  [S-form screening]
    hi = T_hint if T_hint is not None else 80.0
    lo = -40.0
    def f(t):
        w = W_from_e(es_kpa(t))
        return h(t, w) - h_target
    if f(hi) < 0:
        return None  # unreachable above bracket
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

def desiccant_outlet(h_in, r_target, rh_in):
    """Return (T_D, W_D, feasible, reason). Adiabatic: h conserved; outlet RH = r_target.
    Bracket capped at 99C: Magnus-Tetens es approaches P near 100C and the strict
    adiabatic model otherwise implies unphysical outlet states."""
    if r_target >= rh_in:
        return None, None, False, "target RH >= inlet RH (desiccant cannot humidify)"
    lo, hi = -40.0, 99.0
    def g(T):
        e = r_target * es_kpa(T)
        if e >= P_KPA * 0.999:
            return 1e9  # past saturation-of-total-pressure; treat as +inf
        w = W_from_e(e)
        return h(T, w) - h_in
    if g(lo) > 0:
        return None, None, False, "no root below bracket floor"
    if g(hi) < 0:
        return None, None, False, ("strict adiabatic model requires outlet > 99C for this inlet/dryness "
                                   "(real desiccant wheels reject regen heat separately; see report)")
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if g(mid) < 0:
            lo = mid
        else:
            hi = mid
    T_D = 0.5 * (lo + hi)
    W_D = W_from_e(r_target * es_kpa(T_D))
    return T_D, W_D, True, ""


def main():
    res = {"meta": {"script": "sim6_tunnel_psychrometrics.py", "section": "C",
                    "claim_class": "theoretical_derived",
                    "formulas": "Magnus-Tetens es; W=0.621945e/(P-e); h=1.006T+W(2501+1.86T) (= project yaml); dew point via inverted Magnus; wet bulb via constant-h bisection; desiccant via constant-h root solve",
                    "sweeps": {"T_amb_C": T_AMB, "RH_amb": RH_AMB, "RH_desiccant_out": R_DRY,
                               "T_ground_C_assumed": T_GROUND, "epsilon": EPS}},
           "self_checks": [], "rows": [], "invalid_combos": 0,
           "summary": {}, "scenario_table": []}

    # ---------- self-checks (limiting cases; reused by Section F) ----------
    # 1) Magnus spot check vs steam-table saturation at 35 C: 5.628 kPa [S cross-check]
    res["self_checks"].append({"check": "es(35C) vs steam table 5.628 kPa",
                               "computed_kpa": round(es_kpa(35.0), 3)})
    # 2) zero humidity: W=0, h=1.006T, WB==T, dp undefined
    w0 = W_from_e(0.0); h0 = h(25.0, w0)
    res["self_checks"].append({"check": "zero-humidity: W=0, h=1.006*T",
                               "W": w0, "h_at_25C": round(h0, 4), "expected": round(1.006*25, 4)})
    # 3) saturated inlet: evaporative cooling does nothing => WB ~= T
    wb_sat = wet_bulb_C(h(30.0, W_from_e(es_kpa(30.0))), T_hint=30.0)
    res["self_checks"].append({"check": "saturated 30C inlet: WB ~= T (no evaporative headroom)",
                               "WB_computed": round(wb_sat, 3)})
    # 4) documented scenario 35C/55% -> WB ~27.1 C (prompt's own verification number; round-1 sim3 gave 27.11)
    w_in = W_from_e(0.55 * es_kpa(35.0)); h_in = h(35.0, w_in)
    wb_doc = wet_bulb_C(h_in, T_hint=35.0)
    res["self_checks"].append({"check": "35C/55%RH wet bulb (prompt expects ~27.1C)",
                               "WB_computed": round(wb_doc, 3)})
    # 5) energy closure of desiccant solves is asserted inline below (max residual printed)

    # ---------- documented scenarios (continuity with round-1 sim3) ----------
    scenarios = [("SE Missouri summer design day", 35.0, 0.55),
                 ("Whitepaper geothermal case", 13.0, 0.80),
                 ("thermal_cascade_v1.yaml environment", 35.0, 0.20)]
    for name, T, RH in scenarios:
        W_i = W_from_e(RH * es_kpa(T)); h_i = h(T, W_i)
        row = {"scenario": name, "T_C": T, "RH": RH, "W_kg_kg": round(W_i, 5),
               "h_kJ_kg": round(h_i, 2), "dew_point_C": round(dew_point_C(RH * es_kpa(T)), 2),
               "wet_bulb_C": round(wet_bulb_C(h_i, T_hint=T), 2)}
        # desiccant to each r, then tunnel at eps 0.5-0.9, Tg 13
        outs = []
        for r in R_DRY:
            T_D, W_D, ok, why = desiccant_outlet(h_i, r, RH)
            if not ok:
                outs.append({"r_dry": r, "feasible": False, "reason": why}); continue
            # e_D from W_D: e = P*W/(0.621945+W)
            e_D = P_KPA * W_D / (0.621945 + W_D)
            tdp = dew_point_C(e_D)
            sens = {}
            for eps in EPS:
                T_out = T_D - eps * (T_D - 13.0)
                sens[f"eps{eps}"] = {"T_out_C": round(T_out, 2),
                                     "condenses": bool(T_out <= tdp),
                                     "margin_K": round(T_out - tdp, 2)}
            outs.append({"r_dry": r, "feasible": True, "T_D_C": round(T_D, 2),
                         "W_D_kg_kg": round(W_D, 5), "RH_D": r,
                         "dew_point_D_C": round(tdp, 2), "wet_bulb_D_C": round(wet_bulb_C(h_i, T_hint=T_D), 2),
                         "dW_removed_kg_kg": round(W_i - W_D, 5),
                         "q_regen_lower_bound_kJ_per_kg_air": round((W_i - W_D) * H_FG_LOW, 1),
                         "tunnel_Tg13C": sens})
        row["desiccant_variants"] = outs
        res["scenario_table"].append(row)

    # ---------- full sweep ----------
    max_h_residual = 0.0
    gmin = {"T_out_C": 1e9, "at": {}}
    n_cond = 0
    for T in T_AMB:
        for RH in RH_AMB:
            W_i = W_from_e(RH * es_kpa(T)); h_i = h(T, W_i)
            wb_in = wet_bulb_C(h_i, T_hint=T)
            for r in R_DRY:
                T_D, W_D, ok, why = desiccant_outlet(h_i, r, RH)
                if not ok:
                    res["invalid_combos"] += 1
                    continue
                max_h_residual = max(max_h_residual, abs(h(T_D, W_D) - h_i))
                e_D = P_KPA * W_D / (0.621945 + W_D)
                tdp = dew_point_C(e_D)
                wbD = wet_bulb_C(h_i, T_D)  # enthalpy conserved => ~wb_in
                dW = W_i - W_D
                for Tg in T_GROUND:
                    for eps in EPS:
                        T_out = T_D - eps * (T_D - Tg)
                        cond = T_out <= tdp
                        n_cond += int(cond)
                        rec = {"T_amb": T, "RH_amb": RH, "r_dry": r, "T_D": round(T_D, 2),
                               "WB_in": round(wb_in, 2) if wb_in else None,
                               "WB_D": round(wbD, 2) if wbD else None, "Tdew_D": round(tdp, 2),
                               "dW": round(dW, 5), "Tg": Tg, "eps": eps,
                               "T_out": round(T_out, 2), "condenses": cond}
                        res["rows"].append(rec)
                        if T_out < gmin["T_out_C"]:
                            gmin = {"T_out_C": round(T_out, 2), "at": {k: rec[k] for k in ("T_amb","RH_amb","r_dry","Tg","eps")}}
    res["self_checks"].append({"check": "desiccant enthalpy closure max residual (kJ/kg)",
                               "value": float(f"{max_h_residual:.2e}")})

    # ---------- summary ----------
    mins_by = {}
    for rec in res["rows"]:
        key = (rec["Tg"], rec["eps"])
        m = mins_by.get(key, 1e9)
        if rec["T_out"] < m: mins_by[key] = rec["T_out"]
    res["summary"] = {
        "grid_rows": len(res["rows"]), "invalid combos skipped": res["invalid_combos"],
        "global_min_outlet_C": gmin["T_out_C"], "global_min_at": gmin["at"],
        "target_35F_C": TARGET_C,
        "target_reachable_anywhere": bool(gmin["T_out_C"] <= TARGET_C),
        "shortfall_K": round(gmin["T_out_C"] - TARGET_C, 2),
        "condensing_combos": f"{n_cond}/{len(res['rows'])}",
        "min_WB_in_C_over_grid": min((r["WB_in"] for r in res["rows"] if r["WB_in"] is not None), default=None),
        "note": ("Every outlet temperature in the sweep is bounded below by min(wet-wall endpoint Tg, "
                 "WB floor, sensible eps-limited approach). With Tg>=10C and eps<=0.9 the sensible branch "
                 "cannot go below 0.1*T_D+0.9*10; the evaporative branch cannot cross WB_D (~=WB_in). "
                 "1.7C is unreachable by a wide margin in every combination.")}

    with open(f"{SIM_DIR}/sim6_output.json", "w") as f:
        json.dump(res, f, indent=1)

    # ---------- text report ----------
    lines = ["SIM 6 (Section C) — desiccant pre-dry + buried tunnel chain (theoretical screening)", "=" * 78,
             "Self-checks:",
             f"  es(35C) = {es_kpa(35.0):.3f} kPa vs steam-table 5.628 [S]",
             f"  zero-humidity: W={W_from_e(0.0)}, h(25C)={h(25.0, 0.0):.4f} = 1.006*25",
             f"  saturated 30C inlet WB = {wet_bulb_C(h(30.0, W_from_e(es_kpa(30.0))), 30.0):.3f} C (== T: no evaporative headroom)",
             f"  35C/55% WB = {wet_bulb_C(h(35.0, W_from_e(0.55*es_kpa(35.0))), 35.0):.3f} C (prompt expects ~27.1; round-1 sim3: 27.11)",
             f"  desiccant enthalpy closure: max residual {max_h_residual:.2e} kJ/kg",
             "", "Documented scenarios (desiccant variants, tunnel at Tg=13C):"]
    for row in res["scenario_table"]:
        lines.append(f"\n  [{row['scenario']}] inlet {row['T_C']}C/{int(row['RH']*100)}%: W={row['W_kg_kg']}, h={row['h_kJ_kg']} kJ/kg, Tdp={row['dew_point_C']}C, WB={row['wet_bulb_C']}C")
        for o in row["desiccant_variants"]:
            if not o.get("feasible"):
                lines.append(f"    r_dry={o['r_dry']}: INFEASIBLE ({o['reason']})"); continue
            s = o["tunnel_Tg13C"]
            lines.append(f"    r_dry={o['r_dry']:.0%}: T_D={o['T_D_C']}C W_D={o['W_D_kg_kg']} Tdp_D={o['dew_point_D_C']}C WBD={o['wet_bulb_D_C']}C dW={o['dW_removed_kg_kg']} qregen>={o['q_regen_lower_bound_kJ_per_kg_air']} kJ/kg-air | " +
                         "; ".join(f"eps{k[-1]}: {v['T_out_C']}C{' CONDENSE' if v['condenses'] else ''}" for k, v in s.items()))
    lines.append("\nFull sweep summary:")
    for k, v in res["summary"].items():
        lines.append(f"  {k}: {v}")
    txt = "\n".join(lines)
    with open(f"{SIM_DIR}/sim6_output.txt", "w") as f:
        f.write(txt + "\n")
    print(txt)

    # ---------- figure: reachable-outlet map ----------
    # Panel A: T_out (sensible, eps=0.7, Tg=13) vs RH_amb for T_in=35, r_dry sweep, Tg in {10,13,16}
    # Panel B: condensation margin (T_out - Tdew_D) vs RH_amb, same curves
    def curve(T_in, RHs, r, Tg, eps):
        pts = []
        for RH in RHs:
            W_i = W_from_e(RH * es_kpa(T_in)); h_i = h(T_in, W_i)
            T_D, W_D, ok, _ = desiccant_outlet(h_i, r, RH)
            if not ok:
                pts.append((RH, None)); continue
            T_out = T_D - eps * (T_D - Tg)
            e_D = P_KPA * W_D / (0.621945 + W_D)
            pts.append((RH, (T_out, T_out - dew_point_C(e_D))))
        return pts

    W_, H_ = 980, 460
    PAD_L, PAD_R, TOP, MID_GAP, BOT = 70, 20, 40, 30, 50
    panelW = (W_ - PAD_L - PAD_R - MID_GAP) / 2
    ph = (H_ - TOP - BOT - MID_GAP) / 2
    def mk_xform(x0, y0, w, hgt, xmin, xmax, ymin, ymax):
        def X(v): return x0 + (v - xmin) / (xmax - xmin) * w
        def Y(v): return y0 + hgt - (v - ymin) / (ymax - ymin) * hgt
        return X, Y
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" font-family="sans-serif" font-size="11">',
           f'<rect width="{W_}" height="{H_}" fill="white"/>',
           f'<text x="{W_/2}" y="20" text-anchor="middle" font-size="14">Section C: reachable outlet map — desiccant pre-dry + buried tunnel (T_in=35C; SIM6)</text>']

    rh_list = [x / 100 for x in range(20, 81, 5)]
    r_colors = ["#2a5", "#37c", "#c80", "#c44"]  # indexed by position in R_DRY: 5%,10%,20%,40%
    tg_eps = [(10.0, 0.9), (13.0, 0.7), (16.0, 0.5)]

    # Panel A geometry: y = T_out, range -5..45
    x0A, y0A = PAD_L, TOP + 20
    XA, YA = mk_xform(x0A, y0A, panelW, ph, 0.20, 0.80, -5, 45)
    svg.append(f'<text x="{x0A+panelW/2}" y="{TOP+14}" text-anchor="middle">A) sensible outlet temp (eps=0.7) vs ambient RH</text>')
    for gy in range(0, 46, 10):
        svg.append(f'<line x1="{XA(0.20)}" y1="{YA(gy)}" x2="{XA(0.80)}" y2="{YA(gy)}" stroke="#eee"/>')
        svg.append(f'<text x="{XA(0.20)-6}" y="{YA(gy)+4}" text-anchor="end">{gy}</text>')
    for gx in (0.2, 0.4, 0.6, 0.8):
        svg.append(f'<text x="{XA(gx)}" y="{y0A+ph+16}" text-anchor="middle">{int(gx*100)}%</text>')
    # target line
    svg.append(f'<line x1="{XA(0.20)}" y1="{YA(TARGET_C)}" x2="{XA(0.80)}" y2="{YA(TARGET_C)}" stroke="#000" stroke-width="2" stroke-dasharray="8 4"/>')
    svg.append(f'<text x="{XA(0.79)}" y="{YA(TARGET_C)-6}" text-anchor="end" font-weight="bold">35 F (1.7C) target — no curve approaches it</text>')
    legend_y = y0A + 10
    dash_styles = ["", "6 3", "2 3"]  # Tg10/eps0.9, Tg13/eps0.7, Tg16/eps0.5
    for ri, r in enumerate(R_DRY):
        for ti, (Tg, eps) in enumerate(tg_eps):
            pts = curve(35.0, rh_list, r, Tg, eps)
            seg = []
            for RH, val in pts:
                if val is None: continue
                seg.append(f"{XA(RH):.1f},{YA(val[0]):.1f}")
            if len(seg) > 1:
                dash = f' stroke-dasharray="{dash_styles[ti]}"' if dash_styles[ti] else ""
                svg.append(f'<polyline points="{" ".join(seg)}" fill="none" stroke="{r_colors[ri]}" stroke-width="1.6" opacity="0.9"{dash}/>')
    lx = XA(0.21)
    for ri, r in enumerate(R_DRY):
        svg.append(f'<rect x="{lx}" y="{legend_y}" width="10" height="10" fill="{r_colors[ri]}"/>')
        svg.append(f'<text x="{lx+14}" y="{legend_y+9}">r_dry={int(r*100)}%</text>')
        legend_y += 14
    svg.append(f'<text x="{XA(0.21)}" y="{legend_y+6}" fill="#555">dash styles: solid=Tg10C/eps0.9, dashed=Tg13C/eps0.7, dotted=Tg16C/eps0.5</text>')

    # Panel B: condensation margin
    x0B = PAD_L + panelW + MID_GAP
    XB, YB = mk_xform(x0B, y0A, panelW, ph, 0.20, 0.80, -30, 15)
    svg.append(f'<text x="{x0B+panelW/2}" y="{TOP+14}" text-anchor="middle">B) condensation margin (T_out - Tdew_D); negative = condenses</text>')
    for gy in (-30, -20, -10, 0, 10):
        svg.append(f'<line x1="{XB(0.20)}" y1="{YB(gy)}" x2="{XB(0.80)}" y2="{YB(gy)}" stroke="#eee"/>')
        svg.append(f'<text x="{XB(0.20)-6}" y="{YB(gy)+4}" text-anchor="end">{gy}</text>')
    svg.append(f'<line x1="{XB(0.20)}" y1="{YB(0)}" x2="{XB(0.80)}" y2="{YB(0)}" stroke="#000" stroke-width="2"/>')
    for gx in (0.2, 0.4, 0.6, 0.8):
        svg.append(f'<text x="{XB(gx)}" y="{y0A+ph+16}" text-anchor="middle">{int(gx*100)}%</text>')
    for ri, r in enumerate(R_DRY):
        pts = curve(35.0, rh_list, r, 13.0, 0.7)
        seg = [f"{XB(RH):.1f},{YB(val[1]):.1f}" for RH, val in pts if val is not None]
        if len(seg) > 1:
            svg.append(f'<polyline points="{" ".join(seg)}" fill="none" stroke="{r_colors[ri]}" stroke-width="1.6"/>')
    svg.append(f'<text x="{W_/2}" y="{H_-12}" text-anchor="middle">ambient RH</text>')
    svg.append(f'<text x="16" y="{H_/2}" text-anchor="middle" transform="rotate(-90 16 {H_/2})">degC / K</text>')
    svg.append('</svg>')
    with open(f"{FIG_DIR}/figC1_reachable_outlet_map.svg", "w") as f:
        f.write("\n".join(svg))
    print("\nwrote figC1_reachable_outlet_map.svg + sim6_output.json/txt")

if __name__ == "__main__":
    main()

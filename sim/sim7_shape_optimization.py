# REPOSITORY COPY of /data/out/round2/sim/sim7_shape_optimization.py (round-2 evidence chain, Sections B-F).
# Provenance: verbatim logic; portability patches only:
#   - SIM_DIR/FIG_DIR honor AERO_SIM_OUT / AERO_FIG_OUT env overrides (default: <this dir>/out, /figs)

# SPDX-License-Identifier: GPL-3.0-or-later   [CONFIRMED 2026-12-27 — maintainer decision; see LICENSES/README.md]
#!/usr/bin/env python3
"""Sim 7 (Round 2, Section D) — Shape optimization for the designs that survived Section A:
the Aero-Disc (straight + spiral channels) and the buried wet labyrinth (porous-medium limit).
Scope decision: the black-locust RMH leg is a HEAT source, not an air-side exchanger, so
"cooling per kg of air" shape optimization does not apply to it (recorded in the report);
the panel was folded into disc coupons in Section A.5.

OBJECTIVE: maximize sensible temperature depression per kg of dry air,
           dT_db = T_in - T_out [K]; q_sens = cp_moist * dT_db [kJ/kg_da].
CONSTRAINTS (per prompt):
  - pressure drop: passive feasibility as required stack height
        H_req = dP * T_ref / (rho*g*dT_stack), dT_stack = 25 K [S-form; mirrors the project's
        own stack_pa() in porous_exchanger_design.py which uses T_K=305, DT=25]
    PASSIVE family = H_req <= 6 m [A declared envelope; docs feature 2.44 m (8 ft) stacks and
    unsupported 30 m tower claims]; FAN-ASSISTED family = H_req > 6 m with
    W_fan = Q*dP/eta_fan, eta_fan = 0.5 [M:FAN_ETA in project script].
  - no condensation: T_out >= T_dp(inlet) + 0.5 K margin [A]
  - no ice: T_out >= 2.0 C [A margin above freezing]
  - aerocement mass and cost (reuse sim4 approach): mass = V_solid * rho_dry,
    rho_dry = 600 kg/m3 [A mid of BUILD-001 M-band 500-700];
    cost = mass * rate + overhead. RETAIL rate 0.70 $/kg [derived from START-HERE BOM via
    round-1 sim4: $32-57 per ~0.10 m3 batch at ~460 kg/m3 wet]; BULK rate 0.10 $/kg
    [M: single_dome_pneumatic_costs.md "Concrete mix: 120,000kg @ $0.10/kg"]. Overhead:
    disc $15 [A cardboard+acetone/silicone; docs list no prices]; labyrinth excavation and
    formwork EXCLUDED [A flagged].

CORRELATIONS USED (all labeled; none measured; screening grade):
  Straight channels: laminar (Re<2300): Nu=3.66 const-wall-temp circular tube [S];
    dP = 32*mu*L*u/D^2 + 1.5*(rho*u^2/2) entrance term [S + L per project script].
    Turbulent: Blasius f=0.316*Re^-0.25 [S/L]; Nu=0.023*Re^0.8*Pr^0.4 (Dittus-Boelter, cooling) [S/L].
  Spiral: Dean De=Re*sqrt(D/(2*rc)); Ito friction ratio + Dravid-Greif Nu EXACTLY as in the
    project's scripts/porous_exchanger_design.py v2.2 [L following project script; coefficients
    unsourced even there]; helix stretch=sqrt(1+(2*pi*R/pitch)^2) [S geometry]; rc=R+b^2/R,
    b=pitch/(2*pi) [S/L as per project script spiral_geom()].
  Porous medium (labyrinth): Darcy-Forchheimer dP/L=(mu/K)*u+beta*rho*u^2 with K=1e-8 m2,
    beta=1e5 1/m [M-form ASSUMPTIONS from thermal_cascade_v1.yaml, itself flagged "replace with
    measured data"]; Ergun cross-check [S]. Pore-scale Nu=2.0+1.1*Re^0.6*Pr^(1/3) [L project
    script form]; a_v=6*(1-eps)/d_p [L project script form], eps=0.75 [A].
  Effectiveness: NTU method eff=1-exp(-NTU); T_out=T_m+(T_in-T_m)*exp(-NTU) [S-form as in
    project script report()].
  Open-area fraction from wall geometry: phi=(pi*D^2/4)/(D+w)^2 (square pitch D+w) [A];
    calibrates to docs' locked "open-area fraction ~0.45" at D=10mm w=3mm (gives 0.464) [M anchor].
  Inlet psychrometrics: post-desiccant state of SE-Missouri corridor imported from sim6
    (single source of truth): r_dry=5% target; T_in=T_D, plus inlet dew point for the
    condensation constraint.
  Ground/wet-matrix temperature T_m = 13 C [M anchor: whitepaper "55F at 10ft"; sim6 sweep range].

Labels: [M] share-doc quoted; [S] standard; [L] literature/project-script-following;
[A] assumption declared here. NOTHING IN THIS SIMULATION IS MEASURED.

Outputs: sim/sim7_output.json, sim/sim7_output.txt,
         figures/figD1_pareto_front.svg, figures/figD2_sensitivity.svg
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sim6_tunnel_psychrometrics import es_kpa, W_from_e, dew_point_C, desiccant_outlet

SIM_DIR = os.environ.get("AERO_SIM_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
FIG_DIR = os.environ.get("AERO_FIG_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs"))
os.makedirs(SIM_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

# ---- physical constants [S] ----
G = 9.81
RHO_AIR = 1.16          # [M/S] project script uses 1.16 at design conditions
MU_AIR = 1.85e-5        # [M/S] project script constant
CP_AIR = 1005.0         # [S]
K_AIR = 0.026           # [S] W/m-K air
PR = 0.71               # [S]
H_FG = 2.45e6           # [M] project script constant J/kg

# ---- design envelope [A unless noted] ----
Q_DESIGN = 0.18         # [M] aero-disc design airflow m3/s
T_G = 13.0              # [M anchor] wet-matrix/ground temp C
EPS_FAN = 0.5           # [M] project script FAN_ETA
H_PASSIVE_MAX = 6.0     # [A] residential stack envelope
FAN_MAX_W = 100.0       # [A] credible residential/DOAS fan ceiling; rows above are marked
                        #      infeasible-on-power so absurd labyrinths cannot dominate fronts
DT_STACK = 25.0         # [M/S] project script DT_STACK
T_REF = 305.0           # [M/S] project script T_K
RHO_DRY = 600.0         # [A] mid of BUILD-001 band
RETAIL_RATE = 0.70      # [derived] $/kg from sim4 BOM arithmetic
BULK_RATE = 0.10        # [M] dome cost sheet
OVERHEAD_DISC = 15.0    # [A] $
COND_MARGIN = 0.5       # [A] K above inlet dew point
ICE_FLOOR = 2.0         # [A] C

def stack_H_required(dp_pa):
    """H = dp*T_ref/(rho*g*dT) — inverse of the project's stack_pa()."""
    return dp_pa * T_REF / (RHO_AIR * G * DT_STACK)

def fan_watts(dp_pa, q=Q_DESIGN):
    return q * dp_pa / EPS_FAN

# ---------------- straight channels ----------------
def straight_channels(D, w, L, face_area, q=Q_DESIGN):
    phi = (math.pi * D * D / 4) / (D + w) ** 2
    u = (q / face_area) / phi
    re = RHO_AIR * u * D / MU_AIR
    if re < 2300:
        nu = 3.66
        dp = 32.0 * MU_AIR * L * u / D**2 + 1.5 * 0.5 * RHO_AIR * u * u
        regime = "laminar"
    else:
        f = 0.316 * re**-0.25
        dp = f * (L / D) * 0.5 * RHO_AIR * u * u + 1.5 * 0.5 * RHO_AIR * u * u
        nu = 0.023 * re**0.8 * PR**0.4
        regime = "turbulent"
    h = nu * K_AIR / D
    a_v = 4.0 * phi / D
    vol = face_area * L
    ntu = h * a_v * vol / (RHO_AIR * q * CP_AIR)
    solid_vol = (1 - phi) * vol
    return dict(regime=regime, re=re, u=u, dp=dp, ntu=ntu, a_v=a_v, vol=vol,
                solid_vol=solid_vol, phi=phi)

# ---------------- spiral (project-script correlations) ----------------
def ito_friction_ratio(de):
    if de <= 13.5:
        return 1.0
    a = 1.729 / de
    core = math.sqrt(1.0 + a) - math.sqrt(a)
    return 0.1033 * math.sqrt(de) * core**-3

def dravid_nu(de):
    if de < 50.0:
        return 3.66 * (1.0 + (de / 50.0) * (0.76 * math.sqrt(50.0) * PR**0.175 / 3.66 - 1.0))
    return 0.76 * math.sqrt(de) * PR**0.175

def spiral_channel(D, w, L_axial, face_area, pitch=0.080, R_helix=0.025, n_start=7, q=Q_DESIGN):
    """Path-B-style multi-start spiral; correlations copied from porous_exchanger_design.py v2.2."""
    phi = (math.pi * D * D / 4) / (D + w) ** 2
    u = (q / face_area) / phi
    re = RHO_AIR * u * D / MU_AIR
    b = pitch / (2.0 * math.pi)
    rc = R_helix + (b * b) / R_helix
    stretch = math.sqrt(1.0 + (2.0 * math.pi * R_helix / pitch) ** 2)
    l_helix = L_axial * stretch
    de = re * math.sqrt(D / (2.0 * rc))
    if re < 2300:
        f = (64.0 / re) * ito_friction_ratio(de)
        nu = dravid_nu(de)
        regime = "laminar+Dean (Ito/Dravid)"
    else:
        f = 0.316 * re**-0.25
        nu = 0.023 * re**0.8 * PR**0.4
        regime = "turbulent"
    dp = f * (l_helix / D) * 0.5 * RHO_AIR * u * u + 1.5 * 0.5 * RHO_AIR * u * u
    h = nu * K_AIR / D
    a_v = 4.0 * phi / D
    vol = face_area * L_axial
    ntu = h * a_v * vol * stretch / (RHO_AIR * q * CP_AIR)
    solid_vol = (1 - phi) * vol
    return dict(regime=regime, re=re, u=u, dp=dp, ntu=ntu, de=de, a_v=a_v, vol=vol,
                solid_vol=solid_vol, phi=phi, l_helix=l_helix)

# ---------------- porous labyrinth ----------------
def labyrinth(L, face_area, d_pore=1e-3, K=1e-8, beta=1e5, eps=0.75, q=Q_DESIGN):
    """Darcy-Forchheimer + project-script pore Nu/a_v forms."""
    u = q / face_area
    dp = ((MU_AIR * L / K) * u + beta * RHO_AIR * u * u) * L
    # Ergun cross-check (spherical-particle form) [S]
    ergun = (150.0 * MU_AIR * (1 - eps)**2 / (eps**3 * d_pore**2) * u
             + 1.75 * RHO_AIR * (1 - eps) / (eps**3 * d_pore) * u * u) * L
    re_p = RHO_AIR * u * d_pore / (MU_AIR * (1 - eps))
    nu = 2.0 + 1.1 * re_p**0.6 * PR**(1.0 / 3.0)
    h = nu * K_AIR / d_pore
    a_v = 6.0 * (1 - eps) / d_pore
    vol = face_area * L
    ntu = h * a_v * vol / (RHO_AIR * q * CP_AIR)
    solid_vol = (1 - eps) * vol
    return dict(dp=dp, ergun_dp=ergun, ntu=ntu, re_p=re_p, a_v=a_v, vol=vol,
                solid_vol=solid_vol, u=u)

# ---------------- objective evaluation ----------------
def evaluate(geom, T_in, Tdp_in, label):
    ntu = geom["ntu"]
    eff = 1.0 - math.exp(-ntu)
    t_out = T_G + (T_in - T_G) * math.exp(-ntu)
    dt_db = T_in - t_out
    cp_moist = CP_AIR / 1000.0  # kJ/kg-K approx for moist air at low W [S-form]
    q_sens = cp_moist * dt_db
    mass = geom["solid_vol"] * RHO_DRY
    cost_retail = mass * RETAIL_RATE + OVERHEAD_DISC
    cost_bulk = mass * BULK_RATE
    h_req = stack_H_required(geom["dp"])
    passive = h_req <= H_PASSIVE_MAX
    cond_ok = t_out >= Tdp_in + COND_MARGIN
    ice_ok = t_out >= ICE_FLOOR
    # two solution classes per prompt ("stack height, optional fan"):
    #   PASSIVE: stack-equivalent within envelope; FAN-ASSISTED: above it, W_fan reported.
    # Condensation/ice constraints apply to both; a credible-fan-power ceiling keeps
    # absurd labyrinths off the fronts.
    fan_needed_w = 0.0 if passive else fan_watts(geom["dp"])
    feasible = cond_ok and ice_ok and (passive or fan_needed_w <= FAN_MAX_W)
    return dict(label=label, ntu=round(ntu, 3), eff=round(eff, 4), T_out=round(t_out, 2),
                dT_db=round(dt_db, 2), q_sens_kJ_kg=round(q_sens, 1),
                dp_pa=round(geom["dp"], 2), stack_H_req_m=round(h_req, 2),
                passive=passive, fan_W=round(fan_needed_w, 1),
                cond_ok=cond_ok, ice_ok=ice_ok, feasible=feasible,
                mass_kg=round(mass, 1), cost_retail=round(cost_retail, 0),
                cost_bulk=round(cost_bulk, 0),
                extras={k: (round(v, 4) if isinstance(v, float) else v)
                        for k, v in geom.items() if k in ("regime", "re", "u", "phi", "de", "ergun_dp")})

def main():
    # inlet from sim6 corridor: SE Mo 35C/55%, r_dry=5%
    T_amb, RH_amb, r_dry = 35.0, 0.55, 0.05
    W_i = W_from_e(RH_amb * es_kpa(T_amb)); h_i = 1.006 * T_amb + W_i * (2501 + 1.86 * T_amb)
    T_D, W_D, ok, why = desiccant_outlet(h_i, r_dry, RH_amb)
    assert ok, why
    e_D = 101.325 * W_D / (0.621945 + W_D)
    Tdp_D = dew_point_C(e_D)
    res = {"meta": {"script": "sim7_shape_optimization.py", "section": "D",
                    "claim_class": "theoretical_derived",
                    "inlet": {"scenario": "SE Missouri summer design day (sim6 corridor)",
                              "T_in_C": round(T_D, 2), "W_in": round(W_D, 5),
                              "Tdp_in_C": round(Tdp_D, 2),
                              "note": "post-desiccant adiabatic state per sim6 §C.2 r_dry=5%"},
                    "constants_labels": "see module docstring"},
           "disc_straight": [], "disc_spiral": [], "labyrinth": [], "pareto": [], "summary": {}}

    # ---- grid sweeps [A ranges anchored where possible] ----
    # straight/disc channels: D 4-16mm, wall 2-6mm, axial length 0.5-3m, face area fixed by docs 0.478 m2
    for D_mm in (4, 6, 8, 10, 12, 16):
        for w_mm in (2, 3, 4, 6):
            for L in (0.5, 1.0, 1.5, 2.0, 3.0):
                g = straight_channels(D_mm / 1000, w_mm / 1000, L, 0.478)
                res["disc_straight"].append(evaluate(g, T_D, Tdp_D,
                    f"D{D_mm} w{w_mm} L{L}"))
    # spiral: locked-ish geometry scaled over D,w,L
    for D_mm in (6, 8, 10, 12):
        for w_mm in (3, 4, 6):
            for L in (0.19, 0.5, 1.0):
                g = spiral_channel(D_mm / 1000, w_mm / 1000, L, 0.478)
                res["disc_spiral"].append(evaluate(g, T_D, Tdp_D,
                    f"spiral D{D_mm} w{w_mm} L{L}"))
    # labyrinth: length 1-10m, pore 0.5-4mm, face area 0.05-0.5, K swept
    for L in (1.0, 2.0, 3.048, 5.0, 10.0):
        for d_mm in (0.5, 1.0, 2.0, 4.0):
            for face in (0.05, 0.1, 0.25, 0.5):
                for K in (1e-9, 1e-8, 1e-7):
                    g = labyrinth(L, face, d_pore=d_mm / 1000, K=K)
                    res["labyrinth"].append(evaluate(g, T_D, Tdp_D,
                        f"lab L{L} p{d_mm}mm A{face} K{K:.0e}"))

    all_rows = res["disc_straight"] + res["disc_spiral"] + res["labyrinth"]
    feas = [r for r in all_rows if r["feasible"]]
    feas_passive = [r for r in feas if r["passive"]]
    feas_fan = [r for r in feas if not r["passive"]]

    # ceilings [derived]: NTU-saturation ceiling set by ground temp; absolute ceiling by cond margin
    ceil_ground = T_D - T_G                      # 51.74 K
    ceil_cond = T_D - (Tdp_D + COND_MARGIN)      # 54.01 K
    res["meta"]["ceilings_K"] = {"ground_limited": round(ceil_ground, 2),
                                 "condensation_limited_absolute": round(ceil_cond, 2),
                                 "note": ("dT_db saturates at min(ground, dew-point-margin) ceiling once NTU>~4; "
                                          "fronts below therefore differentiate on cost/mass/stack-height/fan-W, "
                                          "not on dT. Mirrors project-script rule: 'NTU past ~5 buys almost nothing "
                                          "but extra dP.'")}

    # ---- Pareto front: maximize dT_db subject to cost_retail (and passive-only variant) ----
    def pareto(rows, key_cost):
        rows = sorted(rows, key=lambda r: r[key_cost])
        front, best = [], -1e9
        for r in rows:
            if r["dT_db"] > best:
                front.append(r); best = r["dT_db"]
        return front
    pf_all = pareto(feas, "cost_retail")
    pf_passive = pareto([r for r in feas if r["passive"]], "cost_retail")
    res["pareto"] = {"all_feasible_cost_retail": pf_all, "passive_only_cost_retail": pf_passive}

    # summary stats (FEASIBLE rows only — family "best" must not include power-infeasible designs)
    def stats(rows):
        rows = [r for r in rows if r["feasible"]]
        if not rows: return {"n_feasible": 0}
        b = max(rows, key=lambda r: r["dT_db"])
        c = min(rows, key=lambda r: r["cost_retail"])
        return {"n_feasible": len(rows),
                "best_dT": {"label": b["label"], "dT_db": b["dT_db"], "T_out": b["T_out"],
                            "cost_retail": b["cost_retail"], "stack_H_req": b["stack_H_req_m"],
                            "fan_W": b["fan_W"], "mass_kg": b["mass_kg"]},
                "cheapest": {"label": c["label"], "dT_db": c["dT_db"], "cost_retail": c["cost_retail"],
                             "mass_kg": c["mass_kg"]}}
    res["summary"] = {
        "rows_total": len(all_rows), "feasible_cond_ice_ok": len(feas),
        "feasible_passive": len(feas_passive), "feasible_fan_assisted": len(feas_fan),
        "disc_straight": stats(res["disc_straight"]), "disc_spiral": stats(res["disc_spiral"]),
        "labyrinth": stats(res["labyrinth"]),
        "feasible_best": stats(feas),
        "decision_grade_selections": {
            "cheapest_passive_ge_95pct_ceiling": None,
            "cheapest_any_ge_95pct_ceiling": None},
        "notes": ["All results theoretical_derived.",
                  "dT_db saturates at the ground-limited ceiling (%.2f K) once NTU >~ 4; absolute ceiling %.2f K "
                  "is dew-point-margin limited. Selections therefore pick the CHEAPEST design reaching >=95%% of "
                  "the ground ceiling, split by passive vs fan-assisted." % (ceil_ground, ceil_cond),
                  "Labyrinth Ergun cross-check included per row (extras.ergun_dp) but not used for pass/fail."]}

    thr = 0.95 * ceil_ground
    cp_rows = [r for r in feas_passive if r["dT_db"] >= thr]
    ca_rows = [r for r in feas if r["dT_db"] >= thr]
    if cp_rows:
        b = min(cp_rows, key=lambda r: r["cost_retail"])
        res["summary"]["decision_grade_selections"]["cheapest_passive_ge_95pct_ceiling"] = {
            "label": b["label"], "dT_db": b["dT_db"], "cost_retail": b["cost_retail"],
            "mass_kg": b["mass_kg"], "stack_H_req_m": b["stack_H_req_m"], "ntu": b["ntu"]}
    if ca_rows:
        b = min(ca_rows, key=lambda r: r["cost_retail"] + 0.05 * r["fan_W"])
        res["summary"]["decision_grade_selections"]["cheapest_any_ge_95pct_ceiling"] = {
            "label": b["label"], "dT_db": b["dT_db"], "cost_retail": b["cost_retail"],
            "mass_kg": b["mass_kg"], "stack_H_req_m": b["stack_H_req_m"],
            "fan_W": b["fan_W"], "ntu": b["ntu"]}

    # ---- inlet sensitivity: the adiabatic-drying idealization (finding F-C1) sets T_in,
    # hence the whole ceiling. Re-evaluate the SAME geometry grid at shallower dryness. ----
    sens = []
    for r_d in (0.05, 0.10, 0.20):
        T_Dr, W_Dr, okr, whyr = desiccant_outlet(h_i, r_d, RH_amb)
        if not okr:
            sens.append({"r_dry": r_d, "note": f"infeasible: {whyr}"}); continue
        e_Dr = 101.325 * W_Dr / (0.621945 + W_Dr)
        tdp_r = dew_point_C(e_Dr)
        ceil_r = T_Dr - T_G
        rows_r = []
        for famkey in ("disc_straight", "disc_spiral", "labyrinth"):
            for rec in res[famkey]:
                # recompute T_out at this inlet using stored NTU (geometry unchanged)
                t_out_r = T_G + (T_Dr - T_G) * math.exp(-rec["ntu"])
                dt_r = T_Dr - t_out_r
                ok_r = (t_out_r >= tdp_r + COND_MARGIN) and (t_out_r >= ICE_FLOOR) \
                       and (rec["passive"] or rec["fan_W"] <= FAN_MAX_W)
                if ok_r:
                    rows_r.append((rec["label"], dt_r, rec["cost_retail"], rec["passive"]))
        pass_r = [x for x in rows_r if x[3]]
        best = min(pass_r, key=lambda x: x[2]) if pass_r else None
        sens.append({"r_dry": r_d, "T_in_C": round(T_Dr, 2), "Tdp_in_C": round(tdp_r, 2),
                     "ceiling_K": round(ceil_r, 2), "n_feasible": len(rows_r),
                     "n_feasible_passive": len(pass_r),
                     "cheapest_passive_ge95": ({"label": best[0], "dT_db": round(best[1], 2),
                                                "cost_retail": best[2]}
                                               if best and best[1] >= 0.95 * ceil_r else None)})
    res["inlet_sensitivity"] = sens

    with open(f"{SIM_DIR}/sim7_output.json", "w") as f:
        json.dump(res, f, indent=1)

    # ---- text report ----
    lines = ["SIM 7 (Section D) — shape optimization, Pareto front (theoretical screening)", "=" * 78,
             f"Inlet (sim6 corridor, r_dry=5%): T_in={T_D:.2f} C, Tdp_in={Tdp_D:.2f} C",
             f"Rows: {len(all_rows)} total, {len(feas)} feasible, {len([r for r in feas if r['passive']])} passive-feasible",
             "", "PARETO FRONT (max dT_db vs retail cost, all feasible):"]
    for r in pf_all[:15]:
        mode = "PASSIVE" if r["passive"] else ("FAN %gW" % r["fan_W"])
        lines.append(f"  {r['label']:28s} dT={r['dT_db']:6.2f}K T_out={r['T_out']:6.2f}C "
                     f"cost=${r['cost_retail']:>7.0f} mass={r['mass_kg']:7.1f}kg "
                     f"H_req={r['stack_H_req_m']:6.2f}m {mode}")
    lines.append("")
    lines.append("PASSIVE-ONLY FRONT:")
    for r in pf_passive[:10]:
        lines.append(f"  {r['label']:28s} dT={r['dT_db']:6.2f}K T_out={r['T_out']:6.2f}C "
                     f"cost=${r['cost_retail']:>7.0f} H_req={r['stack_H_req_m']:6.2f}m")
    lines.append("")
    for fam in ("disc_straight", "disc_spiral", "labyrinth"):
        s = res["summary"][fam]
        lines.append(f"[{fam}] feasible n={s.get('n_feasible', 0)}" + (f" best dT={s['best_dT']['dT_db']}K ({s['best_dT']['label']})" if s.get('best_dT') else ""))
    txt = "\n".join(lines)
    with open(f"{SIM_DIR}/sim7_output.txt", "w") as f:
        f.write(txt + "\n")
    print(txt)

    # ---------------- figures ----------------
    # Fig D1: Pareto scatter (x=cost_retail log, y=dT_db), color=family, marker=passive/fan
    W_, H_ = 900, 520
    Lp, Rp, Tp, Bp = 80, 30, 45, 55
    pw, phh = W_ - Lp - Rp, H_ - Tp - Bp
    costs = [r["cost_retail"] for r in feas] or [1]
    cmin, cmax = max(min(costs), 1), max(costs) * 1.2
    dts = [r["dT_db"] for r in feas] or [1]
    ymin, ymax = 0, max(dts) * 1.1
    def X(c): return Lp + (math.log10(max(c, 1)) - math.log10(cmin)) / (math.log10(cmax) - math.log10(cmin)) * pw
    def Y(d): return Tp + phh - (d - ymin) / (ymax - ymin) * phh
    fam_color = {"disc_straight": "#37c", "disc_spiral": "#2a5", "labyrinth": "#c80"}
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" font-family="sans-serif" font-size="11">',
           f'<rect width="{W_}" height="{H_}" fill="white"/>',
           f'<text x="{W_/2}" y="22" text-anchor="middle" font-size="14">Section D: Pareto front — cooling per kg air vs aerocement cost (SIM7, theoretical)</text>']
    for c in (10, 100, 1000, 10000):
        if cmin <= c <= cmax:
            svg.append(f'<line x1="{X(c)}" y1="{Tp}" x2="{X(c)}" y2="{Tp+phh}" stroke="#eee"/>')
            svg.append(f'<text x="{X(c)}" y="{Tp+phh+16}" text-anchor="middle">${c:,}</text>')
    for d in range(0, int(ymax) + 1, 5):
        svg.append(f'<line x1="{Lp}" y1="{Y(d)}" x2="{Lp+pw}" y2="{Y(d)}" stroke="#eee"/>')
        svg.append(f'<text x="{Lp-8}" y="{Y(d)+4}" text-anchor="end">{d}</text>')
    svg.append(f'<text x="{W_/2}" y="{H_-14}" text-anchor="middle">retail material cost ($/unit, log)</text>')
    svg.append(f'<text x="20" y="{Tp+phh/2}" text-anchor="middle" transform="rotate(-90 20 {Tp+phh/2})">dT_db (K cooling per kg air)</text>')
    idx = {id(r): i for i, r in enumerate(all_rows)}
    fam_of = {}
    for fam, rows in (("disc_straight", res["disc_straight"]), ("disc_spiral", res["disc_spiral"]), ("labyrinth", res["labyrinth"])):
        for r in rows: fam_of[id(r)] = fam
    for r in feas:
        c = fam_of.get(id(r), "#888")
        x, y = X(r["cost_retail"]), Y(r["dT_db"])
        if r["passive"]:
            svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{c}" opacity="0.55"/>')
        else:
            svg.append(f'<rect x="{x-2.5:.1f}" y="{y-2.5:.1f}" width="5" height="5" fill="{c}" opacity="0.85"/>')
    # front polyline
    pts = " ".join(f"{X(r['cost_retail']):.1f},{Y(r['dT_db']):.1f}" for r in sorted(pf_all, key=lambda r: r["cost_retail"]))
    svg.append(f'<polyline points="{pts}" fill="none" stroke="#000" stroke-width="2"/>')
    lx = Lp + 10
    for fam, c in fam_color.items():
        svg.append(f'<circle cx="{lx}" cy="{Tp+12}" r="4" fill="{c}"/><text x="{lx+8}" y="{Tp+16}">{fam}</text>')
        lx += 150
    svg.append(f'<line x1="{lx}" y1="{Tp+12}" x2="{lx+16}" y2="{Tp+12}" stroke="#000" stroke-width="2"/><text x="{lx+20}" y="{Tp+16}">Pareto front</text>')
    svg.append(f'<text x="{lx}" y="{Tp+30}" fill="#555">circle=passive, square=fan-assisted</text>')
    svg.append('</svg>')
    with open(f"{FIG_DIR}/figD1_pareto_front.svg", "w") as f:
        f.write("\n".join(svg))

    # Fig D2: sensitivity — dT_db and passive-feasibility vs stack-height requirement, per family
    # x = stack_H_req (log-ish clipped), y = dT_db; shade passive region <= 6 m
    W2, H2 = 900, 420
    L2, R2, T2, B2 = 70, 30, 40, 50
    pw2, ph2 = W2 - L2 - R2, H2 - T2 - B2
    hs = [max(r["stack_H_req_m"], 0.05) for r in all_rows]
    hmin, hmax = min(hs), max(hs)
    def XH(h): return L2 + (math.log10(h) - math.log10(hmin)) / (math.log10(hmax) - math.log10(hmin)) * pw2
    svg2 = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" font-family="sans-serif" font-size="11">',
            f'<rect width="{W2}" height="{H2}" fill="white"/>',
            f'<text x="{W2/2}" y="20" text-anchor="middle" font-size="14">Section D: sensitivity — dT_db vs required stack height (PASSIVE zone shaded &lt;= 6 m)</text>',
            f'<rect x="{XH(H_PASSIVE_MAX)}" y="{T2}" width="{L2+pw2-XH(H_PASSIVE_MAX)}" height="{ph2}" fill="#e8f3e8" opacity="0.7"/>']
    for d in range(0, int(ymax) + 1, 5):
        svg2.append(f'<line x1="{L2}" y1="{Y(d)}" x2="{L2+pw2}" y2="{Y(d)}" stroke="#eee"/>')
        svg2.append(f'<text x="{L2-8}" y="{Y(d)+4}" text-anchor="end">{d}</text>')
    for h in (0.05, 0.1, 0.5, 1, 6, 30, 100, 300):
        if hmin <= h <= hmax:
            svg2.append(f'<text x="{XH(h)}" y="{T2+ph2+16}" text-anchor="middle">{h:g}</text>')
    svg2.append(f'<line x1="{XH(H_PASSIVE_MAX)}" y1="{T2}" x2="{XH(H_PASSIVE_MAX)}" y2="{T2+ph2}" stroke="#2a5" stroke-dasharray="6 3"/>')
    for r in all_rows:
        x = XH(max(r["stack_H_req_m"], hmin)); y = Y(min(r["dT_db"], ymax))
        c = fam_of.get(id(r), "#888")
        svg2.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2" fill="{c}" opacity="0.4"/>')
    svg2.append(f'<text x="{W2/2}" y="{H2-12}" text-anchor="middle">required stack height for passive operation (m, log)</text>')
    svg2.append(f'<text x="18" y="{T2+ph2/2}" text-anchor="middle" transform="rotate(-90 18 {T2+ph2/2})">dT_db (K)</text>')
    svg2.append('</svg>')
    with open(f"{FIG_DIR}/figD2_sensitivity.svg", "w") as f:
        f.write("\n".join(svg2))
    print("\nwrote figD1_pareto_front.svg, figD2_sensitivity.svg, sim7_output.json/txt")

if __name__ == "__main__":
    main()

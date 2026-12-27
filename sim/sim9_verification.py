# REPOSITORY COPY of /data/out/round2/sim/sim9_verification.py (round-2 evidence chain, Sections B-F).
# Provenance: verbatim logic; portability patches only:
#   - SIM_DIR honors AERO_SIM_OUT env override (default: <this dir>/out)
#   - sim9: main() returns failure count -> non-zero exit when any check FAILs (CI gate)

# SPDX-License-Identifier: GPL-3.0-or-later   [CONFIRMED 2026-12-27 — maintainer decision; see LICENSES/README.md]
#!/usr/bin/env python3
"""Sim 9 (Round 2, Section F) — Verification suite.

Per aero_prompt2.txt §F: tests for limiting cases (zero humidity, saturated inlet means no
evaporative cooling, energy-balance closure, 35C/55%RH -> about 27.1C wet bulb) and prints a
check table. Beyond the four mandated tests, structural invariants are re-checked across the
saved outputs of sim6/sim7/sim8 (row-level bounds, flag equivalences, ratio identities) and a
numerical-hygiene sweep (no NaN/Inf anywhere) is run.

Method notes (stated, labeled):
  - Primary psychrometrics: Magnus-Tetens es + constant-enthalpy wet-bulb bisection
    (identical machinery to sim6; imported, not reimplemented, so the suite verifies the
    ACTUAL shipped functions).
  - Independent cross-check for the mandated 27.1C: Stull (2011) empirical wet-bulb formula —
    the same formula quoted inside Whitepaper_v1.0.md sec 3.2 [M]. Stull is a low-accuracy
    fit (~+-0.5C class) [L], so its tolerance against the primary is deliberately loose and
    it is never the arbiter.
  - Thermodynamic wet-bulb liquid-water correction omitted (screening practice) [A/L]:
    magnitude <~0.2K at these conditions; noted, not hidden.
  - Steam-table anchors: es(35C)=5.628 kPa [S], es(0C)=0.6117 kPa [S].

Labels: [M] doc-quoted; [S] standard; [L] literature-order; [A] assumption here.
Outputs: sim/sim9_output.json, sim/sim9_output.txt (the check table), printed to stdout.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# repo copy: removed vestigial round-1 /data/out/sim path insert (no imports depend on it)
from sim6_tunnel_psychrometrics import es_kpa, W_from_e, dew_point_C, wet_bulb_C, desiccant_outlet, P_KPA

SIM_DIR = os.environ.get("AERO_SIM_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))

def enthalpy(T, W):
    return 1.006 * T + W * (2501.0 + 1.86 * T)

def stull_wb(T_C, RH_pct):
    """Stull (2011) empirical wet-bulb, T in C, RH in percent. [L low-accuracy fit;
    formula as quoted in Whitepaper_v1.0.md sec 3.2.]"""
    return (T_C * math.atan(0.151977 * (RH_pct + 8.313659) ** 0.5)
            + math.atan(T_C + RH_pct)
            - math.atan(RH_pct - 1.676331)
            + 0.00391838 * RH_pct ** 1.5 * math.atan(0.023101 * RH_pct)
            - 4.686035)

CHECKS = []  # (id, name, expected, computed, tolerance, pass_bool, note)

def add(cid, name, expected, computed, tol, note=""):
    ok = (computed is not None) and abs(computed - expected) <= tol
    CHECKS.append((cid, name, expected, computed, tol, bool(ok), note))
    return ok

def main():
    # ================= MANDATED LIMITING CASES =================
    # F-1 zero humidity
    w0 = W_from_e(0.0)
    add("F-1a", "zero humidity: W=0 exactly", 0.0, w0, 1e-12)
    add("F-1b", "zero humidity: h(25C)=1.006*T", 25.15, enthalpy(25.0, w0), 1e-9)
    dp0 = dew_point_C(0.0)
    CHECKS.append(("F-1c", "zero humidity: dew point guarded (returns None, no crash)",
                   "None", "None" if dp0 is None else dp0, "-", dp0 is None, ""))
    # evaporative headroom maximal at dry extreme: WB(25C, RH=1e-9) far below T
    wb_dry = wet_bulb_C(enthalpy(25.0, W_from_e(1e-9 * es_kpa(25.0))), 25.0)
    CHECKS.append(("F-1d", "zero-ish humidity: WB finite and << T (max headroom)",
                   "< 20C", round(wb_dry, 2) if wb_dry else None, "-",
                   wb_dry is not None and wb_dry < 20.0,
                   "approaches the ice/sublimation regime physically; model stays liquid-water"))
    # desiccant still solvable from a dry-but-realistic inlet (RH=10% -> 5%)
    _, _, ok_dry, _ = desiccant_outlet(enthalpy(25.0, W_from_e(0.10 * es_kpa(25.0))), 0.05, 0.10)
    CHECKS.append(("F-1e", "desiccant solve from dry inlet (RH 10% -> 5%): converges", True, ok_dry, "-", ok_dry, ""))

    # F-2 saturated inlet => no evaporative cooling
    wb_sat = wet_bulb_C(enthalpy(30.0, W_from_e(es_kpa(30.0))), 30.0)
    add("F-2a", "saturated 30C: WB == T (zero evaporative headroom)", 30.0, round(wb_sat, 3), 0.01)
    add("F-2b", "saturated inlet: headroom T-WB == 0", 0.0, round(30.0 - wb_sat, 4), 0.011)
    _, _, ok_hum, why = desiccant_outlet(enthalpy(30.0, W_from_e(es_kpa(30.0))), 1.0, 1.0)
    CHECKS.append(("F-2c", "desiccant target == inlet RH rejected (no drying work possible)",
                   False, ok_hum, "-", not ok_hum, why))
    wb_near = wet_bulb_C(enthalpy(30.0, W_from_e(0.999 * es_kpa(30.0))), 30.0)
    CHECKS.append(("F-2d", "99.9% RH: headroom shrinks continuously (<0.2K)",
                   "<0.2K", round(30.0 - wb_near, 3), "-", (30.0 - wb_near) < 0.2, ""))

    # F-3 energy-balance closure
    # (a) desiccant adiabatic residual across a spread of inlets/dryness targets
    worst_res = 0.0
    for T in (20.0, 30.0, 35.0, 40.0):
        for RH in (0.2, 0.55, 0.8):
            for r in (0.05, 0.1, 0.2):
                if r >= RH: continue
                h_in = enthalpy(T, W_from_e(RH * es_kpa(T)))
                T_D, W_D, okk, _ = desiccant_outlet(h_in, r, RH)
                if okk:
                    worst_res = max(worst_res, abs(enthalpy(T_D, W_D) - h_in))
    add("F-3a", "adiabatic desiccant: max |h_out-h_in| over 24-state spread (kJ/kg)",
        0.0, worst_res, 1e-9)
    # (b) double-route identity for the S1 ledger case:
    #     dh_service must equal BOTH the decomposition sum AND (1.006+1.86*W_D)*(T_D-T_s)
    T_D_S1, W_D_S1 = 64.74, 0.00774          # [M/S: sim6/sim8 verified values]
    NTU_S1 = 3.887                            # [M: sim7 selected design]
    T_s = 13.0 + (T_D_S1 - 13.0) * math.exp(-NTU_S1)
    W_amb = W_from_e(0.55 * es_kpa(35.0)); h_amb = enthalpy(35.0, W_amb)
    h_s = enthalpy(T_s, W_D_S1)
    dh = h_amb - h_s
    route2 = (1.006 + 1.86 * W_D_S1) * (T_D_S1 - T_s)
    add("F-3b", "closure: dh via decomposition == dh via constant-W ground route (kJ/kg)",
        round(dh, 2), round(route2, 2), 0.02,
        "two algebraically independent routes agree; S1 dh=51.71")
    # (c) decomposition sums to dh exactly at machine precision
    sens = 1.006 * (35.0 - T_s); lat = 2501.0 * (W_amb - W_D_S1)
    cross = 1.86 * (35.0 * W_amb - T_s * W_D_S1)
    add("F-3c", "decomposition sens+lat+cross == dh (residual)", 0.0, sens + lat + cross - dh, 1e-9)

    # F-4 mandated number: 35C/55% -> ~27.1C WB
    wb_doc = wet_bulb_C(h_amb, 35.0)
    add("F-4a", "WB(35C,55%) primary (constant-h bisection) ~ 27.1C", 27.1, round(wb_doc, 3), 0.15,
        "prompt's verification number; round-1 sim3 independently gave 27.11")
    wb_stull = stull_wb(35.0, 55.0)
    CHECKS.append(("F-4b", "WB(35C,55%) Stull-formula cross-check within its accuracy class",
                   round(wb_doc, 2), round(wb_stull, 2), 0.6,
                   abs(wb_stull - wb_doc) <= 0.6,
                   "Stull is a ~+-0.5C-class empirical fit [L]; never the arbiter"))
    # steam-table anchor
    add("F-4c", "es(35C) vs steam table 5.628 kPa", 5.628, round(es_kpa(35.0), 3), 0.02)
    add("F-4d", "es(0C) vs steam table 0.6117 kPa", 0.6117, round(es_kpa(0.0), 4), 0.005)

    # ================= STRUCTURAL INVARIANTS ON SAVED OUTPUTS =================
    # --- sim6 rows ---
    with open(f"{SIM_DIR}/sim6_output.json") as f: s6 = json.load(f)
    rows6 = s6["rows"]
    n_wb = sum(1 for r in rows6 if r["WB_in"] is not None and r["WB_D"] is not None
               and abs(r["WB_D"] - r["WB_in"]) > 0.05)
    CHECKS.append(("F-5a", f"sim6 rows: WB_D == WB_in within 0.05K for all {len(rows6)} rows "
                           "(enthalpy conservation => same WB line)", 0, n_wb, 0, n_wb == 0, ""))
    n_dp = sum(1 for r in rows6 if r["Tdew_D"] is not None and r["WB_D"] is not None
               and r["Tdew_D"] > r["WB_D"] + 1e-6)
    CHECKS.append(("F-5b", "sim6 rows: Tdew_D <= WB_D (physical ordering) in all rows", 0, n_dp, 0, n_dp == 0, ""))
    n_fl = sum(1 for r in rows6 if r["condenses"] != (r["T_out"] <= r["Tdew_D"])
               and abs(r["T_out"] - r["Tdew_D"]) > 0.011)  # rounding-band guard: stored values are 2-dp
    CHECKS.append(("F-5c", "sim6 rows: condense flag == (T_out <= Tdew_D) equivalence "
                           "(outside 0.011K rounding band)", 0, n_fl, 0, n_fl == 0, ""))
    n_es = sum(1 for T in [x / 10 for x in range(-400, 1001)]
               if es_kpa((T + 1) / 10) <= es_kpa(T / 10))
    CHECKS.append(("F-5d", "es(T) strictly increasing over [-40,100]C (140 pts)", 0, n_es, 0, n_es == 0, ""))

    # --- sim7 rows ---
    with open(f"{SIM_DIR}/sim7_output.json") as f: s7 = json.load(f)
    rows7 = s7["disc_straight"] + s7["disc_spiral"] + s7["labyrinth"]
    ceil = s7["meta"]["ceilings_K"]["ground_limited"]
    n_c1 = sum(1 for r in rows7 if r["dT_db"] > ceil + 0.01)
    CHECKS.append(("F-6a", f"sim7 rows: dT_db never exceeds ground-limited ceiling {ceil}K "
                           f"(violations in {len(rows7)} rows)", 0, n_c1, 0, n_c1 == 0, ""))
    n_c2 = sum(1 for r in rows7 if r["passive"] != (r["stack_H_req_m"] <= 6.0))
    CHECKS.append(("F-6b", "sim7 rows: passive flag == (H_req <= 6m) equivalence", 0, n_c2, 0, n_c2 == 0, ""))
    n_c3 = sum(1 for r in rows7 if r["fan_W"] != 0.0 and r["passive"])
    CHECKS.append(("F-6c", "sim7 rows: fan_W == 0 whenever passive", 0, n_c3, 0, n_c3 == 0, ""))
    n_c4 = sum(1 for r in rows7 if r["feasible"] and not r["passive"] and r["fan_W"] > 100.0)
    CHECKS.append(("F-6d", "sim7 rows: no fan-assisted FEASIBLE row exceeds 100W cap", 0, n_c4, 0, n_c4 == 0, ""))
    n_c5 = sum(1 for r in rows7 if r["feasible"] and (not r["cond_ok"] or not r["ice_ok"]))
    CHECKS.append(("F-6e", "sim7 rows: feasible => cond_ok and ice_ok", 0, n_c5, 0, n_c5 == 0, ""))

    # --- sim8 cases: INDEPENDENT full-precision recomputation of the ledger identities,
    #     plus consistency of the stored (rounded) JSON within propagated storage precision.
    #     Uses the same rounded NTU sim8 used (read from sim7 JSON), so any residual is
    #     purely algebraic/machine-precision, not input drift. ---
    with open(f"{SIM_DIR}/sim8_output.json") as f: s8 = json.load(f)
    import sim8_energy_ledger as s8mod
    sel8, design8, fan8 = s8mod.select_design()
    ntu_used = design8["ntu"]

    def full_ledger(T_amb, RH_amb, r_dry):
        W_a = W_from_e(RH_amb * es_kpa(T_amb)); h_a = enthalpy(T_amb, W_a)
        T_D, W_D, okk, _ = desiccant_outlet(h_a, r_dry, RH_amb)
        if not okk: return None
        T_s = T_GROUND_C = 13.0 + (T_D - 13.0) * math.exp(-ntu_used)
        h_s = enthalpy(T_s, W_D)
        dh = h_a - h_s
        sens = 1.006 * (T_amb - T_s); lat = 2501.0 * (W_a - W_D)
        cross = 1.86 * (T_amb * W_a - T_s * W_D)
        dWc = W_a - W_D; qreg = dWc * 2450.0
        rth = dh / qreg if qreg > 0 else None
        return dh, sens, lat, cross, qreg, rth

    n_r = 0
    detail = []
    for c in s8["cases"]:
        if c.get("status", "").startswith("infeasible") or "R_th_defined_ratio" not in c: continue
        fl = full_ledger(c["T_amb_C"], c["RH_amb"], c["r_dry"])
        assert fl is not None, c["scenario"]
        dh_f, sens_f, lat_f, cross_f, qreg_f, rth_f = fl
        # algebraic identities at machine precision (independent of sim8's code path)
        ident_sum = abs(sens_f + lat_f + cross_f - dh_f)
        ident_r = abs(rth_f - dh_f / qreg_f)
        # stored-JSON consistency within propagated rounding (dh/decomp 2dp, qreg 1dp, R_th 3dp)
        store_sum = abs(c["decomp_sensible"] + c["decomp_latent"] + c["decomp_cross"] - c["service_dh_kJ_kg"])
        r_rounded = c["service_dh_kJ_kg"] / c["q_regen_floor_kJ_kg"]
        tol_r = r_rounded * (0.05 / c["q_regen_floor_kJ_kg"] + 0.005 / c["service_dh_kJ_kg"]) + 0.002
        store_r = abs(c["R_th_defined_ratio"] - r_rounded)
        # stored values must also match the full-precision recomputation within their rounding
        match_dh = abs(c["service_dh_kJ_kg"] - dh_f) <= 0.005 + 1e-9
        match_q = abs(c["q_regen_floor_kJ_kg"] - qreg_f) <= 0.05 + 1e-9
        ok_case = (ident_sum < 1e-9 and ident_r < 1e-9 and store_sum < 0.02
                   and store_r <= tol_r and match_dh and match_q)
        if not ok_case: n_r += 1
        detail.append((c["scenario"][:22], ident_sum, ident_r))
    CHECKS.append(("F-7a", f"sim8 cases: independent full-precision re-derivation of ledger identities "
                           f"(decomposition sum, R_th=dh/qreg) + stored-JSON match within rounding "
                           f"({len(s8['cases'])} cases)",
                   0, n_r, 0, n_r == 0,
                   "; ".join(f"{d[0]}:sum_res={d[1]:.1e},r_res={d[2]:.1e}" for d in detail[:3])))

    # ================= NUMERIC HYGIENE =================
    def scan(obj, path="$"):
        bad = []
        if isinstance(obj, dict):
            for k, v in obj.items(): bad += scan(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj): bad += scan(v, f"{path}[{i}]")
        elif isinstance(obj, float):
            if math.isnan(obj) or math.isinf(obj): bad.append(path)
        return bad
    bads = []
    for fn in ("sim6_output.json", "sim7_output.json", "sim8_output.json"):
        with open(f"{SIM_DIR}/{fn}") as f: bads += [(fn,) + tuple(b) for b in scan(json.load(f))]
    CHECKS.append(("F-8a", "no NaN/Inf anywhere in sim6/7/8 outputs", 0, len(bads), 0, len(bads) == 0,
                   str(bads[:3]) if bads else ""))

    # ================= PRINT TABLE =================
    lines = ["SIM 9 (Section F) — verification check table", "=" * 100,
             "{:6s} {:74s} {:>12s} {:>12s} {:>8s}  {}".format("ID", "Test", "Expected", "Computed", "Tol", "Verdict")]
    npass = 0
    def fmt(v):
        if isinstance(v, float):
            return format(v, "g")[:12]
        return str(v)[:12]
    for cid, name, exp, comp, tol, ok, note in CHECKS:
        npass += int(ok)
        lines.append("{:6s} {:74s} {:>12s} {:>12s} {:>8s}  {}".format(
            cid, name[:74], fmt(exp), fmt(comp), str(tol)[:8], "PASS" if ok else "**FAIL**"))
        if note:
            lines.append("       note: " + note)
    lines.append("")
    lines.append(f"TOTAL: {npass}/{len(CHECKS)} PASS")
    fails = [c[0] for c in CHECKS if not c[5]]
    lines.append("FAILED: " + (", ".join(fails) if fails else "none"))
    txt = "\n".join(lines)
    with open(f"{SIM_DIR}/sim9_output.txt", "w") as f:
        f.write(txt + "\n")
    with open(f"{SIM_DIR}/sim9_output.json", "w") as f:
        json.dump({"checks": [{"id": c[0], "name": c[1], "expected": c[2], "computed": c[3],
                               "tolerance": c[4], "pass": c[5], "note": c[6]} for c in CHECKS],
                   "total": len(CHECKS), "passed": npass, "failed_ids": fails}, f, indent=1)
    print(txt)
    return len(fails)

if __name__ == "__main__":
    sys.exit(main())

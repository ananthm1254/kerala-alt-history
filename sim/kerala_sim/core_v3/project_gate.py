"""project_gate_core (V3-55, Neon round 2 section 1): the Plan's capital spending goes through a project register instead of a flow.
The register holds, for each Plan sector (alloc_p > 0), rolling generic programmes: one cohort is queued each month with weight 1/T of the sector's budget and, once admitted,
progresses by v/T a month (v = min(rho_fx, rho_L by grade E, T, S, rho_fin)). A cohort's spending is weight x budget x [alpha_oh + (1 - alpha_oh) v] (a mothballed one alpha_moth); local spending
is the construction demand and the FX part of the Plan is the capital-import demand that follows it (market_trade: I_real). WIP is the cohort's real spending; on completion it moves to
sector capital (m['gate_compl_real'], which feeds the production kernel's investment input instead of the month's spending) and the construction labour is added to the operating
labour L_op. The register is seeded with cohorts of k = 1..T-1 months of work done (the month's new cohort makes T) spending at the cutover rate, so with v = 1 the 1962 Plan spending and the kernel input are unchanged.
Skills (E, T, S): N = (1-d) N + Grad(lag tau) + Ret - Emig; Gulf emigration scales with theta_gulf (0 before 1973). Guard rails: the zombie freeze (below 0.5 speed, until 0.7),
the brain-drain cap. The Plan is financed as before: the gate only delays or withholds spending (unspent budget stays in the treasury)."""
from __future__ import annotations

import numpy as np


class ProjectGate:
    name = "project_gate_core"

    def calibrate(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        lv = lambda k: float(sim.L(k))
        a = np.asarray(cal["alloc_p"], float)
        J = np.where(a > 0)[0]
        overrun = max(1.0, float(sim.L("plan.overrun"))) if "plan.overrun" in sim.levers.t else 1.0
        T_base = np.asarray(sim.L("gate.build_months"), float)
        g = {"J": J, "a": a, "T_base": {int(j): float(T_base[j]) for j in J}, "T": {int(j): max(1, int(round(T_base[j] * overrun))) for j in J}}
        from .state import IMPORT_GROUPS
        mach = float(cal["M0"][IMPORT_GROUPS.index("machinery")])
        g["fx_share"] = mach / (cal["I_hh0"] + cal["Plan0"] + mach)             # the imported share of capital spending at the cutover (derived)
        g["coh"] = {}
        for j in J:
            Tj = g["T"][int(j)]
            g["coh"][int(j)] = {"p": [k / Tj for k in range(1, Tj)], "wip": [k / Tj * a[j] * cal["Plan0"] for k in range(1, Tj)], "moth": [False] * (Tj - 1)}
        g["queue"] = {int(j): 0 for j in J}
        mix = np.asarray(sim.L("gate.labour_mix"), float)
        D0 = mix * cal["Plan0"]                                                 # construction labour demand of the Plan at the cutover, in lakh of real spending
        op0 = lv("gate.op_share0")
        N0 = (1.0 + lv("gate.skill_slack")) * D0 / (1.0 - op0)
        g["mix"], g["N"], g["N0"] = mix, N0.copy(), N0.copy()
        g["Lop0"] = op0 * N0
        g["K"] = 1.0
        g["compl0"] = cal["Plan0"]
        g["dm"] = 1.0 - (1.0 - lv("gate.attrition")) ** (1.0 / 12.0)
        tau = [int(x) for x in sim.L("gate.tau_months")]
        g["ring"] = [[g["dm"] * N0[i]] * tau[i] for i in range(3)]
        g["M_abroad"] = np.zeros(3)
        g["freeze"] = False
        cal["gate"] = g
        h["gate_unspent"] = 0.0

    def step(self, sim) -> None:
        if float(sim.L("gate.on")) <= 0:
            return
        s, cal, h, m, L = sim.state, sim.state.cal, sim.state.hist, sim.m, sim.ledger
        g = cal["gate"]
        lv = lambda k: float(sim.L(k))
        budget = float(m["Plan"])
        defl = float(h["cpi_hist"][-1] / cal["cpi_ref"])
        a, J = np.asarray(cal["alloc_p"], float), g["J"]                  # V3-89: the Plan's mix may change at the next plan (cal alloc_p)
        overrun = max(1.0, float(sim.L("plan.overrun"))) if "plan.overrun" in sim.levers.t else 1.0
        g["T"] = {int(j): max(1, int(round(g["T_base"][j] * overrun))) for j in J}
        g["a"] = a
        n = sim.n_month()
        # ---- free reserves and the three speed ratios
        imp = float(np.mean(h["imports_hist"][-12:]))
        smooth = lv("gate.fx_mode") > 0                                      # V3-92: the FX the Plan can use is the reserve above the floor plus a margin (the rationing's own reserve floor), not above the halt line
        ref = lv("rbk.reserve_floor_months") + lv("gate.fx_margin") if smooth else lv("rbk.cover_halt")
        R_free = max(0.0, L.fx_reserves() - ref * imp)
        N = g["N"]
        Lop = g["Lop0"] * g["K"]
        S_L = np.maximum(N - Lop, 0.0)
        real_full = budget / max(defl, 1e-9)
        D_L = g["mix"] * real_full
        rho_L = np.minimum(1.0, S_L / np.maximum(D_L, 1e-12))
        active_w = {int(j): sum(1.0 for md in g["coh"][int(j)]["moth"] if not md) / g["T"][int(j)] for j in J}
        fxd = g["fx_share"] * budget * sum(a[j] * active_w[int(j)] for j in J)       # committed FX a month of the active cohorts at full speed
        if smooth:
            x_fx = min(1.0, R_free / max(lv("gate.fx_slope") * fxd, 1e-9))
            rho_fx = lv("gate.fx_min") + (1.0 - lv("gate.fx_min")) * x_fx          # a smooth factor: the local-content spending goes on at fx_min, the imported part follows the headroom
        else:
            rho_fx = min(1.0, R_free / max(lv("gate.fx_horizon") * fxd, 1e-9))
        gd = L.p("gov", "deposits")
        rho_fin = min(1.0, gd / max(lv("gate.fin_months") * budget, 1e-9))
        rho_min = min(rho_fx, float(rho_L.min()), rho_fin)
        if g["freeze"] and rho_min >= lv("gate.zombie_hi"):
            g["freeze"] = False
        elif not g["freeze"] and rho_min < lv("gate.zombie_lo"):
            g["freeze"] = True
        v = float(np.clip(rho_min, 0.0, 1.0))
        # ---- admission: this month's cohorts join the queue; the best scores are admitted while committed FX stays under phi_fx x free reserves
        sec = s.sec
        u = np.asarray(m.get("u_gate", sec.util), float)
        pol = np.asarray(sim.L("gate.pol_boost"), float)
        score = {int(j): lv("gate.w_plan") * a[j] + lv("gate.w_gap") * max(0.0, float(u[j]) - lv("gate.u_star")) + lv("gate.w_pol") * float(pol[j])
                 - lv("gate.w_fx") * (g["fx_share"] * budget * a[j] / g["T"][int(j)]) / max(R_free, 1e-9) for j in J}
        for j in J:
            g["queue"][int(j)] = min(g["queue"][int(j)] + 1, g["T"][int(j)])
        admitted = 0
        if not g["freeze"]:
            for j in sorted((int(x) for x in J), key=lambda k: -score[k]):
                while g["queue"][j] > 0:
                    add = g["fx_share"] * budget * a[j] / g["T"][j]
                    if fxd + add > lv("gate.phi_fx") * R_free:
                        break
                    c = g["coh"][j]
                    c["p"].append(0.0); c["wip"].append(0.0); c["moth"].append(False)
                    g["queue"][j] -= 1; fxd += add; admitted += 1
            for j in J:
                g["coh"][int(j)]["moth"] = [False] * len(g["coh"][int(j)]["p"])
        else:                                                              # the zombie freeze: no admissions; the lower-scoring half of the sectors is mothballed (overhead only)
            low = {int(x) for x in sorted(J, key=lambda k: score[int(k)])[: len(J) // 2]}
            for j in J:
                g["coh"][int(j)]["moth"] = [int(j) in low] * len(g["coh"][int(j)]["p"])
        # ---- spending, progress, completions
        a_oh, a_m = lv("gate.alpha_oh"), lv("gate.alpha_moth")
        spent, compl = 0.0, 0.0
        compl_j = {}
        for j in J:
            c = g["coh"][int(j)]
            T = g["T"][int(j)]
            keep = {"p": [], "wip": [], "moth": []}
            for p, w, md in zip(c["p"], c["wip"], c["moth"]):
                sp = budget * a[j] / T * (a_m if md else a_oh + (1.0 - a_oh) * v)
                spent += sp
                w += sp / max(defl, 1e-9)
                if not md:
                    p += v / T
                if p >= 1.0 - 1e-12:
                    compl += w
                    compl_j[int(j)] = compl_j.get(int(j), 0.0) + w
                else:
                    keep["p"].append(p); keep["wip"].append(w); keep["moth"].append(md)
            g["coh"][int(j)] = keep
        h["gate_unspent"] = budget - spent
        m["Plan_budget"], m["Plan"] = budget, spent
        compl_eff = compl / (overrun ** 0.5)
        compl_j_eff = {int(k): v / (overrun ** 0.5) for k, v in compl_j.items()}
        m["gate_compl_real"], m["gate_defl"] = compl_eff, max(defl, 1e-9)
        m["gate_compl_j"] = compl_j_eff                                          # V3-104: completions by selling sector (the infrastructure core's physical stock)
        # ---- capital stock of finished projects (operating labour follows it)
        dk = (1.0 + lv("gate.dep_rate")) ** (1.0 / 12.0) - 1.0
        g["K"] = g["K"] * (1.0 - dk) + dk * compl_eff / g["compl0"]
        # ---- skills
        tau = [int(x) for x in sim.L("gate.tau_months")]
        enrol = g["dm"] * g["N0"] * (1.0 + lv("gate.enrol_growth")) ** (n / 12.0)
        resp = lv("gate.skill_resp.on") > 0.0                                # V3-274: the skilled pool answers a shortage: intake expands (graduating after tau) and the educated unemployed are recruited
        short = np.maximum(D_L - S_L, 0.0) if resp else np.zeros(3)
        if resp:
            enrol = enrol * (1.0 + lv("gate.enrol_resp") * np.clip(short / np.maximum(D_L, 1e-12), 0.0, 1.0))
        grad = np.zeros(3)
        for i in range(3):
            g["ring"][i].append(float(enrol[i]))
            if len(g["ring"][i]) > tau[i]:
                grad[i] = g["ring"][i].pop(0)
        emig = lv("gate.theta_gulf") * lv("gate.mu_emig") * N * max(0.0, lv("gate.gulf_wage_ratio") - lv("gate.gulf_rbar")) ** lv("gate.gamma_emig")
        emig = np.minimum(emig, lv("gate.drain_cap") * N)
        ret = lv("gate.return_rate") / 12.0 * g["M_abroad"]
        g["M_abroad"] = g["M_abroad"] + emig - ret
        g["N"] = (1.0 - g["dm"]) * N + grad + ret - emig
        if resp:
            ued = float(h.get("u_ed_prev", cal.get("u_ed_ref", 1.0))) / max(float(cal.get("u_ed_ref", 1.0)), 1e-9) if "u_ed_ref" in cal else 1.0
            g["N"] = g["N"] + lv("gate.ed_draw") * short * float(np.clip(ued, 0.0, 2.0))
        m["gate"] = {"v": v, "rho_fx": rho_fx, "rho_L": rho_L.tolist(), "rho_fin": rho_fin, "R_free": R_free, "committed_fx": fxd, "freeze": g["freeze"], "admitted": admitted,
                     "active": sum(len(g["coh"][int(j)]["p"]) for j in J), "spent": spent, "budget": budget, "unspent": budget - spent, "compl_real": compl, "K": g["K"],
                     "N": g["N"].tolist(), "op_cap": float(np.min(np.minimum(1.0, g["N"] / np.maximum(g["Lop0"] * g["K"], 1e-12)))), "queue": sum(g["queue"].values())}

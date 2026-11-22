"""india_core (V3-50): India as a neighbour that makes decisions (Gemini Neon round 2, section 3), and the rice supply legs of Kerala's balance.
State: harvest anomaly h (a dated estimate path in canon mode, an AR(1) with keyed shocks in ensemble mode), relations B, stress z.
Decisions (all dated levers): the rice quota Q = 0 if h < h_crit else Qbar(t) clamp(1 + g_h h + g_B B - g_z z, q_min, q_max) as a multiple of the cutover
private inflow; the border friction f = clamp(fbar + psi_B max(0,-B), 0, f_max); the tariff on Kerala exports tau_IN = clamp(taubar - th_B B + th_retal tau_KL, 0, tau_max).
Kerala's rice legs (used by DemandCore): the India leg is arbitrage (share of demand x (open price / landed price)^sigma) capped by the quota, bought at
e P_IN (1 + c_f f); the rest-of-world leg (Burma, Thailand) is ordered when the cover is short and arrives after a lag (a queue in hist). The Food Zone closure of
1 Nov 1964 is a cut in Qbar and a rise in fbar; statutory rationing from 24 Oct 1965 (private wholesale trade illegal) is a further cut of Qbar."""
from __future__ import annotations

import numpy as np

SECTOR_IDX = {"plantations": 1, "coconut_coir": 2, "cashew": 3}


class IndiaCore:
    name = "india_core"

    def calibrate(self, sim) -> None:
        h = sim.state.hist
        h["india_h"] = 0.0
        h["india_B"] = float(sim.L("india.B"))
        h["rice_in_prev"] = 0.0          # filled by DemandCore.calibrate (cutover inflow)
        h["rice_bind"] = 0.0
        h["row_queue"] = [0.0] * int(sim.L("row.lag_months"))

    def step(self, sim) -> None:
        h, m, L = sim.state.hist, sim.m, (lambda k: float(sim.L(k)))
        # harvest anomaly: a dated path (canon); the ensemble adds an AR(1) shock
        hh = L("india.h")
        if sim.shocks:
            rho = L("india.rho_h")
            h["india_h_ar"] = rho * h.get("india_h_ar", 0.0) + L("india.sigma_h") * float(sim.rng("india_h").standard_normal())
            hh = hh + h["india_h_ar"]
        B = float(np.clip(L("india.B"), -1.0, 1.0)) + h.get("india_dB", 0.0)       # Kerala's enacted bills move relations through india_dB (set by an event or bill hook)
        B = float(np.clip(B, -1.0, 1.0))
        z = max(0.0, -hh) + L("india.pol_stress")
        ban = 1.0 if hh < L("india.h_crit") else 0.0
        qmult = L("india.q_bar") * float(np.clip(1.0 + L("india.g_h") * hh + L("india.g_B") * B - L("india.g_z") * z, L("india.q_min"), L("india.q_max")))
        qmult *= (1.0 - ban * (1.0 - L("india.ban_leak")))
        f = float(np.clip(L("india.f_bar") + L("india.psi_B") * max(0.0, -B), 0.0, L("india.f_max")))
        f0 = float(sim.L("india.f_bar", sim.cut))
        # Kerala's own tariff change (average rise over the cutover) provokes retaliation
        tar = np.array(sim.L("import.tariff"), float); tar0 = np.array(sim.L("import.tariff", sim.cut), float)
        tau_kl = max(0.0, float((1.0 + tar.mean()) / (1.0 + tar0.mean()) - 1.0))
        tau_x = float(np.clip(L("india.tau_bar") - L("india.th_B") * B + L("india.th_retal") * tau_kl, 0.0, L("india.tau_max")))
        cf = L("india.c_f")
        landed = sim.m["E"] * L("india.p_rel") * (1.0 + cf * f) / (1.0 + cf * f0) * L("india.rupee")       # landed price of India's rice relative to the cutover, in KRs (V3-201: x the rupee's value in KRs)
        m["india"] = {"h": hh, "B": B, "z": z, "ban": ban, "qmult": qmult, "f": f, "tau_x": tau_x, "landed": landed}

    def export_factor(self, sim) -> np.ndarray:
        """Armington cut of the exports to India: the tariff (and, by a lever, the border friction) on the India-bound share of each sector's exports."""
        ind = sim.m["india"]
        sig = float(sim.L("india.sigma_x"))
        share = np.array(sim.L("india.export_share"), float)
        pwr = float(sim.L("india.f_export_pass"))
        rel = (1.0 + ind["tau_x"]) * (1.0 + pwr * float(sim.L("india.c_f")) * ind["f"]) / (1.0 + pwr * float(sim.L("india.c_f")) * float(sim.L("india.f_bar", sim.cut)))
        rel = rel / float(sim.L("india.rupee"))                                      # V3-201: a falling rupee makes Kerala goods dearer in India
        return 1.0 - share + share * float(sim.L("india.demand")) * rel ** (-sig)

    def rice_legs(self, sim, D: float, inv_rice: float, q_rice: float) -> tuple[float, float, float, float, float]:
        """The India leg and the rest-of-world arrivals this month (real units of rice_food output). Returns (I_in, arrivals, order, I_des, landed_rel)."""
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        L = lambda k: float(sim.L(k))
        ind = m["india"]
        pop_idx = float(s.cells.persons.sum() / s.marks["pop_total"])
        p0 = float(m["p"][0])
        l = ind["landed"]
        arb = float(np.clip((p0 / max(l, 1e-9)) ** L("india.sigma_arb"), 0.0, L("india.arb_max")))
        I_des = cal["phi_in0"] * D * arb
        cap = cal["I0_in"] * pop_idx * ind["qmult"]
        I_in = float(min(I_des, cap, 0.95 * D))
        h["rice_bind"] = float(np.clip(1.0 - I_in / max(I_des, 1e-9), 0.0, 1.0)) if I_des > 1e-9 else 0.0
        h["rice_in_prev"] = I_in
        # rest of the world: ordered when the cover is short, arrives after the lag (queue in hist)
        cmin = L("rice.cover_min")
        aid = L("aid.food_share") * cal["Dm0"][0] * pop_idx                         # V3-103: food aid in kind (PL 480 style), a dated lever: a share of the cutover monthly demand, a grant at the landed world price
        m["rice_aid_q"] = aid
        short = max(0.0, L("rice.import_speed") * (cmin * h["sales_ema"][0] - (inv_rice + q_rice + I_in + aid - D)))
        cap_row = L("row.cap_share") * cal["Dm0"][0] * pop_idx
        if L("row.parity_on") > 0:                                              # V3-100: the world market opens as the home price rises over the landed world price (food is protected from rationing, V3-85)
            prem = float(np.log(max(p0, 1e-9) / max(cal["P_im_rice_rel"] * m["E"] * m["import_world"], 1e-9)))
            cap_row *= float(np.clip(1.0 + L("row.cap_gain") * max(0.0, prem - L("row.prem_free")), 1.0, L("row.cap_mult_max")))
        order = float(min(short, cap_row))
        floor = L("rice.import_floor")
        if floor > 0.0:                                                          # V3-113: the central allotment's floor: a minimum monthly order (share of the cutover demand) whatever the cover
            order = max(order, floor * cal["Dm0"][0] * pop_idx)
        queue = h["row_queue"]
        queue.append(order)
        arrival = queue.pop(0) if len(queue) > int(L("row.lag_months")) else 0.0
        return I_in, float(arrival), order, I_des, l

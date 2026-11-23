"""production_core: monthly output = capacity x utilisation (season, weather, demand), wages and surplus by sector, employment by sector.
Choice V3-11: the prod kernel (kerala_sim/prod) stays out of the loop: production is monthly and capacity grows with investment (ICOR, depreciation),
calibrated to the 1961 capacity growth. Supply-led sectors (crops, plantations, fisheries, forestry) produce capacity x season x weather; the others
follow last month's sales with partial adjustment (the demand-led sectors), limited by capacity."""
from __future__ import annotations

import numpy as np

from . import kits
from .state import SECTORS

SUPPLY_LED = np.array([0, 1, 2, 3, 4, 5])
DEMAND_LED = np.array([6, 7, 8, 9, 10, 12])
PAE = 11
RICE = 0


class Production:
    name = "production_core"

    def calibrate(self, sim) -> None:
        s, cal = sim.state, sim.state.cal
        sec = s.sec
        season0 = np.ones(13)
        season0[RICE] = float(cal["season0_rice"]) if cal.get("crop_on") else float(kits.rice_profile()[11])      # December of the plain profile (1.6104 at the area paddy share); V3-62: crop.paddy_share
        cal["season0"] = season0
        cal["uref"] = sec.util / season0
        cal["n0"] = sec.output / season0                             # normal (deseasonalised) output at the cutover = demand at the cutover
        cal["q0"] = sec.output.copy()
        cal["wb0"] = sec.wage_bill.copy()
        cal["emp0"] = np.maximum(sec.employment, 0.0)
        cal["emp_other"] = float(s.marks["employed"] - sec.employment.sum())     # employed outside the 13 sectors' count (V3-12): held
        cal["q_pae0"] = float(sec.output[PAE])
        s.hist["q"] = sec.output.copy()
        s.hist["wi"] = 1.0
        s.hist["wi_pae"] = 1.0
        s.hist["pae_q"] = float(sec.output[PAE])
        s.hist["sales_real"] = cal["n0"].copy()
        s.hist["sales_ema"] = cal["n0"].copy()

    def season(self, sim) -> np.ndarray:
        se = np.ones(13)
        se[RICE] = sim.m["season_crop"]["rice_food"] if sim.state.cal.get("crop_on") else sim.m["rice_profile_m"]
        return se

    def step(self, sim) -> None:
        s, cal, m, h = sim.state, sim.state.cal, sim.m, sim.state.hist
        sec = s.sec
        season = self.season(sim)
        m["season"] = season
        q = np.zeros(13)
        sl = SUPPLY_LED
        q[sl] = sec.cap[sl] * season[sl] * cal["uref"][sl]
        if cal.get("crop_on"):                                                    # V3-62..65: the crop layer (crop_core) owns these three volumes
            vol = m["crop_volume"]
            q[1] *= vol["plantations"]
            q[2] *= vol["coconut_coir"]
        else:
            q[RICE] *= float(sim.L("rice.supply_factor"))                       # V3-37: the home rice trend
        if "fish_vol" in m:
            q[4] *= m["fish_vol"]                                                   # V3-259: the fisheries core's catch over its reference path
        dl = DEMAND_LED
        lam = float(sim.L("prod.adjust"))
        inv_star = cal["inv_mult"] * h["sales_ema"]
        target = h["sales_real"] + float(sim.L("inv.gap_speed")) * (inv_star - sec.inventory)
        umax = float(sim.L("prod.umax")) * np.maximum(cal["uref"], 1.0)
        q[dl] = (1 - lam) * h["q"][dl] + lam * np.clip(target[dl], 0.0, (sec.cap * umax)[dl])
        n = sim.n_month()
        q[PAE] = cal["q_pae0"] * (1.0 + float(sim.L("pub.real_growth"))) ** (n / 12.0)
        q = np.where(sec.cap <= 0, 0.0, q)
        if "diff_tfp" in m:                                                       # V3-70: the spread of new methods against the reference path (diffusion.on)
            q[sl] = q[sl] * m["diff_tfp"][sl]                                     # supply-led: more output; demand-led: a lower unit cost (market_trade)
        if "urban_tfp" in h:                                                      # V3-213: agglomeration productivity of the supply-led sectors (urban_core, urban.on)
            q[sl] = q[sl] * h["urban_tfp"][sl]
        lab = "lab_cut" in m                                                       # V3-68: strikes and lockouts beyond the 1961 level (labour_core, labour.on)
        hz = h.get("hartals") if float(sim.L("hartals.on")) > 0.0 else None                # V3-255: hartal days enter the same lost-days factor once (labour owns strike days, hartals the hartal days)
        lost_h = hz["lost"] if hz is not None else 0.0
        if lab:
            lost = np.clip(m["lab_psi"] * m["lab_cut"] + lost_h, -0.2, 0.6)
            q = q * (1.0 - lost)
        elif hz is not None:
            q = q * (1.0 - np.clip(lost_h, -0.2, 0.6))
        if hz is not None:
            q = q * hz["n_mult"]
        if "infra" in m:                                                          # V3-105: power rationing (infra_core) cuts the electricity-using share of each sector's output
            q = q * m["infra"]["pow_mult"]
        p = m["p"]
        out = q * p
        # ---- employment and wages
        theta = np.array(sim.L("labour.elasticity"), float)
        q_sa = q / np.where(season > 0, season, 1.0)
        hw = float(sim.L("labour.hoarding"))
        h["q_sa_ema"] = (1.0 - hw) * h["q_sa_ema"] + hw * q_sa if "q_sa_ema" in h else cal["n0"].copy()
        ratio = np.where(cal["n0"] > 0, h["q_sa_ema"] / np.maximum(cal["n0"], 1e-9), 1.0)
        L = cal["emp0"] * ratio ** theta
        if float(sim.L("labour.pool.on")) > 0.0:
            theta_p = np.array(sim.L("labour.pool.theta"), float)
            K = sim.m.get("K")
            if K is not None:
                K_arr = np.asarray(K, float)
                K0 = cal.setdefault("K0", K_arr.copy())
                L_prev = h.get("L_s_prev", cal["emp0"])
                d_ln_kl = np.log(np.maximum(K_arr / np.maximum(L_prev, 1e-9), 1e-9) / np.maximum(K0 / np.maximum(cal["emp0"], 1e-9), 1e-9))
                offset = float(sim.L("labour.pool.gamma_prod")) * np.maximum(0.0, d_ln_kl)
                h["K_prev"] = K_arr.copy()
            else:
                offset = 0.0
            L = cal["emp0"] * (ratio ** theta_p) * np.exp(-offset)
        L[PAE] = cal["emp0"][PAE] * ((1.0 + float(sim.L("pub.emp_growth"))) ** (n / 12.0) if "payroll" not in sim.m else sim.m["payroll"]["idx"])          # V3-254: the cadre total carves the public pool out of the old growth path
        m["L_s"] = L
        h["L_s_prev"] = L.copy()
        # wage index: indexation to lagged inflation, a Phillips term on last month's unemployment, trend real growth
        pi = m.get("pi_lag", 0.0)
        u_ref = cal.get("u_ref", s.marks["unemployment_rate"])
        u_prev = h.get("u_prev", u_ref)
        if float(sim.L("labour.pool.on")) > 0.0:
            u_ref = cal.get("u_gen_ref", u_ref)
            u_prev = h.get("u_gen_prev", u_ref)
        if float(sim.L("foodp.on")) > 0:                  # V3-45: EMA-lagged indexation, W = W_{t-1} exp(beta pi_bar + psi (u0 - u) + g_A)
            ch = h["cpi_hist"]
            pi1 = float(np.log(ch[-1] / ch[-2])) if len(ch) >= 2 else 0.0
            eta = float(sim.L("foodp.eta_w"))
            h["pi_bar"] = eta * pi1 + (1.0 - eta) * h.get("pi_bar", 0.0)
            dlw = float(sim.L("foodp.beta_w")) * h["pi_bar"] + float(sim.L("foodp.psi_l")) * (u_ref - u_prev) + float(sim.L("foodp.g_A"))
            if float(sim.L("lewis.on")) > 0.0:                    # V3-97: the labour-surplus regime replaces the Phillips term and the trend (Neon section 2)
                u_l = max(float(u_prev), 1e-3)
                sw = 1.0 / (1.0 + float(np.exp(np.clip(float(sim.L("lewis.kappa")) * (u_l - float(sim.L("lewis.u_ltp"))), -40.0, 40.0))))
                gA = float(np.mean(h["growth_tfp"][6:11])) if "growth_tfp" in h else 1.0
                dA = float(np.log(max(float(h["growth_tfp"][7]), 1e-9) / max(h.get("lewis_A_prev", 1.0), 1e-9))) if "growth_tfp" in h else 0.0
                h["lewis_A_prev"] = float(h["growth_tfp"][7]) if "growth_tfp" in h else 1.0
                push = float(sim.L("lewis.gamma_w")) / 12.0 * max(0.0, float(sim.L("lewis.u_ltp")) / u_l - 1.0) + float(sim.L("lewis.gamma_a")) * dA
                dlw = float(sim.L("lewis.phi_pi")) * h["pi_bar"] + (1.0 - sw) * float(sim.L("lewis.g_surplus")) + sw * (push + float(sim.L("foodp.g_A")))
            h["wi"] = h["wi"] * np.exp(np.clip(dlw, -0.02, 0.03))
        else:
            dlw = float(sim.L("wage.index")) * pi + float(sim.L("wage.phillips")) * (u_ref - u_prev) / 1.0                 + float(sim.L("wage.real_growth")) / 12.0
            h["wi"] = h["wi"] * np.exp(np.clip(dlw, -0.02, 0.03))
            ch = h["cpi_hist"]
            if s.label[5:7] == "07" and len(ch) >= 13:                           # V3-40: the July settlement passes a share of the last 12 months' CPI rise into wages
                h["wi"] *= 1.0 + float(sim.L("wage.july_index")) * float(np.clip(ch[-1] / ch[-13] - 1.0, -0.05, 0.30))
        wb = cal["wb0"] * np.where(cal["q0"] > 0, q / np.maximum(cal["q0"], 1e-9), 0.0) * h["wi"] * h["rel"]                 # V3-56: the relative sector wage (non-tradable drift, tradable spillover)
        if lab:                                                                   # V3-68: the union wage factor and the struck wages (wb already follows q)
            wb = wb * m["lab_w"] * (1.0 - m["lab_cut"] * (1.0 - m["lab_strike_pay"])) / np.maximum(1.0 - lost, 0.2)
        wb[PAE] = 0.0
        surplus = out - wb
        m["q"], m["out"], m["wb"], m["surplus"] = q, out, wb, surplus
        h["q"] = q
        sec.util = np.where(sec.cap > 0, q / np.maximum(sec.cap, 1e-9), 0.0)
        sec.output, sec.wage_bill, sec.surplus, sec.employment = out, wb, surplus, L
        m["gdp"] = float(out.sum())

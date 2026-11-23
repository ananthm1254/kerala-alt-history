"""households_core: the 450 cells (division x settlement x community x class) are the sole owner of cell income, consumption, saving, deposits,
poverty and unemployment. Consumption is the buffer-stock rule of Gemini part 1 (original equations):
  Y^e_t = (1 - th) Y^e_{t-1} (1 + pi^e) + th Y^d_t / S_{i,m};   C^raw = F + a1 max(0, Y^e - F) + a2 (V_{t-1} - lam 12 Y^e) + (1 - s_rem) R + o Y^e
  C = clip(C^raw, min(F, Y^d + psi V_{t-1}), Y^d + psi V_{t-1});  V_t = V_{t-1} + Y^d + R - C - I_hh
o is the single calibration offset per cell that makes the cutover month reproduce the World's consumption (V3-16).
Poverty: lognormal CDF at the cell's own basket cost z (ration price included in the rice price), one calibration scalar on z so the cutover gives
the World's 40.907%. Unemployment: the cells' labour force against the employment the sectors demand, spread over the cells by class chance."""
from __future__ import annotations

import numpy as np
from scipy.special import ndtr

from . import kits
from .export import rake
from .state import CLASSES, GOODS, SETTLEMENTS

SRC = ("wage_priv", "wage_pub", "draw", "remit", "transfer", "interest")
HH_DIRECT_KINDS = ("import|hh|row",)


def _cfg_b(sim):
    import yaml
    from pathlib import Path
    p = Path(__file__).resolve().parents[2] / "params" / "households.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8"))


class Households:
    name = "households_core"

    # ---------------------------------------------------------------- calibration at the cutover
    def calibrate(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        c = s.cells
        mk = s.marks
        f = mk["flows_1961"][sim.cut]
        fl = lambda k: sum(v for kk, v in f.items() if kk.startswith(k))
        P = c.persons
        D, U, C_, K = P.shape
        # ---- sources
        tot = {"wage_priv": fl("wage:private|") + fl("wage:firms_agent|"), "wage_pub": fl("wage:public|"), "draw": fl("profit:drawings|"),
               "remit": fl("transfer:remittance|"), "transfer": fl("transfer:other|") + fl("transfer:fund_release|")}
        G = float(c.gross.sum())
        tot["interest"] = G - sum(tot.values())
        cal["src0"] = np.array([tot[k] for k in SRC])
        cal["fa_wage0"] = fl("wage:firms_agent|")
        Gk = c.gross.sum(axis=(0, 1, 2))
        Fm = rake(np.array(sim.L("hh.source_prior"), float), [((0,), Gk), ((1,), cal["src0"])])
        cal["F"] = Fm / Gk[:, None]                                   # (class, source) share of class gross income
        a = c.gross[..., None] * cal["F"][None, None, None, :, :]     # (D,U,C,K,src)
        cal["sh0"] = a / a.sum(axis=(0, 1, 2, 3), keepdims=True)
        tau = c.tax.sum(axis=(0, 1, 2)) / Gk
        cal["tau"] = tau
        cal["gross0"] = c.gross.copy()
        cal["emp0_cell"] = np.maximum(c.employed, 1e-9)
        cal["lf_rate"] = np.where(P > 0, c.labour_force / np.maximum(P, 1e-9), 0.0)
        ut = float(sim.L("labour.u_1961"))                                  # V3-47: the unemployment level at the cutover from the NSS 16th round (Hydrogen), by scaling the participation
        lf_old = float(c.labour_force.sum())
        if ut > 0.0:
            cal["lf_rate"] = cal["lf_rate"] * (float(c.employed.sum()) / (1.0 - ut)) / lf_old
        cal["lf0_total"] = float((P * cal["lf_rate"]).sum())
        cal["u_ref"] = ut if ut > 0.0 else float(s.marks["unemployment_rate"])
        cal["emp_prop"] = np.array(sim.L("labour.emp_chance"), float)
        cal["rho_pi"] = tot["draw"] / float(s.sec.surplus.sum() - s.sec.surplus[11])
        if float(sim.L("labour.pool.on")) > 0.0:
            if not hasattr(sim.education, "skill"):
                sim.education.calibrate(sim)
            skill0 = float(sum(sim.education.skill.values()))
            cal["skill0"] = skill0
            cal["ed_share0"] = skill0 / max(float(P.sum()), 1e-9)
            omega_ed = np.asarray(sim.L("labour.pool.omega_ed"), float)
            psi = float(sim.L("labour.pool.psi"))
            L_ed_dem0 = float((omega_ed * cal["emp0"]).sum())
            u_ed_target = float(sim.L("labour.pool.u_ed0"))
            LF_ed0 = L_ed_dem0 / max(1e-9, 1.0 - u_ed_target / max(1e-9, 1.0 - psi))
            cal["LF_ed0"] = LF_ed0
            LF_gen0 = max(0.0, cal["lf0_total"] - LF_ed0)
            cal["LF_gen0"] = LF_gen0
            L_gen_dem0 = float(((1.0 - omega_ed) * cal["emp0"]).sum() + cal["emp_other"])
            U_ed_raw0 = max(0.0, LF_ed0 - L_ed_dem0)
            U_ed0 = (1.0 - psi) * U_ed_raw0
            E_gen0 = max(0.0, LF_gen0 + psi * U_ed_raw0 - L_gen_dem0)
            cal["E_gen0"] = E_gen0
            cal["u_ed_ref"] = U_ed0 / max(LF_ed0, 1e-9)
            cal["u_gen_ref"] = E_gen0 / max(LF_gen0, 1e-9)
            cal["alpha_inf"] = float(sim.L("labour.pool.alpha_inf"))
            h["u_gen_prev"] = cal["u_gen_ref"]
            h["E_gen_prev"] = E_gen0
            h["L_inf"] = 0.0
        # ---- seasonal profile by class from the 1961 monthly wage and drawings series
        flows = mk["flows_1961"]
        labs = sorted(flows)
        wage_s = np.array([mk["wage_series_1961"][l] for l in labs])
        draw_s = np.array([sum(v for kk, v in flows[l].items() if kk.startswith("profit:drawings|")) for l in labs])
        sw, sd = wage_s / wage_s.mean(), draw_s / draw_s.mean()
        Sk = np.zeros((K, 12))
        for k in range(K):
            Sk[k] = cal["F"][k, 0] * sw + cal["F"][k, 2] * sd + (1 - cal["F"][k, 0] - cal["F"][k, 2])
            Sk[k] /= Sk[k].mean()
        cal["Sk"] = Sk
        ring = np.zeros((12,) + P.shape)
        R0r = a[..., 3]
        for mi in range(12):
            ring[mi] = (c.income - R0r) * (Sk[:, mi] / Sk[:, 11])[None, None, None, :]
        h["inc_ring"] = ring                                          # synthetic trailing 12 months of net income, by calendar month
        # ---- remittances and income net of them
        R0 = a[..., 3]
        cal["R_share"] = R0 / R0.sum()
        cal["Rtot0"] = float(R0.sum())
        # ---- floor and prices
        gam = np.array(mk["gamma"], float)
        cal["gam"] = gam
        sp = np.array(mk["settlement_price"], float)
        cal["sp"] = sp
        subs0 = float(sim.L("floor.subsistence_rs_head0"))
        cal["zeta0"] = subs0 / gam.sum()
        # budget shares and the ration share of rice
        cfg = _cfg_b(sim)
        bg = cfg["b_group"]
        bmat = np.array([[float(cfg["b_low" if bg[k] == "low" else "b_high"][g]) for g in GOODS] for k in CLASSES])   # (K, G)
        cal["bmat"] = bmat / bmat.sum(axis=1, keepdims=True)
        cal["sM"] = fl("import|hh|row") / float(c.cons.sum())
        T = np.array([fl("consumption:rice|") + fl("sales:ration|"), fl("consumption:other_food|"), fl("consumption:clothing|"),
                      fl("consumption:fuel_light|"), fl("consumption:housing_services|"), fl("consumption:other|") + fl("sales:firms_agent|")])
        cal["T_goods0"] = T
        # consumption at the cutover spends C(1 - sM) over the six goods: chi_g makes the totals match
        self._cal_goods(sim)
        # ---- the formula parameters (levers, Gemini part 1) and the offset o
        self._cal_consumption(sim)
        self._cal_poverty(sim)
        cal["part"] = cal["lf_rate"]
        h["Ye"] = cal["Ye0"].copy()
        h["u_prev"] = mk["unemployment_rate"]
        cal["C_total0"] = float(c.cons.sum())
        s.sc["hh_money_gap"] = float(c.deposits.sum() - s.ledger_pos[0, 0] - s.ledger_pos[0, 1])
        cal["hh_invest0"] = fl("investment:housing|") + fl("investment:small_enterprise|") + fl("share_issue|")
        Cg0 = c.cons * (1.0 - cal["sM"])
        sp0 = Cg0[..., None] * cal["w0"]
        g0 = sp0.sum(axis=(0, 1, 2, 3))
        g0[0] = float((sp0[..., 0] * (1.0 - cal["ration_share_cell"])).sum())
        cal["cons_goods0"] = g0
        sa = (c.cons / cal["seasf0"] * (1.0 - cal["sM"]))[..., None] * cal["w0"]
        g1 = sa.sum(axis=(0, 1, 2, 3))
        g1[0] = float((sa[..., 0] * (1.0 - cal["ration_share_cell"])).sum())
        cal["cons_goods0_sa"] = g1                                  # the cutover's consumer spending net of the December seasonal high (V3-28)
        h["V_prev"] = c.deposits.copy()
        h["dep0"] = np.maximum(c.deposits, 1e-9).copy()

    def _shares(self, sim, C, F, Pc):
        """Budget shares by good (D,U,C,K,G): floor goods at the cell's prices plus marginal shares of the rest, times chi."""
        cal = sim.state.cal
        u = cal["sp"][None, :, None, None]
        Fg = cal["gam"][None, None, None, None, :] * cal["zeta0"] * u[..., None] * Pc * sim.state.cells.persons[..., None] / 1e5
        Fs = Fg.sum(axis=-1)
        qs = cal.get("qsub_pp")
        if qs is not None:                                            # V3-51: Stone-Geary subsistence quantities (rice, other food) bought first at any price
            Ssub = qs * sim.state.cells.persons[..., None] * Pc
            Ssub = Ssub * np.minimum(1.0, 0.9 * C / np.maximum(Ssub.sum(axis=-1), 1e-300))[..., None]
        else:
            Ssub = 0.0
        Crem = C - (Ssub.sum(axis=-1) if qs is not None else 0.0)
        extra = np.maximum(Crem - Fs, 0.0)
        w = Fg + cal.get("bmat_eff", cal["bmat"])[None, None, None, :, :] * extra[..., None]
        w = w * cal["chi"]
        w = w / np.maximum(w.sum(axis=-1, keepdims=True), 1e-300)
        if qs is not None:
            w = (Ssub + Crem[..., None] * w) / np.maximum(C, 1e-300)[..., None]
        return w

    def _cal_goods(self, sim) -> None:
        s, cal = sim.state, sim.state.cal
        c = s.cells
        Cg = c.cons * (1.0 - cal["sM"])
        ones = np.ones(c.cons.shape + (6,))
        cal["chi"] = np.ones(6)
        cal["ration_share_cell"] = np.zeros(c.cons.shape)
        cal["P_open_rel"] = 1.0
        F = (cal["gam"].sum() * cal["zeta0"] * cal["sp"][None, :, None, None] * c.persons) / 1e5
        cal["F0"] = F
        for _ in range(40):
            w = self._shares(sim, Cg, F, ones)
            tot = (Cg[..., None] * w).sum(axis=(0, 1, 2, 3))
            cal["chi"] = cal["chi"] * cal["T_goods0"] / np.maximum(tot, 1e-300)
        w = self._shares(sim, Cg, F, ones)
        sub = np.array(sim.L("hh.sub_share"), float)                  # V3-51: the subsistence quantity as a share of the cell's cutover purchase of the good
        if sub.any():
            cal["qsub_pp"] = sub[None, None, None, None, :] * Cg[..., None] * w / np.maximum(c.persons, 1e-9)[..., None]
            for _ in range(40):
                w = self._shares(sim, Cg, F, ones)
                tot = (Cg[..., None] * w).sum(axis=(0, 1, 2, 3))
                cal["chi"] = cal["chi"] * cal["T_goods0"] / np.maximum(tot, 1e-300)
            w = self._shares(sim, Cg, F, ones)
        cal["w0"] = w
        rice = Cg * w[..., 0]
        # ration share of each cell's rice by class: tilt scaled so the total matches the World's ration sales
        tilt = np.array(sim.L("ration.class_tilt"), float)
        ration_sales0 = cal["ration_value0"] if "ration_value0" in cal else 0.0
        f = s.marks["flows_1961"][sim.cut]
        allm = s.marks["flows_1961"]
        ration_sales0 = sum(v for lab in allm for k, v in allm[lab].items() if k.startswith("sales:ration|")) / len(allm)     # 1961 monthly average (V3-32)
        cal["ration_value0"] = ration_sales0
        base = float((rice * tilt[None, None, None, :]).sum())
        scale = ration_sales0 / base
        r = np.minimum(tilt * scale, 0.97)
        cal["ration_share_cell"] = np.broadcast_to(r[None, None, None, :], c.cons.shape).copy()
        cal["ration_q_cell"] = cal["ration_share_cell"] * rice * 1e5 / float(sim.L("ration.price"))        # maunds a month
        cal["ration_share_rice"] = float((cal["ration_share_cell"] * rice).sum() / rice.sum())
        cal["W_goods"] = np.array([(Cg * w[..., g]).sum() for g in range(6)]) / float(Cg.sum())

    def _floor_rel(self, sim, Pc):
        cal = sim.state.cal
        return (cal["gam"][None, None, None, None, :] * Pc).sum(axis=-1) / cal["gam"].sum()

    def _cal_consumption(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        c = s.cells
        L = lambda k: np.array(sim.L(k), float)
        cal["a1"], cal["a2"], cal["lam"] = L("hh.alpha1"), L("hh.alpha2"), L("hh.lambda")
        Sdec = cal["Sk"][:, 11][None, None, None, :]
        R0 = cal["Rtot0"] * cal["R_share"]
        cal["Ye0"] = (c.income - R0) / Sdec
        F = cal["F0"]
        srem = float(sim.L("hh.remit_save"))
        psi = float(sim.L("hh.draw_psi"))
        raw = F + cal["a1"] * np.maximum(0.0, cal["Ye0"] - F) + cal["a2"] * (c.deposits - cal["lam"] * 12.0 * cal["Ye0"]) + (1 - srem) * R0
        zc = float(sim.L("hh.cons_seasonality"))
        seasf0 = 1.0 + zc * (Sdec - 1.0)
        cal["seasf0"] = seasf0
        cal["offset"] = (c.cons / seasf0 - raw) / np.maximum(cal["Ye0"], 1e-9)
        h["C_raw0"] = raw
        # household investment (housing, small enterprise, shares) as a share of saving
        f = s.marks["flows_1961"][sim.cut]
        inv0 = sum(v for k, v in f.items() if k.startswith(("investment:housing|", "investment:small_enterprise|", "share_issue|")))
        cal["iota"] = inv0 / float(cal["Ye0"].sum())

    def _cal_poverty(self, sim) -> None:
        s, cal = sim.state, sim.state.cal
        c = s.cells
        mk = s.marks
        sig = np.array(mk["sigma_class"], float)
        beta = np.array(mk["beta_class"], float)
        y0 = c.income * 1e5 / np.maximum(c.persons, 1e-9)
        ch = c.cons * 1e5 / np.maximum(c.persons, 1e-9)
        el = np.clip(beta[None, None, None, :] * y0 / np.maximum(ch, 1e-9), 0.3, 1.0)
        cal["sig_cell"] = sig[None, None, None, :] * el
        cal["pov_zeta"] = 1.0
        live = c.persons > 1.0
        cal["live"] = live
        target = mk["poverty_pct"] / 100.0

        def pov(zs):
            z = zs * cal["zeta0"] * cal["gam"].sum() * cal["sp"][None, :, None, None]
            mu = np.log(np.maximum(ch, 1e-9)) - 0.5 * cal["sig_cell"] ** 2
            pr = ndtr((np.log(z) - mu) / cal["sig_cell"])
            return float((pr * c.persons)[live].sum() / c.persons[live].sum())

        lo, hi = 0.2, 3.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if pov(mid) < target:
                lo = mid
            else:
                hi = mid
        cal["pov_zeta"] = 0.5 * (lo + hi)

    # ---------------------------------------------------------------- helpers shared by calibration and step
    # ---------------------------------------------------------------- the month
    def _kaleckian(self, sim, base: float, g_obs) -> float:
        """V3-96 (Neon round 10 section 3): private investment relative to its cutover path, I/I0 = 1 + e_pi (r_prof/r_prof0 - 1) + e_u (u - 1) - e_r (r_real - r_real0) + e_g (g^e - g0) + phi_inf (K - 1),
        clipped to [lo, hi]; the rise is limited to `ramp_pts` points of output a year (against the multiple of a year ago), and, with fin_on, to the finance of the extra investment:
        retained extra profit + a share of the bank credit room + foreign direct investment. The baselines are the first month's values, so the first month is unchanged."""
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        L = lambda k: float(sim.L(k))
        sec = s.sec
        out, sur = float(sec.output.sum() - sec.output[11]), float(sec.surplus.sum() - sec.surplus[11])
        pi = sur / max(out, 1e-9)
        ch = h["cpi_hist"]
        infl = float(ch[-1] / ch[-13] - 1.0) if len(ch) >= 13 else 12.0 * float(m.get("pi_lag", 0.0))
        r_real = float(m.get("r_L", s.sc["lending_rate"])) - infl
        k = cal.setdefault("kal", {"pi0": pi, "r0": r_real, "share0": base / max(float(m.get("gdp", 1.0)), 1e-9) if "gdp" in m else base / max(float(cal["gdp0"]), 1e-9), "sur0": sur / max(float(ch[-1] / cal["cpi_ref"]), 1e-9), "hist": []})
        K = float(cal["gate"]["K"]) if "gate" in cal and L("gate.on") > 0 else 1.0
        g_e = L("invest.g0") if g_obs is None else float(g_obs)
        cap_on = bool(cal.get("cap_on"))
        eps_g = L("cap.eps_g") if cap_on else L("invest.eps_g")                # V3-268: the on-branch's growth semi-elasticity
        raw = (1.0 + L("invest.eps_pi") * (pi / max(k["pi0"], 1e-9) - 1.0) + L("invest.eps_u") * (h.get("u_dl", 1.0) - 1.0) - L("invest.eps_r") * (r_real - k["r0"])
               + eps_g * (g_e - L("invest.g0")) + L("invest.phi_inf") * (K - 1.0))
        if L("hartals.on") > 0.0 and "hartals" in h:                      # V3-255: the hurdle premium of the unrest stocks, an interest-rate-like term
            raw -= L("invest.eps_r") * float(h["hartals"]["rho_bar"])
        hist = k["hist"]
        if cap_on:                                                        # V3-268: partial adjustment to I*, which grows with the capital stock; no hard clip, no ramp pin
            K0s = np.asarray(cal["cap"]["K0"], float)
            kr = float(np.asarray(h.get("K", K0s), float).sum()) / max(float(K0s.sum()), 1e-9)
            i_star = base * max(raw, 0.0) * kr
            i_prev = float(h.get("inv_prev", base))
            mult = (i_prev + L("cap.lam_i") * (i_star - i_prev)) / max(base, 1e-9)
            hist.append(mult)
            hist_k = k.setdefault("hist_i", [])
            hist_k.append(base * mult)
            del hist_k[:-13]
        else:
            mult = float(np.clip(raw, L("invest.lo"), L("invest.hi")))
            if len(hist) >= 12:
                mult = min(mult, hist[-12] + L("invest.ramp_pts") / 100.0 / max(k["share0"], 1e-9))
        fin = float("inf")
        term = cap_on and L("credit.term.on") > 0.0
        m["I_term"] = 0.0
        want = 0.0
        mult_tot = None
        proj = 0.0                                                            # V3-279/280: project investment (DFI loans with their equity, zone co-investment) kept out of the adjustment state
        if mult > 1.0 and (L("invest.fin_on") > 0.0 or term):
            re_extra = L("invest.ret_share") * max(0.0, sur / max(float(ch[-1] / cal["cpi_ref"]), 1e-9) - k["sur0"])
            if L("fix.fin_cap.on") > 0.0 or term:
                re_extra *= float(ch[-1] / cal["cpi_ref"])                      # V3-228: the retained-profit term in nominal terms, like credit room, FDI and base
            if term:                                                          # V3-269: internal funds (retained extra profit, FDI) are spent out of the households' money;
                fin = 1.0 + (re_extra + float(m.get("fdi_in", 0.0))) / max(base, 1e-9)       # the rest of the desired rise is asked of the banks as term credit (capital_core.term)
                want = max(0.0, mult - max(1.0, fin)) * base
                mult = max(1.0, min(mult, fin))
            else:
                fin = 1.0 + (re_extra + L("invest.credit_share") * float(h.get("credit_room", 0.0)) + float(m.get("fdi_in", 0.0))) / max(base, 1e-9)
                mult = max(1.0, min(mult, fin))
        if term:
            dfi_m = L("credit.dfi.lakh_pa") / 12.0 if L("credit.dfi.crowd.on") > 0.0 else 0.0      # V3-279 (Neon G4): a development bank's loans finance projects that would not happen otherwise
            co = L("fdi.ftz.dom_crowd") * float(m.get("fdi_in", 0.0)) if L("fdi.ftz") > 0.0 else 0.0     # V3-280 (Neon G6): local suppliers and joint ventures invest beside the zone's foreign capital
            ds = 0.0
            if L("credit.deepen.on") > 0.0:                                   # V3-281: credit deepening: a rising share of all private investment is financed by bank term loans
                ds = L("credit.deepen.target") * min(1.0, sim.n_month() / max(L("credit.deepen.months"), 1.0))
            debt = ds * base * mult
            ask = want + dfi_m + co + debt
            m["I_term"] = sim.capital.term(sim, ask) if ask > 0.0 else 0.0
            fill = min(1.0, m["I_term"] / ask) if ask > 0.0 else 0.0
            proj = (dfi_m + co) * fill
            mult_tot = mult
            mult *= 1.0 - ds                                                  # the households (own funds) pay the rest; the unlent debt part is investment lost
            m["credit_deepen"] = {"ds": ds, "debt": debt, "fill": fill}
            if dfi_m > 0.0:                                                   # the promoters' equity that comes with them, from own funds
                eq = (L("credit.dfi.crowd_in") - 1.0) * dfi_m * fill
                mult += eq / max(base, 1e-9)
                proj += eq
        if not cap_on:
            hist.append(mult)
        h["inv_prev"] = base * mult + m["I_term"] - proj                          # V3-268: the realised private investment (own funds and term credit) the partial adjustment starts from
        m["kal"] = {"raw": raw, "mult": mult if mult_tot is None else mult_tot, "mult_own": mult, "fin_cap": fin, "pi": pi / max(k["pi0"], 1e-9), "r_real": r_real, "g_e": g_e, "K": K, "I_term": m["I_term"]}
        return mult

    def step(self, sim) -> None:
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        c = s.cells
        mo = int(s.label[5:7])
        mob = float(sim.L("hh.mobility.on")) > 0.0
        if mob and mo == 1:
            self.january(sim)                                           # V3-247: the yearly class mobility, before the month's cells are read
        P = c.persons
        sec = s.sec
        # ---- employment: sectors demand L_total; the cells' labour force supplies; class chance spreads the unemployment
        qr = h.setdefault("q_ring", [])
        qr.append(float(m["q"].sum()))
        g12 = float(sum(qr[-12:]) / sum(qr[-24:-12]) - 1.0) if len(qr) >= 24 else 0.0
        if float(sim.L("labour.pool.on")) > 0.0:
            edu = m.get("education")
            skill_t = float(sum(edu["skill"].values())) if edu and "skill" in edu else float(sum(sim.education.skill.values()))
            ed_share_t = skill_t / max(float(P.sum()), 1e-9)
            d_ed = ed_share_t - cal["ed_share0"]
            f_share = float(s.pop.n[:, :, :, 0, :].sum()) / max(float(s.pop.n.sum()), 1e-9)
            gamma_blend = float(sim.L("labour.pool.gamma_f")) * f_share + float(sim.L("labour.pool.gamma_m")) * (1.0 - f_share)
            p_c = cal["lf_rate"] + gamma_blend * d_ed
            t_yr = sim.n_month() / 12.0
            gate_abroad = float(getattr(getattr(sim, "gate", None), "g", {}).get("M_abroad", np.zeros(1)).sum())
            emig_share = t_yr * float(sim.L("labour.emig_rate")) + gate_abroad / max(float((P * p_c).sum()), 1e-9)
            LF = P * p_c * max(0.0, 1.0 - emig_share)
            LF_tot = float(LF.sum())

            skill0 = cal["skill0"]
            LF_ed = cal["LF_ed0"] * (skill_t / max(skill0, 1e-9)) * (LF_tot / max(cal["lf0_total"], 1e-9)) ** 0.5
            LF_ed = min(LF_tot, max(0.0, LF_ed))
            LF_gen = max(0.0, LF_tot - LF_ed)

            omega_ed = np.asarray(sim.L("labour.pool.omega_ed"), float)
            psi = float(sim.L("labour.pool.psi"))
            L_s = m["L_s"]
            L_ed_dem = float((omega_ed * L_s).sum())
            L_gen_dem = float(((1.0 - omega_ed) * L_s).sum() + cal["emp_other"])

            U_ed_raw = max(0.0, LF_ed - L_ed_dem)
            U_ed = (1.0 - psi) * U_ed_raw

            E_gen = max(0.0, LF_gen + psi * U_ed_raw - L_gen_dem)
            E_gen_prev = h.get("E_gen_prev", cal["E_gen0"])
            dE_gen = E_gen - E_gen_prev
            h["E_gen_prev"] = E_gen

            alpha_inf = cal.get("alpha_inf", float(sim.L("labour.pool.alpha_inf")))
            L_inf = h.get("L_inf", 0.0)
            dL_inf = alpha_inf * dE_gen * (1.0 - L_inf / max(LF_gen, 1e-9))
            L_inf = max(0.0, min(L_inf + dL_inf, E_gen))
            h["L_inf"] = L_inf

            U_gen = max(0.0, E_gen - L_inf)
            U = U_gen + U_ed
            E_total = max(0.0, LF_tot - U)

            m["u_gen"] = float(U_gen / max(LF_gen, 1e-9))
            m["u_ed"] = float(U_ed / max(LF_ed, 1e-9))
            h["u_ed_prev"] = m["u_ed"]                                         # V3-274: read by the project gate next month
            h["u_gen_prev"] = m["u_gen"]
            m["absorb"] = float(L_inf)
        else:
            LF = P * cal["lf_rate"]
            absorb = float(np.clip(float(sim.L("labour.informal_absorb")) + float(sim.L("labour.absorb_growth")) * g12, 0.0, 1.0))   # V3-38
            m["absorb"] = absorb
            E_total = float(m["L_s"].sum() + cal["emp_other"] + absorb * (LF.sum() - s.marks["labour_force"]))
        w = LF * cal["emp_prop"][None, None, None, :]
        E = np.minimum(w * min(E_total / max(w.sum(), 1e-9), 1.0 / cal["emp_prop"].min()), LF)
        for _ in range(8):
            gap = E_total - E.sum()
            if abs(gap) < 1e-6:
                break
            room = np.where(E < LF - 1e-9, w, 0.0)
            if room.sum() <= 0:
                break
            E = np.minimum(E + gap * room / room.sum(), LF)
        E = np.maximum(E, 0.0)
        U_cell = LF - E
        c.labour_force, c.employed, c.unemployed = LF, E, U_cell
        m["unemp_rate"] = float(U_cell.sum() / max(LF.sum(), 1e-9))
        m["u_now"] = m["unemp_rate"]
        # ---- income by source -> cells
        wb_priv = float(m["wb"].sum()) + cal["fa_wage0"] * h["wi"]
        surplus_hh = max(0.0, float(m["surplus"].sum() - m["surplus"][11]))
        draw = cal["rho_pi"] * surplus_hh + m.get("bank_div", 0.0) + m.get("excess_payout", 0.0)
        remit = cal["Rtot0"] * m["E"] * (1.0 + float(sim.L("remit.growth"))) ** (sim.n_month() / 12.0)
        interest = m.get("int_hh", 0.0) + m.get("int_ss", 0.0)
        tot = np.array([wb_priv, m["W_pub"], draw, remit, m["transfers"], interest])
        m["income_sources"] = tot
        sh = cal["sh0"].copy()
        ratio = np.where(cal["emp0_cell"] > 1e-9, E / cal["emp0_cell"], 1.0)
        sh[..., 0] = sh[..., 0] * ratio
        sh[..., 0] /= sh[..., 0].sum()
        dep = np.maximum(c.deposits, 0.0)
        r = dep / np.maximum(h["dep0"], 1e-9)
        sh[..., 5] = sh[..., 5] * r
        sh[..., 5] /= sh[..., 5].sum()
        gross = (sh * tot[None, None, None, None, :]).sum(axis=-1)
        # the persons of a cell grow with the population: sources are totals, so shares already carry it
        tax = gross * cal["tau"][None, None, None, :] * float(sim.L("tax.pit_scale")) * h.get("tax_mult", 1.0)
        R = sh[..., 3] * remit
        Ynet = gross - tax
        Yd = Ynet - R                                               # disposable income excluding remittances (Gemini part 1)
        if float(sim.L("pf.on")) > 0.0 and "pf" in m and m["pf"] is not None:
            ee = float(m["pf"]["ee"])
            sec_indices = list(sim.L("pf.sectors")) if "pf.sectors" in sim.levers.t else [6, 7, 8, 9, 10, 12]
            sec_priv_wb = float(np.sum(s.sec.wage_bill[sec_indices]))
            w_cell = float(sim.L("pf.formal_share")) * sec_priv_wb * sh[..., 0] + m["W_pub"] * sh[..., 1]
            ee_cell = ee * (w_cell / max(float(w_cell.sum()), 1e-9))
            pf_deduct = ee_cell * (1.0 - float(sim.L("pf.crowd_out")))
            Yd = Yd - pf_deduct
        m["tax_hh"] = float(tax.sum())
        c.gross, c.tax, c.income = gross, tax, Ynet
        # ---- seasonal index from the trailing 12 months of the cell's own income, expected income, consumption
        ring = h["inc_ring"]
        Sidx = ring[mo - 1] / np.maximum(ring.mean(axis=0), 1e-9)
        Sidx = np.clip(Sidx, 0.5, 2.0)
        pi_e = float(np.log(h["cpi_hist"][-1] / h["cpi_hist"][-13]) / 12.0) if len(h["cpi_hist"]) >= 13 else m.get("pi_lag", 0.0)
        th = float(sim.L("hh.theta_y"))
        Ye = (1 - th) * h["Ye"] * (1.0 + pi_e) + th * (Yd - (R if float(sim.L("fix.hh_ye.on")) <= 0.0 else 0.0)) / Sidx
        h["Ye"] = Ye
        ring[mo - 1] = Yd
        # prices seen by the cell
        Peff = m["Peff"]
        Pc = np.broadcast_to(Peff, P.shape + (6,)).copy()
        q = cal["ration_share_cell"]
        pr_rel = m["pr_rel"]
        open_rel = m["Pg"][0]
        Pc[..., 0] = q * pr_rel + (1.0 - q) * open_rel
        floor_rel = (cal["gam"][None, None, None, None, :] * Pc).sum(axis=-1) / cal["gam"].sum()
        F = cal["gam"].sum() * cal["zeta0"] * cal["sp"][None, :, None, None] * floor_rel * P / 1e5
        srem, psi = float(sim.L("hh.remit_save")), float(sim.L("hh.draw_psi"))
        V = c.deposits
        seasf = 1.0 + float(sim.L("hh.cons_seasonality")) * (Sidx - 1.0)
        raw = (F + cal["a1"] * np.maximum(0.0, Ye - F) + cal["a2"] * (V - cal["lam"] * 12.0 * Ye) + (1 - srem) * R + cal["offset"] * Ye) * seasf
        cap = Yd + R + psi * V
        low = np.minimum(F, cap)
        Cc = np.clip(raw, low, np.maximum(cap, low))
        Cc = np.where(P > 0, Cc, 0.0)
        sav = Yd + R - Cc
        inv = np.minimum(cal["iota"] * Ye, 0.5 * np.maximum(V + sav, 0.0))      # housing and small-enterprise investment follow expected income (V3-26)
        if float(sim.L("invest.kal_on")) > 0.0:                         # V3-96: the Kaleckian function replaces the accelerator below (not stacked)
            inv = inv * self._kaleckian(sim, float(inv.sum()), g12 if len(qr) >= 24 else None)
        else:
            inv = inv * float(np.clip(1.0 + float(sim.L("growth.inv_beta")) * (h.get("u_dl", 1.0) - 1.0), 0.7, 1.5))      # V3-91: investment responds to utilisation of the demand-led sectors against the cutover
        c.cons = Cc
        if mob:
            self.record_mobility(sim, F, Cc)
        m["seasf"], m["Pc"] = seasf, Pc
        c.deposits = V + sav - inv
        h["V_prev"] = V
        # ---- spending by good, ration and direct imports
        Cg = Cc * (1.0 - cal["sM"])
        if float(sim.L("rer.on")) > 0:                                  # V3-56: remittance-financed spending is more non-tradable (0.68 against 0.45), as a deviation from the cutover remittance share
            z = float(R.sum() / max(float(gross.sum()), 1e-9))
            nt = np.array(sim.L("rer.nt_goods"), float)
            k = 1.0 + (float(sim.L("rer.beta_nt_rem")) / float(sim.L("rer.beta_nt_dom")) - 1.0) * (z - cal.setdefault("z_rem0", z))
            bm = cal["bmat"] * np.where(nt > 0, k, 1.0)[None, :]
            cal["bmat_eff"] = bm / bm.sum(axis=1, keepdims=True)
        w_g = self._shares(sim, Cg, F, Pc)
        spend = Cg[..., None] * w_g
        rice = spend[..., 0]
        ration = np.minimum(cal["ration_q_cell"] * (s.cells.persons.sum() / s.marks["pop_total"]) * m["P_r"] * m.get("ration_frac", 1.0) / 1e5, 0.98 * rice)
        m["ration_sales"] = float(ration.sum())
        goods = spend.sum(axis=(0, 1, 2, 3))
        goods[0] = float((rice - ration).sum())
        un = float(m.get("ration_unmet", 0.0))                                   # V3-48: the unmet ration requirement is bought in the open market, out of the other goods
        if un > 0.0:
            extra = un * cal["P_proc0"] * (1.0 + float(sim.L("rice.open_premium"))) * float(m["p"][0]) / 1e5 * float(sim.L("ration.spill"))      # V3-50: the open price is above the ration price
            extra = min(extra, 0.5 * float(goods[1:].sum()))
            goods[1:] -= extra * goods[1:] / max(float(goods[1:].sum()), 1e-9)
            goods[0] += extra
            m["ration_spill"] = extra
        m["cons_goods"] = goods
        m["C_total"] = float(Cc.sum())
        m["I_hh"] = float(inv.sum())
        m["M_hh_share"] = cal["sM"]
        m["hh_direct_import"] = float((Cc * cal["sM"]).sum())
        # ---- poverty, deprivation, living standard
        ch = Cc * 1e5 / np.maximum(P, 1e-9)
        z = cal["pov_zeta"] * cal["zeta0"] * cal["gam"].sum() * cal["sp"][None, :, None, None] * floor_rel
        mu = np.log(np.maximum(ch, 1e-9)) - 0.5 * cal["sig_cell"] ** 2
        pr = ndtr((np.log(z) - mu) / cal["sig_cell"])
        live = cal["live"]
        m["poverty"] = float((pr * P)[live].sum() / P[live].sum())
        m["pov_cell"] = pr
        m["P_floor"] = floor_rel
        m["hh_money_cells"] = float(c.deposits.sum())

    # ------------------------------------------------------------------ V3-247: yearly class mobility (hh.mobility.on)
    def record_mobility(self, sim, F, Cc) -> None:
        """Month-end bookkeeping for the January rules: employment of the worker and white-collar sectors, the degree-level outturn, and the months a cell could not
        meet its consumption floor (cash below the floor by more than 1 percent: the legacy A-HH-8 'unmet need')."""
        h, m, s = sim.state.hist, sim.m, sim.state
        w = np.asarray(sim.L("hh.mobility.worker_sectors"), float)
        wc = np.asarray(sim.L("hh.mobility.white_sectors"), float)
        e = np.asarray(s.sec.employment, float)
        h.setdefault("mob_emp", []).append((float(e @ w), float(e @ wc)))
        gr = (m.get("education") or {}).get("grads") or {}
        h.setdefault("mob_grad", []).append(float(gr.get("q2", 0.0) + gr.get("q3", 0.0) + gr.get("q4", 0.0)))
        short = ((F - Cc) > 0.01 * F) & (s.cells.persons > 0)
        um = h.get("mob_unmet")
        h["mob_unmet"] = short.astype(float) if um is None else um + short

    @staticmethod
    def _mv(cs, dep, ye, src: int, dst: int, amt):
        """Move the class share `amt` (>= 0, per cell) from class src to dst inside every (division, settlement, community); the moved persons carry the same share of the
        source class's deposits and expected income with them (per-person values of the source unchanged). Returns the share moved per cell."""
        amt = np.clip(amt, 0.0, cs[..., src])
        phi = np.where(cs[..., src] > 1e-12, amt / np.maximum(cs[..., src], 1e-12), 0.0)
        for a in (dep, ye):
            d = a[..., src] * phi
            a[..., src] -= d
            a[..., dst] += d
        cs[..., src] -= amt
        cs[..., dst] += amt
        return amt

    def january(self, sim) -> None:
        """V3-247 (AUDIT-OLD-ENGINE rows 1 and 3): the legacy households' January transitions (_january, _graduates_to_middle, _displaced) on `cells.cs`:
        labourers <-> workers with the year's worker-sector job growth (cap 5 percent a year), any class -> middle with white-collar job growth (cap 5 percent),
        the owners of cells in distress months sell up, graduates enter the middle class, and workers the prod kernel displaced last year fall to labourer.
        The first January after the cutover has no year of data and moves nobody (neutral cutover)."""
        s, h, m = sim.state, sim.state.hist, sim.m
        c = s.cells
        ring = h.get("mob_emp") or []
        K = {k: i for i, k in enumerate(CLASSES)}
        L = lambda k: sim.L(k)
        moved = {"labourer_to_worker": 0.0, "to_middle": 0.0, "distress_sales": 0.0, "graduates_to_middle": 0.0, "displaced_to_labourer": 0.0}
        if len(ring) < 12:
            h["mob_last"] = {"g_workers": 0.0, "g_white_collar": 0.0, **moved}
            return
        cal = s.cal
        N3 = c.persons.sum(axis=-1)
        cs, dep, ye = np.array(s.cells.cs, float), c.deposits, h["Ye"]
        cur = np.mean(ring[-12:], axis=0)
        prev = np.mean(ring[-24:-12], axis=0) if len(ring) >= 24 else np.array([float(cal["emp0"] @ np.asarray(L("hh.mobility.worker_sectors"), float)), float(cal["emp0"] @ np.asarray(L("hh.mobility.white_sectors"), float))])
        g_w = float(cur[0] / prev[0] - 1.0) if prev[0] > 0 else 0.0
        g_m = float(cur[1] / prev[1] - 1.0) if prev[1] > 0 else 0.0
        gm_src = np.asarray(L("hh.mobility.middle_from"), float)
        ds_dst = np.asarray(L("hh.mobility.distress_to"), float)
        lw, wi, mi, oi = K["labourer"], K["worker"], K["middle"], K["owner"]
        ppg = float(L("hh.mobility.persons_per_graduate"))
        if float(L("hh.mobility.replace_hh9")) > 0.0 and ppg > 0.0:
            g_m = 0.0
        # labourer <-> worker
        cap = float(L("hh.mobility.lab_cap"))
        f = np.clip(g_w * cs[..., wi], -cap * cs[..., wi], cap * cs[..., lw])
        a = self._mv(cs, dep, ye, lw, wi, np.maximum(f, 0.0))
        b = self._mv(cs, dep, ye, wi, lw, np.maximum(-f, 0.0))
        moved["labourer_to_worker"] = float(((a - b) * N3).sum())
        # any -> middle with white-collar growth
        fm = np.minimum(max(g_m, 0.0) * cs[..., mi], float(L("hh.mobility.middle_cap")) * cs[..., mi] + 1e-12)
        for k in range(len(CLASSES)):
            if gm_src[k] > 0:
                moved["to_middle"] += float((self._mv(cs, dep, ye, k, mi, np.minimum(fm * gm_src[k], cs[..., k] * 0.5)) * N3).sum())
        # distress sales of owners
        um = h.get("mob_unmet")
        if um is not None:
            hit = um[..., oi] >= float(L("hh.mobility.distress_months"))
            sell = np.where(hit, float(L("hh.mobility.distress_rate")) * cs[..., oi], 0.0)
            for k in range(len(CLASSES)):
                if ds_dst[k] > 0:
                    moved["distress_sales"] += float((self._mv(cs, dep, ye, oi, k, sell * ds_dst[k]) * N3).sum())
        # graduates into the middle class: last year's degree-level outturn, pro rata to persons (GUESS)
        grads = float(sum(h.get("mob_grad", [])[-12:])) * ppg
        if grads > 0:
            want = np.where(N3 > 0, grads / max(float(N3.sum()), 1e-9), 0.0)
            for k in range(len(CLASSES)):
                if gm_src[k] > 0:
                    moved["graduates_to_middle"] += float((self._mv(cs, dep, ye, k, mi, np.minimum(want * gm_src[k], cs[..., k] * 0.5)) * N3).sum())
        # workers displaced by the production kernel's labour-saving switches (December's year) fall to labourer, by division
        pd = h.get("prod_disp")
        share = float(L("hh.mobility.displaced_share"))
        if pd is not None and pd["year"] == int(s.label[:4]) - 1 and share > 0 and pd["workers"] > 0:
            ppw = float(N3.sum()) / pd["workers"]
            for d in range(cs.shape[0]):
                wp = N3[d] * cs[d][..., wi]
                tot = float(wp.sum())
                if pd["div_k"][d] <= 0 or tot <= 0:
                    continue
                persons = min(share * pd["div_k"][d] * 1000.0 * ppw, float(L("hh.mobility.displaced_cap")) * tot)
                amt = np.zeros_like(cs[..., wi])
                amt[d] = persons / tot * cs[d][..., wi]
                moved["displaced_to_labourer"] += float((self._mv(cs, dep, ye, wi, lw, amt) * N3).sum())
        cs = np.maximum(cs, 0.0)
        cs = cs / np.maximum(cs.sum(axis=-1, keepdims=True), 1e-300)
        c.cs = cs
        c.persons = N3[..., None] * cs
        h["mob_unmet"] = None
        h["mob_last"] = {"g_workers": g_w, "g_white_collar": g_m, **moved}
        m["mobility"] = h["mob_last"]

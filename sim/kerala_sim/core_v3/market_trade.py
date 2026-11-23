"""market_trade_core: prices, demand, inventories, behavioural imports and the balance of payments.
PricingCore (start of the month): non-tradables P_t = P_{t-1}(1 + eta ln(D/S)) clamped, from last month's demand against normal supply plus the
inventory gap; tradables a blend of the border price (world price x peg x (1+tariff)) and the domestic price; import pass-through by sector phased
in at 0.30 a month (Gemini part 4: dln P_g = theta phi dln(P_world E (1+tau)) + (1-theta) dln P_dom); CPI from the six consumer goods with rice at the
blended ration/open price and the sales tax on the non-rice goods.
DemandCore (after households and fiscal): sector demand = consumption + investment + government + exports + a calibrated autonomous residual (V3-13);
inventories take the difference between output and sales; imports by nine goods from consumption, intermediate use and investment with an Armington
price response (Gemini part 4: M_g = mu_g D_g (P^M/P^D)^-sigma), cut by licences when reserve cover is low; the BoP posts go to row."""
from __future__ import annotations

import numpy as np

from . import kits
from .state import GOODS, IMPORT_GROUPS, SECTORS
DL_FIX = np.array([6, 7, 8, 9, 10, 12])                                # V3-230: the demand-led sectors, as production.DEMAND_LED

PAE, RICE = 11, 0
CONS_GOODS_OF_GROUP = {"sugar": 1, "other_food": 1, "cloth": 2, "kerosene_fuel": 3, "other_consumer": 5}
TAX_GOODS = (1, 2, 3, 5)           # the goods that bear the sales tax (rice and housing services do not)


class PricingCore:
    name = "pricing"

    def calibrate(self, sim) -> None:
        s, cal = sim.state, sim.state.cal
        cal["Mgs"] = kits.goods_sector_matrix(s.marks["goods_to_sector"])
        cal["pt_state"] = np.zeros(13)
        s.hist["p_dom"] = np.ones(13)
        s.hist["p"] = np.ones(13)
        s.hist["cpi_hist"] = [s.sc["cpi"]] * 4
        s.sc["cpi"] = s.sc["cpi"]

    def step(self, sim) -> None:
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        sec = s.sec
        eta, clamp = float(sim.L("price.eta")), float(sim.L("price.clamp"))
        S = sec.cap * cal["uref"]
        inv_star = cal["inv_mult"] * h["sales_ema"]
        S_eff = S + float(sim.L("inv.price_speed")) * (sec.inventory - inv_star)
        if float(sim.L("india.on")) > 0:
            S_eff = S_eff.copy(); S_eff[RICE] += h.get("rice_in_prev", 0.0)              # V3-50: the India leg is supply to the rice balance
        ratio = np.where(S_eff > 1e-9, h["sales_real"] / np.maximum(S_eff, 1e-9), 1.0)
        dln = np.clip(eta * np.log(np.clip(ratio, 0.2, 5.0)), -clamp, clamp)
        dln[PAE] = 0.0
        # landed price index of imports (pass-through target) per sector, phased in at `pt.speed`
        tar = np.array(sim.L("import.tariff"), float)
        tar0 = np.array(sim.L("import.tariff", sim.state.marks.get("cut_label", "1961-12")), float)
        tau_idx = (1.0 + tar.mean()) / (1.0 + tar0.mean())
        PM = m["import_world"] * m["E"] * tau_idx
        cal["PM"] = PM
        target = np.array(sim.L("pt.sector"), float) * np.log(PM)
        new_pt = cal["pt_state"] + float(sim.L("pt.speed")) * (target - cal["pt_state"])
        dpt = new_pt - cal["pt_state"]
        cal["pt_state"] = new_pt
        if float(sim.L("foodp.on")) > 0:
            p = self._neon(sim, dln, new_pt, dpt)
        else:
            p_dom = h["p_dom"] * np.exp(dln)                       # the demand-supply part of the domestic price
            h["p_dom"] = p_dom
            p_cost = p_dom * np.exp(new_pt)                        # plus the imported-cost part, a level: it lasts while the landed price stays up (Gemini part 4)
            om = np.array(sim.L("price.tradable_weight"), float)
            bd = np.full(13, m["E"] * m["import_world"])
            for g, i in (("plantations", 1), ("coconut_coir", 2), ("cashew", 3)):
                bd[i] = m["border"][g]
            p = om * bd + (1.0 - om) * p_cost
            m["bd"] = bd
        p[PAE] = h["wi_pae_idx"] if "wi_pae_idx" in h else 1.0
        m["p"] = p
        m["ratio"] = ratio
        h["p"] = p
        sec.price = p
        # ---- the six consumer goods and the CPI
        Pg = cal["Mgs"] @ p
        q_rat = cal["ration_share_rice"]
        pr_rel = float(sim.L("ration.price")) / cal["ration_price0"]
        P_rice_cell_free = Pg[0]
        sales_f = (1.0 + float(sim.L("tax.sales.rate"))) / (1.0 + cal["sales_rate0"])
        Peff = Pg.copy()
        Peff[list(TAX_GOODS)] *= sales_f
        Peff[0] = q_rat * pr_rel + (1.0 - q_rat) * P_rice_cell_free
        m["Pg"], m["Peff"], m["pr_rel"] = Pg, Peff, pr_rel
        if float(sim.L("foodp.on")) > 0:                                            # V3-45: geometric CPI (Neon)
            wg = cal["W_goods"] / cal["W_goods"].sum()
            cpi = s.sc["cpi0"] * float(cal["W_goods"].sum()) * float(np.exp((wg * np.log(np.maximum(Peff, 1e-9))).sum()))
            h["pf_prev"] = float((cal["W_goods"][:2] * Peff[:2]).sum() / cal["W_goods"][:2].sum())
        else:
            cpi = s.sc["cpi0"] * float((cal["W_goods"] * Peff).sum())
        m["cpi"] = cpi
        ch = h["cpi_hist"]
        m["pi_lag"] = float(np.log(ch[-1] / ch[-4]) / 3.0) if len(ch) >= 4 else 0.0
        ch.append(cpi)
        s.sc["cpi"] = cpi
        h["wi_pae_idx"] = h["wi_pae_idx"] if "wi_pae_idx" in h else 1.0


    def _neon(self, sim, dln, new_pt, dpt):
        """V3-45 price formation (Gemini Neon, 2026-11-22). Prices are those of the start of the step (frozen for the month).
        Rice (flex-price food): pi = phi_s (s* - s)/s* + phi_d (D/S - 1) + phi_m ln((1 + tau_fz)/(1 + tau_0) P_Fm / P_Fd), clipped. The pass-through term of the
        other sectors is unchanged. The demand-led sectors (other_trad .. finance) follow a cost-push price: UC = a_L W/A + a_T P_T + a_F P_F, target UC (1 + mu)/(1 + mu0)
        with mu widening asymmetrically with smoothed utilisation, partial adjustment lambda, capped; the sector price is cost-push^omega x demand-supply^(1-omega)."""
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        sec = s.sec
        L = lambda k: float(sim.L(k))
        n = sim.n_month()
        # ---- rice: flex price
        stock_m = float(sec.inventory[RICE] / max(h["sales_ema"][RICE], 1e-9))
        s_star = L("foodp.s_star") or float(s.sc["rice_stock_months"])
        in_prev = h.get("rice_in_prev", 0.0) if L("india.on") > 0 else 0.0
        if L("foodp.flow_actual") > 0:                                                # V3-99: the flow gap is demand over the supply that exists (the home crop on its index, India, rest of world and aid, smoothed); the stock gap is the stock term's alone
            sup = sec.cap[RICE] * cal["uref"][RICE] * (m.get("crop_idx", 1.0) if cal.get("crop_on") else 1.0) + in_prev + h.get("row_arr_ema", 0.0)
            flow = float(np.clip(h["sales_real"][RICE] / max(sup, 1e-9) - 1.0, -0.5, 0.5))
        else:
            flow = float(np.clip(h["sales_real"][RICE] / max(sec.cap[RICE] * cal["uref"][RICE] + in_prev + L("inv.price_speed") * (sec.inventory[RICE] - cal["inv_mult"][RICE] * h["sales_ema"][RICE]), 1e-9) - 1.0, -0.5, 0.5))
        pfm = m["E"] * m["import_world"]
        phi_m = L("foodp.phi_m")
        if L("india.on") > 0:                                                         # V3-50: parity is India's landed price, and it stops pulling when the quota binds
            pfm = m["india"]["landed"]
            if L("foodp.row_anchor") > 0:                                          # V3-101: where the India quota binds the margin is the world market, and the price is pulled to its landed price (shipping and handling wedge), not released
                bnd = h.get("rice_bind", 0.0)
                pfm = (1.0 - bnd) * pfm + bnd * cal["P_im_rice_rel"] * m["E"] * m["import_world"] * (1.0 + L("foodp.row_wedge"))
            else:
                phi_m *= 1.0 - L("india.anchor_release") * h.get("rice_bind", 0.0)
        wedge = (1.0 + L("foodp.tau_fz")) / (1.0 + L("foodp.tau_0"))
        pi_stock = L("foodp.phi_s") * (s_star - stock_m) / s_star
        if L("foodp.cycle.on") > 0 and "rice_cum" in cal and s.label < str(sim.levers.at("foodp.cycle.end", s.label)):     # V3-265: the gap to this month's seasonal norm, not to a constant cover
            inv_norm = (cal["rice_inv0"] + cal["n0"][RICE] * float(cal["rice_cum"][int(s.label[5:7]) - 1])) * h["rice_dref"] / cal["rice_ref0"]
            stock_gap = float((inv_norm - sec.inventory[RICE]) / max(inv_norm, 1e-9))
            m["rice_stock_gap"] = stock_gap; pi_stock = L("foodp.phi_s") * stock_gap
        pi_f = pi_stock + L("foodp.phi_d") * flow + phi_m * float(np.log(wedge * pfm / max(h["p_dom"][RICE], 1e-9)))
        lim = L("foodp.cap_food")
        dln = dln.copy()
        dln[RICE] = float(np.clip(pi_f, -lim, lim))
        p_dom = h["p_dom"] * np.exp(dln)
        h["p_dom"] = p_dom
        p_cost = p_dom * np.exp(new_pt)
        p_cost[RICE] = p_dom[RICE]                                                    # rice is anchored by parity above, not by the pass-through term
        # ---- cost-push for the demand-led sectors
        dl = np.array([6, 7, 8, 9, 10])
        aL, aT = L("foodp.a_L"), L("foodp.a_T")
        aF = 1.0 - aL - aT
        A = float(np.exp(L("foodp.g_A") * n)) * float(np.mean(h.get("growth_tfp", np.ones(13))[dl]))      # V3-90: catch-up and public-capital productivity of the demand-led sectors
        uc = aL * h["wi"] * m.get("lab_w", 1.0) / (A * m.get("diff_tfp", 1.0) * h.get("urban_tfp", 1.0)) + aT * cal["PM"] + aF * h.get("pf_prev", 1.0)      # V3-68: the union wage factor by sector (labour.on)
        r = np.log(np.clip(h["sales_real"] / np.maximum(sec.cap * cal["uref"], 1e-9), 0.2, 5.0))
        h["u_sm"] = (1.0 - 1.0 / 3.0) * h["u_sm"] + r / 3.0 if "u_sm" in h else r.copy()                    # three-month smoothing
        dmu = L("foodp.gamma_up") * np.maximum(0.0, h["u_sm"]) - L("foodp.gamma_dn") * np.maximum(0.0, -h["u_sm"])
        target = uc * (1.0 + L("foodp.mu0") + dmu) / (1.0 + L("foodp.mu0"))
        pcp = h.setdefault("p_cp", np.ones(13))
        step = L("foodp.lambda_nt") * (target - pcp)
        step = np.clip(step, -L("foodp.cap_nt") * pcp, L("foodp.cap_nt") * pcp)
        new = pcp + step * np.isin(np.arange(13), dl)
        h["p_cp"] = new
        om_w = L("foodp.nt_costpush_weight")
        p_nt = new ** om_w * p_dom ** (1.0 - om_w)
        p_cost[dl] = p_nt[dl]
        om = np.array(sim.L("price.tradable_weight"), float)
        bd = np.full(13, m["E"] * m["import_world"])
        for g, i in (("plantations", 1), ("coconut_coir", 2), ("cashew", 3)):
            bd[i] = m["border"][g]
        m["bd"] = bd
        m["food_flow"], m["rice_stock_m"] = flow, stock_m
        return om * bd + (1.0 - om) * p_cost


class DemandCore:
    name = "demand"

    def calibrate(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        sec = s.sec
        c0 = cal["cons_goods0_sa"]                                  # consumer spending paid to firms by good at the cutover, seasonally adjusted (nominal)
        Dm = (c0[:, None] * cal["Mgs"]).sum(axis=0)
        alloc_i, alloc_g, alloc_p = (np.array(sim.L(k), float) for k in ("alloc.invest", "alloc.gov", "alloc.plan"))
        cal["alloc_i"], cal["alloc_g"], cal["alloc_p"] = alloc_i / alloc_i.sum(), alloc_g / alloc_g.sum(), alloc_p / alloc_p.sum()
        f = s.marks["flows_1961"][sim.cut]
        fl = lambda k: sum(v for kk, v in f.items() if kk.startswith(k))
        cal["I_hh0"] = cal["hh_invest0"]
        cal["G_purch0"] = fl("gov_purchase:budget|") + fl("gov_purchase:development|")
        cal["Plan0"] = fl("investment:treasury|")
        allm = s.marks["flows_1961"]
        cal["proc0"] = sum(v for lab in allm for kk, v in allm[lab].items() if kk.startswith("trade:ration_procurement|")) / len(allm)
        Dm = Dm + cal["I_hh0"] * cal["alloc_i"] + cal["G_purch0"] * cal["alloc_g"] + cal["Plan0"] * cal["alloc_p"]
        Dm[RICE] += cal["proc0"]
        cal["xs"] = np.where(sec.output > 0, sec.export / np.maximum(sec.output, 1e-9), 0.0)     # exported share of output volume
        Xs = sec.export.copy()
        Dm_dom = Dm.copy()
        Dm = Dm + Xs
        Z = cal["n0"] - Dm
        # V3-13: a sector whose demand from the cutover flows exceeds its normal output (net of intermediate use and import content) sells only the
        # fraction theta of it; a sector with a shortfall has a constant autonomous demand Z (intermediate use, imputed output, valuation)
        neg = (Z < 0) & (np.arange(13) != PAE)
        theta = np.ones(13)
        theta[neg] = (cal["n0"][neg] - Xs[neg]) / np.maximum(Dm_dom[neg], 1e-9)
        cal["I0_in"], cal["phi_in0"] = 0.0, 0.0
        if float(sim.L("india.on")) > 0 and Z[RICE] < 0:                       # V3-50: the rice demand above the home crop is the private inflow from India, not a scale-down
            # the private inflow is sized in tonnes against the central allotment (the cutover import quantity = 2.45 lakh t, Hydrogen); the rest of the excess is scope
            # (the sector also meets the other-food demand that imports supply) and stays scaled away by theta
            mgov0 = sum(v for lab in allm for kk, v in allm[lab].items() if kk.startswith("import|gov|")) / len(allm)
            I0 = float(min(-Z[RICE], float(sim.L("india.leg_lakh_t")) / float(sim.L("india.central_lakh_t")) * mgov0 / float(sim.L("ration.import_discount"))))
            cal["I0_in"] = I0
            theta[RICE] = (cal["n0"][RICE] - Xs[RICE] + I0) / max(Dm_dom[RICE], 1e-9)
            cal["phi_in0"] = float(I0 / (cal["n0"][RICE] + I0))
            s.hist["rice_in_prev"] = cal["I0_in"]
            s.hist["in_val_prev"] = cal["I0_in"]
        cal["theta"] = theta
        cal["Z"] = np.where(neg, 0.0, Z)
        cal["Z_raw"] = Z
        cal["Dm0"] = Dm
        # inventories: half a month of normal sales; rice: the legacy stock cover in months of rice sales
        inv = float(sim.L("inv.months")) * cal["n0"]
        rice_sales0 = c0[0] + cal["ration_value0"]
        inv[RICE] = s.sc["rice_stock_months"] * rice_sales0
        sec.inventory = inv
        h["sales_ema"] = cal["n0"].copy()
        # V3-265 (foodp.cycle.on): the seasonal stock norm of the rice price. The stock the price is measured against is the cutover (December) stock moved along the neutral crop profile
        # (the home crop arrives on the profile, imports and demand are flat), anchored so that the norm closes at the cutover month; scaled by smoothed demand (rice_dref)
        prof = kits.rice_profile(); prof = prof / float(prof.mean())
        cal["rice_cum"] = np.concatenate([[0.0], np.cumsum(prof - 1.0)])                   # cum[k] = the profile surplus over the first k calendar months (cum[12] = 0)
        cal["rice_inv0"] = float(inv[RICE]); cal["rice_ref0"] = float(cal["n0"][RICE] + cal.get("I0_in", 0.0))
        h["rice_dref"] = cal["rice_ref0"]
        cal["inv_mult"] = inv / np.maximum(cal["n0"], 1e-9)
        # imports at the cutover by group (nine goods) and the residual a firm pays (services and other)
        mk = s.marks["imports_goods"]
        g9 = {"sugar": mk["sugar"], "other_food": mk["other_food"], "cloth": mk["cloth"], "kerosene_fuel": mk["kerosene_fuel"],
              "fuel_inputs": mk["fuel_inputs"], "raw_cashew": mk["raw_cashew"], "machinery": mk["machinery"],
              "intermediates": mk["intermediates"] + mk.get("coal", 0.0) + mk.get("cotton", 0.0), "other_consumer": mk["other_consumer"]}
        cal["M0"] = np.array([g9[g] for g in IMPORT_GROUPS])
        cal["M_other_firm0"] = fl("import|firm|row") - cal["M0"].sum()
        cal["M_hh0"] = fl("import|hh|row")
        cal["M_gov0"] = fl("import|gov|row")
        cal["Cgood_real0"] = c0.copy()
        cal["I_real0"] = cal["I_hh0"] + cal["Plan0"] + cal["M0"][IMPORT_GROUPS.index("machinery")]
        cal["q_nonagri0"] = float(sec.output[6:11].sum())
        s.hist["M_prev"] = cal["M0"].copy()
        s.hist["rice_cover_ema"] = s.sc["rice_stock_months"]
        h["lic"] = 0.0
        # V3-276: cutover capacity, utilisation, and border/home price baseline
        if "cap0" not in cal:
            cal["cap0"] = np.asarray(sec.cap, float).copy()
        cap0 = cal["cap0"]
        q0 = cal["q0"]
        cal["ubar"] = np.where(cap0 > 1e-9, q0 / np.maximum(cap0, 1e-9), 1.0)
        p0 = np.maximum(np.asarray(sec.price, float), 1e-9)
        cal["border_home_p0"] = 1.0 / p0                                      # at cutover E=1, import_world=1

    def step(self, sim) -> None:
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        sec = s.sec
        p, q = m["p"], m["q"]
        n = sim.n_month()
        # ---- exports
        xs = cal["xs"] * (sim.india.export_factor(sim) if float(sim.L("india.on")) > 0 else 1.0)
        xs = xs * np.exp(np.asarray(sim.L("growth.eps_world"), float) * float(sim.L("world.income_growth")) * n / 12.0)       # V3-91: world income pulls exports (elasticity x world growth)
        xs = xs * (sim.works.N / float(sim.L("growth.N0")))                                 # V3-91: the exporter mass (entry with sunk-cost hysteresis; 1.0 at the cutover)
        if float(sim.L("rer.on")) > 0:                                                  # V3-56: exports follow the real exchange rate (last month's q), X = Xbar (q/q0)^eps_X
            xs = xs * h["rer_q"] ** float(sim.L("rer.eps_x"))
        if "xs_mult" in m:                                                             # V3-250: export promotion stock and export credit raise the export share (export_support)
            xs = xs * m["xs_mult"]
        X_nom = xs * q * np.where(np.arange(13) < 4, m["bd"], p)
        X_nom = np.where(np.arange(13) == 4, xs * q * p, X_nom)
        X_nom[7] += m.get("works_X", 0.0)                                              # V3-88: the works' and the export zone's sales abroad
        if cal.get("cap_on") and "fdi" in m:                                           # V3-268: the completed export-class FDI capital's output is exported
            kf7 = float(np.asarray(m["fdi"].get("K", np.zeros(13)), float)[7])
            if kf7 > 0.0 and float(np.asarray(sim.L("fdi.export_class"), float)[7]) > 0.0:
                X_nom[7] += float(sim.L("cap.fdi_x")) * kf7 / (12.0 * max(float(sim.L("cap.icor_ftz")), 1e-9)) * p[7]
        if "infra" in m:                                                          # V3-107: port congestion cuts the export volume (infra_core)
            X_nom = X_nom * m["infra"]["f_port"]
            if cal.get("cap_on"):                                                # V3-271: the port capacity an export bonus (capital block)
                X_nom = X_nom * float(m.get("infra_xport", 1.0))
        dl_open = bool(cal.get("cap_on") and float(sim.L("cap.open_dl.on")) > 0.0)
        if dl_open:
            dl_sectors = np.array([6, 7, 8, 9, 10, 12])
            spare = np.zeros(13)
            for s_i in dl_sectors:
                q_ub = q[s_i] / max(cal["ubar"][s_i], 1e-9)
                spare[s_i] = max(0.0, float(sec.cap[s_i] - q_ub))
            chi = np.array(sim.L("cap.exp_share"), float)
            if float(sim.L("fdi.ftz")) > 0.0:
                chi[7] += float(sim.L("cap.exp_ftz_add"))
            eps = float(sim.L("cap.exp_comp_elast"))
            rho = ((m["E"] * m["import_world"]) / np.maximum(p, 1e-9)) / cal["border_home_p0"]
            rho_comp = np.maximum(rho, 1e-9) ** eps
            psi = float(sim.L("cap.exp_mass_elast"))
            n0_works = max(float(sim.L("growth.N0")), 1e-9)
            mass_ratio = np.maximum(sim.works.N / n0_works, 1e-9) if hasattr(sim, "works") else 1.0
            n_mass = mass_ratio ** psi
            f_port = float(m["infra"]["f_port"]) if ("infra" in m and "f_port" in m["infra"]) else 1.0
            infra_xport = float(m.get("infra_xport", 1.0))
            dX = chi * spare * rho_comp * n_mass * f_port * infra_xport
            dX_nom = dX * p
            X_nom = X_nom + dX_nom
            m["X_dl"] = dX_nom.copy()
        m["X_s"] = X_nom
        # ---- imports (behavioural, Armington) before demand so that spill into domestic demand is known
        sig = np.array(sim.L("import.sigma"), float)
        tar = np.array(sim.L("import.tariff"), float)
        tar0 = np.array(sim.L("import.tariff", sim.cut), float)
        PMg = m["import_world"] * m["E"] * (1.0 + tar) / (1.0 + tar0)                # landed price index by group
        cg = m["cons_goods"]                                                          # nominal consumer spending by good paid to firms
        Cr = cg / np.maximum(m["Peff"], 1e-9)
        real_idx = np.ones(9)
        for j, g in enumerate(IMPORT_GROUPS):
            if g in CONS_GOODS_OF_GROUP:
                gi = CONS_GOODS_OF_GROUP[g]
                real_idx[j] = Cr[gi] / cal["Cgood_real0"][gi]
        sec_q = q / cal["q0"].clip(1e-9)
        qa = float((q[6:11]).sum() / cal["q_nonagri0"])
        real_idx[IMPORT_GROUPS.index("fuel_inputs")] = qa
        real_idx[IMPORT_GROUPS.index("raw_cashew")] = sec_q[3]
        real_idx[IMPORT_GROUPS.index("intermediates")] = float((q[6:8].sum()) / cal["q0"][6:8].sum())
        I_real = (m["I_hh"] + m.get("I_term", 0.0) + m["Plan"]) / float((cal["alloc_i"] * p).sum()) + cal["M0"][IMPORT_GROUPS.index("machinery")]
        real_idx[IMPORT_GROUPS.index("machinery")] = I_real / cal["I_real0"]
        if float(sim.L("fix.mach_real.on")) > 0.0:                                   # V3-229: machinery in I_real moves with the machinery demanded (M0 x its index), not the 1961 constant; the rationed part is still cut by invest.mach_cut below
            I_real = I_real + cal["M0"][IMPORT_GROUPS.index("machinery")] * (real_idx[IMPORT_GROUPS.index("machinery")] - 1.0)
        if "gate_compl_real" in m:                                                    # V3-55: the Plan's capital counts when its projects are completed (WIP -> capital), not when it is spent
            I_real = I_real + m["gate_compl_real"] - m["Plan"] / m["gate_defl"]
        PD = np.array([m["Peff"][1], m["Peff"][1], m["Peff"][2], m["Peff"][3], p[7], p[7], p[7], p[7], m["Peff"][5]])
        PD = np.where(np.array([False] * 9), 1.0, PD)
        arm = (PMg / np.maximum(PD, 1e-9)) ** (-sig)
        Mdem = cal["M0"] * real_idx * arm * PMg                                        # nominal
        if m.get("works_Msub", 0.0) > 0.0:                                            # V3-88: the works' domestic output replaces imports of machinery and intermediates
            ji = [IMPORT_GROUPS.index("machinery"), IMPORT_GROUPS.index("intermediates")]
            wsh = Mdem[ji] / max(float(Mdem[ji].sum()), 1e-9)
            Mdem[ji] = np.maximum(Mdem[ji] - m["works_Msub"] * wsh, 0.5 * Mdem[ji])
        # V3-276: import substitution for demand-led sectors before licences
        if dl_open:
            sub_map = {"intermediates": 7, "machinery": 7, "cloth": 6, "other_consumer": 7}
            sigma_sub = float(sim.L("cap.msub_sigma"))
            msub_floor = float(sim.L("cap.msub_floor"))
            msub_ceil = float(sim.L("cap.msub_ceil")) if "cap.msub_ceil" in sim.levers.t else 1.25
            phi_by_group = {}
            msub_by_group = {}
            msub_by_sector = np.zeros(13)
            for g_name, s_idx in sub_map.items():
                gj = IMPORT_GROUPS.index(g_name)
                q_ub = q[s_idx] / max(cal["ubar"][s_idx], 1e-9)
                r_s = sec.cap[s_idx] / max(q_ub, 1e-9)
                phi_g = float(np.clip(r_s ** (-sigma_sub), msub_floor, msub_ceil))
                phi_by_group[g_name] = phi_g
                Mdem_before = float(Mdem[gj])
                Mdem[gj] = Mdem_before * phi_g
                msub_val = (1.0 - phi_g) * Mdem_before
                msub_by_group[g_name] = msub_val
                msub_by_sector[s_idx] += msub_val
            m["open_dl"] = {"spare": spare, "dX": dX_nom, "phi": phi_by_group, "msub": msub_by_group}
        # licences and the reserve rule (RBK): consumer goods and machinery are cut, intermediates much less
        lic = h["lic"]
        cut = np.array(sim.L("rbk.lic_pattern"), float) * lic
        M = Mdem * (1.0 - cut)
        M_other = cal["M_other_firm0"] * (m["gdp"] / s.marks["output_month_lakh"]) * m["E"] * m["import_world"]
        rc, ro = sim.finance.ration(sim, M, M_other, float(X_nom.sum()))                   # V3-85: the reserve floor
        M = M * (1.0 - rc)
        if float(sim.L("invest.mach_cut")) > 0.0:                                     # V3-96: the machinery that is not delivered (licences and rationing) is capital that is not built
            jm = IMPORT_GROUPS.index("machinery")
            short = max(0.0, float(Mdem[jm] - M[jm])) / max(float(PMg[jm]), 1e-9)
            I_real = max(0.3 * I_real, I_real - float(sim.L("invest.mach_cut")) * short)
            m["mach_short"] = short
        spill = (Mdem - M)
        m["M_g"], m["M_dem"] = M, Mdem
        m["M_other_firm"] = M_other * (1.0 - ro)
        # ---- demand by sector (nominal) and inventories (real)
        Nom = (cg[:, None] * cal["Mgs"]).sum(axis=0)
        for j, g in enumerate(IMPORT_GROUPS):
            if g in CONS_GOODS_OF_GROUP and spill[j] > 0:
                Nom += spill[j] * cal["Mgs"][CONS_GOODS_OF_GROUP[g]]                # rationed import demand spills into domestic demand
        ai = cal["alloc_i"].copy()
        if float(sim.L("rer.on")) > 0 and h["rer_f"] < 1.0:                           # V3-56: a squeezed tradable margin moves household investment demand to the non-tradables
            moved = ai[:8].sum() * (1.0 - h["rer_f"])
            ai[:8] *= h["rer_f"]
            ai[8:] += moved * ai[8:] / max(ai[8:].sum(), 1e-12)
        Nom += (m["I_hh"] + m.get("I_term", 0.0)) * ai +m["G_purch"] * cal["alloc_g"] + m["Plan"] * cal["alloc_p"]
        Nom[RICE] += m["proc"]
        Nom = Nom * cal["theta"] + X_nom
        Nom = Nom + m.get("works_Nom", 0.0)                                           # V3-88: the works' domestic sales
        zg = (1.0 + float(sim.L("z.growth"))) ** (n / 12.0)
        Nom += cal["Z"] * zg * p
        if dl_open:
            Nom += msub_by_sector
        D_real = Nom / np.maximum(p, 1e-9)
        # rice legs: the India leg (arbitrage under the quota), the rest-of-world leg with its shipping lag (V3-50); without india.on the old stabilising import
        inv = sec.inventory.copy()
        cover = inv[RICE] / max(h["sales_ema"][RICE], 1e-9)
        cmin = float(sim.L("rice.cover_min"))
        row_p = cal["P_im_rice_rel"] * m["E"] * m["import_world"]
        if float(sim.L("india.on")) > 0:
            I_in, arr, order, I_des, landed = sim.india.rice_legs(sim, float(D_real[RICE]), float(inv[RICE]), float(q[RICE]))
            rice_imp_q = I_in + arr + m["rice_aid_q"]
            h["row_arr_ema"] = h.get("row_arr_ema", 0.0) + (arr - h.get("row_arr_ema", 0.0)) / 6.0       # V3-99: smoothed rest-of-world arrivals (the price flow gap)
            m["rice_imp_val_in"], m["rice_imp_val_row"] = I_in * landed, (arr + m["rice_aid_q"]) * row_p
            m["rice_aid_val"] = m["rice_aid_q"] * row_p                                 # V3-103: the aid is a grant: the import is matched by a transfer (fiscal.settle) and is not a draw on the reserve cover (finance)
            m["rice_in"], m["rice_row"], m["rice_row_order"], m["rice_in_des"] = I_in, arr, order, I_des
            m["india_settle"] = float(sim.L("india.settle_share")) * h["in_val_prev"]          # the India trade is settled by sales to India and central flows (V3-50)
            h["in_val_prev"] = m["rice_imp_val_in"]
        else:
            rice_imp_q = max(0.0, float(sim.L("rice.import_speed")) * (cmin * h["sales_ema"][RICE] - (inv[RICE] + q[RICE] - D_real[RICE])))
            m["rice_imp_val_in"], m["rice_imp_val_row"], m["india_settle"] = 0.0, rice_imp_q * row_p, 0.0
        m["rice_imp_q"] = rice_imp_q
        m["rice_imp_val"] = m["rice_imp_val_in"] + m["rice_imp_val_row"]
        h["rice_val_prev"] = m["rice_imp_val"]
        inv_new = inv + q - D_real
        inv_new[RICE] += rice_imp_q
        m["inv_before"], m["D_real"], m["Nom"] = inv, D_real, Nom
        m["dinv_val"] = float(((q - D_real) * p).sum()) + rice_imp_q * p[RICE]
        sec.inventory = inv_new
        h["sales_real"] = D_real
        h["sales_ema"] = h["sales_ema"] + (D_real - h["sales_ema"]) / 12.0
        if "rice_dref" in h:
            h["rice_dref"] = h["rice_dref"] + (float(D_real[RICE]) - h["rice_dref"]) / 12.0                                    # V3-265
        # ---- capacity: investment (real) over ICOR less depreciation (the old path; V3-268 cap.v2.on replaces it with the capital stock in capital_core)
        Ireal_tot = I_real
        if not cal.get("cap_on"):
            icor, dep = float(sim.L("capacity.icor")), float(sim.L("capacity.depreciation"))
            sl = np.array([0, 1, 2, 3, 4, 5])
            dl = DL_FIX if float(sim.L("fix.dl_shared.on")) > 0.0 else np.array([6, 7, 8, 9, 10])        # V3-230
            w_cap = np.zeros(13)
            w_cap[sl] = sec.cap[sl] * np.array(sim.L("capacity.share"), float)[sl]
            dcap = w_cap / max(float(sec.cap.sum() - sec.cap[PAE]), 1e-9) * Ireal_tot / (icor * 12.0) - dep / 12.0 * sec.cap
            # V3-29: in the demand-led sectors capacity follows output (an accelerator), so their prices do not drift with a fixed split of investment
            lam_c = float(sim.L("capacity.accelerator"))
            dcap[dl] = np.maximum(lam_c * (q[dl] / np.maximum(cal["uref"][dl], 1e-9) - sec.cap[dl]), -dep / 12.0 * sec.cap[dl])
            pull = float(sim.L("prod.cap_pull"))                                      # V3-39: the prod kernel's real value-added growth, from the v3 investment
            if pull > 0.0 and "prod_gm" in h:
                dcap[sl] = (1.0 - pull) * dcap[sl] + pull * sec.cap[sl] * h["prod_gm"][sl]
            if "inv_drag" in m:                                                     # V3-68: the militancy reputation drags capacity growth (labour.on)
                dcap = np.where(dcap > 0, dcap * m["inv_drag"], dcap)
            dcap[PAE] = 0.0
            if cal.get("crop_on"):                                                    # V3-65: land, palms and trees are the crop layer's capacity: held here
                dcap[:3] = 0.0
            sec.cap = sec.cap + dcap
        m["I_real"] = I_real
        m["gdp_exp"] = float(Nom.sum()) + 0.0
        dlx = np.array([6, 7, 8, 9, 10])
        h["u_dl"] = float((sec.util[dlx] / np.maximum(cal["uref"][dlx], 1e-9) * cal["n0"][dlx]).sum() / cal["n0"][dlx].sum())
        h["u_prev"] = m.get("u_now", h.get("u_prev", 0.0))

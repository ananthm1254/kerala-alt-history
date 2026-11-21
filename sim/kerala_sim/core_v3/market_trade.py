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
        p_dom = h["p_dom"] * np.exp(dln)                       # the demand-supply part of the domestic price
        h["p_dom"] = p_dom
        p_cost = p_dom * np.exp(new_pt)                        # plus the imported-cost part, a level: it lasts while the landed price stays up (Gemini part 4)
        om = np.array(sim.L("price.tradable_weight"), float)
        bd = np.full(13, m["E"] * m["import_world"])
        for g, i in (("plantations", 1), ("coconut_coir", 2), ("cashew", 3)):
            bd[i] = m["border"][g]
        p = om * bd + (1.0 - om) * p_cost
        p[PAE] = h["wi_pae_idx"] if "wi_pae_idx" in h else 1.0
        m["p"], m["bd"] = p, bd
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
        cpi = s.sc["cpi0"] * float((cal["W_goods"] * Peff).sum())
        m["cpi"] = cpi
        ch = h["cpi_hist"]
        m["pi_lag"] = float(np.log(ch[-1] / ch[-4]) / 3.0) if len(ch) >= 4 else 0.0
        ch.append(cpi)
        s.sc["cpi"] = cpi
        h["wi_pae_idx"] = h["wi_pae_idx"] if "wi_pae_idx" in h else 1.0


class DemandCore:
    name = "demand"

    def calibrate(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        sec = s.sec
        c0 = cal["cons_goods0_sa"]                                  # consumer spending paid to firms by good at the cutover, seasonally adjusted (nominal)
        Dm = (c0[:, None] * cal["Mgs"]).sum(axis=0)
        alloc_i, alloc_g, alloc_p = (np.array(sim.L(k), float) for k in ("alloc.invest", "alloc.gov", "alloc.plan"))
        cal["alloc_i"], cal["alloc_g"], cal["alloc_p"] = alloc_i / alloc_i.sum(), alloc_g / alloc_g.sum(), alloc_p / alloc_p.sum()
        f = s.marks["flows_1961"]["1961-12"]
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
        cal["inv_mult"] = inv / np.maximum(cal["n0"], 1e-9)
        # imports at the cutover by group (nine goods) and the residual a firm pays (services and other)
        mk = s.marks["imports_goods"]
        g9 = {"sugar": mk["sugar"], "other_food": mk["other_food"], "cloth": mk["cloth"], "kerosene_fuel": mk["kerosene_fuel"],
              "fuel_inputs": mk["fuel_inputs"], "raw_cashew": mk["raw_cashew"], "machinery": mk["machinery"],
              "intermediates": mk["intermediates"] + mk["coal"] + mk["cotton"], "other_consumer": mk["other_consumer"]}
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

    def step(self, sim) -> None:
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        sec = s.sec
        p, q = m["p"], m["q"]
        n = sim.n_month()
        # ---- exports
        X_nom = cal["xs"] * q * np.where(np.arange(13) < 4, m["bd"], p)
        X_nom = np.where(np.arange(13) == 4, cal["xs"] * q * p, X_nom)
        m["X_s"] = X_nom
        # ---- imports (behavioural, Armington) before demand so that spill into domestic demand is known
        sig = np.array(sim.L("import.sigma"), float)
        tar = np.array(sim.L("import.tariff"), float)
        tar0 = np.array(sim.L("import.tariff", "1961-12"), float)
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
        I_real = (m["I_hh"] + m["Plan"]) / float((cal["alloc_i"] * p).sum()) + cal["M0"][IMPORT_GROUPS.index("machinery")]
        real_idx[IMPORT_GROUPS.index("machinery")] = I_real / cal["I_real0"]
        PD = np.array([m["Peff"][1], m["Peff"][1], m["Peff"][2], m["Peff"][3], p[7], p[7], p[7], p[7], m["Peff"][5]])
        PD = np.where(np.array([False] * 9), 1.0, PD)
        arm = (PMg / np.maximum(PD, 1e-9)) ** (-sig)
        Mdem = cal["M0"] * real_idx * arm * PMg                                        # nominal
        # licences and the reserve rule (RBK): consumer goods and machinery are cut, intermediates much less
        lic = h["lic"]
        cut = np.array(sim.L("rbk.lic_pattern"), float) * lic
        M = Mdem * (1.0 - cut)
        spill = (Mdem - M)
        m["M_g"], m["M_dem"] = M, Mdem
        m["M_other_firm"] = cal["M_other_firm0"] * (m["gdp"] / s.marks["output_month_lakh"]) * m["E"] * m["import_world"]
        # ---- demand by sector (nominal) and inventories (real)
        Nom = (cg[:, None] * cal["Mgs"]).sum(axis=0)
        for j, g in enumerate(IMPORT_GROUPS):
            if g in CONS_GOODS_OF_GROUP and spill[j] > 0:
                Nom += spill[j] * cal["Mgs"][CONS_GOODS_OF_GROUP[g]]                # rationed import demand spills into domestic demand
        Nom += m["I_hh"] * cal["alloc_i"] + m["G_purch"] * cal["alloc_g"] + m["Plan"] * cal["alloc_p"]
        Nom[RICE] += m["proc"]
        Nom = Nom * cal["theta"] + X_nom
        zg = (1.0 + float(sim.L("z.growth"))) ** (n / 12.0)
        Nom += cal["Z"] * zg * p
        D_real = Nom / np.maximum(p, 1e-9)
        # rice stabilising imports when the stock cover is low (state trading)
        inv = sec.inventory.copy()
        cover = inv[RICE] / max(h["sales_ema"][RICE], 1e-9)
        cmin = float(sim.L("rice.cover_min"))
        rice_imp_q = max(0.0, float(sim.L("rice.import_speed")) * (cmin * h["sales_ema"][RICE] - (inv[RICE] + q[RICE] - D_real[RICE])))
        m["rice_imp_q"] = rice_imp_q
        m["rice_imp_val"] = rice_imp_q * cal["P_im_rice_rel"] * m["E"] * m["import_world"]
        inv_new = inv + q - D_real
        inv_new[RICE] += rice_imp_q
        m["inv_before"], m["D_real"], m["Nom"] = inv, D_real, Nom
        m["dinv_val"] = float(((q - D_real) * p).sum()) + rice_imp_q * p[RICE]
        sec.inventory = inv_new
        h["sales_real"] = D_real
        h["sales_ema"] = h["sales_ema"] + (D_real - h["sales_ema"]) / 12.0
        # ---- capacity: investment (real) over ICOR less depreciation
        Ireal_tot = I_real
        icor, dep = float(sim.L("capacity.icor")), float(sim.L("capacity.depreciation"))
        sl = np.array([0, 1, 2, 3, 4, 5])
        dl = np.array([6, 7, 8, 9, 10])
        w_cap = np.zeros(13)
        w_cap[sl] = sec.cap[sl] * np.array(sim.L("capacity.share"), float)[sl]
        dcap = w_cap / max(float(sec.cap.sum() - sec.cap[PAE]), 1e-9) * Ireal_tot / (icor * 12.0) - dep / 12.0 * sec.cap
        # V3-29: in the demand-led sectors capacity follows output (an accelerator), so their prices do not drift with a fixed split of investment
        lam_c = float(sim.L("capacity.accelerator"))
        dcap[dl] = np.maximum(lam_c * (q[dl] / np.maximum(cal["uref"][dl], 1e-9) - sec.cap[dl]), -dep / 12.0 * sec.cap[dl])
        pull = float(sim.L("prod.cap_pull"))                                      # V3-39: the prod kernel's real value-added growth, from the v3 investment
        if pull > 0.0 and "prod_gm" in h:
            dcap[sl] = (1.0 - pull) * dcap[sl] + pull * sec.cap[sl] * h["prod_gm"][sl]
        dcap[PAE] = 0.0
        sec.cap = sec.cap + dcap
        m["I_real"] = I_real
        m["gdp_exp"] = float(Nom.sum()) + 0.0
        h["u_prev"] = m.get("u_now", h.get("u_prev", 0.0))

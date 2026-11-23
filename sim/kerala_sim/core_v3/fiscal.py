"""state_fiscal_core: the budget sets spending heads and tax rates each July; spending runs monthly; tax is assessed monthly on the realised base
and collected the month after (so a rate raised in July is collected from August: check C7); the Annual Plan spends 1/12 a month; the ration scheme buys
rice (home procurement and imports), sells it at the issue price and shows its subsidy in the accounts. Rates in force are the 1961-12 lever tree
(tax.sales.rate 0.05, tax.land.rs_per_acre 3.0, tax.excise.schedule 1.3); the yields are calibrated to the cutover (V3-14)."""
from __future__ import annotations

import numpy as np

from .market_trade import TAX_GOODS
from .state import IMPORT_GROUPS

MAUND_PER_TONNE = 1000.0 / 37.32


class Fiscal:
    name = "state_fiscal_core"

    def calibrate(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        f = s.marks["flows_1961"][sim.cut]
        fl = lambda k: sum(v for kk, v in f.items() if kk.startswith(k))
        allm = s.marks["flows_1961"]
        fa = lambda k: sum(v for lab in allm for kk, v in allm[lab].items() if kk.startswith(k)) / len(allm)    # a 1961 monthly average (V3-32)
        cal["W_pub0"] = fl("wage:public|")
        cal["T0"] = fl("transfer:other|") + fl("transfer:fund_release|")
        cal["svc0"] = fl("services:foreign|")
        cal["proc0"] = fa("trade:ration_procurement|")
        cal["ration_value0"] = fa("sales:ration|")
        cal["M_gov0"] = fa("import|gov|")
        cal["P_r0"] = float(sim.L("ration.price"))
        Q_r = cal["ration_value0"] * 1e5 / cal["P_r0"]                       # maunds a month at the cutover (V3-15)
        cal["Q_r0"] = Q_r
        disc = float(sim.L("ration.import_discount"))
        P_proc = (cal["proc0"] + cal["M_gov0"] / disc) * 1e5 / Q_r
        cal["P_proc0"] = P_proc
        cal["Q_d0"] = cal["proc0"] * 1e5 / P_proc
        cal["Q_m0"] = cal["M_gov0"] * 1e5 / (disc * P_proc)
        cal["P_im_rice_rel"] = disc
        cal["ration_price0"] = cal["P_r0"]
        cal["sales_rate0"] = float(sim.L("tax.sales.rate", sim.cut))
        # tax yields at the cutover: sales, land, customs, excise, other (indirect 360.8 + state enterprises)
        ind_dec = fl("tax:indirect|")
        ind0 = fa("tax:indirect|")
        cal["ind0"] = ind0
        cal["se0"] = fa("tax:state_enterprises|")
        yields = s.marks["tax_yield_annual"]
        c0 = cal["cons_goods0_sa"]
        B_sales0 = float(c0[list(TAX_GOODS)].sum())
        T_sales0 = yields["st"] / 12.0
        T_land0 = yields["lt"] / 12.0
        tar0 = np.array(sim.L("import.tariff", sim.cut), float)
        m_avg = fa("import|firm|row") / fl("import|firm|row")                       # 1961 average imports over December imports
        T_cust0 = float((cal["M0"] * tar0 / (1.0 + tar0)).sum()) * m_avg
        T_exc0 = float(sim.L("tax.excise.yield0_annual")) / 12.0
        T_oth0 = ind0 - T_sales0 - T_land0 - T_cust0 - T_exc0
        out0 = float(np.mean(list(s.marks["output_series_1961"].values())))                 # the 1961 monthly mean of output (V3-32)
        cal["kappa"] = {"sales": T_sales0 / (cal["sales_rate0"] * B_sales0), "land": T_land0 / float(s.sec.output[:2].sum()),
                        "excise": T_exc0 / float(c0[5]), "other": T_oth0 / out0}
        cal["kappa_se"] = cal["se0"] / out0
        cal["t0"] = {"sales": T_sales0, "land": T_land0, "customs": T_cust0, "excise": T_exc0, "other": T_oth0}
        cal["dir0"] = fa("tax:direct|")
        cal["rev0"] = ind0 + cal["se0"] + cal["dir0"] + fa("tax:export_duty|")
        h["tax_due"] = {"ind": ind_dec, "se": fl("tax:state_enterprises|")}   # December's assessments are collected in January
        h["pay_idx"] = 1.0
        h["wi_pae_idx"] = 1.0
        h["budget_factor"] = 1.0
        h["tax_mult"] = 1.0                                                      # the discretionary rate level set at each July budget (V3-36)
        h["fy"] = []                                                             # (revenue, spending, output) of the last months, for the budget step
        cal["gdp0"] = out0
        h["gdp_ring"] = list(s.marks["output_series_1961"].values())
        cal["cpi_ref"] = s.sc["cpi"]
        s.sc["cpi0"] = s.sc["cpi"] / float((cal["W_goods"] * np.ones(6)).sum())

    def plan(self, sim) -> None:
        """Spending plan of the month (before prices): pay bill, transfers, purchases, Plan capital, ration."""
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        lab = s.label
        n = sim.n_month()
        if lab[5:7] == "07":
            h["budget_factor"] *= 1.0 + float(sim.L("budget.real_growth"))      # the July budget: real heads grow
            fy = h["fy"][-12:]
            if len(fy) >= 6:                                                     # the July rate step: close the gap to the deficit target (V3-36)
                rev, spd, gdp, scal = (sum(x[i] for x in fy) for i in range(4))
                gap = (spd - rev) - float(sim.L("budget.deficit_target_gdp")) * gdp
                if float(sim.L("fiscal.aid_in_gap.on")) > 0.0:                    # V3-275 (Neon G5): Plan spending paid by extra aid and project credit is financed, not a gap for the tax step
                    gap -= float(sim.L("fiscal.aid_in_gap.share")) * float(sum(h.get("ext_fin", [])[-12:]))
                elif float(sim.L("pf.on")) > 0.0:
                    gap -= float(sum(h.get("ext_fin", [])[-12:]))
                step = float(np.clip(float(sim.L("budget.step_gain")) * gap / max(scal, 1e-9), -float(sim.L("fix.ratchet_down_frac")) * float(sim.L("budget.step_max")) if float(sim.L("fix.ratchet_down.on")) > 0.0 else 0.0, float(sim.L("budget.step_max"))))
                if float(sim.L("budget.auto_tax_on")) > 0.0:
                    h["tax_mult"] *= 1.0 + step
                    sim.m["budget_step"] = step
    
                else:
                    sim.m["budget_step"] = 0.0

        cpi_rel = h["cpi_hist"][-1] / cal["cpi_ref"]
        pi = m.get("pi_lag", 0.0) if "pi_lag" in m else float(np.log(h["cpi_hist"][-1] / h["cpi_hist"][-4]) / 3.0)
        h["pay_idx"] *= np.exp(float(sim.L("pub.pay_index")) * pi + float(sim.L("pub.pay_real")) / 12.0)
        h["wi_pae_idx"] = h["pay_idx"]
        pop_idx = s.cells.persons.sum() / s.marks["pop_total"]
        bf = h["budget_factor"]
        ind = float(sim.L("budget.indexation"))
        px = cpi_rel ** ind
        m["W_pub"] = cal["W_pub0"] * h["pay_idx"] * (1.0 + float(sim.L("pub.emp_growth"))) ** (n / 12.0)
        if float(sim.L("payroll.on")) > 0.0:                                          # V3-254: the six cadres rebuild the public wage bill
            sim.payroll.plan(sim)
        if float(sim.L("pf.on")) > 0.0:                                              # V3-281: Employees' Provident Fund payroll saving
            sec_indices = list(sim.L("pf.sectors")) if "pf.sectors" in sim.levers.t else [6, 7, 8, 9, 10, 12]
            wb_sec = float(np.sum(s.sec.wage_bill[sec_indices]))
            W_cov = float(sim.L("pf.formal_share")) * wb_sec + float(m["W_pub"])
            ee = float(sim.L("pf.rate_ee")) * W_cov
            er = float(sim.L("pf.rate_er")) * W_cov
            stock_prev = float(h.get("pf_stock", 0.0))
            int_pf = (float(sim.L("pf.rate")) / 12.0) * stock_prev
            withdraw = (float(sim.L("pf.withdraw")) / 12.0) * stock_prev
            net_inflow = ee + er + int_pf - withdraw
            to_plan = float(sim.L("plan.pf_pass")) * net_inflow
            m["pf"] = {"W_cov": W_cov, "ee": ee, "er": er, "stock": stock_prev + net_inflow, "to_plan": to_plan}
        else:
            m["pf"] = None
        m["transfers"] = cal["T0"] * px * bf * pop_idx
        qh = h.get("q")                                                            # V3-90: the real output index (12-month EMA over the cutover) that spending can follow
        if qh is not None and "q0" in cal:
            h["gdp_ridx"] = h.get("gdp_ridx", 1.0) + (float(np.sum(qh)) / float(np.sum(cal["q0"])) - h.get("gdp_ridx", 1.0)) / 12.0
        ridx = float(h.get("gdp_ridx", 1.0))
        m["G_purch"] = cal["G_purch0"] * px * bf * ridx ** float(sim.L("budget.gdp_elast"))
        plan_mult = 1.0
        if float(sim.L("plan.next.on")) > 0 and lab >= str(sim.L("plan.next.start")):          # V3-89: the placeholder for the plan after the Second (not canon): its size and mix
            plan_mult = float(sim.L("plan.next.size")) * ridx ** float(sim.L("plan.next.elast"))
            a0 = cal.setdefault("alloc_p0", np.asarray(cal["alloc_p"], float).copy())
            a1 = np.asarray(sim.L("plan.next.alloc"), float) * (a0 > 0)
            cal["alloc_p"] = a1 / a1.sum() if a1.sum() > 0 else a0
        m["plan_quality"] = float(sim.L("plan.quality"))
        plan_today = cal["Plan0"] * px * bf * float(sim.L("plan.scale")) * plan_mult
        if float(sim.L("plan.v2.on")) > 0.0:
            target_gdp = float(sim.L("plan.target_gdp"))
            gdp_avg12 = float(np.mean(h["gdp_ring"])) if "gdp_ring" in h and h["gdp_ring"] else cal["gdp0"]
            plan_base = target_gdp * gdp_avg12 if target_gdp > 0.0 else plan_today
            fy = h.get("fy", [])[-12:]
            drev = (float(np.mean([x[3] for x in fy])) - cal["rev0"] * px * ridx) if len(fy) >= 6 else 0.0
            aid0 = float(cal.get("fin", {}).get("aid0", 0.0))
            daid = aid0 * (float(sim.L("aid.scale")) - 1.0) * float(sim.m["E"])
            proj_cred = float(sim.L("credit.proj.lakh_pa")) / 12.0 if float(sim.L("credit.terms")) > 0.0 else 0.0
            dss = float(m.get("ss_collected", 0.0)) - float(cal.get("ss0", 0.0))
            ext = float(sim.L("plan.aid_pass")) * max(0.0, daid) + float(sim.L("plan.proj_pass")) * proj_cred
            if float(sim.L("pf.on")) > 0.0 and "pf" in m and m["pf"] is not None:
                ext += float(m["pf"]["to_plan"])
            h.setdefault("ext_fin", []).append(ext)
            del h["ext_fin"][:-12]
            m["Plan"] = (plan_base
                         + float(sim.L("plan.rev_pass")) * max(0.0, drev)
                         + float(sim.L("plan.aid_pass")) * max(0.0, daid)
                         + float(sim.L("plan.proj_pass")) * proj_cred
                         + float(sim.L("plan.ss_pass")) * max(0.0, dss)
                         + (float(m["pf"]["to_plan"]) if (float(sim.L("pf.on")) > 0.0 and "pf" in m and m["pf"] is not None) else 0.0)
                         + h.get("acts_spend", 0.0))
        else:
            m["Plan"] = plan_today + h.get("acts_spend", 0.0)
        m["svc"] = cal["svc0"] * sim.m["E"] * sim.m["import_world"]
        # ration (V3-15): quantity follows population; price is a lever; cost = home procurement at the open price + imports at the landed price
        # V3-48: the ration requirement = the cutover offtake x population x (oz a day / 6 oz) x coverage (dated: the 1 Nov 1964 universal ration, the early 1966 cut)
        m["ration_req"] = cal["Q_r0"] * pop_idx * float(sim.L("ration.quantity")) * float(sim.L("ration.oz_day")) / 6.0 * float(sim.L("ration.coverage"))
        m["ration_q"] = m["ration_req"]
        ring = h.setdefault("rice_ring", [])
        if "q" in h:
            ring.append(float(h["q"][0]))
            del ring[:-12]
        if "rice_ref" not in h and len(ring) == 12:
            h["rice_ref"] = float(np.mean(ring))
        m["crop_idx"] = float(np.mean(ring) / h["rice_ref"]) if "rice_ref" in h else 1.0
        if float(sim.L("ration.cost_recovery")) > 0:                             # V3-75: the issue price repriced to last month's unit cost (the steer's cost recovery)
            uc = h.get("ration_unit_cost") or (cal["proc0"] + cal["M_gov0"]) * 1e5 / cal["Q_r0"]
            sim.levers.set("ration.price", float(uc), lab)
        m["P_r"] = float(sim.L("ration.price"))
        m["pi_gov"] = pi

    def ration_costs(self, sim) -> None:
        """V3-48: supply = own procurement (a fixed share of the home crop: the cutover quantity scaled by the crop index and the population) + the central
        allotment (Hydrogen, rice.allotment x the cutover imports); the ration sells what is supplied (capped at the requirement); the unmet requirement is
        households' demand that falls back on the open market at the open price."""
        s, cal, m = sim.state, sim.state.cal, sim.m
        pop_idx = s.cells.persons.sum() / s.marks["pop_total"]
        p_rice = m["p"][0]
        R = m["ration_req"]
        q_d = min(cal["Q_d0"] * pop_idx * m["crop_idx"] ** float(sim.L("ration.proc_elast")), R)
        cap = float(sim.L("rice.allotment")) * cal["Q_m0"] * pop_idx
        q_m = min(max(R - q_d, 0.0), cap)
        q_w = min(max(R - q_d - q_m, 0.0), float(sim.L("ration.wheat_allot")) * cal["Q_m0"] * pop_idx)         # V3-50: central wheat issued in the ration replaces rice
        S = q_d + q_m + q_w
        m["ration_wheat"] = q_w
        m["ration_cut"] = max(0.0, R - S)                                      # the unmet requirement
        m["ration_q"] = S
        m["ration_frac"] = S / max(cal["Q_r0"] * pop_idx, 1e-9)               # supplied quantity against the cutover offtake (above 1 with the universal ration)
        m["ration_unmet"] = m["ration_cut"]
        m["proc"] = q_d * cal["P_proc0"] * p_rice / 1e5
        m["M_gov"] = (q_m + q_w) * cal["P_proc0"] * cal["P_im_rice_rel"] * m["E"] * m["import_world"] / 1e5
        if float(sim.L("ration.cost_recovery")) > 0 and S > 0:                    # V3-75: the scheme's economic cost a maund this month
            sim.state.hist["ration_unit_cost"] = (m["proc"] + m["M_gov"]) * 1e5 / S
        m["wheat_aid"] = float(sim.L("ration.wheat_aid_share")) * q_w * cal["P_proc0"] * cal["P_im_rice_rel"] * m["E"] * m["import_world"] / 1e5      # V3-50: PL 480 wheat arrives as aid in kind

    def settle(self, sim) -> None:
        """Taxes assessed on this month's bases; those assessed last month are collected now; posts of the fiscal flows."""
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        k = cal["kappa"]
        sales_rate = float(sim.L("tax.sales.rate"))
        land_scale = float(sim.L("tax.land.rs_per_acre")) / 3.0
        exc_scale = float(sim.L("tax.excise.schedule")) / 1.3
        tar = np.array(sim.L("import.tariff"), float)
        cg = m["cons_goods"]
        tm = h["tax_mult"] * (m["gdp"] / cal["gdp0"]) ** (float(sim.L("tax.buoyancy")) - 1.0)    # rate level x buoyancy on the nominal base (V3-36)
        a_sales = tm * k["sales"] * sales_rate * float(cg[list(TAX_GOODS)].sum())
        a_land = tm * k["land"] * land_scale * float(m["out"][:2].sum())
        a_cust = float((m["M_g"] * tar / (1.0 + tar)).sum())
        a_exc = tm * k["excise"] * exc_scale * float(cg[5]) * float(m.get("abkari_exc", 1.0))             # V3-258: abkari's revenue over its cutover-policy reference
        a_oth = tm * k["other"] * m["gdp"] * float(m.get("justice_rev", 1.0))
        m["assess"] = {"sales": a_sales, "land": a_land, "customs": a_cust, "excise": a_exc, "other": a_oth}
        due = h["tax_due"]
        m["tax_ind_cash"] = due["ind"]
        m["tax_se_cash"] = due["se"]
        h["tax_due"] = {"ind": a_sales + a_land + a_cust + a_exc + a_oth, "se": tm * cal["kappa_se"] * m["gdp"]}
        m["revenue"] = m["tax_ind_cash"] + m["tax_se_cash"] + m["tax_hh"] + m["ration_sales"]
        # V3-112: the export duty (a rate by sector on the export value), the plantation tax (a rate on the plantations' output) and the agricultural income tax (a rate on the
        # surplus of rice, plantations and coconut above the exemption, from its commencement): levers, all 0 by default (the cutover's own flows sit in the calibrated heads, so a
        # default rate would count them twice); collected in the month, paid by the firms
        duty = float((np.asarray(sim.L("export.duty"), float) * np.asarray(m["X_s"], float)).sum())
        plant = float(sim.L("tax.plantation.rate")) * float(m["out"][1])
        agri = float(sim.L("tax.agri_income.rate")) * max(0.0, float(m["surplus"][:3].sum()) - float(sim.L("tax.agri_income.exempt_lakh")))
        m["tax_new"] = {"export_duty": duty, "plantation": plant, "agri_income": agri}
        m["revenue"] += duty + plant + agri + m.get("slide_revenue", 0.0)          # V3-249: the windfall duty not put into the fund is revenue
        m["ration_subsidy"] = m["proc"] + m["M_gov"] - m["ration_sales"]
        h["fy"].append((m["revenue"], m["W_pub"] + m["transfers"] + m["G_purch"] + m["Plan"] + m["proc"] + m["M_gov"] + m["svc"], m["gdp"], m["revenue"] - m["ration_sales"] - m["tax_se_cash"] * 0.0))
        h["gdp_ring"] = (h.get("gdp_ring", []) + [float(m["gdp"])])[-12:]
        P = m["posts"]
        P.append(("wage:public", "gov", "hh", m["W_pub"]))
        P.append(("transfer:other", "gov", "hh", m["transfers"]))
        P.append(("gov_purchase", "gov", "firm", m["G_purch"]))
        P.append(("investment:treasury", "gov", "firm", m["Plan"]))
        P.append(("trade:ration_procurement", "gov", "firm", m["proc"]))
        P.append(("import:gov", "gov", "row", m["M_gov"]))
        P.append(("transfer:grain_aid", "row", "gov", m["wheat_aid"] + m.get("rice_aid_val", 0.0)))
        P.append(("services:foreign", "gov", "row", m["svc"]))
        P.append(("tax:indirect", "firm", "gov", m["tax_ind_cash"]))
        P.append(("tax:state_enterprises", "firm", "gov", m["tax_se_cash"]))
        P.append(("tax:direct", "hh", "gov", m["tax_hh"]))
        if m.get("slide_duty"):
            P.append(("tax:windfall_duty", "firm", "gov", m["slide_duty"]))
        if m["tax_new"]["export_duty"] or m["tax_new"]["plantation"] or m["tax_new"]["agri_income"]:
            P.append(("tax:export_duty", "firm", "gov", m["tax_new"]["export_duty"]))
            P.append(("tax:plantation", "firm", "gov", m["tax_new"]["plantation"]))
            P.append(("tax:agri_income", "firm", "gov", m["tax_new"]["agri_income"]))
        P.append(("sales:ration", "hh", "gov", m["ration_sales"]))

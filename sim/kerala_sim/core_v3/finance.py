"""finance_ledger_core: one balance sheet. Every month's flows (all cores append to sim.m['posts']) are executed on the ledger; banks create loans from
firms' demand (Gemini part 3, original equations: demand falls with the lending rate; supply is the smaller of the capital-adequacy cap with an NPL
factor and the liquidity cap), every loan creates a deposit; the government's cash need is met from aid credits, the banks' paper and the RBK; the
RBK holds reserves in line with deposits (open market) and applies the cover rule (bank rate up and consumer licences cut when cover is low; a halt
for the user below 2.5 months, never an automatic devaluation). I-1 to I-3 hold by construction (ledger.check) and are tested every month."""
from __future__ import annotations

import numpy as np

from .ledger import II, IN
from .state import IMPORT_GROUPS

CONS_IMPORTS = ("sugar", "other_food", "cloth", "kerosene_fuel", "other_consumer")


def h_out_ratio(sim) -> float:
    h = sim.state.hist
    return h["out_ema"] / sim.state.cal["out_exc0"] if "out_ema" in h else 1.0


class Finance:
    name = "finance_ledger_core"

    def calibrate(self, sim) -> None:
        s, cal, h, L = sim.state, sim.state.cal, sim.state.hist, sim.ledger
        f = s.marks["flows_1961"][sim.cut]
        fl = lambda k: sum(v for kk, v in f.items() if kk.startswith(k))
        hh_dep = L.p("hh", "deposits")
        b0 = float(sim.L("rbk.bank_rate"))                              # V3-52: the dated Bank Rate level at the cutover (0.04; the legacy mark stored 0.03): the spreads are solved against it so the cutover rates are unchanged
        cal["bank_rate0"] = b0
        cal["fin"] = {
            "r_dep_spread": b0 - 12.0 * fl("interest:bank_deposits|") / hh_dep,
            "r_gb_spread": 12.0 * fl("interest:market_loans|") / L.p("bank", "gov_debt_dom") - b0,
            "r_wm": 12.0 * fl("interest:ways_means|") / L.p("rbk", "gov_debt_dom"),
            "r_ext": 12.0 * fl("interest:external_debt|") / -L.p("gov", "gov_debt_ext"),
            "red_dom": fl("repay|gov|bank") / -L.p("gov", "gov_debt_dom"),
            "red_ext": float(sim.L("gov.red_ext_rate")),
            "aid0": fl("loan|row|gov"),
        }
        tot_cur_hh = L.p("hh", "currency"); tot_cur_f = L.p("firm", "currency")
        cal["cur_share"] = {"hh": tot_cur_hh / (tot_cur_hh + hh_dep), "firm": tot_cur_f / (tot_cur_f + L.p("firm", "deposits"))}
        cal["res_ratio0"] = L.p("bank", "reserves") / -L.p("bank", "deposits")
        D, loans = -L.p("bank", "deposits"), L.p("bank", "loans")
        s.sc["npl"] = s.sc["bank_bad"] / loans
        out_exc = float(s.sec.output.sum() - s.sec.output[11])
        cal["out_exc0"] = out_exc
        cal["wc_share"] = loans / out_exc                              # V3-18: scaled once so the cutover credit demand equals the cutover loans
        cal["L_tight0"] = 0.0
        cal["s0"] = s.sc["lending_rate"] - b0 - float(sim.L("credit.s_npl")) * s.sc["npl"]
        cal["firm_dep0"] = L.p("firm", "deposits")
        cal["firm_dep_min"] = float(sim.L("credit.firm_dep_min")) * L.p("firm", "deposits")
        cal["treas_months"] = (L.p("gov", "deposits")) / max(1.0, self._gov_outflow0(f))
        h["lic"] = 0.0
        h["bank_rate_add"] = 0.0
        h["imports_hist"] = list(s.sc["imports_hist"])
        h["E_float"] = 1.0
        h["dev_mult"], h["dev_below"], h["dev_last"], h["dev_log"], h["dev_credit_due"] = 1.0, 0, -999, [], 0.0
        h["loans_prev"] = loans
        h["tr"], h["proj_credit_due"], h["fdi_stock"], h["fdi_gdp"] = [], 0.0, 0.0, 0.0                  # V3-94/95: the credit tranches (IMF and project) and the FDI stock

    @staticmethod
    def _gov_outflow0(f) -> float:
        return sum(v for k, v in f.items() if k.split("|")[1:2] == ["gov"] and not k.startswith(("loan", "repay", "dev_deposit", "fund_release", "bank_", "default")))

    # ------------------------------------------------------------------ the reserve floor and import rationing (V3-85)
    def floor_abs(self, sim) -> float:
        return float(sim.L("rbk.reserve_floor_months")) * float(np.mean(sim.state.hist["imports_hist"][-12:]))

    def ration(self, sim, M, M_other, X_total):
        """V3-85: imports cannot be paid from reserves below the floor. The month's allowance is the non-import foreign inflow (exports, remittances,
        the India settlement, aid, less external redemption and interest) plus a share `ration.draw` of the reserves above the floor. If the import bill
        exceeds it, the shortfall is cut from the licensed goods by priority tier (tier 1 first, each tier to its own cap), and the essentials (food,
        drugs, the ration's imports, hand-to-mouth inputs) are not cut before the cheaper tiers are exhausted. Returns (cut by group, cut of other)."""
        h, m, L, cal = sim.state.hist, sim.m, sim.ledger, sim.state.cal
        lv = lambda k: float(sim.L(k))
        z = np.zeros(len(M))
        if lv("ration.on") <= 0.0:
            return z, 0.0
        fc = cal["fin"]
        settle = lv("india.settle_share") * h["in_val_prev"] if lv("india.on") > 0 else 0.0
        F = float(X_total) + float(m["income_sources"][3]) + settle + fc["aid0"] * lv("aid.scale") * m["E"] - m["red_ext_now"] - m["int_ext"] + float(h.get("dev_credit_due", 0.0)) + float(h["proj_credit_due"]) + m["fdi_in"] - m["fdi_repat"] - m.get("fdi_exit", 0.0) - m.get("own_row_net", 0.0)
        R, floor = L.fx_reserves(), self.floor_abs(sim)
        A = max(0.0, F + lv("ration.draw") * (R - floor))
        fixed = float(m["hh_direct_import"]) + float(m["M_gov"]) + float(h.get("rice_val_prev", 0.0))
        pool = np.append(np.asarray(M, float), float(M_other))
        need = float(pool.sum()) + fixed - A
        tier = np.append(np.asarray(sim.L("ration.tier"), float), lv("ration.tier_other")).astype(int)
        caps = np.asarray(sim.L("ration.max_cut"), float)
        cut = np.zeros(len(pool))
        for t in (1, 2, 3):
            if need <= 1e-9:
                break
            sel = tier == t
            avail = float((pool * sel).sum()) * caps[t - 1]
            if avail <= 0:
                continue
            take = min(need, avail)
            cut += sel * caps[t - 1] * take / avail
            need -= take
        m["ration"] = {"allow": A, "bill": float(pool.sum()) + fixed, "F": F, "R": R, "floor": floor, "short": max(0.0, need), "cut": float((pool * cut).sum())}
        return cut[:-1], float(cut[-1])

    # ------------------------------------------------------------------ rates and interest, before the households read them
    def pre(self, sim) -> None:
        s, cal, m, L = sim.state, sim.state.cal, sim.m, sim.ledger
        fc = cal["fin"]
        rv = float(sim.state.hist.get("reval_frac", 0.0))
        if rv != 0.0:                                          # V3-86: the foreign exchange reserves are revalued at the new peg (a valuation change, not a flow: I-3 reads it through nfa0)
            gain = rv * L.fx_reserves()
            L.pos[II["row"], IN["reserves"]] -= gain; L.pos[II["rbk"], IN["reserves"]] += gain
            L.nfa0[II["row"]] -= gain; L.nfa0[II["rbk"]] += gain
            sim.state.hist["reval_frac"] = 0.0; m["reval_gain"] = gain
        br = float(sim.L("rbk.bank_rate")) + sim.state.hist["bank_rate_add"] + float(sim.L("rbk.bank_rate_add"))        # V3-52: dated Bank Rate + the cover rule's add (separate) + the RBK's discretionary add
        m["bank_rate"] = br
        m["r_dep"] = br - fc["r_dep_spread"]
        loans = L.p("bank", "loans")
        m["int_hh"] = m["r_dep"] / 12.0 * L.p("hh", "deposits")
        m["int_loans"] = m["r_L"] / 12.0 * loans if "r_L" in m else s.sc["lending_rate"] / 12.0 * loans
        m["int_gb"] = (br + fc["r_gb_spread"]) / 12.0 * L.p("bank", "gov_debt_dom")
        m["int_wm"] = fc["r_wm"] / 12.0 * L.p("rbk", "gov_debt_dom")
        m["int_ext"] = fc["r_ext"] / 12.0 * -L.p("gov", "gov_debt_ext") * m["E"]
        m["red_ext_now"] = fc["red_ext"] * -L.p("gov", "gov_debt_ext")
        m["tr_rep"] = []
        if float(sim.L("credit.terms")) > 0.0 and sim.state.hist["tr"]:             # V3-94: tranches carry their own interest and repayment schedule; the old stock keeps the old rates
            tr, n = sim.state.hist["tr"], sim.n_month()
            T_out = sum(t["out"] for t in tr)
            generic = max(0.0, -L.p("gov", "gov_debt_ext") - T_out)
            m["int_ext"] = fc["r_ext"] / 12.0 * generic * m["E"] + sum(t["rate"] / 12.0 * t["out"] for t in tr)
            rep = []
            for t in tr:
                age = n - t["n0"]
                r_ = min(t["out"], t["amt"] / max(t["mat"] - t["grace"], 1.0)) if t["grace"] < age <= t["mat"] else 0.0
                rep.append(r_)
            m["tr_rep"] = rep
            m["red_ext_now"] = fc["red_ext"] * generic + sum(rep)
        m["fdi_in"] = float(sim.L("fdi.lakh_pa")) / 12.0                                # V3-95: dated FDI inflow and the profit remittance on its stock
        m["fdi_repat"] = float(sim.L("fdi.repat")) / 12.0 * sim.state.hist["fdi_stock"]
        if float(sim.L("fdi.endo.on")) > 0.0:                                          # V3-253: FDI by sector from the logit, the pipeline and the completed capital (fdi_core)
            sim.fdi.pre(sim)
        sim.ownership.pre(sim)                                                          # V3-239: the ownership layer (own.on): profit on the change of owners, sales, the FDI profit by sector
        profit = m["int_loans"] + m["int_gb"] - m["int_hh"]
        m["bank_profit"] = profit
        f_target = cal["firm_dep0"] * h_out_ratio(sim)
        m["excess_payout"] = float(sim.L("firm.excess_payout")) * max(0.0, L.p("firm", "deposits") - f_target)
        m["bank_div"] = (1.0 - float(sim.L("bank.retain"))) * max(0.0, profit)

    # ------------------------------------------------------------------ the month's execution
    def post(self, sim) -> None:
        s, cal, h, m, L = sim.state, sim.state.cal, sim.state.hist, sim.m, sim.ledger
        fc = cal["fin"]
        P = m["posts"]
        # households, firms, abroad
        wb_priv = float(m["wb"].sum()) + cal["fa_wage0"] * h["wi"]
        draw_firm = m["income_sources"][2] - m["bank_div"] - m["excess_payout"]
        P.append(("wage:private", "firm", "hh", wb_priv))
        P.append(("profit:drawings", "firm", "hh", draw_firm))
        P.append(("dividend:excess", "firm", "hh", m["excess_payout"]))
        P.append(("transfer:remittance", "row", "hh", m["income_sources"][3]))
        P.append(("interest:bank_deposits", "bank", "hh", m["int_hh"]))
        P.append(("dividend:bank", "bank", "hh", m["bank_div"]))
        P.append(("consumption", "hh", "firm", float(m["cons_goods"].sum())))
        P.append(("investment:hh", "hh", "firm", m["I_hh"]))
        P.append(("import:hh", "hh", "row", m["hh_direct_import"]))
        P.append(("import", "firm", "row", float(m["M_g"].sum()) + m["M_other_firm"] + m["rice_imp_val"]))
        P.append(("export", "row", "firm", float(m["X_s"].sum())))
        P.append(("transfer:india_settlement", "row", "firm", float(m["india_settle"])))
        P.append(("interest:bank_loans", "firm", "bank", m["int_loans"]))
        P.append(("interest:market_loans", "gov", "bank", m["int_gb"]))
        P.append(("interest:ways_means", "gov", "rbk", m["int_wm"]))
        P.append(("interest:external_debt", "gov", "row", m["int_ext"]))
        if m["fdi_in"] != 0.0 or m["fdi_repat"] != 0.0 or m.get("fdi_exit", 0.0) != 0.0:                                      # V3-95: foreign direct investment into the firms, and its profits remitted
            P.append(("transfer:fdi", "row", "firm", m["fdi_in"]))
            P.append(("transfer:fdi_repat", "firm", "row", m["fdi_repat"]))
            if m.get("fdi_exit", 0.0) != 0.0:
                P.append(("transfer:fdi_exit", "firm", "row", m["fdi_exit"]))                         # V3-253: capital leaving, paid out in foreign exchange
            h["fdi_stock"] += m["fdi_in"] - m["fdi_repat"] - m.get("fdi_exit", 0.0)
            h["fdi_gdp"] = 12.0 * m["fdi_in"] / max(12.0 * float(m.get("gdp", 1.0)), 1e-9)
        P.extend(m.get("own_posts", ()))                                                       # V3-239: profit abroad or kept at home, the state's receipt, instalments of a sale
        fx0 = L.fx_reserves()
        rows_in = sum(a for k, f_, t, a in P if f_ == "row")
        rows_out = sum(a for k, f_, t, a in P if t == "row")
        if float(sim.L("ration.on")) > 0.0:                    # V3-85: the backstop. The allowance is an estimate; the floor is a rule: invisibles are cut to hold it
            cr = float(h.get("dev_credit_due", 0.0))
            net = rows_in - rows_out + fc["aid0"] * float(sim.L("aid.scale")) * m["E"] - m["red_ext_now"] + cr + float(h["proj_credit_due"])
            gold_pr = float(h.get("port_gold_out_prev", 0.0)) if float(sim.L("ration.gold.on")) > 0.0 else 0.0                      # V3-252: the households' gold import is posted after this step: project it from last month's
            over = self.floor_abs(sim) - (fx0 + net - max(gold_pr, 0.0))
            if over > 1e-9:
                for i, (k, f_, t, a) in enumerate(P):
                    if k == "import" and f_ == "firm":
                        cutb = min(over, 0.9 * a)
                        P[i] = (k, f_, t, a - cutb); rows_out -= cutb; over -= cutb
                        m["ration_backstop"] = cutb
                        break
        for kind, frm, to, a in P:
            L.flow(kind, frm, to, float(a))
        if m.get("slide_fund_move"):
            L.fund_move(float(m["slide_fund_move"]))                                       # V3-249: the Commodity Stabilisation Fund account at the RBK
        # Provident fund (V3-284): contributions, interest, withdrawals, and ledger stock
        if float(sim.L("pf.on")) > 0.0 and "pf" in m and m["pf"] is not None:
            pf = m["pf"]
            ee, er = float(pf["ee"]), float(pf["er"])
            stock_prev = float(h.get("pf_stock", 0.0))
            int_pf = (float(sim.L("pf.rate")) / 12.0) * stock_prev
            withdraw = (float(sim.L("pf.withdraw")) / 12.0) * stock_prev
            if ee > 0.0:
                L.pay("hh", "gov", ee, cash=False)
                L._add("hh", "small_sav", ee); L._add("gov", "small_sav", -ee)
                s.sc["hh_money_gap"] += ee
            if er > 0.0:
                L.pay("firm", "gov", er, cash=False)
                L.nl[II["firm"]] -= er
                L.nl[II["hh"]] += er
                L._add("hh", "small_sav", er); L._add("gov", "small_sav", -er)
            if int_pf > 0.0:
                L.nl[II["gov"]] -= int_pf
                L.nl[II["hh"]] += int_pf
                L._add("hh", "small_sav", int_pf); L._add("gov", "small_sav", -int_pf)
            if withdraw > 0.0:
                L.pay("gov", "hh", withdraw, cash=False)
                L._add("hh", "small_sav", -withdraw); L._add("gov", "small_sav", withdraw)
                s.sc["hh_money_gap"] -= withdraw
            pf_stock_new = stock_prev + ee + er + int_pf - withdraw
            h["pf_stock"] = pf_stock_new
            pf["stock"] = pf_stock_new
        # ---- financial side: government borrowing and redemptions
        aid = fc["aid0"] * float(sim.L("aid.scale")) * m["E"]
        red_dom = fc["red_dom"] * -L.p("gov", "gov_debt_dom")
        red_ext = m["red_ext_now"]
        # redemptions: paid to the banks and the RBK in proportion to their holdings, and abroad
        dom_b, dom_r = L.p("bank", "gov_debt_dom"), L.p("rbk", "gov_debt_dom")
        tot_d = max(dom_b + dom_r, 1e-9)
        L.bond("bank", -red_dom * dom_b / tot_d); L.bond("rbk", -red_dom * dom_r / tot_d)
        L.bond("row", -red_ext, ext=True)
        x_aid = fc["aid0"] * max(float(sim.L("aid.scale")) - 1.0, 0.0) * m["E"]
        if float(sim.L("aid.extra.on")) > 0.0 and x_aid > 0.0 and float(sim.L("credit.terms")) > 0.0:     # V3-275 (Neon G5): aid above the cutover is part grant, part concessional credit
            g = float(sim.L("aid.grant_share")) * x_aid
            L.flow("transfer:aid_grant", "row", "gov", g)
            L.bond("row", aid - g, ext=True)
            h["tr"].append({"kind": "aid", "amt": x_aid - g, "out": x_aid - g, "n0": sim.n_month(), "rate": float(sim.L("aid.extra.rate")), "grace": float(sim.L("aid.extra.grace")), "mat": float(sim.L("aid.extra.maturity"))})
            m["aid_grant"] = g
        else:
            L.bond("row", aid, ext=True)
        cr = float(h.get("dev_credit_due", 0.0))
        if cr > 0.0:                                             # V3-86: the stabilisation credit agreed with the devaluation (an external loan on the ledger's row bond)
            L.bond("row", cr, ext=True); aid += cr; h["dev_credit_due"] = 0.0
            if float(sim.L("credit.terms")) > 0.0:
                h["tr"].append({"kind": "imf", "amt": cr, "out": cr, "n0": sim.n_month(), "rate": float(sim.L("dev.imf_rate")), "grace": float(sim.L("dev.imf_grace")), "mat": float(sim.L("dev.imf_maturity"))})
        pc = float(h["proj_credit_due"])
        if pc > 0.0:                                             # V3-94: Western project credit tied to Plan spending (concessional tranche)
            L.bond("row", pc, ext=True); aid += pc; h["proj_credit_due"] = 0.0
            h["tr"].append({"kind": "proj", "amt": pc, "out": pc, "n0": sim.n_month(), "rate": float(sim.L("credit.proj.rate")), "grace": float(sim.L("credit.proj.grace")), "mat": float(sim.L("credit.proj.maturity"))})
        for t, r_ in zip(h["tr"], m["tr_rep"]):
            t["out"] -= r_
        target = cal["treas_months"] * max(1.0, sum(a for k, f_, t, a in P if f_ == "gov") + red_dom + red_ext)
        need = target - L.p("gov", "deposits")
        m["gov_need"] = need
        mkt_share = float(sim.L("gov.market_share"))
        if need > 0:
            bank_cap = max(0.0, self._bank_paper_room(sim))
            mkt = min(need * mkt_share, bank_cap)
            L.bond("bank", mkt); L.bond("rbk", need - mkt)
        else:
            back = min(-need, L.p("rbk", "gov_debt_dom"))
            L.bond("rbk", -back)
        if float(sim.L("bank.slr_enforce.on")) > 0.0:                                   # V3-282: the SLR is a holding rule: banks below it buy government paper from the RBK
            Dn = -L.p("bank", "deposits")
            gap = float(sim.L("bank.slr")) * Dn - L.p("bank", "gov_debt_dom")
            if gap > 0.0:
                x = min(float(sim.L("bank.slr_speed")) * gap, L.p("rbk", "gov_debt_dom"))
                if x > 0.0:
                    L.bond("bank", x); L.bond("rbk", -x)
                    m["slr_buy"] = x
        m["gov_deficit"] = -(sum(a for k, f_, t, a in P if t == "gov") - sum(a for k, f_, t, a in P if f_ == "gov") - 0.0)
        # ---- credit (demand-driven, capped), then liquidity: notes and bank reserves
        self._credit(sim)
        self._notes(sim)
        if sim.portfolio.active(sim):                                    # V3-233: the households' portfolio (trust, shares, gold, small savings, chitty, notes and deposits)
            sim.portfolio.step(sim)
        self._reserves(sim)
        # ---- balance of payments: the change in reserves is the sum of the abroad flows (aid and debt service included)
        m["bop_flows"] = (sum(a for k, f_, t, a in P if f_ == "row") - sum(a for k, f_, t, a in P if t == "row")) + aid - red_ext - m.get("port_gold_out", 0.0)
        m["bop_dR"] = L.fx_reserves() - fx0
        h["proj_credit_due"] = (float(sim.L("credit.proj.share")) * float(m["Plan"]) + float(sim.L("credit.proj.lakh_pa")) / 12.0) if float(sim.L("credit.terms")) > 0.0 else 0.0
        self._cover_rule(sim)
        h["bop_dR_prev"] = float(m["bop_dR"])

    def _devalue(self, sim, cover: float) -> None:
        """V3-86: the unattended answer to the devaluation halt (the 'recommended path' a year run's halt card would settle). When the 12-month cover has been under
        rbk.cover_halt for dev.months months running, and the last step is at least dev.min_interval months old, the peg is stepped by dev.step (E x (1 + step), up
        to dev.max_total over the peg) and a stabilisation credit of dev.credit_months of imports is drawn next month. Off when dev.auto = 0, under a float, or once the
        user's own policy (a dated fx.border_mult above the rule's level) already holds the peg at least that high. Published in m["dev"] as the default option."""
        s, h, m = sim.state, sim.state.hist, sim.m
        lv = lambda k: float(sim.L(k))
        c3 = float(m["cover"])                                                  # Neon's cover: reserves over the 3-month mean of imports
        gap = max(0.0, 1.0 - float(h.get("rer_q", 1.0)))
        rer_trig = lv("dev.rer_gap") > 0.0 and gap >= lv("dev.rer_gap") and c3 < lv("dev.rer_cover")          # V3-93: the real exchange rate has been overvalued past the trigger while the cover is under its looser line
        h["dev_below"] = h["dev_below"] + 1 if (c3 < lv("dev.cover") or rer_trig) else 0
        n = sim.n_month()
        E_now = lv("fx.border_mult") * h["dev_mult"]
        auto = lv("dev.auto") > 0 and int(lv("fx.regime")) == 0
        step = float(np.clip(lv("dev.step_base") + lv("dev.step_rer") * gap, lv("dev.step_min"), lv("dev.step_max")))
        due = auto and h["dev_below"] >= lv("dev.months") and n - h["dev_last"] >= lv("dev.min_interval") and E_now < lv("dev.max_total")
        imp12m = float(np.mean(h["imports_hist"][-12:]))
        cap_room = float("inf")
        if lv("dev.credit_cap_months") > 0.0:                                   # V3-283: a quota: stabilisation credit outstanding stays under dev.credit_cap_months of imports
            cap_room = max(0.0, lv("dev.credit_cap_months") * imp12m - sum(t["out"] for t in h.get("tr", []) if t["kind"] == "imf"))
        if auto and c3 < lv("dev.credit_cover") and n - h.setdefault("dev_credit_last", -999) >= lv("dev.credit_cooldown") and not due and cap_room > 0.0:      # stage 3: the stabilisation credit
            h["dev_credit_last"] = n
            h["dev_credit_due"] = min(lv("dev.credit_months") * imp12m, cap_room)
            h["dev_log"].append({"label": s.label, "credit_only": True, "cover": c3, "credit": h["dev_credit_due"]})
        fired = False
        if due:
            new = min(lv("dev.max_total"), E_now * (1.0 + step))
            h["dev_mult"] *= new / E_now; h["reval_frac"] = new / E_now - 1.0
            h["dev_last"], h["dev_below"], fired = n, 0, True
            imp12 = float(np.mean(h["imports_hist"][-12:]))
            h["dev_credit_due"] = min(lv("dev.credit_months") * imp12, cap_room); h["dev_credit_last"] = n
            h["dev_log"].append({"label": s.label, "E_from": E_now, "E_to": new, "cover": cover, "credit": h["dev_credit_due"]})
        m["dev"] = {"fired": fired, "E": lv("fx.border_mult") * h["dev_mult"], "months_below": h["dev_below"], "cover": cover,
                    "proposed_step": step, "credit_months": lv("dev.credit_months"), "log": list(h["dev_log"])}

    def _bank_paper_room(self, sim) -> float:
        L = sim.ledger
        D = -L.p("bank", "deposits")
        return L.p("bank", "reserves") - float(sim.L("bank.crr")) * D - 0.5 * float(sim.L("bank.reserve_buffer")) * D

    def _credit(self, sim) -> None:
        s, cal, h, m, L = sim.state, sim.state.cal, sim.state.hist, sim.m, sim.ledger
        loans = L.p("bank", "loans")
        D = -L.p("bank", "deposits")
        B = L.p("bank", "gov_debt_dom")
        crr, slr, car = float(sim.L("bank.crr")), float(sim.L("bank.slr")), float(sim.L("bank.car_min"))
        eq = L.pos[II["bank"]].sum() + s.bank_nonfin
        npl = s.sc["npl"]
        Lcar = eq / car * (1.0 - float(sim.L("credit.phi_npl")) * npl)
        Lliq = max(0.0, (1.0 - crr - slr) * D - max(0.0, B - slr * D) + float(sim.L("credit.refinance")))
        term = bool(cal.get("cap_on")) and float(sim.L("credit.term.on")) > 0.0          # V3-269: term credit (capital_core.term)
        if term:
            rx = float(sim.L("rbk.export_rediscount"))
            if rx > 0.0:                                                                # the export-bill rediscount adds to the banks' liquidity, x last month's exports of sectors 6-7
                Lliq += rx * float(np.asarray(h.get("X_prev", np.zeros(13)), float)[6:8].sum())
            h["X_prev"] = np.asarray(m.get("X_s", np.zeros(13)), float).copy()
            Lt = np.asarray(h.get("L_term", np.zeros(13)), float)
            repay = Lt / max(float(sim.L("credit.term.months")), 1.0)
            dLt = np.asarray(h.get("term_dL", np.zeros(13)), float) if m.get("I_term", 0.0) > 0.0 else np.zeros(13)
            h.pop("term_dL", None)
            Lt = Lt + dLt - repay
            h["L_term"] = Lt
            dterm = float(dLt.sum() - repay.sum())
            if dterm != 0.0:
                L.loan("bank", "firm", dterm)                                           # new term loans less the month's amortisation
            Lterm_tot = float(Lt.sum())
        Lmax = min(Lcar, Lliq)
        if float(sim.L("credit.rbi1960.on")) > 0.0:                                  # V3-279 (Neon G3): no capital rule in 1960s India; liquidity (CRR, SLR, a cash buffer) and the RBI's credit-deposit norm bind
            Lliq = max(0.0, Lliq - float(sim.L("bank.cash_buf")) * D)
            Lcdr = float(sim.L("bank.cdr_max")) * D * (1.0 - float(sim.L("credit.phi_npl")) * npl) + float(sim.L("credit.refinance"))
            Lmax = min(Lliq, Lcdr)
            m["Lcdr"] = Lcdr
        rL = m.get("r_L", s.sc["lending_rate"])
        eps = float(sim.L("credit.rate_elast"))
        out_now = float(m["out"].sum() - m["out"][11])
        h["out_ema"] = h["out_ema"] + (out_now - h["out_ema"]) / 12.0 if "out_ema" in h else cal["out_exc0"]
        out_exc = h["out_ema"]
        Ld = cal["wc_share"] * out_exc * (max(rL, 1e-4) / s.sc["lending_rate"]) ** (-eps)
        gapdem = max(0.0, cal["firm_dep_min"] - L.p("firm", "deposits"))
        Ld += gapdem
        if term:                                                                        # working capital keeps first claim on the room; the term stock is not pulled back to Ld
            loans = L.p("bank", "loans") - Lterm_tot
        Lstar = min(Ld, Lmax)
        psi = float(sim.L("credit.speed"))
        Lnew = loans + psi * (Lstar - loans)
        dl = Lnew - loans
        # an overdraft top-up when the month's flows leave the firms short of deposits
        short = max(0.0, -L.p("firm", "deposits") + 0.0)
        if short > 0 and Lnew + short <= Lmax * 1.05:
            dl += short
        if dl != 0.0:
            L.loan("bank", "firm", dl)
        fill = (loans + dl) / max(Ld, 1e-9)
        tight = Ld / max(Lmax, 1e-9)
        if term and float(sim.L("credit.tight_term.on")) > 0.0:                         # V3-282: the term-loan stock uses the same limit, so it counts in the tightness that prices credit
            tight = (Ld + Lterm_tot) / max(Lmax, 1e-9)
        h["credit_room"] = max(0.0, Lmax - (loans + dl))                       # V3-96: the room the firms' investment may borrow into next month
        if term:                                                                        # next month's term-credit room: a share of the free room, the amortisation rolled over, and the DFI window
            h["term_avail"] = (max(0.0, float(sim.L("credit.term.phi")) * (Lmax - (loans + dl) - Lterm_tot)) + float(repay.sum())
                               + float(sim.L("credit.dfi.lakh_pa")) / 12.0)
            h["credit_room"] = max(0.0, h["credit_room"] - Lterm_tot)
            m["credit_term_post"] = {"L_term": Lterm_tot, "dL": float(dLt.sum()), "repay": float(repay.sum()), "avail_next": h["term_avail"]}
        m["credit"] = {"Ld": Ld, "Lcar": Lcar, "Lliq": Lliq, "Lmax": Lmax, "loans": loans + dl + (Lterm_tot if term else 0.0), "fill": fill, "tight": tight}
        br = m["bank_rate"]
        r_eff = br + cal["s0"] + float(sim.L("credit.s_tight")) * max(0.0, tight - float(sim.L("credit.tight_knee"))) + float(sim.L("credit.s_npl")) * npl      # Neon round 1: r_eff = r_base + nu max(0, L/Lmax - knee)
        if float(sim.L("credit.slack.on")) > 0.0:                                                    # V3-281: banks with idle liquidity cut the spread to find borrowers (lagged)
            tgt = float(sim.L("credit.s_slack")) * max(0.0, float(sim.L("credit.slack_knee")) - tight)
            h["slack_adj"] = h.get("slack_adj", 0.0) + (tgt - h.get("slack_adj", 0.0)) / max(float(sim.L("credit.slack_lag")), 1.0)
            r_eff = max(br + float(sim.L("credit.spread_min")), r_eff - h["slack_adj"])
        ceil = float(sim.L("credit.rate_ceiling"))                                                   # V3-52: the RBI advance-rate ceiling (0 = none)
        m["r_L_next"] = min(r_eff, ceil) if ceil > 0.0 else r_eff
        m["r_L"] = m["r_L_next"]
        m["credit"]["r_uncapped"], m["credit"]["ceiling"], m["credit"]["rate_binds"] = r_eff, ceil, float(ceil > 0.0 and r_eff > ceil)
        s.sc["lending_rate"] = s.sc["lending_rate"] if sim.state.label == "1961-12" else s.sc["lending_rate"]
        # capital: retained profit of the month
        m["bank_capital"] = float(L.pos[II["bank"]].sum() + s.bank_nonfin)

    def _notes(self, sim) -> None:
        """Hold the notes share of each private holder's money at its cutover value (the treasury handles notes on the ration flows in the legacy)."""
        cal, L = sim.state.cal, sim.ledger
        for who in (("firm",) if sim.portfolio.active(sim) else ("hh", "firm")):          # V3-233: with the portfolio core the households' notes and deposits are set there
            cur, dep = L.p(who, "currency"), L.p(who, "deposits")
            want = cal["cur_share"][who] * (cur + dep)
            d = want - cur
            if abs(d) > 1e-12:
                L.to_currency(who, d)

    def _reserves(self, sim) -> None:
        """Open-market operations hold the banks' reserves at the cutover ratio of deposits (V3-19): the RBK buys paper from the banks when reserves are short
        and sells paper back when they are in excess (limited by its own holdings)."""
        cal, L, m = sim.state.cal, sim.ledger, sim.m
        D = -L.p("bank", "deposits")
        want = float(sim.L("rbk.reserve_target_mult")) * cal["res_ratio0"] * D
        zeta = float(sim.L("rer.zeta"))                                  # V3-56: sterilisation (off by default): the RBK absorbs zeta of the reserve inflows by selling paper
        if zeta > 0.0:
            h = sim.state.hist
            h["ster"] = min(h.get("ster", 0.0) + zeta * max(0.0, h.get("bop_dR_prev", 0.0)), float(sim.L("rer.ster_cap_gdp")) * 12.0 * float(m.get("gdp", 0.0)))
            want = max(0.0, want - h["ster"])
        d = want - L.p("bank", "reserves")           # >0: the RBK buys paper from the banks
        if d > 0:
            d = min(d, L.p("bank", "gov_debt_dom"))
            if float(sim.L("bank.slr_enforce.on")) > 0.0:                         # V3-282: the RBK does not buy the banks' paper below the SLR (the shortfall stays an overdraft, and the credit limit binds)
                d = max(0.0, min(d, L.p("bank", "gov_debt_dom") - float(sim.L("bank.slr")) * D))
            L.pay("rbk", "bank", d, cash=False)
            L._add("bank", "gov_debt_dom", -d); L._add("rbk", "gov_debt_dom", d)
        elif d < 0:
            d = -min(-d, L.p("rbk", "gov_debt_dom"))
            L.pay("bank", "rbk", -d, cash=False)
            L._add("bank", "gov_debt_dom", -d); L._add("rbk", "gov_debt_dom", d)
        m["omo"] = d

    def _cover_rule(self, sim) -> None:
        """The peg rule (Gemini part 4): cover under the trigger raises the bank rate +100 bp a quarter (to +300) and cuts consumer licences 10% (to 40%);
        under 2.5 months a halt for the user. Cover = reserves over the mean imports of the last 3 months (the legacy window)."""
        s, h, m, L = sim.state, sim.state.hist, sim.m, sim.ledger
        imp = float(m["M_g"].sum()) + m["M_other_firm"] + m["rice_imp_val_row"] - m.get("rice_aid_val", 0.0) + m["hh_direct_import"] + m["M_gov"]      # V3-50: the India leg is settled in rupee trade and is not a draw on the reserve cover
        h["imports_hist"].append(imp)
        m["imports_total"] = imp
        m["cover"] = L.fx_reserves() / max(np.mean(h["imports_hist"][-3:]), 1e-9)          # reported as the rbk engine does: a 3-month window
        cover = L.fx_reserves() / max(np.mean(h["imports_hist"][-12:]), 1e-9)               # the rule's window is a year (A-RB-2 of the legacy policy)
        m["cover12"] = cover
        thr = float(sim.L("rbk.cover_trigger"))
        mo = int(s.label[5:7])
        if mo in (3, 6, 9, 12) and float(sim.L("fx.cover.smooth.on")) > 0.0:                  # V3-251: a smooth band instead of the hard trigger
            band = max(float(sim.L("rbk.cover_band")), 1e-9)
            sev = min(1.0, max(0.0, (thr - cover) / band))                                    # 0 at the trigger, 1 a band below it
            tgt = float(sim.L("rbk.lic_max")) * sev
            stp = float(sim.L("rbk.lic_step"))
            h["lic"] = h["lic"] + min(max(tgt - h["lic"], -stp), stp)                          # moves toward its target by at most a step a quarter, up or down (no release margin: the target is continuous in cover)
            if float(sim.L("rbk.cover_rate_steps")) > 0:
                rt = float(sim.L("rbk.rate_max")) * sev
                rs = float(sim.L("rbk.rate_step"))
                h["bank_rate_add"] = h["bank_rate_add"] + min(max(rt - h["bank_rate_add"], -rs), rs)
        elif mo in (3, 6, 9, 12):
            if cover < thr:
                h["lic"] = min(float(sim.L("rbk.lic_max")), h["lic"] + float(sim.L("rbk.lic_step")))
                if float(sim.L("rbk.cover_rate_steps")) > 0:                  # V3-58: 0 leaves the Bank Rate to its dated lever (the licence cuts still act)
                    h["bank_rate_add"] = min(float(sim.L("rbk.rate_max")), h["bank_rate_add"] + float(sim.L("rbk.rate_step")))
            elif cover > thr + float(sim.L("rbk.cover_release")):
                h["lic"] = max(0.0, h["lic"] - float(sim.L("rbk.lic_step")))
                h["bank_rate_add"] = max(0.0, h["bank_rate_add"] - float(sim.L("rbk.rate_step")))
        m["lic"] = h["lic"]
        m["halt"] = "devaluation" if cover < float(sim.L("rbk.cover_halt")) else None
        self._devalue(sim, cover)
        if int(float(sim.L("fx.regime"))) == 1:                       # float: E moves with the unmanaged BoP and the cover target term
            M = max(np.mean(h["imports_hist"][-12:]), 1e-9)
            dln = -float(sim.L("fx.float_gamma")) * (m["bop_dR"] / M) + float(sim.L("fx.cover_gamma")) * (float(sim.L("fx.cover_target")) - cover)
            h["E_float"] *= float(np.exp(np.clip(dln, -float(sim.L("fx.float_cap")), float(sim.L("fx.float_cap")))))

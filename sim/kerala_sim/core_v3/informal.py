"""informal_credit_core (V3-53, Neon round 2 section 4b): an INF sector on the signed balance sheet. Rows: chitty subscriptions (an asset of households, a liability of
INF), informal loans (a liability of households, an asset of INF), INF deposits in banks, INF net worth (an equity claim of the moneylender households on INF).
INF is a sub-sector of households as far as the cells go: the cells' money is the households' plus INF's deposits (check HH-3), so payments between the two do not
move the cells; the cells carry no debt. Formal household debt is the cutover coop stock, held constant.
Monthly, after the finance post: (1) interest on informal loans hh -> INF at r_inf = min(cap, Bank Rate + s + kd d + kg rationed share); (2) the chitty return INF -> hh;
(3) the owners' payout; (4) default as a revaluation of loans and net worth (a negative net worth haircuts chitty subscriptions, and gamma_cont of the haircut runs from
deposits into notes: off by default); (5) formalisation: chitty -> bank deposits at [lam_br dphi + lam_r (r_dep - r_ch)/12] Dch, dphi from the dated branch-reach growth;
(6) residual lending: demand = (cutover debt x income index x rate effect) less formal debt, moved to at a speed and limited to psi of INF's deposits."""
from __future__ import annotations

import numpy as np


def _logit(p: float) -> float:
    return float(np.log(p / (1.0 - p)))


class InformalCredit:
    name = "informal_credit_core"

    def calibrate(self, sim) -> None:
        s, cal, h, L = sim.state, sim.state.cal, sim.state.hist, sim.ledger
        F = -L.p("hh", "loans")                                              # the formal household debt (coop loans)
        share = float(sim.L("inf.share0"))
        L0 = share / (1.0 - share) * F                                       # informal share of household debt at the cutover (AIRDIS 1961-62: about 80 percent)
        Dch = float(sim.L("inf.chitty_ratio")) * L0
        NW = L0 - Dch
        L._add("hh", "inf_loans", -L0); L._add("inf", "inf_loans", L0)
        L._add("hh", "chitty", Dch); L._add("inf", "chitty", -Dch)
        L._add("hh", "equity", NW); L._add("inf", "equity", -NW)
        cal["inf"] = {"F": F, "L0": L0, "T0": L0 + F, "Dch0": Dch, "NW0": NW, "r0": float(cal["bank_rate0"]) + float(sim.L("inf.s_inf")) + float(sim.L("inf.kappa_d")) * float(sim.L("inf.d0"))}
        cal["inf"]["dsr0"] = cal["inf"]["r0"] * L0 / (12.0 * float(s.cells.gross.sum()))
        h["inf_phi"] = 1.0
        h["inf_y_ema"] = float(s.cells.gross.sum())
        h["inf_ag_ring"] = []
        h["inf_r"] = cal["inf"]["r0"]
        h["inf_d"] = float(sim.L("inf.d0"))

    def step(self, sim) -> None:
        if float(sim.L("inf.on")) <= 0:
            return
        s, cal, h, m, L = sim.state, sim.state.cal, sim.state.hist, sim.m, sim.ledger
        c = cal["inf"]
        lv = lambda k: float(sim.L(k))
        y = float(s.cells.gross.sum())
        h["inf_y_ema"] += (y - h["inf_y_ema"]) / 12.0
        idx = h["inf_y_ema"] / float(cal["gross0"].sum())
        Dch = -L.p("inf", "chitty")
        Lo = L.p("inf", "inf_loans")
        NW, Dinf = -L.p("inf", "equity"), L.p("inf", "deposits")
        r_dep, r_ch = float(m["r_dep"]), lv("inf.r_chitty")
        # ---- rate of the month (from the stocks at its start)
        r_inf = min(lv("inf.r_cap"), float(m["bank_rate"]) + lv("inf.s_inf") + lv("inf.kappa_d") * h["inf_d"] + lv("inf.kappa_gap") * h.get("inf_gapshare", 0.0))
        h["inf_r"] = r_inf
        # ---- (1)-(3) current flows: interest, chitty return, owners' payout
        i_in = r_inf / 12.0 * Lo
        i_ch = r_ch / 12.0 * Dch
        L.flow("interest:informal", "hh", "inf", i_in, cash=False)
        L.flow("interest:chitty", "inf", "hh", i_ch, cash=False)
        pay_out = lv("inf.payout") * max(0.0, i_in - i_ch)
        L.flow("dividend:inf", "inf", "hh", pay_out, cash=False)
        # ---- (4) default: a revaluation of loans and of net worth
        ag = float(m["out"][:2].sum())
        ring = h["inf_ag_ring"]; ring.append(ag)
        dag = float(ag / ring[-13] - 1.0) if len(ring) >= 13 else 0.0
        dsr = r_inf * Lo / (12.0 * h["inf_y_ema"])
        d_ann = 1.0 / (1.0 + np.exp(-(_logit(lv("inf.d0")) + lv("inf.a_dsr") * (dsr - c["dsr0"]) - lv("inf.a_ag") * dag))) + lv("inf.default_shock")
        d_ann = float(np.clip(d_ann, 0.0, 1.0))
        h["inf_d"] = d_ann
        w = min(d_ann / 12.0 * Lo, Lo)
        L._add("inf", "inf_loans", -w); L._add("hh", "inf_loans", w)
        L._add("inf", "equity", w); L._add("hh", "equity", -w)             # NW falls (the owners' claim, a liability of INF, is written down)
        NW = -L.p("inf", "equity")
        hair = 0.0
        if NW < 0.0:                                                       # insolvent: the chitty subscribers take the loss
            hair = min(-NW, Dch)
            L._add("inf", "chitty", hair); L._add("hh", "chitty", -hair)
            L._add("inf", "equity", -hair); L._add("hh", "equity", hair)
            run = min(lv("inf.gamma_cont") * hair, max(0.0, L.p("hh", "deposits")))
            if run > 0.0:
                L.to_currency("hh", run)                                   # a run on the (small) banks: deposits into notes; the RBK refills reserves by open-market operations
        Dch = -L.p("inf", "chitty"); Lo = L.p("inf", "inf_loans")
        # ---- (5) formalisation and new subscriptions
        h["inf_phi"] *= 1.0 + lv("inf.reach_growth") / 12.0
        dphi = lv("inf.reach_growth") / 12.0
        g = float(np.log(max(idx, 1e-9) / h.get("inf_idx_prev", 1.0)))
        h["inf_idx_prev"] = max(idx, 1e-9)
        sub = max(0.0, Dch * g)                                            # chitty subscriptions grow with nominal household income
        form = float(np.clip(lv("inf.lambda_br") * dphi + lv("inf.lambda_r") * (r_dep - r_ch) / 12.0, -0.02, 0.2)) * Dch
        Dinf = L.p("inf", "deposits")
        form = min(form, Dinf + sub)
        net_ch = sub - form
        if sim.portfolio.active(sim):                                      # V3-233: the households' portfolio moved the chitty to its target in finance.post; no flow here
            net_ch, form = 0.0, -float(h["port"]["flows"]["C"])
        if abs(net_ch) > 0.0:
            L.pay("hh", "inf", net_ch, cash=False)
            L._add("hh", "chitty", net_ch); L._add("inf", "chitty", -net_ch)
        # ---- (6) residual lending
        rr = max(r_inf, 1e-4) / c["r0"]
        F = -L.p("hh", "loans")
        demand = c["T0"] * idx ** lv("inf.demand_elast") * rr ** (-lv("inf.rate_elast"))
        Lstar = max(0.0, demand - F)
        want = lv("inf.speed") * (Lstar - Lo)
        Dinf = L.p("inf", "deposits")
        dL = min(want, lv("inf.psi") * max(0.0, Dinf)) if want > 0 else want
        if dL != 0.0:
            L.pay("inf", "hh", dL, cash=False)
            L._add("inf", "inf_loans", dL); L._add("hh", "inf_loans", -dL)
        Lo = L.p("inf", "inf_loans")
        h["inf_gapshare"] = float(max(0.0, Lstar - Lo) / max(Lstar, 1e-9)) if Lstar > 0 else 0.0
        m["inf"] = {"L": Lo, "F": F, "share": Lo / max(Lo + F, 1e-9), "r": r_inf, "d": d_ann, "dsr": dsr, "Dch": -L.p("inf", "chitty"), "NW": -L.p("inf", "equity"), "Dinf": L.p("inf", "deposits"),
                    "writeoff": w, "haircut": hair, "form": form, "newloan": dL, "Lstar": Lstar, "gap": h["inf_gapshare"], "phi": h["inf_phi"]}

"""portfolio_core (V3-233 on, banking stage F1; collab/core-v3/BANKING-F1.md): the households' money portfolio. Assets: notes N, gold G (a real memo stock outside the
ledger), chitty C, bank deposits D, small savings P (a government liability, new instrument `small_sav`). Shares s_a move toward a softmax target (notes the numeraire)
at lambda_p a month; the attractiveness terms are the real deposit rate, bank-branch density, trust in the banks, remittances, the real chitty and small-savings rates
and expected inflation (for gold). Every alpha is set so the cutover shares are reproduced exactly. Replaces finance._notes for households (the firms keep the fixed
share) and informal step 5's formalisation.
Hooks: `pre` (after finance.pre: the interest on small savings, as a post to the households and into their cell income), `step` (inside finance.post in place of
_notes for households: trust and failures, shares, then the ledger moves; before the open-market rule), informal.step (the chitty move is made here instead of `form`).
Cells: the cells' money is not changed (HH-3); every ledger change to the households' money that the cells do not echo (small savings, gold, write-offs, the
deposit insurance payment) is added to the constant memo gap sc['hh_money_gap']."""
from __future__ import annotations

import numpy as np

ASSETS = ("N", "G", "C", "D", "P")


class Portfolio:
    name = "portfolio_core"

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def active(sim) -> bool:
        return bool(sim.state.cal.get("port", {}).get("active", False))

    @staticmethod
    def _money(L) -> float:
        """The households' money as HH-3 sees it: notes and deposits of the households and of INF (moneylenders are households)."""
        return L.p("hh", "currency") + L.p("hh", "deposits") + L.p("inf", "deposits") + L.p("inf", "currency")

    # ------------------------------------------------------------------ calibration (after finance and informal)
    def calibrate(self, sim) -> None:
        s, cal, L = sim.state, sim.state.cal, sim.ledger
        lv = lambda k: float(sim.L(k))
        on = lv("bank.port.on") > 0.0
        cal["port"] = {"active": on}
        if not on:
            return
        h = s.hist
        c = cal["port"]
        ss_on, gold_on, inf_on = lv("bank.port.ss.on") > 0.0, lv("bank.port.gold.on") > 0.0, lv("inf.on") > 0.0
        c.update(ss_on=ss_on, gold_on=gold_on, inf_on=inf_on)
        theta = lv("bank.port.theta_c")
        # ---- INF holds theta_c of its chitty liabilities as notes (relabelled out of the households' notes; HH-3 reads INF's notes as well)
        Dch0 = L.p("hh", "chitty")
        K0 = theta * Dch0 if inf_on else 0.0
        if K0 > 0.0:
            L._add("hh", "currency", -K0); L._add("inf", "currency", K0)
            L._add("hh", "equity", K0); L._add("inf", "equity", -K0)             # INF gains the notes as an asset; its owners (households) hold the matching equity claim, so no net worth moves
        # ---- small savings: a relabelling of households' deposits against the government's domestic debt held by the banks (every total unchanged)
        P0 = lv("bank.port.ss0_crore") * (1.0 + lv("bank.port.ss_sc_uplift")) * 100.0 if ss_on else 0.0
        P0 = min(P0, 0.9 * L.p("hh", "deposits"), L.p("bank", "gov_debt_dom"))
        if P0 > 0.0:
            L._add("hh", "deposits", -P0); L._add("hh", "small_sav", P0)
            L._add("bank", "deposits", P0); L._add("bank", "gov_debt_dom", -P0)
            L._add("gov", "gov_debt_dom", P0); L._add("gov", "small_sav", -P0)
            s.sc["hh_money_gap"] += P0                                           # the cells' money is unchanged while the ledger's falls
            cal["res_ratio0"] = L.p("bank", "reserves") / -L.p("bank", "deposits")   # V3-233: the cutover reserve ratio is re-read after the relabelling so the open-market rule moves nothing in month 1
        N0, D0, C0 = L.p("hh", "currency"), L.p("hh", "deposits"), L.p("hh", "chitty")
        # ---- gold: flow-neutral calibration (default) or the stock guess of 0.15 of annual GDP
        gdp_ann = 12.0 * float(cal["gdp0"])
        inc_ann = 12.0 * float(s.cells.gross.sum())
        if lv("bank.port.gold_calib") > 0.0:
            G0 = lv("bank.gold_flow0") * inc_ann / max(lv("bank.port.v_growth0"), 1e-6)
        else:
            G0 = lv("bank.port.gold0_gdp") * gdp_ann
        G0 = G0 if gold_on else 0.0
        V0 = N0 + G0 + C0 + D0 + P0
        sh = {"N": N0 / V0, "G": G0 / V0, "C": C0 / V0, "D": D0 / V0, "P": P0 / V0}
        c["act"] = {"N": True, "G": gold_on, "C": inf_on, "D": True, "P": ss_on}
        c["alpha"] = {a: (float(np.log(sh[a] / sh["N"])) if (c["act"][a] and sh[a] > 0.0) else -np.inf) for a in ASSETS}
        c["alpha"]["N"] = 0.0
        # ---- reference levels (the cutover values; every term is zero at the cutover)
        fc = cal["fin"]
        c["r_dep0"] = float(cal["bank_rate0"]) - fc["r_dep_spread"]
        c["r_p0"] = float(sim.L("bank.ss_rate", sim.cut))
        c["r_ch0"] = float(sim.L("inf.r_chitty", sim.cut))
        ch = h["cpi_hist"]
        ring = [float(x) for x in ch[-13:]] if len(ch) >= 13 else [float(ch[-1])] * 13
        pi0 = float(np.log(ring[-1] / ring[-13]))
        c["pi0"] = pi0
        c["rem0"] = float(cal["Rtot0"]) / float(cal["gross0"].sum())
        c["pop0"] = float(s.cells.persons.sum())
        c["off0"] = lv("bank.port.offices0")
        c["B0"] = c["off0"] / (c["pop0"] / 1e5)
        c["tau0"] = lv("bank.trust.tau0")
        # ---- state
        h["port"] = {"s": dict(sh), "G": G0, "pg": float(sim.L("bank.gold_price", sim.cut)), "pi_e": pi0, "tau": c["tau0"], "off": c["off0"], "cpi_ring": ring,
                     "V0": V0, "Vprev": V0, "flows": {a: 0.0 for a in ASSETS}}
        c["G0"], c["P0"], c["V0"], c["shares0"] = G0, P0, V0, dict(sh)

    # ------------------------------------------------------------------ the month's interest on small savings (a post, executed by finance.post)
    def pre(self, sim) -> None:
        if not self.active(sim):
            return
        m, L = sim.m, sim.ledger
        P = max(0.0, L.p("hh", "small_sav") - sim.state.hist.get("pf_stock", 0.0))
        i = float(sim.L("bank.ss_rate")) / 12.0 * P
        m["int_ss"] = i
        if i != 0.0:
            m["posts"].append(("interest:small_sav", "gov", "hh", i))

    # ------------------------------------------------------------------ attractiveness and targets
    def _targets(self, sim, h, c, m, B, rem) -> tuple[dict, dict]:
        lv = lambda k: float(sim.L(k))
        clip = lambda x: float(np.clip(x, -0.15, 0.20))
        pi_e, tau = h["pi_e"], h["tau"]
        dpi = pi_e - c["pi0"]
        lnB = float(np.log((B + lv("bank.port.b0")) / (c["B0"] + lv("bank.port.b0"))))
        u = {"N": 0.0}
        u["D"] = c["alpha"]["D"] + lv("bank.port.beta_rd") * clip((float(m["r_dep"]) - c["r_dep0"]) - dpi) + lv("bank.port.beta_b") * lnB \
            + lv("bank.port.beta_tau") * (tau - c["tau0"]) + lv("bank.port.beta_rem") * (rem - c["rem0"])
        u["P"] = c["alpha"]["P"] + lv("bank.port.beta_rp") * clip((lv("bank.ss_rate") - c["r_p0"]) - dpi)
        u["C"] = c["alpha"]["C"] + lv("bank.port.beta_rc") * clip((lv("inf.r_chitty") - c["r_ch0"]) - dpi) - lv("bank.port.gamma_bc") * lnB
        u["G"] = c["alpha"]["G"] + lv("bank.port.beta_pig") * dpi - lv("bank.port.beta_taug") * (tau - c["tau0"])
        free = [a for a in ASSETS if c["act"][a] and np.isfinite(c["alpha"][a])]
        fixed_share = 0.0
        if not c["inf_on"]:                                                   # chitty with INF off is frozen: it keeps its actual share, the rest share what is left
            free = [a for a in free if a != "C"]
            fixed_share = h["s"]["C"]
        z = np.array([u[a] for a in free]); z = np.exp(z - z.max()); z /= z.sum()
        tgt = {a: 0.0 for a in ASSETS}
        for a, v in zip(free, z):
            tgt[a] = float(v) * (1.0 - fixed_share)
        if not c["inf_on"]:
            tgt["C"] = fixed_share
        # ceilings: the deposit share, then the notes floor (transactions need notes) on liquid money
        dmax = lv("bank.port.d_ceiling")
        if tgt["D"] > dmax:
            ex = tgt["D"] - dmax; tgt["D"] = dmax
            oth = [a for a in free if a != "D"]
            tot = sum(tgt[a] for a in oth)
            for a in oth:
                tgt[a] += ex * tgt[a] / tot
        liq = tgt["N"] + tgt["D"] + tgt["C"] + tgt["P"]
        nmin = lv("bank.port.n_floor") * liq
        if tgt["N"] < nmin:
            need = nmin - tgt["N"]; tgt["N"] = nmin
            tgt["D"] = max(0.0, tgt["D"] - need)
        return u, tgt

    # ------------------------------------------------------------------ the month (called from finance.post in place of _notes for the households)
    def step(self, sim) -> None:
        s, cal, m, L = sim.state, sim.state.cal, sim.m, sim.ledger
        h, c = s.hist["port"], cal["port"]
        lv = lambda k: float(sim.L(k))
        money0 = self._money(L)
        S = h["s"]
        # ---- trust, failures and the deposit insurance
        fs, di = lv("bank.fail_share"), lv("bank.di_coverage")
        tau = h["tau"] + lv("bank.trust.k_ins") * di * (lv("bank.trust.tau_bar") - h["tau"]) + lv("bank.trust.k_calm") * (lv("bank.trust.tau_base") - h["tau"]) - lv("bank.trust.k_fail") * fs
        h["tau"] = float(np.clip(tau, 0.0, 1.0))
        wo = 0.0
        fire = fs > 0.0 and (fs != h.get("fs_prev", 0.0) or lv("bank.fail_hold") > 0.0)   # V3-267: a one-month pulse when the lever steps up; held values fail no further banks
        h["fs_prev"] = fs
        if fire:
            wo = min(fs * lv("bank.fail_loss") * L.p("hh", "deposits"), 0.9 * L.p("hh", "deposits"))
            cap = float(L.pos[4].sum() + s.bank_nonfin)
            L._add("hh", "deposits", -wo); L._add("bank", "deposits", wo)           # a write-off: a valuation change (I-3 reads it through nfa0), not a flow
            L.nfa0[0] -= wo; L.nfa0[4] += wo
            s.bank_nonfin -= wo + fs * max(0.0, cap)                                 # the failed banks' bad assets and their capital leave the system
            if di > 0.0 and wo > 0.0:
                L.flow("transfer:di", "gov", "hh", di * wo, cash=False)              # the insured part is paid by the government
        # ---- expected inflation, branch density, remittance share
        ring = h["cpi_ring"]; ring.append(float(m["cpi"]))
        pi = float(np.clip(np.log(ring[-1] / ring[-13]), -0.3, 0.6))
        h["pi_e"] = 0.85 * h["pi_e"] + 0.15 * pi
        del ring[:-13]
        h["off"] *= (1.0 + lv("bank.branch_growth")) ** (1.0 / 12.0)
        B = h["off"] / (float(s.cells.persons.sum()) / 1e5)
        rem = float(m["income_sources"][3]) / max(float(s.cells.gross.sum()), 1e-9)
        # ---- gold revaluation (a valuation change of a real memo stock) and wealth
        pg = lv("bank.gold_price")
        G = h["G"] * pg / h["pg"]; h["pg"] = pg
        N, D, C, P = L.p("hh", "currency"), L.p("hh", "deposits"), L.p("hh", "chitty"), max(0.0, L.p("hh", "small_sav") - s.hist.get("pf_stock", 0.0))
        V = N + G + C + D + P
        if not c["inf_on"]:
            S["C"] = C / V
        u, tgt = self._targets(sim, h, c, m, B, rem)
        lam = lv("bank.port.lambda")
        for a in ASSETS:
            S[a] += lam * (tgt[a] - S[a])
        tot = sum(S.values())
        for a in ASSETS:
            S[a] /= tot
        fl = {a: 0.0 for a in ASSETS}
        # ---- gold: net purchases are an import (the leaking share); sales stay inside the kingdom unless exports are allowed
        gold_out = 0.0
        if c["gold_on"]:
            want = S["G"] * V - G
            if want > 0.0:
                gold_out = lv("bank.gold_leak") * want
            elif lv("bank.gold_export") > 0.0:
                gold_out = want
            gold_out = min(gold_out, 0.5 * L.p("hh", "deposits"))
            if lv("ration.gold.on") > 0.0 and lv("ration.on") > 0.0 and gold_out > 0.0:                      # V3-252: gold cannot be bought with reserves below the floor (the realised shortfall guard)
                gold_out = min(gold_out, max(0.0, L.fx_reserves() - sim.finance.floor_abs(sim)))
            if gold_out != 0.0:
                L.flow("import:gold", "hh", "row", gold_out, cash=False)
                G += gold_out
            fl["G"] = gold_out
        # ---- chitty: moved to its target (INF's deposits and notes limit it), then small savings
        h["C_target"] = S["C"] * V
        fl["C"] = -self.move_chitty(sim) if c["inf_on"] else 0.0
        if c["ss_on"]:
            dP = S["P"] * V - P
            dP = max(dP, -P)
            if dP != 0.0:
                L.pay("hh", "gov", dP, cash=False)
                L._add("hh", "small_sav", dP); L._add("gov", "small_sav", -dP)
            fl["P"] = dP
        m["ss_collected"] = fl["P"]
        # ---- notes and deposits split what is left of the money, in the proportion of their state shares
        N, D = L.p("hh", "currency"), L.p("hh", "deposits")
        Fm = N + D
        n_star = Fm * S["N"] / max(S["N"] + S["D"], 1e-12)
        d = n_star - N
        if abs(d) > 1e-12:
            L.to_currency("hh", d)
        fl["N"], fl["D"] = d, -d
        h["G"] = G
        h["flows"] = fl
        h["wo"] = wo
        m["port_gold_out"] = gold_out
        s.hist["port_gold_out_prev"] = gold_out
        dm = self._money(L) - money0
        s.sc["hh_money_gap"] -= dm
        if wo > 0.0 and lv("bank.fail_cells") > 0.0:                               # V3-267: the uninsured loss also leaves the cells' deposits, so households cannot spend it
            loss = (1.0 - di) * wo
            dep = np.maximum(s.cells.deposits, 0.0)
            loss = min(loss, 0.9 * float(dep.sum()))
            s.cells.deposits = s.cells.deposits - loss * dep / max(float(dep.sum()), 1e-9)
            s.sc["hh_money_gap"] -= loss
        V1 = L.p("hh", "currency") + G + L.p("hh", "chitty") + L.p("hh", "deposits") + P
        gdp12 = 12.0 * float(m.get("gdp", 1.0))
        m["port"] = {"s": dict(S), "s_target": tgt, "s_actual": {"N": L.p("hh", "currency") / V1, "G": G / V1, "C": L.p("hh", "chitty") / V1, "D": L.p("hh", "deposits") / V1, "P": P / V1},
                     "V": V1, "tau": h["tau"], "B": B, "offices": h["off"], "pi_e": h["pi_e"], "pi": pi, "flows": fl, "gold_import": gold_out, "ss_collected": fl["P"],
                     "dep_gdp": -L.p("bank", "deposits") / gdp12, "hh_dep_gdp": L.p("hh", "deposits") / gdp12, "gold_stock": G, "small_sav": P, "writeoff": wo,
                     "real_dep_rate": float(m["r_dep"]) - h["pi_e"], "rem": rem}

    # ------------------------------------------------------------------ chitty
    def move_chitty(self, sim) -> float:
        """Move the households' chitty to its target. The funds hold theta_c of their liabilities as notes (INF's own notes, relabelled at the cutover), so the cash share
        released (or bought) changes bank liquidity; the rest is a transfer of INF's deposits, which limit it. Returns the amount of chitty turned into deposits
        (negative: new chitty)."""
        s, cal, L = sim.state, sim.state.cal, sim.ledger
        h = s.hist["port"]
        theta = float(sim.L("bank.port.theta_c"))
        C = -L.p("inf", "chitty")
        x = C - float(h["C_target"])                                      # > 0: chitty falls
        K = L.p("inf", "currency")
        if x > 0.0:
            room = (L.p("inf", "deposits") + K - theta * C) / max(1.0 - theta, 1e-9)
            x = max(0.0, min(x, room, C))
        if abs(x) <= 1e-12:
            return 0.0
        L._add("hh", "chitty", -x); L._add("inf", "chitty", x)
        tk = theta * (C - x)
        if x > 0.0:
            L.to_currency("inf", tk - K); L.pay("inf", "hh", x, cash=False)
        else:
            L.pay("inf", "hh", x, cash=False); L.to_currency("inf", tk - K)
        return x

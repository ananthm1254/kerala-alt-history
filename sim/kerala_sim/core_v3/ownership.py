"""ownership (V3-239 to V3-243): who owns the surplus of each of the 13 sectors, and what a change of owner does to the money that leaves the kingdom.
collab/core-v3/MALAYSIA-POLICIES.md, "Update (2026-11-23): foreign ownership for every sector".

Two foreign owners per sector, as shares of the sector's operating surplus: European (`own.foreign_share.<sector>`) and Indian from outside Kerala
(`own.india_share.<sector>`), the 1947 register carried to the 1961 cutover unchanged (V3-239). The mission share is treated as domestic.

Neutral by construction: the 1961 calibration of incomes and the balance of payments already contains the profit the foreign owners then took out, so the
cutover shares (the lever values at the cutover month) move no money. Only the change moves it, month by month:
    firm-side outflow  = own.payout x surplus x (share in force - cutover share + share sold to the state)    (> 0 leaves; < 0 stays: row to firm)
    state receipt      = own.payout x surplus x share sold to the state                                        (row to government: non-tax revenue)
A share raised by lever (a new foreign stake) sends its profit out; a share sold to Kerala domestic groups keeps its profit in the kingdom; a share sold to the
state brings that profit to the budget.
A sale (`own.sale`, a list of rows {sector, owner (eu or in), share (the fraction of the owner's share then in force), date, mult, buyer (domestic or state), months})
changes hands in the month `date`. The price is mult x the annual profit the share sent abroad (12 x payout x surplus x the share sold), paid to the seller in
foreign exchange in `months` equal instalments (`own.pay_months` by default): domestic groups pay from firm deposits, the state from the budget.
`own.cap` (dated, 1 = no cap) is a dilution rule like India's FERA 1973 band: foreign (European plus Indian) shares above it are sold to domestic groups at `own.cap_mult`.
New FDI (fdi.lakh_pa) adds to the foreign share of its sector by `own.fdi_sector`; its profit outflow stays the one fdi.repat x stock outflow (one outflow, not two),
reported by sector as a share of the sector's surplus."""
from __future__ import annotations

import numpy as np

from .state import SECTORS

OWNERS = ("eu", "in")
LEVER = {"eu": "own.foreign_share.", "in": "own.india_share."}
N = len(SECTORS)
PAE = SECTORS.index("public_admin_edu_health")


class Ownership:
    name = "ownership"

    def calibrate(self, sim) -> None:
        cut = sim.cut
        self.base = {o: np.array([float(sim.L(LEVER[o] + sec, cut)) for sec in SECTORS]) for o in OWNERS}
        sim.state.hist["own"] = {"dom": {o: np.zeros(N) for o in OWNERS}, "state": {o: np.zeros(N) for o in OWNERS}, "queue": [], "log": []}

    def active(self, sim) -> bool:
        return float(sim.L("own.on")) > 0

    def levers(self, sim) -> dict:
        return {o: np.array([float(sim.L(LEVER[o] + sec)) for sec in SECTORS]) for o in OWNERS}

    @staticmethod
    def split(lv: np.ndarray, st_sold: np.ndarray, dm_sold: np.ndarray):
        """State-held and domestic-held parts of what was sold, then the share still foreign."""
        st = np.minimum(st_sold, lv)
        dm = np.minimum(dm_sold, lv - st)
        return st, dm, lv - st - dm

    def pre(self, sim) -> None:
        """Called from finance.pre after the FDI lines: sets m["own_posts"] (the month's posts), m["own_row_net"] (net money abroad, for the ration allowance) and m["own"]."""
        s, m, h = sim.state, sim.m, sim.state.hist
        m["own_posts"], m["own_row_net"] = [], 0.0
        if not self.active(sim):
            return
        o = h["own"]
        lab = s.label
        payout, pay_months = float(sim.L("own.payout")), max(1, int(round(float(sim.L("own.pay_months")))))
        sur = np.maximum(np.asarray(s.sec.surplus, float), 0.0).copy()
        sur[PAE] = 0.0
        lv = self.levers(sim)
        sales = []
        for row in (sim.L("own.sale") or []):
            if str(row.get("date")) == lab:
                sales.append(dict(row, buyer=str(row.get("buyer", "domestic"))))
        cap = float(sim.L("own.cap"))
        if cap < 1.0:                                                            # the dilution rule: the excess is sold to domestic groups, pro rata over the owners
            eff = {k: self.split(lv[k], o["state"][k], o["dom"][k])[2] for k in OWNERS}
            for i in range(N):
                tot = eff["eu"][i] + eff["in"][i]
                if tot > cap + 1e-12:
                    for k in OWNERS:
                        if eff[k][i] > 0:
                            sales.append({"sector": SECTORS[i], "owner": k, "share": (tot - cap) / tot, "mult": float(sim.L("own.cap_mult")), "buyer": "domestic", "months": pay_months, "cap": True})
        sold_now = []
        for row in sales:
            i, k = SECTORS.index(row["sector"]), row["owner"]
            assert k in OWNERS, row
            eff_i = self.split(lv[k], o["state"][k], o["dom"][k])[2][i]
            amt = float(np.clip(float(row["share"]), 0.0, 1.0)) * eff_i
            if amt <= 0.0:
                continue
            price = float(row.get("mult", sim.L("own.price_mult"))) * 12.0 * payout * float(sur[i]) * amt
            bucket = o["state"] if row["buyer"] == "state" else o["dom"]
            bucket[k][i] += amt
            n = max(1, int(round(float(row.get("months", pay_months)))))
            o["queue"].append({"buyer": row["buyer"], "left": price, "each": price / n, "n": n, "sector": row["sector"], "owner": k})
            o["log"].append({"label": lab, "sector": row["sector"], "owner": k, "share": amt, "price": price, "buyer": row["buyer"]})
            sold_now.append((row["sector"], k, amt, price, row["buyer"]))
        # profit: the change against the cutover shares
        firm_net, state_in, sh_eff = {}, 0.0, {}
        for k in OWNERS:
            st, dm, eff = self.split(lv[k], o["state"][k], o["dom"][k])
            firm_net[k] = float(payout * (sur * (eff + st - self.base[k])).sum())
            state_in += float(payout * (sur * st).sum())
            sh_eff[k] = eff
        # instalments of the prices
        paid_dom = paid_state = 0.0
        keep = []
        for q in o["queue"]:
            a = min(q["each"], q["left"])
            q["left"] -= a
            if q["buyer"] == "state":
                paid_state += a
            else:
                paid_dom += a
            if q["left"] > 1e-9:
                keep.append(q)
        o["queue"] = keep
        P = m["own_posts"]
        if firm_net["eu"] != 0.0:
            P.append(("transfer:profit_abroad", "firm", "row", firm_net["eu"]))
        if firm_net["in"] != 0.0:
            P.append(("transfer:profit_india", "firm", "row", firm_net["in"]))
        if state_in != 0.0:
            P.append(("transfer:own_profit_state", "row", "gov", state_in))
        if paid_dom != 0.0:
            P.append(("transfer:own_sale", "firm", "row", paid_dom))
        if paid_state != 0.0:
            P.append(("transfer:own_sale", "gov", "row", paid_state))
        m["own_row_net"] = firm_net["eu"] + firm_net["in"] - state_in + paid_dom + paid_state
        # new FDI by sector: its profit (the fdi.repat outflow) over the sector's surplus, reported as a foreign share
        w = np.array(sim.L("own.fdi_sector"), float)
        fdi_p = float(m.get("fdi_repat", 0.0)) * w
        fdi_share = np.where(sur > 0, fdi_p / np.maximum(payout * sur, 1e-9), 0.0)
        if m.get("fdi_endo"):                                                    # V3-253 (closes V3-242): only completed foreign capital is owned; its profit is what fdi_core remits by sector
            fdi_p, fdi_share = np.asarray(m["fdi"]["rem_i"], float), np.asarray(m["fdi"]["omega"], float)
        m["own"] = {"profit_eu": firm_net["eu"], "profit_in": firm_net["in"], "state_receipt": state_in, "sale_paid_dom": paid_dom, "sale_paid_state": paid_state, "fdi_profit": float(fdi_p.sum()),
                    "row_net": m["own_row_net"] + float(m.get("fdi_repat", 0.0)), "eu_share": sh_eff["eu"].copy(), "in_share": sh_eff["in"].copy(), "fdi_share": fdi_share, "sales": sold_now}

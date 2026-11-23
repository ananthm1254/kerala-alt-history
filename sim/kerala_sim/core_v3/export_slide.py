"""export_slide (V3-249): the sliding-scale windfall export duty and the Commodity Stabilisation Fund (old World commodities engine, A-M50d, A-CM1, A-CM2).
For each priced channel c (rubber, pepper, tea; cashew and coconut oil by lever) the world price relative to the cutover wp_c is set against a base b_c (the mean of the
36 months before, or a fixed base by lever). With V_c the channel's export value (the sector's exports times its channel weight times wp_c over the sector's border price,
last month's value because the duty is fixed before the month's exports exist):
    wp_c > b_c : duty = rate_c x V_c x (1 - b_c / wp_c)       (half the price above the base, as the 1950 rule)
    wp_c < b_c for `release_after` months running : release = min(fund_c, rate_c x V_c x (b_c / wp_c - 1))
The duty is paid by the exporters to the government as `tax:windfall_duty`; the `reserve_share` of it goes into the fund (a financial reclassification of the government's deposits,
ledger instrument `fund`, 67.27 lakh at the cutover), the rest is ordinary revenue (the old engine sent it to the Development Fund, which v3 does not have: GUESS). A release is paid to
the growers through m["transfers"] before households read their income, and taken out of the fund. Off (export.slide.on 0): nothing is computed and the fund stays at its cutover balance."""
from __future__ import annotations

import pickle

import numpy as np

from .cuts import OUT, DEFAULT, cache

CH = ("rubber", "pepper", "tea", "cashew", "coconut_oil")
LEGACY = {"rubber": 0, "pepper": 1, "tea": 2}


def load_slide(cut: str = DEFAULT) -> dict:
    """The legacy fund by commodity, the below-base runs and the 36 months of prices before the cut relative to the cut month, cached from the approved World."""
    path = cache("slide", cut, OUT / "slide_1961-12.pkl")
    if not path.is_file():
        from .cuts import world as world_at
        from ..world import drivers
        from ..world.kits import commodity as cm
        w = world_at(cut)
        st = w.by_key["commodities"].state
        rel = {}
        for c in LEGACY:
            p0 = float(drivers.price(c, cut)[0])
            rel[c] = [float(drivers.price(c, cm._minus_months(cut, k))[0]) / p0 for k in range(35, -1, -1)]      # 36 months, oldest first, the last is the cut month (1.0)
        d = {"fund": {c: float(st["fund"].get(c, 0.0)) for c in LEGACY}, "below": {c: int(st["below_run"].get(c, 0)) for c in LEGACY}, "ring": rel}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(d, protocol=4))
    return pickle.loads(path.read_bytes())


class ExportSlide:
    name = "export_slide"

    def calibrate(self, sim) -> None:
        d = load_slide(sim.cut)
        self.fund = np.zeros(5)
        self.below = np.zeros(5)
        self.ring = [[1.0] * 36 for _ in range(5)]
        for c, i in LEGACY.items():
            self.fund[i] = d["fund"][c]; self.below[i] = d["below"][c]; self.ring[i] = list(d["ring"][c])
        led = float(sim.ledger.p("gov", "fund"))                                  # the ledger's balance is the account (the legacy channel balances differ from it by rounding)
        if self.fund.sum() > 0:
            self.fund = self.fund * (led / float(self.fund.sum()))
        self.fund0 = self.fund.copy()
        sim.state.hist["slide_X"] = np.asarray(sim.state.sec.export, float).copy()

    def step(self, sim) -> None:
        if float(sim.L("export.slide.on")) <= 0:
            return
        s, m, cal, h = sim.state, sim.m, sim.state.cal, sim.state.hist
        L = sim.L
        wp = np.asarray(cal["world_price"], float)
        idx = float(cal.get("import_world_idx", 1.0)) if float(L("export.slide.deflate")) > 0 else 1.0
        wr = wp / idx                                                              # the price against the world price level (Neon review: a structural fall is not a cycle)
        rate = np.asarray(L("export.slide.rate"), float)
        fixed = np.asarray(L("export.slide.base"), float)
        nb = int(L("export.slide.months"))
        after = int(L("export.slide.release_after"))
        X = h["slide_X"]
        val = np.zeros(5)                                                         # export value by channel, last month's exports, Rs lakh
        sectors = {"plantations": 1, "coconut_coir": 2, "cashew": 3}
        for g, w in cal["export_channel_w"].items():
            pg = float(w @ wp) + (1.0 - float(w.sum()))
            val += float(X[sectors[g]]) * (w * wp) / max(pg, 1e-9)
        base = np.array([float(np.mean(self.ring[i][-nb:])) if fixed[i] <= 0 else fixed[i] for i in range(5)])
        rel = wr / np.maximum(base, 1e-9)
        duty = np.where(rel > 1.0, rate * val * (1.0 - 1.0 / np.maximum(rel, 1e-9)), 0.0)
        self.below = np.where(rel < 1.0, self.below + 1, 0)
        want = np.where((rel < 1.0) & (self.below >= after), rate * val * (1.0 / np.maximum(rel, 1e-9) - 1.0), 0.0)
        rs = float(L("export.slide.reserve_share"))
        into = rs * duty
        rel_amt = np.minimum(want, self.fund + into)
        self.fund = self.fund + into - rel_amt
        for i in range(5):
            self.ring[i].append(float(wr[i]))
            del self.ring[i][0]
        d, r = float(duty.sum()), float(rel_amt.sum())
        m["transfers"] = m["transfers"] + r
        m["export_duty_eff"] = np.where(val > 0, duty / np.maximum(val, 1e-9), 0.0)      # the effective duty rate by channel (share of its export value), for the world-prices core to read instead of stacking its own
        m["slide"] = {"duty": d, "release": r, "to_fund": float(into.sum()), "fund": float(self.fund.sum()), "eff": m["export_duty_eff"].copy(), "rel": rel.copy(), "base": base, "value": val}
        m["slide_fund_move"] = float(into.sum()) - r
        m["slide_duty"] = d
        m["slide_revenue"] = d - float(into.sum())

    def after(self, sim) -> None:
        """End of month (after settle): this month's exports are next month's base for the duty."""
        if float(sim.L("export.slide.on")) > 0:
            sim.state.hist["slide_X"] = np.asarray(sim.m["X_s"], float).copy()

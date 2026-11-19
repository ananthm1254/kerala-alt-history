"""D1 distribution (sim/design/D34-distribution.md), first cut: links off by default, levers, the opening offtake (A-DB-14), uptake, the
storage rule's seasonal index and the lean-season rise."""
import numpy as np
import pytest

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import distribution as db


class _W:
    def __init__(self, stock_months=2.5, harvest=(1.0,)):
        self.by_key, self.lag, self.out = {}, {}, {}
        self.stock_months, self.harvest, self.i = stock_months, harvest, 0

    def get(self, key, who):
        if key == "agriculture.food":
            return {"need_t": 150000.0, "harvest_t": 150000.0 * self.harvest[self.i % len(self.harvest)], "imports_t": 20000.0,
                    "stock_months": self.stock_months, "open_market_premium": 0.01}
        if key == "agriculture.ration":
            return {"economic_cost_rs_maund": 18.0, "issue_price": 18.0}
        if key == "population.total":
            return 1.5e7
        if key == "~econ.year":
            return {"gdp_crore": 677.0, "cpi": 1.16}
        raise KeyError(key)

    def put(self, key, value, who):
        self.out[key] = value


def _run(w, e, n):
    for k in range(n):
        w.i = k
        e.step(w, Tick(year=1959 + k // 12, month=k % 12 + 1), [], np.random.default_rng(1))


def test_links_off_by_default_and_levers():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()
    for name, v in db.base()["links"].items():
        assert int(v["live_from"]) == 9999 and not db.live(None, name, "2020-01")
    assert t.has("distribution.pds.hh_per_shop")


def test_opening_offtake_is_six_tenths_of_need():
    w, e = _W(), db.Distribution()
    _run(w, e, 1)
    assert w.out["distribution.pds"]["offtake_share"] == pytest.approx(0.60, rel=1e-6)
    assert w.out["distribution.pds"]["uptake"] == pytest.approx(0.90, rel=1e-6)


def test_uptake_rises_with_the_price_gap():
    p = db.base()
    assert db.uptake(p, 0.0, 0.2, 1.0, 1.0) > db.uptake(p, 0.0, 0.0, 1.0, 1.0) > db.uptake(p, 0.0, 0.0, 1.5, 1.0)


def test_a_bumper_harvest_lowers_the_lean_season_rise():
    season = (3.0, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 2.0, 0.2, 0.2, 0.2, 0.2)
    good, bad = _W(3.0, season), _W(0.5, season)          # stock above and below the floor
    e1, e2 = db.Distribution(), db.Distribution()
    _run(good, e1, 24)
    _run(bad, e2, 24)
    assert good.out["distribution.month"]["lean_season_rise_pct"] > 0
    assert bad.out["distribution.month"]["lean_season_rise_pct"] >= good.out["distribution.month"]["lean_season_rise_pct"]
    assert e1.st["carry"] >= 0


def test_the_seasonal_index_restarts_at_a_harvest():
    p, st = db.base(), {}
    db.seasonal(st, p, 0.0, 100.0, 2.5)
    db.seasonal(st, p, 0.0, 100.0, 2.5)
    assert st["carry"] == 2
    db.seasonal(st, p, 500.0, 100.0, 2.5)
    assert st["carry"] == 0

"""K2 abroad (sim/design/D35-migration.md), first cut: links off by default, levers, the kit's Gulf year, the opening against the legacy
remittance (A-K2-11), conservation of the stock, and the backtest's in-sample fit (tools/k2_gulf_backtest.py)."""
import numpy as np
import pytest

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import abroad as ab
from kerala_sim.world.kits import abroad as ka


class _Mig:
    stock = np.array([[110.0, 196.0]])
    remittances = np.array([11.5])


class _Econ:
    class model:
        mig = _Mig()


class _W:
    def __init__(self):
        self.by_key, self.lag, self.out = {"econ": _Econ()}, {}, {}

    def get(self, key, who):
        if key == "~econ.year":
            return {"cpi": 1.16, "gdp_crore": 677.0, "remit_gdp_pct": 1.8}
        if key == "population.total":
            return 1.5e7
        raise KeyError(key)

    def put(self, key, value, who):
        self.out[key] = value


def test_links_off_and_levers():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()
    for name, v in ab.base()["links"].items():
        assert int(v["live_from"]) == 9999 and not ab.live(None, name, "2020-01")
    assert t.has("abroad.access.gulf") and t.has("abroad.gulf.k0")


def test_gcc_employment_has_every_year():
    assert ka.gcc_employment(1960) > 0 and ka.gcc_employment(1990) > ka.gcc_employment(1970) and ka.gcc_employment(2030) > ka.gcc_employment(2019)


def test_gulf_access_zero_stops_departures():
    g = ab.base()["gulf"]
    assert ka.gulf_year(1000.0, 1980, g, access=0.0)["departures"] == 0.0
    assert ka.gulf_year(1000.0, 1980, g, access=1.0)["departures"] > 0.0


def test_opening_matches_the_legacy_remittance():
    w, e = _W(), ab.Abroad()
    e.st = e._open(w, ab.base())
    e.st["year"] = 1959
    e.st["flows"] = ab.year_flows(ab.base(), e.st["start"], 1959)
    e.st["end"] = dict(e.st["start"])                      # no movement: the opening month alone
    e.step(w, Tick(year=1959, month=1), [], None)
    assert w.out["abroad.month"]["remittance_lakh"] * 12 == pytest.approx(1150.0, rel=1e-4)
    assert w.out["abroad.month"]["stock"]["ceylon"] == pytest.approx(110000.0)


def test_stocks_follow_flows():
    p = ab.base()
    s = {d: float(p["opening"][d]) for d in ab.DESTS}
    f = ab.year_flows(p, s, 1960)
    for d in ab.DESTS:
        x = f[d]
        assert x["stock"] == pytest.approx(s[d] + x["departures"] - x["returns"] - x.get("deaths", 0.0), abs=1e-6)


def test_backtest_in_sample_fit():
    import importlib.util
    import pathlib
    spec = importlib.util.spec_from_file_location("bt", pathlib.Path(__file__).resolve().parents[1] / "tools" / "k2_gulf_backtest.py")
    bt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bt)
    e = bt.err(bt.run(dict(ab.base()["gulf"]), y1=1990), bt.FIT)
    assert all(abs(v) < 0.25 for v in e.values())

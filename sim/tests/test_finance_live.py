"""K3 finance links (sim/design/D30-finance-live.md): switches off by default; each reader reads only while its switch is live."""
import copy
from types import SimpleNamespace

import numpy as np
import pytest

from kerala_sim.world import fin_links as fl
from kerala_sim.world.engines import firms_agent as fa


def _world(lag, live=()):
    return SimpleNamespace(by_key={}, lag=lag, state={})


@pytest.fixture
def live_all(monkeypatch):
    b = copy.deepcopy(fl.base())
    for k, v in b.items():
        if isinstance(v, dict) and "live_from" in v:
            v["live_from"] = 1959
    monkeypatch.setattr(fl, "base", lambda: b)
    return b


def test_every_switch_is_off_by_default():
    for name, v in fl.base().items():
        assert int(v["live_from"]) == 9999, name
        assert not fl.live(None, name, "2020-01")


def test_levers_mirror_the_file():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()
    for name, v in fl.base().items():
        for k, x in v.items():
            assert t.has(f"finance_links.{name}.{k}"), (name, k)
            assert t.params[f"finance_links.{name}.{k}"].default == x


BANKS = {"sums": {"deposits": 10000.0, "loans": 7000.0, "bad": 700.0}, "failures_12m": []}


def test_shadow_readers_are_neutral():
    w = _world({"finance.banks": BANKS, "finance.companies": {"accounts": {"a": {"capex": 10.0, "built": 2.0}}}})
    assert fa.credit_premium(w, "1960-01") == 0.0
    assert fa.financed_share(w, "1960-01") == 1.0


def test_f2_premium(live_all):
    w = _world({"finance.banks": BANKS})
    p = live_all["F2"]
    want = p["k_ad"] * (0.7 - p["ad_ref"]) + p["k_bad"] * (0.1 - p["bad_ref"])
    assert fa.credit_premium(w, "1960-01") == pytest.approx(want)
    w2 = _world({"finance.banks": {**BANKS, "failures_12m": [{"division": "cochin"}]}})
    assert fa.credit_premium(w2, "1960-01") == pytest.approx(want + p["failure_add"])


def test_f3_financed_share_floored(live_all):
    w = _world({"finance.companies": {"accounts": {"a": {"capex": 10.0, "built": 8.0}, "b": {"capex": 10.0, "built": 10.0}}}})
    assert fa.financed_share(w, "1960-01") == pytest.approx(0.9)
    w = _world({"finance.companies": {"accounts": {"a": {"capex": 10.0, "built": 1.0}}}})
    assert fa.financed_share(w, "1960-01") == live_all["F3"]["floor"]


def test_f4_informal_credit_sums_to_zero_inside_households(live_all):
    from kerala_sim.world.engines.households import Households
    h = Households.__new__(Households)
    h.cfg = {"division_order": ["a"]}
    h.dep = None
    h.fin_hist = [{"label": "1959-12", "debt": [10.0] * 6, "net_worth": [100.0] * 6, "interest": 0.0, "shares": {"bank": 0.0}},
                  {"label": "1960-12", "debt": [22.0] * 6, "net_worth": [100.0] * 6, "interest": 0.0, "shares": {"bank": 0.0}}]
    w = _world({})
    shape = (1, 1, 1, 6)
    out = h._fin_flows(w, SimpleNamespace(label="1961-01"), np.ones(6), shape)
    assert out["cons_add"].sum() == pytest.approx(6.0)        # 72 of new debt a year, a twelfth a month
    assert out["sav_add"].sum() == pytest.approx(0.0)         # all informal: the owner class lends it
    assert out["posts"] == []


def test_f8_hurts():
    from kerala_sim.politics.sentiment import fin_hurts
    st = SimpleNamespace(X=np.zeros((3, 5, 6, 2, 4)), E=SimpleNamespace(div=np.array([0, 1, 2])))
    h = fin_hurts(st, {"fail": [0.1, 0, 0, 0], "debt_to_assets": [0.0, 0.15, 0, 0, 0, 0], "k_fail": 0.5, "k_debt": 1.0, "debt_ref": 0.05})
    assert h[0, 0, 0, 0] == pytest.approx(0.05) and h[1, 0, 0, 0] == 0.0
    assert h[1, 0, 1, 0] == pytest.approx(0.10)

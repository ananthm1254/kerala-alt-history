"""Price formation (V3-45): flex-price rice with the Food Zone wedge, cost-push non-tradables, EMA wages, geometric CPI; invariants hold."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def run(**lv):
    L = Levers.load()
    for k, v in lv.items():
        L.set(k.replace("__", "."), v, "1961-12")
    sim = build(levers=L)
    return sim, sim.run(60)


@pytest.fixture(scope="module")
def base():
    return run()


def test_invariants_hold(base):
    _, h = base
    for r in h:
        for k in ("I-1", "I-2", "I-3", "I-4"):
            assert abs(r["checks"][k]) < 1e-9
        if "I-6" in r["checks"]:
            assert abs(r["checks"]["I-6"]) < 1e-9


def test_food_zone_wedge_raises_the_rice_price(base):
    sim0, _ = base
    sim1 = build(); sim1.levers.t["foodp.tau_fz"]["changes"] = []; sim1.run(60)
    assert sim0.m["p"][0] > sim1.m["p"][0] * 1.01


def test_wages_follow_prices_through_the_ema(base):
    sim, h = base
    assert sim.state.hist["wi"] > 1.08 and sim.state.hist["pi_bar"] != 0.0


def test_non_tradable_costpush_reaches_prices(base):
    sim, _ = base
    off = Levers.load(); off.set("foodp.nt_costpush_weight", 0.0, "1961-12")
    s2 = build(levers=off); s2.run(60)
    assert sim.m["p"][8] != s2.m["p"][8]


def test_determinism():
    a, b = build().run(20), build().run(20)
    assert [r["cpi"] for r in a] == [r["cpi"] for r in b]

"""V3-57: interest-group clout is a steering weight on the government's bill choice only. groups.on = 0 changes nothing; at 1 the seat-based vote of the same bill is unchanged."""
import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

SALES_BILL = {"id": "sales_tax_1962", "title": "Kerala General Sales Tax (Amendment)", "introduce": "1962-01", "controversy": 0.2,
              "effects": [{"type": "set_param", "param": "tax.sales.rate", "value": 0.07}]}
LOST_BILL = {"id": "lost_1962", "title": "Kerala Contested Levy", "introduce": "1962-01", "controversy": 1.0, "shift": {"econ": -1.0, "land": 1.0},
             "effects": [{"type": "set_param", "param": "tax.sales.rate", "value": 0.20}]}


def mk(on, n=18, gov=False):
    L = Levers.load()
    if on:
        L.set("groups.on", 1, "1961-12")
    sim = build(levers=L, legislature=True, government=gov, politics=gov)
    if not gov:
        sim.legislature.introduce(SALES_BILL); sim.legislature.introduce(LOST_BILL)
    return sim, sim.run(n)


def test_switch_off_is_identical_and_on_leaves_the_vote_alone():
    a, ha = mk(False)
    b, hb = mk(True)
    assert [r["cpi"] for r in ha] == [r["cpi"] for r in hb] and [r["gdp"] for r in ha] == [r["gdp"] for r in hb]
    assert a.state.hist["leg_status"] == b.state.hist["leg_status"]
    assert {r["id"]: r["effects"][0]["state"] for r in a.legislature.register} == {r["id"]: r["effects"][0]["state"] for r in b.legislature.register}


def test_clout_is_a_distribution_that_moves_and_biases_the_agent():
    sim, h = mk(True, 24, gov=True)
    C = sim.state.hist["clout"]
    assert abs(C.sum() - 1.0) < 1e-12 and (C > 0).all() and np.ptp(C) > 1e-3
    bias = sim.groups.bias(sim)
    assert len(bias) > 5 and all(k.endswith(".") for k, _ in bias)
    off, ho = mk(False, 24, gov=True)
    assert "clout" not in off.m

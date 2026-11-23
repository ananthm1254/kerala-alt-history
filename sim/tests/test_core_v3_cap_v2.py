"""V3-268 (growth build B1, Neon F rank 1): the sector capital stock and capacity = A x M x K / (12 nu) (capital_core.py, cap.v2.on)."""
import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def _run(sets, n):
    lv = Levers.load()
    for k, v in sets.items():
        t = lv.t[k]; t["changes"] = []; t["value"] = v
    sim = build(seed=1962, levers=lv)
    out = []
    for _ in range(n):
        r = dict(sim.step()); r["Q"] = float(np.sum(sim.m["q"])); out.append(r)
    return sim, out


def test_off_path_publishes_nothing_and_on_is_neutral_in_1962():
    off, ro = _run({"cap.v2.on": 0, "credit.term.on": 0}, 12)
    assert "K" not in off.m and "cap" not in off.state.cal
    on, rn = _run({"cap.open_dl.on": 0}, 12)                                # the capital block alone (V3-276 adds spare-capacity trade on top of it)
    assert "K" in on.m and on.m["K"][11] == 0.0
    for a, b in zip(ro, rn):
        assert abs(b["gdp"] / a["gdp"] - 1.0) < 0.01                         # within 1 percent a month (largest 0.6 percent)


def test_a_bigger_plan_builds_more_capital_and_output():
    base, rb = _run({}, 48)
    big, rg = _run({"plan.scale": 1.5}, 48)
    assert big.m["K"].sum() > base.m["K"].sum()
    assert big.state.sec.cap.sum() > base.state.sec.cap.sum()                      # more capacity by 1965 (the output effect over 1962-71 is in the B6 growth tests)

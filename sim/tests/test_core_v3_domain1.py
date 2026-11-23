"""Domain 1 of the full rebuild: July tax step, rice allotment shock, demand-led unemployment, determinism (canon mode)."""
import numpy as np
import pytest

from kerala_sim.core_v3.tick import build


@pytest.fixture(scope="module")
def runs():
    a, b = build(), build()
    for x in (a, b):
        x.levers.set("payroll.on", 0, "1961-12")                              # V3-254: the July step is read against the old public wage path (the payroll core's lagged DA and slower hiring close part of the gap)
    return a, a.run(60), b.run(60)


def test_determinism(runs):
    _, h1, h2 = runs
    assert [r["gdp"] for r in h1] == [r["gdp"] for r in h2]
    assert [r["cpi"] for r in h1] == [r["cpi"] for r in h2]


def test_july_step_raises_rates(runs):
    sim, _, _ = runs
    assert sim.state.hist["tax_mult"] > 1.0                    # V3-231: the July step can now fall, so the multiplier no longer only ratchets up (it was > 1.1)


def test_deficit_is_policy_set(runs):
    sim, _, _ = runs
    fy = sim.state.hist["fy"]
    d = [sum(x[1] - x[0] for x in fy[12 * y:12 * y + 12]) / sum(x[2] for x in fy[12 * y:12 * y + 12]) for y in range(5)]
    assert max(d) < 0.045 and d[1] < d[0]


def test_allotment_cuts_ration(runs):
    from kerala_sim.core_v3.levers import Levers
    lv = Levers.load()
    lv.set("rice.allotment", 0.5, "1962-01")                   # a central allotment cut to half the cutover imports binds the ration
    cut = build(levers=lv)
    cut.run(10)
    assert cut.m["ration_frac"] < 0.95
    sim, h, _ = runs
    assert sim.m["ration_frac"] >= 0.99                         # with Hydrogen's central allotments (V3-46) the ration is met


def test_unemployment_follows_labour_demand(runs):
    _, h, _ = runs
    u = [100 * np.mean([r["unemployment"] for r in h[12 * y:12 * y + 12]]) for y in range(5)]
    assert all(6.0 < x < 12.0 for x in u), u              # NSS 8.8 percent (1960-61) and BES 9.0 (1965-66): the level, not the legacy rise (V3-47)

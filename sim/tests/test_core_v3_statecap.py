"""State capacity and implementation core (collab/core-v3/ROUND3-ENGINES.md section 2, V3-69): a reporter. 24 months with the legislature and
the government agent, statecap on and off."""
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state

N = 24


def lv(on=1, **dated):
    v = Levers.load()
    v.set("statecap.on", on, "1961-12")
    for k, (val, frm) in dated.items():
        v.set(k.replace("__", "."), val, frm)
    return v


@pytest.fixture(scope="module")
def runs():
    out = {}
    for on in (0, 1):
        sim = build(levers=lv(on), state=load_state(), legislature=True, government=True, politics=True)
        sc = []
        for _ in range(N):
            sim.step()
            sc.append(sim.m.get("statecap"))
        out[on] = (sim, sc)
    return out


def test_reporter_moves_nothing(runs):
    a, b = runs[0][0], runs[1][0]
    assert all(x["gdp"] == y["gdp"] and x["cpi"] == y["cpi"] and x["revenue"] == y["revenue"] for x, y in zip(a.history, b.history))
    assert runs[0][1][-1] is None and runs[1][1][-1] is not None


def test_baseline_levels(runs):
    sc = runs[1][1]
    assert abs(sc[0]["A"] - 0.55) < 1e-3 and abs(sc[-1]["A"] - 0.55) < 0.01       # nothing changed: capacity holds
    assert abs(sc[0]["pds_leak"] - 0.17) < 0.01 and 0.0 <= sc[-1]["K"] <= 1.0
    assert abs(sc[0]["plan_absorb"] - 1.0) < 1e-3


def test_coverage_by_class(runs):
    acts = runs[1][1][-1]["acts"]
    assert acts, "the government agent put measures on the register"
    fast = [a for a in acts.values() if a["fast"]]
    slow = [a for a in acts.values() if not a["fast"]]
    assert fast and all(a["C"] > 0.5 * a["Cmax"] for a in fast if a["age"] >= 4)
    assert all(a["C"] < 0.5 for a in slow)
    for a in acts.values():
        for e in a["eff"].values():
            lo, hi = sorted((e["old"], e["new"]))
            assert lo - 1e-12 <= e["gated"] <= hi + 1e-12


def test_instability_lowers_capacity():
    sim = build(levers=lv(1, statecap__instability=(1, "1962-01")), state=load_state())
    sim.run(12)
    assert sim.m["statecap"]["A"] < 0.55 * 0.9                                  # theta_PR 0.015 a month for a year

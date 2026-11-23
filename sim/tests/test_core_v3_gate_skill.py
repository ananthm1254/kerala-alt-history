"""V3-274: the project gate's skilled pool answers a shortage (gate.skill_resp.on): intake expands and the educated unemployed are
recruited, so a bigger Plan slows the gate for a few years instead of for good."""
from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def _speeds(sets, n):
    lv = Levers.load()
    for k, v in sets.items():
        t = lv.t[k]; t["changes"] = []; t["value"] = v
    sim = build(seed=1962, levers=lv)
    out = []
    for _ in range(n):
        r = sim.step(); out.append((r["gdp"], sim.m["gate"]["v"]))
    return out


def test_neutral_without_a_shortage():
    on, off = _speeds({}, 6), _speeds({"gate.skill_resp.on": 0}, 6)
    assert on == off


def test_a_bigger_plan_recovers_its_speed():
    on = _speeds({"plan.scale": 1.5}, 54)
    off = _speeds({"plan.scale": 1.5, "gate.skill_resp.on": 0}, 54)
    assert on[-1][1] > off[-1][1] + 0.1
    assert on[-1][1] > 0.9

"""V3-271 (Neon F rank 4): infrastructure stocks into sector capacity (m['infra_M'], read by the capital block), condition recovery, Plan
quality on the assets built, and the gate-off fallback."""
import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def _sim(sets):
    lv = Levers.load()
    for k, v in sets.items():
        t = lv.t[k]; t["changes"] = []; t["value"] = v
    return build(seed=1962, levers=lv)


def _run(sets, n):
    sim = _sim(sets)
    out = [sim.step() for _ in range(n)]
    return sim, out


def test_neutral_at_cutover_and_off_path_publishes_nothing():
    sim, _ = _run({}, 1)
    assert np.allclose(sim.m["infra_M"], 1.0, atol=2e-3)
    off, _ = _run({"infra.prod.on": 0}, 1)
    assert "infra_M" not in off.m


def test_more_power_and_ports_raise_the_multiplier():
    base, _ = _run({}, 48)
    big, _ = _run({"plan.scale": 2.0}, 48)
    assert big.m["infra_M"][7] > base.m["infra_M"][7]


def test_poor_maintenance_lowers_it_and_quality_scales_assets():
    base, _ = _run({}, 48)
    low, _ = _run({"infra.maint": 0.5}, 48)
    assert low.m["infra_M"][7] < base.m["infra_M"][7]
    sims = []
    for q in (0.6, 1.2):
        s = _sim({})
        for _ in range(24):
            s.m["plan_quality"] = q                                     # as T-0147 publishes it each month (here set before infra reads it)
            s.step()
        sims.append(s.m["infra"]["mw"])
    assert sims[1] >= sims[0]


def test_gate_off_still_builds_stocks():
    sim, _ = _run({"gate.on": 0}, 24)
    assert sum(sim.m["infra"]["add"]) > 0.0

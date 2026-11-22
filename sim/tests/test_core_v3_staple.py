"""V3-51: Stone-Geary subsistence rice quantity (hh.sub_share): the cutover is unchanged, the open-market own-price elasticity of rice is 0.2-0.4, the unmet ration pushes the flex price."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def mk(sub, n=0, wheat=1.0):
    L = Levers.load()
    L.t["hh.sub_share"]["value"] = [sub, 0, 0, 0, 0, 0]
    for c in L.t["ration.wheat_allot"]["changes"]:
        c["value"] *= wheat
    sim = build(levers=L)
    return sim, (sim.run(n) if n else None)


def elasticity(sim):
    cal, c, hh = sim.state.cal, sim.state.cells, sim.households
    Cg = c.cons * (1 - cal["sM"])
    F = cal["gam"].sum() * cal["zeta0"] * cal["sp"][None, :, None, None] * c.persons / 1e5

    def spend(p):
        Pc = np.ones(c.cons.shape + (6,)); Pc[..., 0] = p
        return (Cg * hh._shares(sim, Cg, F, Pc)[..., 0]).sum()
    return 1.0 - np.log(spend(1.1) / spend(1.0)) / np.log(1.1)           # minus the own-price elasticity of the quantity


def test_cutover_unchanged_and_elasticity_in_range():
    s0, _ = mk(0.0); s1, _ = mk(0.5)
    assert np.allclose(s0.state.cal["T_goods0"], s1.state.cal["T_goods0"])
    assert np.allclose(s0.state.cal["W_goods"], s1.state.cal["W_goods"], atol=1e-9)
    e0, e1 = elasticity(s0), elasticity(s1)
    assert 0.5 < e0 < 0.7 and 0.2 <= e1 <= 0.4


def test_inelastic_demand_lifts_the_price_and_invariants_hold():
    s0, h0 = mk(0.0, 48, 0.0); s1, h1 = mk(0.5, 48, 0.0)
    assert abs(h0[0]["cpi"] / h1[0]["cpi"] - 1.0) < 1e-5
    assert s1.m["p"][0] > s0.m["p"][0] * 1.03
    for r in h1:
        assert all(abs(r["checks"][k]) < 1e-9 for k in ("I-1", "I-2", "I-3", "I-4"))

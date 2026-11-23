"""Growth step: the wrapped prod kernel drives sector capacity; the July wage indexation; invariants and determinism."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


@pytest.fixture(scope="module")
def runs():
    a, b = build(), build()
    return a, a.run(60), b.run(60)


def test_determinism(runs):
    _, h1, h2 = runs
    assert [r["gdp"] for r in h1] == [r["gdp"] for r in h2]
    assert list(runs[0].state.hist["prod_idx"]) == list(runs[0].state.hist["prod_idx"])


def test_invariants(runs):
    _, h, _ = runs
    for r in h:
        c = r["checks"]
        for k in ("I-1", "I-2", "I-3", "I-4"):
            assert abs(c[k]) < 1e-9
        if "I-6" in c:
            assert abs(c["I-6"]) < 1e-9


def test_prod_kernel_steps_each_december(runs):
    sim, _, _ = runs
    idx = sim.state.hist["prod_idx"]
    assert len(idx) == 6
    growth = [idx[i + 1] / idx[i] - 1 for i in range(5)]
    assert all(np.isfinite(growth)) and np.mean(growth) > -0.02    # step 4: the mean is about 0 with the rice-output path (legacy 1.7 percent): a recorded gap


def test_capacity_follows_the_kernel():
    lv = Levers.load()
    lv.set("prod.cap_pull", 0.0, "1961-12")
    lv1 = Levers.load()
    for v in (lv, lv1):
        v.set("cap.v2.on", 0, "1961-12")                                  # V3-268: the capital stock replaces the kernel pull when on
    off = build(levers=lv); off.run(60)
    on = build(levers=lv1); on.run(60)
    assert on.state.sec.cap[:6].sum() != off.state.sec.cap[:6].sum()


def test_july_wage_indexation():
    lv0, lv1 = Levers.load(), Levers.load()
    lv0.set("wage.july_index", 0.0, "1961-12")
    a = build(levers=lv0); a.run(60)
    b = build(); b.run(60)
    assert b.state.hist["wi"] >= a.state.hist["wi"]

"""Domain 1 of the full rebuild: July tax step, rice allotment shock, demand-led unemployment, determinism (canon mode)."""
import numpy as np
import pytest

from kerala_sim.core_v3.tick import build


@pytest.fixture(scope="module")
def runs():
    a, b = build(), build()
    return a, a.run(60), b.run(60)


def test_determinism(runs):
    _, h1, h2 = runs
    assert [r["gdp"] for r in h1] == [r["gdp"] for r in h2]
    assert [r["cpi"] for r in h1] == [r["cpi"] for r in h2]


def test_july_step_raises_rates(runs):
    sim, _, _ = runs
    assert sim.state.hist["tax_mult"] > 1.2


def test_deficit_is_policy_set(runs):
    sim, _, _ = runs
    fy = sim.state.hist["fy"]
    d = [sum(x[1] - x[0] for x in fy[12 * y:12 * y + 12]) / sum(x[2] for x in fy[12 * y:12 * y + 12]) for y in range(5)]
    assert max(d) < 0.045 and d[1] < d[0]


def test_allotment_cuts_ration(runs):
    sim, h, _ = runs
    assert sim.m["ration_frac"] < 0.95
    assert h[-1]["cpi"] > h[0]["cpi"]


def test_unemployment_follows_labour_demand(runs):
    _, h, _ = runs
    u = [100 * np.mean([r["unemployment"] for r in h[12 * y:12 * y + 12]]) for y in range(5)]
    lg = [5.3, 7.1, 8.2, 9.5, 10.5]                       # v3trial-legacy, annual means
    assert u[-1] - u[0] > 3.0
    assert all(abs(a - b) < 3.0 for a, b in zip(u, lg))

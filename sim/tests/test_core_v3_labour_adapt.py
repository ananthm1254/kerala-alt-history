"""V3-256: the strike-level fixes in labour_core (labour.adapt): baseline prevalence with lockouts, net-of-DA round trigger, density anchored at 1961, mandays0 from Hydrogen item 5."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def run(adapt, n=96):
    v = Levers.load()
    v.set("labour.adapt", adapt, "1961-12")
    if not adapt:
        for k in ("plan.v2.on", "cap.v2.on", "credit.term.on", "infra.prod.on", "labour.pool.on", "gate.skill_resp.on"):    # the old baseline: the growth blocks (V3-268 to V3-274) off too
            v.set(k, 0, "1961-12")
    sim = build(levers=v, seed=1962, shocks=False)
    yr, dens = {}, {}
    for _ in range(n):
        r = sim.step()
        l = sim.m["labour"]
        y = r["label"][:4]
        yr[y] = yr.get(y, 0.0) + l["mandays_m"] * 1000.0
        dens[y] = float(np.mean([u["U"] for u in l["units"].values()]))
    return yr, dens


@pytest.fixture(scope="module")
def paths():
    return {1: run(1), 0: run(0)}


def test_level_in_neons_band_and_near_hydrogen(paths):
    yr, _ = paths[1]
    assert all(800 <= v <= 3500 for v in yr.values())                 # Neon 0.8-3.5 million
    assert 0.6 * 977 < yr["1962"] < 1.6 * 977                          # Hydrogen 1957-65 mean 977 thousand


def test_red_flag_no_runaway_drift(paths):
    yr, dens = paths[1]
    assert yr["1969"] < 2.8 * yr["1962"]                               # the off path ends near 4x
    assert dens["1969"] / dens["1962"] < 1.08                          # density anchored at 1961 (literacy only)
    y0, d0 = paths[0]
    assert d0["1969"] / d0["1962"] > 1.15                              # the old density_target trend
    assert y0["1969"] > 2.5 * y0["1962"]


def test_off_is_the_old_baseline(paths):
    y0, _ = paths[0]
    assert 700 < y0["1962"] < 1500

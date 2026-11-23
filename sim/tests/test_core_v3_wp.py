"""V3-257 world_prices: on against off in the tree, the neutral cutover, the price-maker and taker behaviours, Neon's red flags (non-positive or exploding prices, rivals that jump, Kerala share above 1,
rubber moving the world price by more than 2 percent), and the duty read from the sliding duty (no second duty)."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def go(n, sets=(), shocks=False, seed=1962):
    v = Levers.load()
    for k, val, frm in sets:
        v.set(k, val, frm)
    sim = build(levers=v, seed=seed, shocks=shocks)
    rows = []
    for _ in range(n):
        r = sim.step()
        rows.append((r, sim.m.get("world_prices")))
    return sim, rows


@pytest.fixture(scope="module")
def base():
    return go(84)


def test_off_publishes_nothing_and_prices_stay_the_boundary_s():
    sim, rows = go(6, [("wp.on", 0, "1961-12")])
    assert all(w is None for _, w in rows)
    assert sim.state.cal["world_price"][1] == 1.0 and sim.state.cal["world_price"][3] == 1.0      # pepper and cashew have no recorded series


def test_cutover_month_is_neutral(base):
    _, rows = base
    r0, w0 = rows[0]
    assert np.allclose(w0["f"], 1.0)
    _, off = go(1, [("wp.on", 0, "1961-12")])
    assert abs(r0["gdp"] / off[0][0]["gdp"] - 1.0) < 1e-6 and abs(r0["cpi"] / off[0][0]["cpi"] - 1.0) < 1e-6


def test_baseline_price_is_flat_and_shares_follow_hydrogen(base):
    _, rows = base
    f = np.array([w["f"] for _, w in rows])
    assert (f[:, 1] > 0.95).all() and (f[:, 1] < 1.05).all()              # pepper: no Kerala departure from the reference
    assert abs(f[:, 0] - 1.0).max() < 0.25                                 # cashew moves on Kerala's own volume path only
    w = rows[-1][1]
    assert 0.55 < w["share_k"][0] < 0.75                                   # Hydrogen: Indian cashew share 82 (1965) to 71 (1970) percent, Kerala 92 percent of it
    assert w["share_k"][3] < 0.005                                         # rubber: Kerala is a negligible exporter


def test_red_flags_prices_positive_bounded_share_below_one_rubber_taker(base):
    _, rows = base
    f = np.array([w["f"] for _, w in rows])
    assert (f > 0).all() and (f < 3.0 + 1e-9).all()
    assert np.abs(f[:, 3] - 1.0).max() < 0.02                              # rubber: Kerala's volume (and its own doubling) moves the world price by under 2 percent
    assert all((w["share_k"] <= 1.0).all() for _, w in rows)


def test_quota_raises_price_then_rivals_erode_it_after_the_gestation_lag():
    _, rows = go(96, [("wp.quota", [0.9, 1.0, 1.0, 1.0], "1962-06")])
    _, ref = go(96)
    f = np.array([w["f"][0] for _, w in rows]) / np.array([w["f"][0] for _, w in ref])
    assert 1.05 < f[12:30].mean() < 1.30                                   # Neon: 8-20 percent in years 1-3 (a 10 percent cut of Kerala's cashew)
    assert f[84:96].mean() < f[12:30].mean() - 0.02                        # eroded by the rivals' expansion
    dev = np.array([w["dev"][0] for _, w in rows]); dev0 = np.array([w["dev"][0] for _, w in ref])
    assert np.allclose(dev[:50], dev0[:50], atol=1e-9)                     # no rival response before the 48-month gestation lag has run (the price shock is dated month 6)


def test_rival_entry_enters_through_the_adjustment_not_a_jump():
    _, rows = go(30, [("wp.rival_entry", [1.5, 1.0, 1.0, 1.0], "1962-06")])
    dev = np.array([w["dev"][0] for _, w in rows])
    assert abs(dev[5] / dev[4] - 1.0) < 0.02                              # one month after the shift: a twelfth of 0.35 of the gap at most (0.0146)
    assert dev[29] > dev[8]


def test_duty_is_read_from_the_sliding_duty_not_levied_again():
    sim, _ = go(3)
    sim.m["export_duty_eff"] = np.array([0.0, 0.10, 0.0, 0.10, 0.0])
    sim.m.pop("xs_mult", None)
    sim.wprices.quota(sim)
    assert sim.m["xs_mult"][3] == pytest.approx(0.9 ** 0.3)
    assert sim.m["xs_mult"][2] == 1.0
    assert not any("duty" in k for k in sim.m.get("world_prices", {}))   # the core publishes no duty of its own


def test_ensemble_balances_and_stays_bounded():
    _, rows = go(36, shocks=True, seed=7)
    for r, w in rows:
        c = r["checks"]
        assert abs(c["BoP"]) < 1e-6 and abs(c["I-3"]) < 1e-6
        assert (w["f"] > 0).all() and (w["price"] < 5.0).all()

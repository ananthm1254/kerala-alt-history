"""Labour relations core (collab/core-v3/ROUND3-ENGINES.md section 1, V3-68). One 60-month run with labour.on = 1; the off path and the draws."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state

N = 60


def lv_on():
    lv = Levers.load()
    lv.set("labour.on", 1, "1961-12")
    return lv


def lv_off(*keys):
    """V3-77: the round-3 cores are on by default; the off path is set explicitly."""
    v = Levers.load()
    for k in keys:
        v.set(k, 0, "1961-12")
    return v


@pytest.fixture(scope="module")
def run():
    sim = build(levers=lv_on(), state=load_state())
    md = {}
    for _ in range(N):
        r = sim.step()
        md[r["label"]] = sim.m["labour"]["mandays_m"]
    return sim, md


def test_off_is_the_old_path():
    sim = build(levers=lv_off("labour.on"), state=load_state())
    sim.step()
    assert "lab_cut" not in sim.m and "inv_drag" not in sim.m and "lab_w" not in sim.m
    assert sim.m["labour"]["mandays_m"] > 0                      # still published


def test_cutover_month_is_neutral():
    a, b = build(levers=lv_off("labour.on"), state=load_state()), build(levers=lv_on(), state=load_state())
    ra, rb = a.step(), b.step()
    assert abs(rb["gdp"] / ra["gdp"] - 1.0) < 1e-4                     # month 1 moves only by the first density and DA steps (about 1e-5)
    assert abs(rb["cpi"] / ra["cpi"] - 1.0) < 1e-4


def test_baseline_mandays_and_the_price_crisis(run):
    _, md = run
    base = float(Levers.load().at("labour.mandays0", "1962-01")) / 12.0
    assert abs(md["1962-01"] / base - 1.0) < 0.15
    assert md["1966-12"] > 1.5 * base                             # 1964-66 inflation erodes real wages: more disputes


def test_union_wage_factor(run):
    sim, _ = run
    w = sim.m["lab_w"]
    lo, hi = sim.L("labour.w_lo"), sim.L("labour.w_hi")
    assert np.all(w >= lo - 1e-12) and np.all(w <= hi + 1e-12)
    assert w[1] > 1.0                                             # plantation DA (kappa 0.70) and rounds outpace the general index
    assert w[11] == 1.0                                           # public pay stays with fiscal


def test_reputation_drag_and_invariants(run):
    sim, _ = run
    L = sim.m["labour"]
    assert L["M"] > L["M0"] and 0.0 < L["drag"] < 1.0
    assert L["flight"] == 0.0 or L["rel"] > sim.L("labour.m_thresh")
    worst = max(abs(v) for r in sim.history for k, v in r["checks"].items() if isinstance(v, float) and k != "negative")
    assert worst < 1e-6


def test_draws_are_keyed():
    ev = []
    for _ in range(2):
        sim = build(levers=lv_on(), state=load_state(), shocks=True)
        sim.run(24)
        ev.append([(e["label"], e["unit"]) for e in sim.labour.events])
    assert ev[0] == ev[1] and len(ev[0]) > 0


def test_off_never_flags_a_strike_in_an_ensemble():
    """With labour.on = 0 the government facade's striking flag stays False even with shocks (the old path)."""
    sim = build(levers=lv_off("labour.on"), state=load_state(), shocks=True, government=True)
    for _ in range(24):
        sim.step()
        assert sim.m["labour"]["striking"] is False

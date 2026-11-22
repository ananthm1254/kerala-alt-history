"""V3-201 (dated world events 1962-66) and V3-202 (light disasters)."""
import numpy as np

from kerala_sim.core_v3 import worldev
from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def sim_of(strip=False, shocks=False, **lev):
    lv = Levers.load()
    if strip:
        worldev.strip(lv)
    for k, v in lev.items():
        lv.set(k.replace("__", "."), v, "1961-12")
    return build(levers=lv, shocks=shocks)


def test_devaluation_cuts_india_rice_price_and_exports_to_india():
    on, off = sim_of(), sim_of(strip=True)
    for s in (on, off):
        s.run(53)                                                                  # 1966-05
    assert on.m["india"]["landed"] == off.m["india"]["landed"]
    for s in (on, off):
        s.step()                                                                   # 1966-06
    assert abs(on.m["india"]["landed"] / off.m["india"]["landed"] - 0.6347) < 1e-3
    assert on.india.export_factor(on)[1] < off.india.export_factor(off)[1]        # plantations: the India-bound share is dearer there


def test_following_the_devaluation_is_a_kerala_choice():
    peg, follow = sim_of(), sim_of()
    follow.levers.set("fx.border_mult", 1.575, "1966-06")
    peg.run(66); follow.run(66)
    assert follow.history[-1]["X"] > peg.history[-1]["X"]


def test_world_event_news_is_dated():
    from kerala_sim.core_v3 import rerun_1961 as R
    sim, _ = R.make(True)
    nw = sim.politics.news
    wc = nw._world_cfg()
    assert {e["label"] for e in wc["dated"]} == {"1962-10", "1964-05", "1965-08", "1966-06"}


def test_hazard_off_is_the_old_path():
    s = sim_of(hazard__on=0)
    cap0 = s.state.sec.cap.copy()
    s.run(7)
    assert "hazard" not in s.m
    t = sim_of()
    t.run(1)
    assert t.m["hazard"]["deviation_lakh"] == 0.0 and np.array_equal(t.state.sec.cap[:1] > 0, cap0[:1] > 0)   # January has no season: month 1 is neutral


def test_pulse_flood_destroys_capacity_and_pays_relief():
    base, hit = sim_of(), sim_of()
    hit.levers.set("hazard.pulse", [20.0, 1.0, 1.0], "1962-07"); hit.levers.set("hazard.pulse", [1.0, 1.0, 1.0], "1962-08")
    base.run(7); hit.run(7)
    assert hit.state.sec.cap.sum() < base.state.sec.cap.sum()
    assert hit.m["hazard"]["relief_lakh"] > base.m["hazard"]["relief_lakh"]
    hit.run(2)
    assert max(abs(v) for v in hit.history[-1]["checks"].values() if isinstance(v, float)) < 1e-6   # ledger checks hold


def test_plain_takes_expectations_and_shocks_are_keyed():
    a, b = sim_of(), sim_of()
    a.run(8); b.run(8)
    assert np.array_equal(a.m["hazard"]["events"], b.m["hazard"]["events"])
    x, y = sim_of(shocks=True), sim_of(shocks=True)
    x.run(8); y.run(8)
    assert np.array_equal(x.m["hazard"]["events"], y.m["hazard"]["events"]) and np.all(x.m["hazard"]["events"] == np.round(x.m["hazard"]["events"]))

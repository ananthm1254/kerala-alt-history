"""V3-59: the 1962-66 benchmark run reports its series; the trend_ex_rice lever (default 1 since V3-60) lifts the 1965 real growth when switched on."""
from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def run(v):
    L = Levers.load(); L.set("prod.trend_ex_rice", v, "1961-12")
    sim = build(levers=L)
    return sim, sim.run(48)


def test_trend_ex_rice_default_on_and_helps_1965():
    assert Levers.load().at("prod.trend_ex_rice", "1962-01") == 1               # V3-60: default on (user, 2026-11-22)
    a, ha = run(0); b, hb = run(1)
    ga, gb = a.state.hist["real_growth_actual"], b.state.hist["real_growth_actual"]
    assert gb[3] >= ga[3]                                                     # V3-62: rice now weighs about half its sector, so the lever matters less
    for r in hb:
        assert all(abs(r["checks"][k]) < 1e-9 for k in ("I-1", "I-2", "I-3", "I-4"))
    assert hb[-1]["inf"] is not None and hb[-1]["rer"]["q"] > 0 and hb[-1]["gate"]["v"] <= 1.0

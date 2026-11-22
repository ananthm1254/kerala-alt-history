"""V3-78: political news in v3 politics (cut 1960-12, election 1961-02)."""
from kerala_sim.core_v3 import rerun_1961 as R
from kerala_sim.core_v3.news_v3 import NewsV3, load_news


def _run(on, seed=1961, shocks=False, n=2):
    sim, _ = R.make(True, seed=seed, shocks=shocks)
    sim.levers.set("politics.news.on", on, R.CUT)
    for _ in range(n):
        sim.step()
    return sim


def test_off_carries_no_news():
    sim = _run(0, n=1)
    assert sim.politics.news.log == [] and sim.politics.news.active == [] and "news" not in sim.m


def test_carried_news_and_campaign_window():
    sim = _run(1)
    nw = sim.politics.news
    assert load_news(R.CUT)                                                          # the World's running news at the cut
    kinds = {e["kind"] for e in nw.log}
    assert any(k.startswith("campaign:") for k in kinds)                             # the window (1960-12 to 1961-02) draws campaign news
    assert all(e["label"] in ("1961-01", "1961-02") for e in nw.log if e["kind"].startswith("campaign:"))


def test_plain_run_is_deterministic_and_takes_expectations():
    a, b = _run(1), _run(1)
    assert a.state.hist["elections"][0]["seats"] == b.state.hist["elections"][0]["seats"]
    camp = [it for it in a.politics.news.active if str(it.get("source", "")).startswith("campaign:")]
    assert camp and max(abs(float(it["event"].get("approval", 0.0))) for it in camp) < 0.01   # each draw carries 1/K of its size


def test_news_moves_the_vote_not_the_economy():
    off, on = _run(0), _run(1)
    assert off.state.hist["elections"][0]["shares"] != on.state.hist["elections"][0]["shares"]
    assert off.m["gdp"] == on.m["gdp"]


def test_outside_pushes_switch():
    sim, _ = R.make(True)
    nw = NewsV3(R.CUT)
    sim.levers.set("politics.news.outside", 0, R.CUT)
    sim.step()
    ev0 = nw.month(sim, sim.politics.pw, None)
    sim.levers.set("politics.news.outside", 1, R.CUT)
    nw2 = NewsV3(R.CUT)
    ev1 = nw2.month(sim, sim.politics.pw, None)
    assert len(ev1) > len(ev0)

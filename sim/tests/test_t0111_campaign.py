"""T-0111 step 3: the campaign period (window, x2 news, drawn events, momentum, variance held)."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import campaign, election, sentiment
from kerala_sim.politics.world import PoliticalWorld

STATE = paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "world_approved" / "politics"
pytestmark = pytest.mark.skipif(not (STATE / "state.json").is_file(), reason="the approved 1955 politics state is not on disk")


@pytest.fixture(scope="module")
def pw0():
    return PoliticalWorld.load(STATE)


@pytest.fixture
def pw(pw0):
    return pw0.copy()


def test_campaign_window_gate_and_length():
    assert [campaign.window(f"1956-{m:02d}", "1956-03") for m in range(1, 5)] == [True, True, True, False]
    assert campaign.window("1955-12", "1956-02") and not campaign.window("1955-11", "1956-02")     # gated on the election's year: a February election keeps December
    assert not campaign.window("1954-12", "1955-02")                       # before the 1956 gate
    assert campaign.window("1956-01", "1956-02") and not campaign.window("1956-01", None)
    assert not campaign.window("carried", "1956-03")


def test_news_started_in_window_counts_double_in_sentiment(pw):
    a, b, base = pw.copy(), pw.copy(), pw.copy()
    ev = {"approval": -0.02}
    sentiment.step(a, 1 / 12, {"events": [ev]}, a.P, np.random.default_rng(0))
    sentiment.step(b, 1 / 12, {"events": [{**ev, "mult": 2.0}]}, b.P, np.random.default_rng(0))
    sentiment.step(base, 1 / 12, {"events": []}, base.P, np.random.default_rng(0))
    d1, d2 = (base.G - a.G).mean(), (base.G - b.G).mean()
    assert d1 > 0 and abs(d2 / d1 - 2.0) < 1e-6


def test_engine_marks_window_news_only():
    from kerala_sim.world.engines.politics import Politics
    e = Politics()
    e.news_active = [{"event": {"approval": -0.01}, "left": 3, "start": "1956-02"}, {"event": {"approval": -0.01}, "left": 3, "start": "1955-11"},
                     {"event": {"approval": -0.01}, "left": 3, "start": "carried"}]
    evs = e._active_news_tick("1956-03")
    assert [x.get("mult") for x in evs] == [2.0, None, None]
    e.news_active = [{"event": {"approval": -0.01}, "left": 3, "start": "1956-02"}]
    assert "mult" not in e._active_news_tick(None)[0]


def test_momentum_and_sigma():
    m = campaign.momentum({"a": 0.30, "b": 0.20}, {"a": 0.32, "b": 0.19})
    k = campaign.cfg()["momentum_k"]
    assert abs(m["a"] - k * 0.02) < 1e-12 and abs(m["b"] + k * 0.01) < 1e-12 and campaign.momentum(None, {"a": 1.0}) == {}
    P = {"sigma_nat": 0.122, "sigma_div": 0.075, "sigma_comm": 0.1, "sigma_seat": 0.3}
    assert campaign.sigma_for(1955, P) == (0.122, 0.075)
    sn, sd = campaign.sigma_for(1956, P)
    assert sn < 0.122 and sd < 0.075 and abs(sn ** 2 + 0.0587 ** 2 - 0.122 ** 2) < 2e-4      # sigma_nat^2 + measured campaign SD^2 = the old fitted variance
    old = election.draw_errors(np.random.default_rng(3), 5, 3, P)
    same = election.draw_errors(np.random.default_rng(3), 5, 3, P, year=1955)
    assert np.allclose(old["nat"], same["nat"])


def _share(w, year, party="communist_party"):
    return election.run(w, year, np.random.default_rng(2), mc=0, registry=False)["parties"][party]["share"]


def test_momentum_shifts_national_error_from_1956_only(pw):
    a = pw.copy()
    a.momentum = {"communist_party": 0.3}
    assert _share(a, 1956) > _share(pw, 1956)
    assert abs(_share(a, 1955) - _share(pw, 1955)) < 1e-12


def test_campaign_events_are_news_dicts(pw):
    from kerala_sim.world import news
    rng = np.random.default_rng(1)
    got = []
    inten = pw.intention()
    for _ in range(300):
        got += campaign.draw_events(pw, "1956-02", rng, inten)
    assert {"scandal", "gaffe", "communal_incident", "strike", "endorsement", "defection"} <= {e["kind"] for e in got}
    for e in got:
        news._validate_spec({"months": e["months"], **({"target": e["event"]["target"]} if "target" in e["event"] else {})})
        assert set(e["event"]) <= {"approval", "grievance", "salience", "target"} and e["text"]


def test_endorsement_leanings_a_pc_e1(pw):
    """A-PC-E1: the Church and the Samastha never declare for the communists; the SNDP backs them more often than not."""
    rng = np.random.default_rng(5)
    inten = pw.intention()
    pw.endorse_leanings = True                  # lever politics.campaign.endorse_leanings, on from 1961-01
    got = []
    for _ in range(600):
        got += [e for e in campaign.draw_events(pw, "1956-02", rng, inten) if e["kind"] == "endorsement" and e.get("party")]
    by = {}
    for e in got:
        by.setdefault(e["body"], []).append(e["party"])
    assert by["church"] and "communist_party" not in by["church"]
    assert by["samastha"] and "communist_party" not in by["samastha"]
    gov = pw.gov.get("parties", [])
    if "communist_party" not in gov:
        sndp = by["sndp"]
        assert sum(p == "communist_party" for p in sndp) > 0.6 * len(sndp)
        nss = by["nss"]
        assert sum(p in gov for p in nss) > 0.6 * len(nss)

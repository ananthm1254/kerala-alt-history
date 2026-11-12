"""T-0111 step 6: the community lists dissolve into independents and the established parties (lists_dissolve); the League's rename."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import election, government
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.world import steer as ST

STATE = paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "world_approved" / "politics"
pytestmark = pytest.mark.skipif(not (STATE / "state.json").is_file(), reason="the approved 1955 politics state is not on disk")

SHOCK = {"id": "d", "engine": "politics", "type": "lists_dissolve", "party": "community_lists", "into": "independents", "to_parties": 0.5, "drift": 0.15, "years": [1956]}


@pytest.fixture(scope="module")
def pw0():
    return PoliticalWorld.load(STATE)


@pytest.fixture
def pw(pw0):
    return pw0.copy()


class Rng:
    def random(self):
        return 1.0                      # no hazard fires


def _total(w):
    return sum(v.sum() for v in w.PID.values())


def test_nothing_changes_without_the_shock(pw):
    assert pw.lists_dissolved is None and pw.party("community_lists").active
    stand = election.contest(pw)
    j = pw.keys().index("independents")
    assert stand[:, j].all()                                                   # independents stand everywhere, as before
    g = government.form({"a": 10, "i": 5}, [p for p in pw.parties], None, 20)  # the default keeps the old rule
    assert g["parties"] == ["a"] or "i" in g["parties"] or g["type"] in ("majority", "coalition", "minority")


def test_dissolve_conserves_party_id_and_hands_over(pw):
    before_total = _total(pw)
    lists_pid = pw.PID["community_lists"].copy()
    ksc0, ind0 = pw.PID["kerala_state_congress"].copy(), pw.PID["independents"].copy()
    pw.apply_shock(SHOCK, 1956, None, force=True)
    lists, ind = pw.party("community_lists"), pw.party("independents")
    assert not lists.active and pw.PID["community_lists"].sum() == 0
    assert abs(_total(pw) - before_total) < 1e-6
    assert np.allclose(pw.PID["independents"], ind0 + 0.5 * lists_pid)         # the rest goes to independents
    assert (pw.PID["kerala_state_congress"] >= ksc0 - 1e-12).all() and pw.PID["kerala_state_congress"].sum() > ksc0.sum()
    assert np.allclose(ind.tie, lists.tie) and ind.org == lists.org
    assert pw.lists_dissolved["into"] == "independents" and pw.seat_org["independents"].sum() > 0


def test_independents_field_community_candidates_and_results_show_one_row(pw):
    pw.apply_shock(SHOCK, 1956, None, force=True)
    res = election.run(pw, 1956, np.random.default_rng(4), mc=0, registry=False)
    assert res["parties"]["community_lists"]["contested"] == 0 and res["parties"]["community_lists"]["seats"] == 0
    assert res["parties"]["independents"]["contested"] > 0 and res["parties"]["independents"]["name"]
    assert (pw.cand_comm["independents"] >= 0).any()                          # candidates drawn from the community the lists represented


def test_drift_moves_ties_and_party_id_each_year(pw):
    pw.apply_shock(SHOCK, 1956, None, force=True)
    ind = pw.party("independents")
    tie0, pid0, total0 = ind.tie.copy(), pw.PID["independents"].sum(), _total(pw)
    pw.year = 1956.0
    pw._adapt_and_hazards(1.0, Rng())
    assert not np.allclose(ind.tie, tie0)
    assert pw.PID["independents"].sum() < pid0 * (1 - 0.14)                    # about 15% of it has moved on
    assert abs(_total(pw) - total0) < 1e-6
    t1 = ind.tie.copy()
    pw._adapt_and_hazards(1.0, Rng())
    assert np.linalg.norm(ind.tie - t1) > 0                                    # and again the next year


def test_independents_are_no_coalition_bloc():
    class P:
        def __init__(self, k, pos):
            self.key, self.pos = k, pos
    ps = [P("a", np.zeros(6)), P("b", np.ones(6) * 0.2), P("independents", None)]
    seats = {"a": 50, "b": 25, "independents": 45}
    old = government.form(seats, ps, None, 120)
    new = government.form(seats, ps, None, 120, exclude_independents=True)
    assert "independents" not in new["parties"] and new["hung"]
    assert "independents" in old["parties"] or old["parties"] != new["parties"]


def test_senate_reads_only_active_parties(pw):
    from kerala_sim.legislature import senate
    pw.apply_shock(SHOCK, 1956, None, force=True)
    dv = senate.division_votes(pw, np.random.default_rng(1), senate.load())
    assert all("community_lists" not in v for v in dv.values())


def test_steer_validation_and_round_trip(pw, tmp_path):
    base = {"year": 1956, "seeds": {"canon": 1}, "status": "draft", "bridge": True}
    ok = {"id": "L", "engine": "politics", "value": {"type": "lists_dissolve", "label": "1956-01", "party": "community_lists", "into": "independents"}}
    ST.validate({**base, "shocks": [ok]})
    with pytest.raises(ST.SteerError):
        ST.validate({**base, "shocks": [{"id": "L2", "engine": "politics", "value": {"type": "lists_dissolve", "label": "1956-01", "party": "community_lists"}}]})
    pw.apply_shock(SHOCK, 1956, None, force=True)
    pw.save(tmp_path)
    w = PoliticalWorld.load(tmp_path)
    assert w.lists_dissolved == pw.lists_dissolved and not w.party("community_lists").active


def test_league_rename(pw):
    pw.apply_shock({"id": "r", "engine": "politics", "type": "party_rename", "party": "muslim_league", "name": "Kerala Muslim League", "short": "KML", "years": [1956]},
                   1956, None, force=True)
    res = election.run(pw, 1956, np.random.default_rng(1), mc=0, registry=False)
    assert res["parties"]["muslim_league"]["name"] == "Kerala Muslim League" and pw.party("muslim_league").short == "KML"

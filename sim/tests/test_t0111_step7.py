"""T-0111 step 7: League contest rule, campaign kick, split hazard sum, regional founding threshold."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import campaign, parties, vote, wings
from kerala_sim.politics.world import PoliticalWorld

STATE = paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "world_approved" / "politics"
pytestmark = pytest.mark.skipif(not (STATE / "state.json").is_file(), reason="the approved 1955 politics state is not on disk")


@pytest.fixture
def pw():
    return PoliticalWorld.load(STATE)


def test_found_threshold_regional_is_015(pw):
    assert pw.P["found_theta_regional"] == 0.15


def test_league_stands_only_where_muslims_are_many_from_1956(pw):
    from kerala_sim.politics import community, election
    j = pw.keys().index("muslim_league")
    assert election.contest(pw)[:, j].sum() > 100                              # before: 113 seats
    community.seed(pw, "1956-01")
    st = election.contest(pw)[:, j]
    assert 18 <= st.sum() <= 22
    assert (pw.E.comm_share[st, 4] >= 0.36).all() and set(pw.E.seats["division"][st]) <= {"malabar", "canara"}


def test_campaign_kick_is_transient_and_moves_the_government_vote(pw):
    gov = pw.gov["parties"][0]
    j = pw.keys().index(gov)
    stand = np.array([p.active for p in pw.parties])[None, :].repeat(pw.S, 0)
    u0 = vote.utilities(pw, pw.parties, stand, None, candidate=False)[..., j].mean()
    campaign.kick(pw, {"approval": -0.04}, 2.0)
    assert (pw.camp_G < 0).all()
    u1 = vote.utilities(pw, pw.parties, stand, None, candidate=False)[..., j].mean()
    assert u1 < u0 - 0.1                                                     # about 1.6 x 3 x 0.08
    for _ in range(40):
        campaign.decay(pw, 1 / 12)
    assert pw.camp_G is None
    assert abs(vote.utilities(pw, pw.parties, stand, None, candidate=False)[..., j].mean() - u0) < 1e-12


def test_camp_g_saved_only_when_set(pw, tmp_path):
    pw.save(tmp_path / "a")
    assert "campG" not in np.load(tmp_path / "a" / "state_arrays.npz").files
    campaign.kick(pw, {"approval": -0.04}, 1.0)
    pw.save(tmp_path / "b")
    assert np.allclose(PoliticalWorld.load(tmp_path / "b").camp_G, pw.camp_G)


def test_split_hazard_sum_is_about_02_from_1956_only(pw):
    from tools.measure_campaign_spread import prepared
    w = prepared()
    w.apply_shock({"id": "d", "engine": "politics", "type": "lists_dissolve", "party": "community_lists", "into": "independents", "years": [1956]}, 1956, None, force=True)
    w.year = 1956.0
    sh, voters = w.intention_cells()
    tot = sum(min(0.5, parties.split_hazard(p, parties.supporter_stats(w, j, sh, voters)[1], w.P, h0=wings.cfg()["split_h0"]) + wings.hazard(w, p))
              for j, p in enumerate(w.parties) if p.active and p.pos is not None)
    assert 0.18 <= tot <= 0.22
    old = sum(parties.split_hazard(p, parties.supporter_stats(w, j, sh, voters)[1], w.P) for j, p in enumerate(w.parties) if p.active and p.pos is not None)
    assert old < 0.05                                                        # the pre-1956 rate is unchanged

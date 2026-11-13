"""T-0111: politics landscape before the 1956 election (foundings and splits in the World, the Canara party, the League, the campaign, wings)."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import regional, wings
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.world import steer as ST

STATE = paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "world_approved" / "politics"
pytestmark = pytest.mark.skipif(not (STATE / "state.json").is_file(), reason="the approved 1955 politics state is not on disk")


@pytest.fixture(scope="module")
def pw0():
    return PoliticalWorld.load(STATE)


@pytest.fixture
def pw(pw0):
    return pw0.copy()


class Rng:
    def random(self):
        return 0.0

    def normal(self, *a, **k):
        return 0.0


# ---------------------------------------------------------------------------------------------------- step 1
def test_regional_founding_uses_own_support_from_1956(pw):
    mv = next(m for m in pw.movements if m.key == "canara")
    regional.dated_corrections(pw, "1956-01")
    mv.support = np.where(mv.target_mask(pw) > 0, 0.14, mv.support)
    assert mv.national(pw.E.W) < pw.P["found_theta"]                 # the nation never sees it
    assert mv.own_support(pw) > pw.P["found_theta_regional"]
    pw.year = 1956.0
    pw._adapt_and_hazards(1.0, Rng())
    assert any(p["kind"] == "party_found" and p["shock"]["from_movement"] == "canara" for p in pw.proposals)


def test_regional_founding_not_proposed_before_1956(pw):
    mv = next(m for m in pw.movements if m.key == "canara")
    mv.support = np.where(mv.target_mask(pw) > 0, 0.4, mv.support)
    pw.year = 1955.0
    pw._adapt_and_hazards(1.0, Rng())
    assert not any(p["kind"] == "party_found" for p in pw.proposals)


def test_dated_corrections_gated_and_once(pw):
    assert regional.dated_corrections(pw, "1955-12") == []
    first = regional.dated_corrections(pw, "1956-01")
    assert len(first) == 3
    assert regional.dated_corrections(pw, "1956-02") == []
    m = pw.E.div == 3
    W = pw.E.W
    share = W[m].sum((0, 2, 3)) / W[m].sum()
    assert abs(share[4] - 0.2431) < 1e-6 and abs(share[3] - 0.0885) < 1e-6
    names = list(pw.E.seats["name"])
    assert abs(pw.E.seats.at[names.index("Kasaragod"), "malayalam"] - 0.72) < 1e-9


def test_found_canara_party_from_config(pw):
    regional.dated_corrections(pw, "1956-01")
    mv = next(m for m in pw.movements if m.key == "canara")
    seats = [s for s, d in zip(pw.E.seats["name"], pw.E.seats["division"]) if d == "canara"]
    pid_before = {k: v.sum() for k, v in pw.PID.items()}
    pw.apply_shock({"id": "t", "engine": "politics", "type": "party_found", "from_movement": "canara", "years": [1956]}, 1956, None, force=True)
    p = pw.party("kannada_janata_vedike")
    assert p.short == "KJV" and sorted(p.contested_seats) == sorted(seats) and mv.endorse[p.key] == 1.0
    assert p.org["canara"] > 0 and p.org["malabar"] == 0 and set(p.wings) == {"language_rights", "unification"}
    assert abs(sum(w["share"] for w in p.wings.values()) - 1.0) < 1e-9
    assert pw.PID[p.key].sum() > 0 and all(pw.PID[k].sum() <= pid_before[k] + 1e-9 for k in pid_before)
    pw.apply_shock({"id": "t2", "engine": "politics", "type": "party_found", "from_movement": "canara", "years": [1956]}, 1956, None, force=True)
    assert sum(q.key == p.key for q in pw.parties) == 1                # idempotent


def test_canara_party_fit(pw):
    a = regional.fit_regional_alpha(pw, "canara")
    assert abs(a - regional.party_cfg("canara")["alpha"]) < 0.01      # the stored intercept is the fitted one
    w = pw.copy()
    regional.dated_corrections(w, "1956-01")
    mv = next(m for m in w.movements if m.key == "canara")
    w.found_from_movement(mv, 1956)
    sh, voters = w.intention_cells()
    j = [q.key for q in w.parties].index("kannada_janata_vedike")
    m = mv.target_mask(w) > 0
    assert abs((voters * sh[..., j])[m].sum() / voters[m].sum() - regional.party_cfg("canara")["fit_target_kannada"] * 0.227) < 0.01


def test_steer_bridges_found_and_split():
    base = {"year": 1956, "seeds": {"canon": 1}, "status": "draft", "bridge": True}
    ok = {**base, "shocks": [{"id": "S1", "engine": "politics", "value": {"type": "party_found", "label": "1956-01", "from_movement": "canara"}},
                            {"id": "S2", "engine": "politics", "value": {"type": "party_split", "label": "1956-03", "party": "kerala_state_congress"}}]}
    ST.validate(ok)
    assert [b["id"] for b in ST.bridged(ok, "politics")] == ["S1", "S2"]
    for bad in ({"type": "party_found", "label": "1956-01"}, {"type": "party_split", "label": "1956-01"}, {"type": "party_found", "from_movement": "x"}):
        with pytest.raises(ST.SteerError):
            ST.validate({**base, "shocks": [{"id": "B", "engine": "politics", "value": bad}]})


def test_wing_split_names_breakaway(pw):
    wings.seed_wings(pw, "1956-01")
    ksc = pw.party("kerala_state_congress")
    assert set(ksc.wings) == {"mainstream", "socialist"}
    soc = ksc.wings["socialist"]["pos"]
    cpk = pw.party("communist_party").pos
    assert min(ksc.pos[0], cpk[0]) <= soc[0] <= max(ksc.pos[0], cpk[0])
    org0 = dict(ksc.org)
    pw.apply_shock({"id": "w", "engine": "politics", "type": "party_split", "party": "kerala_state_congress", "wing": "socialist", "years": [1956]},
                   1956, None, force=True)
    new = pw.party("kerala_state_congress_socialist")
    assert np.allclose(new.pos, soc) and abs(new.org["malabar"] - 0.2 * org0["malabar"]) < 1e-9
    assert ksc.wings is None and new.wings is None


# ---------------------------------------------------------------------------------------------------- step 2
def test_league_refit_gated_and_hits_target(pw):
    from kerala_sim.politics import community
    assert community.seed(pw, "1955-12") == []
    a0 = pw.party("muslim_league").alpha
    done = community.seed(pw, "1956-01")
    assert len(done) == 2 and pw.party("muslim_league").alpha > a0 and pw.party("muslim_league").base_community == "muslim"
    n = int(community.contested_mask(pw, "muslim_league").sum())
    assert 18 <= n <= 22                                                         # the real League stood in 13-19 seats
    assert abs(community.share_of(pw, "muslim_league", "muslim") - 0.55) < 0.005     # of Muslim voters in the seats it contests
    assert community.seed(pw, "1956-02") == []                       # once


def test_league_org_grows_only_from_1956_and_only_with_a_base(pw):
    from kerala_sim.politics import community
    community.seed(pw, "1956-01")
    org0, ksc0 = dict(pw.party("muslim_league").org), dict(pw.party("kerala_state_congress").org)
    pw.year = 1955.0
    community.grow_org(pw, 1.0)
    assert pw.party("muslim_league").org == org0                      # gated on the year
    pw.year = 1956.0
    community.grow_org(pw, 1.0)
    L = pw.party("muslim_league").org
    assert L["malabar"] > org0["malabar"] and L["canara"] > org0["canara"] and L["malabar"] < 0.75
    assert L["travancore"] == org0["travancore"]                      # below min_org: no organisation to grow
    assert pw.party("kerala_state_congress").org == ksc0


def test_real_members_do_not_follow_an_invented_split(pw):
    """A-PO-W4b (user 2026-11-13): the crossing members are taken only from ◆ members; a real person stays with the old party."""
    wings.seed_wings(pw, "1956-01")
    ksc = [s for s, m in pw.members.items() if m.get("party") == "kerala_state_congress"]
    real = set(pw.reg.loc[pw.reg["real"].astype(str).str.strip().str.lower().isin(["true", "1", "r"]), "pid"])
    assert any(pw.members[s]["pid"] in real for s in ksc)                  # the fixture has real Congress members to protect
    pw.apply_shock({"id": "w", "engine": "politics", "type": "party_split", "party": "kerala_state_congress", "wing": "socialist",
                    "mlas": len(ksc) - 1, "years": [1956]}, 1956, None, force=True)
    crossed = [m for m in pw.members.values() if m.get("party") == "kerala_state_congress_socialist"]
    assert crossed and not any(m["pid"] in real for m in crossed)

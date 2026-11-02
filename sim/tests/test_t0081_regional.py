"""Tests for T-0081 item 3: regional language movements (D2, D3) and the TTNC (review round 2)."""
import math

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import election, movements, regional, sentiment
from kerala_sim.world import news as NEWS
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.runner import step_month


@pytest.fixture(scope="module")
def world_0101():
    """A world stepped through 1953-01 (movements seeded). Tests that mutate it restore what they change."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    step_month(w, Tick(1953, 1), canon_source=CanonSource())
    return w


def _pw(w):
    return w.by_key["politics"].pw


def _mov(pw, key):
    return next(m for m in pw.movements if m.key == key)


class FixedRNG:
    def __init__(self, x):
        self.x = x

    def random(self):
        return self.x


def test_regional_movements_off_before_1953():
    """Movements and TTNC party are absent before 1953-01, and the regional events are empty."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    src = CanonSource()
    for lbl in labels("1952-01", "1952-06"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
    pw = _pw(w)
    assert "tamil_taluk" not in [m.key for m in pw.movements]
    assert "canara" not in [m.key for m in pw.movements]
    assert "ttnc" not in [p.key for p in pw.parties]
    assert regional.events(Tick(1952, 12)) == []


def test_regional_movements_seeded_1953_01(world_0101):
    pw = _pw(world_0101)
    t, k = _mov(pw, "tamil_taluk"), _mov(pw, "canara")
    assert t.demand == "language_rights" and k.demand == "language_rights"
    assert t.radicalism > 0.1 and k.radicalism > 0.1
    assert t.endorse.get("ttnc") == 1.0
    p = pw.party("ttnc")
    assert p.short == "TTNC" and len(p.contested_seats) == 11


def test_movements_live_only_in_their_own_language_cells(world_0101):
    """The Tamil movement stands on Tamil speakers in its eleven seats; the Canara one on the non-Malayalam cells of Canara.
    Neither has any support among Malayalam speakers or outside its seats or division."""
    pw = _pw(world_0101)
    t, k = _mov(pw, "tamil_taluk"), _mov(pw, "canara")
    assert t.languages == [1] and k.languages == [1]
    assert float(t.support[..., 0].sum()) == 0.0 and float(k.support[..., 0].sum()) == 0.0
    names = np.array(pw.E.seats["name"])
    in_t = np.isin(names, regional.cfg()["movements"]["tamil_taluk"]["seats"])
    assert float(t.support[~in_t].sum()) == 0.0
    assert float(k.support[pw.E.div != 3].sum()) == 0.0
    assert 0.40 <= t.own_support(pw) <= 0.55          # TTNC voters / Tamil adults (A-RG4)
    assert 0.0 < k.own_support(pw) < 0.10


def test_movements_stay_in_their_cells_after_steps(world_0101):
    """After Bass diffusion steps, no support leaks into the Malayalam cells."""
    from copy import deepcopy
    pw = _pw(world_0101)
    for key in ("tamil_taluk", "canara"):
        m = deepcopy(_mov(pw, key))
        for _ in range(6):
            movements.step(m, pw, 1 / 12, pw.P)
        assert float(m.support[..., 0].sum()) == 0.0


def test_ttnc_contests_only_target_seats(world_0101):
    pw = _pw(world_0101)
    stand = election.contest(pw)
    j = [p.key for p in pw.parties].index("ttnc")
    standing = set(np.array(pw.E.seats["name"])[stand[:, j]])
    assert standing == set(regional.cfg()["movements"]["tamil_taluk"]["seats"])


def test_ttnc_vote_share_in_its_seats_matches_real(world_0101):
    """A-RG8: the TTNC takes about 44.5% of the votes in its seats on the 1953-01 state (1951-52 and 1954: 43-46%)."""
    from kerala_sim.politics import vote
    pw = _pw(world_0101)
    stand = election.contest(pw)
    out = vote.seat_votes(pw, pw.parties, stand, None)
    j = [p.key for p in pw.parties].index("ttnc")
    idx = np.where(stand[:, j])[0]
    share = out["const"][idx, j].sum() / out["const"][idx].sum()
    assert 0.42 <= share <= 0.47


# ----------------------------------------------------------------------------------------------- news
def _dated(id_):
    return next(e for e in NEWS.load(paths.SIM / "params" / "news_1953.yaml")["dated"] if e["id"] == id_)


def test_language_news_has_a_target_and_a_size_like_the_hazards():
    """The Andhra and SRC news carry the target of the `tamil` and `kannada` hazards and sizes in the approved range."""
    hz = NEWS.load(paths.SIM / "params" / "politics_news.yaml")["hazards"]
    for id_ in ("andhra_state", "src_announced"):
        e = _dated(id_)
        assert e["target"]["language"] == ["other"]
        assert set(e["target"]["division"]) == {"travancore", "canara"}
        assert 0.05 <= e["grievance"]["language"] <= max(hz["tamil"]["grievance"]["language"], 0.20)


def test_news_effects_reach_only_tamil_and_kannada_tulu_speakers(world_0101):
    """The language grievance the Andhra news adds sits only on the `other` language cells of Travancore and Canara."""
    pw = _pw(world_0101)
    base = {"events": [], "policy_effects": []}
    e = NEWS.event_of(_dated("andhra_state"))
    h0 = sentiment.hurts(pw, base, pw.P)["language"]
    h1 = sentiment.hurts(pw, {**base, "events": [e]}, pw.P)["language"]
    diff = h1 - h0
    mask = sentiment.filt(pw, e["target"])
    assert diff[mask == 0].max() == 0.0 and diff[mask == 0].min() == 0.0      # nothing outside the target
    assert diff[..., 0].max() == 0.0                                            # no Malayalam speaker anywhere
    div = pw.E.div
    assert diff[div == 1].max() == 0.0 and diff[div == 2].max() == 0.0           # nor Cochin or Malabar
    assert diff[(div == 0) | (div == 3)][..., 1].min() > 0.0
    assert math.isclose(float(diff[..., 1].max()), e["grievance"]["language"], rel_tol=1e-9)


def test_outside_push_is_a_bounded_constant():
    """The Madras push is an event of constant size from 1953-10 on, targeted at Tamil speakers in the eleven seats."""
    assert regional.events(Tick(1953, 9)) == []
    a = regional.events(Tick(1953, 10))
    b = regional.events(Tick(1956, 11))
    assert a == b and len(a) == 1
    assert a[0]["grievance"]["language"] == regional.cfg()["movements"]["tamil_taluk"]["outside_push"]
    assert a[0]["target"]["language"] == ["other"]


# ----------------------------------------------------------------------------------------------- escalation
def _escalations(pw, m, own, org, years, trials, seed, rad=0.5):
    """Fraction of trials in which the demand has left `language_rights` within `years` years, on a movement set to `own`
    support among its speakers and organisation `org`."""
    tmask = m.target_mask(pw)
    w = pw.E.W * tmask
    s0, d0, u0, r0, o0 = m.support.copy(), m.demand, m.unmet_years, m.radicalism, m.org
    m.support = np.where(tmask > 0, own, 0.0)
    rng = np.random.default_rng(seed)
    n_up = 0
    for _ in range(trials):
        m.demand, m.unmet_years, m.radicalism, m.org = "language_rights", 0.0, rad, org
        for i in range(12 * years):
            regional.step(pw, Tick(1953 + i // 12, 1 + i % 12), rng)
            if m.demand != "language_rights":
                n_up += 1
                break
    m.support, m.demand, m.unmet_years, m.radicalism, m.org = s0, d0, u0, r0, o0
    pw.proposals.clear()
    return n_up / trials


def test_escalation_multiplier_rises_with_support_and_org(world_0101):
    pw = _pw(world_0101)
    m = _mov(pw, "tamil_taluk")
    lad = regional.cfg()["demand_ladder"]
    tm = m.target_mask(pw)
    s0, o0 = m.support.copy(), m.org
    vals = []
    for own in (0.0, 0.01, 0.1, 0.3, 0.48, 0.9):
        m.support = np.where(tm > 0, own, 0.0)
        vals.append(regional.escalation_multiplier(m, pw, lad))
    assert vals == sorted(vals) and vals[0] == 0.0 and vals[-1] <= lad["mult_cap"]
    m.org = 1.0
    assert regional.escalation_multiplier(m, pw, lad) == lad["mult_cap"]
    m.support = np.where(tm > 0, 0.3, 0.0)
    m.org = 0.05
    low_org = regional.escalation_multiplier(m, pw, lad)
    m.org = 0.25
    assert low_org < regional.escalation_multiplier(m, pw, lad)
    m.support, m.org = s0, o0


def test_escalation_probability_rises_with_support(world_0101):
    """A movement with a real base escalates in a 4-year run far more often than one with almost none, which essentially
    never does (the first-build fault: 12 of 30 seeds for Canara at 0.2% support)."""
    pw = _pw(world_0101)
    m = _mov(pw, "tamil_taluk")
    p_real = _escalations(pw, m, own=0.48, org=0.25, years=4, trials=300, seed=1)
    p_mid = _escalations(pw, m, own=0.15, org=0.25, years=4, trials=300, seed=2)
    p_none = _escalations(pw, m, own=0.002, org=0.25, years=4, trials=300, seed=3)
    assert p_real > p_mid > p_none
    assert p_none <= 0.01
    assert p_real > 0.10


def test_canara_at_its_seed_essentially_never_escalates(world_0101):
    pw = _pw(world_0101)
    k = _mov(pw, "canara")
    p = _escalations(pw, k, own=k.own_support(pw), org=k.org, years=4, trials=300, seed=4, rad=0.3)
    assert p <= 0.01


# ----------------------------------------------------------------------------------------------- answers
def _last(pw, key):
    return next(p for p in reversed(pw.proposals) if p["shock"]["movement"] == key)


def test_demand_step_creates_proposal(world_0101):
    """Stepping up to autonomy and then transfer each emits a proposal for the user; none is approved or enacted."""
    pw = _pw(world_0101)
    m = _mov(pw, "tamil_taluk")
    k = _mov(pw, "canara")
    kd0 = k.demand
    d0, r0, u0, n0 = m.demand, m.radicalism, m.unmet_years, len(pw.proposals)
    m.demand, m.radicalism, m.unmet_years = "language_rights", 0.9, 5.0
    regional.step(pw, Tick(1953, 2), FixedRNG(0.0001))
    assert m.demand == "regional_autonomy"
    p1 = _last(pw, "tamil_taluk")
    assert p1["kind"] == "regional_demand" and p1["shock"]["approved"] is False and "regional autonomy" in p1["text"]
    regional.step(pw, Tick(1954, 2), FixedRNG(0.0001))
    assert m.demand == "transfer"
    p2 = _last(pw, "tamil_taluk")
    assert p2["shock"]["demand"] == "transfer" and p2["shock"]["target_state"] == "Madras" and p2["shock"]["approved"] is False
    regional.step(pw, Tick(1955, 2), FixedRNG(0.0001))
    assert m.demand == "transfer"                                   # the top of the ladder
    del pw.proposals[n0:]
    m.demand, m.radicalism, m.unmet_years = d0, r0, u0
    k.demand = kd0


def test_concession_falls_back_a_stage_and_stops_escalation(world_0101):
    pw = _pw(world_0101)
    m = _mov(pw, "tamil_taluk")
    k = _mov(pw, "canara")
    d0, c0, kd0 = m.demand, m.conceded, k.demand
    n0 = sum(p["shock"].get("movement") == "tamil_taluk" for p in pw.proposals)
    m.conceded = True
    m.demand = "transfer"
    regional.step(pw, Tick(1953, 3), FixedRNG(0.0))                  # a certain draw
    assert m.demand == "regional_autonomy"
    regional.step(pw, Tick(1953, 4), FixedRNG(0.0))
    assert m.demand == "language_rights"
    regional.step(pw, Tick(1953, 5), FixedRNG(0.0))                  # a certain draw cannot escalate a conceded movement
    assert m.demand == "language_rights"
    assert sum(p["shock"].get("movement") == "tamil_taluk" for p in pw.proposals) == n0     # (Canara, unconceded, may draw its own)
    m.demand, m.conceded, k.demand = d0, c0, kd0
    pw.proposals[:] = [p for p in pw.proposals if p["kind"] != "regional_demand"]


def test_concession_policy_co_opts_the_movement(world_0101):
    """The existing path: the `minority_language_rights` policy marks language movements conceded; co-optation then cuts support
    faster than it decays unconceded."""
    from copy import deepcopy
    pw = _pw(world_0101)
    m = _mov(pw, "tamil_taluk")
    a, b = deepcopy(m), deepcopy(m)
    b.conceded = True
    for _ in range(24):
        movements.step(a, pw, 1 / 12, pw.P)
        movements.step(b, pw, 1 / 12, pw.P)
    assert b.own_support(pw) < a.own_support(pw)
    assert b.own_support(pw) < 0.8 * m.own_support(pw)
    cfg_policies = __import__("yaml").safe_load((paths.SIM / "params" / "politics_policies.yaml").read_text(encoding="utf-8"))
    assert "language" in cfg_policies["minority_language_rights"]["concedes"]


# ----------------------------------------------------------------------------------------------- the run
def test_single_seed_run_stays_finite_and_news_does_not_accumulate():
    """1953-1956: finite throughout; the Tamil seats' language grievance stays bounded; Malayalam speakers' language grievance is
    untouched by the Andhra and SRC news; the news expires."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    max_tamil, max_mal = 0.0, 0.0
    expired_ok = False
    for lbl in labels("1953-01", "1956-12"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
        if w.halt:
            if str(w.halt.get("reason", "")).startswith("general election held"):
                w.halt = None
            else:
                pytest.fail(f"Unexpected halt at {lbl}: {w.halt}")
        ind = w.history[lbl]["indicators"]
        assert not math.isnan(ind.get("govt_approval_pct", 0.0))
        assert not math.isnan(ind.get("unrest", 0.0))
        pw = _pw(w)
        g = pw.griev["language"]
        assert np.isfinite(g).all()
        idx = np.isin(np.array(pw.E.seats["name"]), regional.cfg()["movements"]["tamil_taluk"]["seats"])
        max_tamil = max(max_tamil, float(g[idx][..., 1].max()))
        max_mal = max(max_mal, float(g[..., 0].max()))
        if lbl == "1954-04":     # Andhra news (1953-10, 6 months) is over; SRC (1953-12) still running
            ids = {i.get("id") for i in w.by_key["politics"].news_active}
            expired_ok = "andhra_state" not in ids
    assert expired_ok
    assert max_tamil < 0.30
    assert max_mal < 0.15
    for m in _pw(w).movements:
        if m.key in ("tamil_taluk", "canara"):
            sup = m.national(_pw(w).E.W)
            assert np.isfinite(sup) and np.isfinite(m.radicalism)
            assert 0.0 <= sup <= 1.0 and 0.0 <= m.radicalism <= 1.0

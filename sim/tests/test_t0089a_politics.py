"""Tests for T-0089 part A, the 1955 politics builds: the steering-shock bridge (from 1955 only), the age-and-literacy target (A-PO-C5), the
educated-unemployment grievance (A-PO-C1), party identification drift (A-PO-C2), the pinned bill (A-LG-P1) and unique private members' bill titles (G3)."""
import copy

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.legislature import bills as B
from kerala_sim.politics import sentiment
from kerala_sim.politics.params import c_params
from kerala_sim.world import news as NEWS
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.runner import step_month

pytestmark = pytest.mark.xdist_group("t0089a")


@pytest.fixture(scope="module")
def run():
    """The 1955 steering World stepped from 1955-01 to the February 1956 election (seed 1955), with the draws of each month and the pw at 1955-02."""
    steer = ST.load_file(paths.SIM / "steer" / "1955.yaml", 1955)
    w = ST.load_world(steer, 1955)
    src = CanonSource()
    out = {"w": w, "steer": steer, "draws": {}, "ind": {}, "pw": {}}
    for lb in labels(ST.first_label(w), "1956-02"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
        w.halt = None
        rec = w.history[lb]
        out["draws"][lb] = [d for d in rec.get("draws", []) if d.get("kind") == "steer"]
        out["ind"][lb] = rec["indicators"]
        if lb in ("1955-01", "1955-02", "1955-03", "1955-12"):
            out["pw"][lb] = copy.deepcopy(w.by_key["politics"].pw)
    return out


def ids(draws, lb):
    return {d["id"] for d in draws[lb]}


# ---- item 1: the bridge
def test_bridge_does_nothing_before_1955():
    s54 = ST.load_file(paths.SIM / "steer" / "1954.yaml", 1954)
    assert ST.bridge_active(s54) is False and ST.bridged(s54) == []
    s55 = ST.load_file(paths.SIM / "steer" / "1955.yaml", 1955)
    assert ST.bridge_active(s55) and len(ST.bridged(s55)) == 9
    forced = {**s54, "bridge": True, "shocks": s55["shocks"]}              # the bridge: true switch
    assert len(ST.bridged(forced)) == 9


def test_stories_without_a_split_multiplier_are_skipped():
    s55 = ST.load_file(paths.SIM / "steer" / "1955.yaml", 1955)
    got = {b["id"] for b in ST.bridged(s55)}
    assert "S3-soviet-visit-cpk" in got
    assert not got & {"S1-bandung-speech", "S2-dock-contract", "S4-kuttanad-strike", "S5-not-one-inch", "S6-fee-strike", "S7-private-industry", "S8-cpk-manifesto"}


def test_engine_inputs_are_untouched_before_1955(run):
    eng = run["w"].by_key["politics"]
    inp = {}
    old = getattr(eng.pw, "pid_drift", None)
    eng._c_inputs(run["w"], Tick(1954, 12), inp, 0.1)
    assert inp == {} and getattr(eng.pw, "pid_drift", None) == old
    assert run["w"].by_key["legislature"]._pinned_pre(run["w"], Tick(1954, 3)) == []


def test_each_type_applies_at_its_label(run):
    d = run["draws"]
    assert ids(d, "1955-01") >= {"cpk-india-axis", "cpk-cultural-front"}
    assert "agri-labour-unions" in ids(d, "1955-03") and "delimitation-act-1955" in ids(d, "1955-03")
    assert "students-federation" in ids(d, "1955-06")
    assert "kerala-raksha-samithi" in ids(d, "1955-10")
    assert "S3-soviet-visit-cpk" in ids(d, "1955-11")
    for lb, recs in d.items():                                             # nothing at another month
        for r in recs:
            assert r["label"] == lb and r["kind"] == "steer" and r["id"] and r["outcome"]
    assert not ids(d, "1955-02") & {"cpk-india-axis", "agri-labour-unions"}


def test_reposition_movements_and_story(run):
    pw = run["w"].by_key["politics"].pw
    cpk = pw.party("communist_party")
    from kerala_sim.politics.params import AXES
    assert cpk.anchor[AXES.index("india")] == -0.2
    mv = {m.key: m for m in pw.movements}
    assert {"agri-labour-1955", "students-1955", "raksha-1955"} <= set(mv)
    assert mv["agri-labour-1955"].endorse == {"communist_party": 1.0} and 0.3 < mv["agri-labour-1955"].radicalism < 0.5
    assert mv["students-1955"].endorse == {"communist_party": 0.8} and mv["students-1955"].issue == "jobs"
    assert mv["raksha-1955"].languages == [0]                              # Malayalam cells only
    assert mv["raksha-1955"].endorse == {} and "raksha" not in " ".join(p.key for p in pw.parties)    # a movement only, no party
    assert "NOT applied" in [d for d in run["draws"]["1955-10"] if d["id"] == "kerala-raksha-samithi"][0]["text"]
    # the labourers' union is seeded in the target class and the listed divisions only (it then spreads by the movement engine's Bass diffusion)
    from kerala_sim.politics.params import CLASSES, DIVS
    pw0 = copy.deepcopy(run["pw"]["1955-02"])
    from kerala_sim.world.engines.politics import Politics
    spawn = [b for b in ST.bridged(run["steer"], "politics") if b["id"] == "agri-labour-unions"][0]
    e = Politics()
    e.pw = pw0
    e.news_active = []
    w = run["w"]
    saved = w.steer
    w.steer = {**run["steer"], "shocks": [s for s in run["steer"]["shocks"] if s["id"] == "agri-labour-unions"]}
    e._bridge(w, Tick(1955, 3))
    w.steer = saved
    sup = {m.key: m for m in pw0.movements}["agri-labour-1955"].support
    k = CLASSES.index("labourer")
    assert sup[:, :, [i for i in range(len(CLASSES)) if i != k], :].max() == 0 and sup[:, :, k, :].max() > 0
    final = mv["agri-labour-1955"].support                                  # after the months of diffusion: still not in Canara
    assert final[np.isin(pw.E.div, [DIVS.index("canara")])].max() == 0 and mv["agri-labour-1955"].divisions == [0, 1, 2]
    # S3: the split hazard of the CPK is doubled for six months from November (two used by December's end, four left)
    hm = run["pw"]["1955-12"].hazard_mult
    assert hm["communist_party"][0] == 2.0 and hm["communist_party"][1] == 4
    assert pw.hazard_mult["communist_party"][1] == 2 and run["pw"]["1955-03"].hazard_mult is None


def test_split_hazard_multiplier_is_applied_and_expires():
    from kerala_sim.world.engines.politics import Politics
    e = Politics()

    class P:
        hazard_mult = {"communist_party": [2.0, 1]}
    e.pw = P()
    e._hazard_countdown()
    assert e.pw.hazard_mult is None                                        # expired: nothing is saved with it


def test_event_is_an_opinion_event_for_its_months(run):
    eng = run["w"].by_key["politics"]
    # January 1955 + 12 months: the cultural front is on the news list through December and gone after
    assert all(not str(it["source"]).startswith("steer:cpk-cultural-front") for it in eng.news_active)
    assert run["ind"]["1955-12"]["news_active"] >= 1


def test_pinned_bill_passes_by_july_and_the_election_sees_14_reserved(run):
    leg = run["w"].by_key["legislature"].leg
    b = leg.bills["pinned-delimitation-act-1955"]
    assert b.status == "act" and b.notes.startswith("pinned:")
    assert b.passed_iso[:7] <= "1955-07" and b.history[-1]["iso"][:7] <= "1955-08"
    assert b.act_title == "Delimitation and Representation of the People Act 1955"
    assert any("1955-03" <= h["iso"][:7] <= "1955-07" and h["stage"] == "introduced" for h in b.history)
    pw = run["w"].by_key["politics"].pw
    seats = pw.E.seats
    got = seats[seats.reserved == "SC"].groupby("division").size().to_dict()
    assert got == {"travancore": 7, "malabar": 4, "cochin": 2, "canara": 1}
    assert run["ind"]["1956-02"].get("election_held") == 1                 # the election was held on the 14-seat map
    assert (seats.reserved == "SC").sum() == 14
    assert pw.pid_drift == c_params()["c2"]["pid_drift"]


def test_pinned_bill_cannot_be_defeated_or_sent_to_committee():
    from kerala_sim.legislature.engine import Legislature
    b = B.make({"key": "p", "title": "X Bill, 1955", "notes": "pinned:x"})
    assert Legislature._pinned(b) and not Legislature._pinned(B.make({"key": "q", "title": "Y Bill, 1955", "notes": "routine"}))


# ---- item 2: the age-and-literacy target
def test_news_validation_accepts_age_and_literate():
    NEWS._validate_spec({"months": 2, "target": {"age": "young", "literate": True}})
    for bad in ({"age": "ancient"}, {"literate": "yes"}, {"height": 1}):
        with pytest.raises(ValueError):
            NEWS._validate_spec({"months": 2, "target": bad})


def test_target_weight_is_young_share_times_literacy(run):
    pw = run["pw"]["1955-01"]
    m = sentiment.filt(pw, {"age": "young", "literate": True})
    assert np.allclose(m, c_params()["c5"]["young_share"] * pw.E.lit)
    assert np.allclose(sentiment.filt(pw, {"age": "young"}), c_params()["c5"]["young_share"])
    assert np.allclose(sentiment.filt(pw, {"literate": False}), 1 - pw.E.lit)
    both = sentiment.filt(pw, {"age": "young", "literate": True, "class": ["worker"]})
    assert both[:, :, 0, :].max() == 0 and both[:, :, 3, :].max() > 0       # still intersects with the other keys


# ---- items 3 and 4
def test_c1_moves_jobs_only_and_only_by_young_literacy(run):
    pw = run["pw"]["1955-02"]
    h0 = sentiment.hurts(pw, {"unemployment": 0.10}, pw.P)
    h1 = sentiment.hurts(pw, {"unemployment": 0.10, "edu_unemp": 0.2}, pw.P)
    for iss in h0:
        if iss != "jobs":
            assert np.array_equal(h0[iss], h1[iss])
    diff = h1["jobs"] - h0["jobs"]
    assert diff.min() >= 0 and diff.max() > 0
    assert np.allclose(diff, np.minimum(h0["jobs"] + 0.2 * 0.28 * pw.E.lit, 2) - h0["jobs"])
    assert np.corrcoef(diff.ravel(), pw.E.lit.ravel())[0, 1] > 0.99          # larger where literacy is


def test_c1_is_fed_by_unemployment_and_school_leavers(run):
    w = run["w"]
    eng = w.by_key["politics"]
    inp = {}
    eng._c_inputs(w, Tick(1955, 6), inp, 0.12)
    c = c_params()["c1"]
    assert inp["edu_unemp"] == pytest.approx(c["coef"] * 0.12 * eng._school_leavers(w, Tick(1955, 6)))
    assert 0.0 <= eng._school_leavers(w, Tick(1955, 6)) <= 2.0
    inp2 = {}
    eng._c_inputs(w, Tick(1955, 6), inp2, 0.24)
    assert inp2["edu_unemp"] == pytest.approx(2 * inp["edu_unemp"])


def test_c2_party_identification_drifts_toward_intention(run):
    pw0 = copy.deepcopy(run["pw"]["1955-03"])
    pw1 = copy.deepcopy(pw0)
    pw0.pid_drift = 0.0
    pw1.pid_drift = 0.6
    sh, _ = pw1.intention_cells()
    before = {k: v.copy() for k, v in pw1.PID.items()}
    pw0._adapt_and_hazards(1 / 12, np.random.default_rng(5))
    pw1._adapt_and_hazards(1 / 12, np.random.default_rng(5))
    for j, k in enumerate(pw1.keys()):
        assert np.array_equal(pw0.PID[k], before[k])                       # off: nothing moves between elections
        assert np.allclose(pw1.PID[k], before[k] + 0.6 / 12 * (sh[..., j] - before[k]))


# ---- item 6: G3
def test_g3_titles_are_unique_from_1955_and_old_years_unchanged():
    rng = np.random.default_rng(3)
    used = set()
    titles = []
    for i in range(40):
        topic = list(B.PMB_POOL_1955)[i % 10]
        b = B.pmb(1955, topic, rng, "A", "ksc", None, np.zeros(6), used)
        titles.append(b.title)
    assert len(titles) == len(set(titles)) and not any("(No." in t for t in titles)
    assert all(t.endswith("Bill, 1955") for t in titles)
    # a pool is spent topic by topic: only then does a repeat get a number
    used2 = set()
    out = [B.pmb(1955, "jobs", rng, "A", "ksc", None, np.zeros(6), used2).title for _ in range(len(B.PMB_POOL_1955["jobs"]) + 1)]
    assert len(set(out)) == len(out) and "(No. 2)" in out[-1]
    # 1952-54: the old subjects, the old rule
    rng = np.random.default_rng(3)
    for y in (1952, 1953, 1954):
        t = B.pmb(y, "jobs", rng, "A", "ksc", None, np.zeros(6), set()).title
        assert t == f"{B.PMB_SUBJECTS['jobs'][0]} Bill, {y}"


# ---- the 1955 run review (2026-11-04)
def test_securities_act_is_a_pinned_bill_with_an_act_number(run):
    """A-LG-P2: C2's Act goes through the legislature (Finance, no seat effect), so it carries an Act number; the exchanges engine has it in force in August."""
    leg = run["w"].by_key["legislature"].leg
    b = leg.bills["pinned-securities-act-1955"]
    assert b.status == "act" and b.act_title == "Securities and Forward Contracts Act 1955" and b.act_no
    assert b.passed_iso[:7] <= "1955-07"
    assert (run["w"].by_key["politics"].pw.E.seats.reserved == "SC").sum() == 14       # no seat effect of its own


def test_unemployment_does_not_climb_within_the_year(run):
    """A-LB-12: from 1955-02 the force is counted when the plan's workers arrive; within 1955 the rate moves only with the light-manufacturing jobs
    (before, it climbed about 0.2 points a month, 4.7 to 6.7 in 1954)."""
    u = [run["ind"][f"1955-{m:02d}"]["labour_unemployment_pct"] for m in range(2, 13)]
    assert max(u) - min(u) < 0.5
    assert u[-1] <= u[0] + 0.05                                              # the new jobs push it down, never up

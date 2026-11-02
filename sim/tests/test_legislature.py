"""Legislature engine tests. Run from sim/: ../.venv/Scripts/python -m pytest tests/test_legislature.py -q
World-level tests use the saved 1946 back-fill state (runs/pol-1946-backfill-s1946/)."""
import copy
import datetime as dt
import json
import re

import numpy as np
import pytest

from kerala_sim.legislature import ConstitutionProcess, Legislature, step
from kerala_sim.legislature import bills as B
from kerala_sim.legislature import votes as V
from kerala_sim.legislature.params import AXES, load
from kerala_sim.paths import RUNS, STATE
from kerala_sim.politics.world import PoliticalWorld

STATE_DIR = RUNS / "pol-1946-backfill-s1946"
needs_state = pytest.mark.skipif(not (STATE_DIR / "state.json").exists(), reason="run the 1946 back-fill first")
DATE_RE = re.compile(r"^\d{1,2} (January|February|March|April|May|June|July|August|September|October|November|December)$")


@pytest.fixture(scope="module")
def pw():
    return PoliticalWorld.load(STATE_DIR, STATE / "politicians.csv")


def fresh(pw, seed=1, **kw):
    rng = np.random.default_rng(seed)
    leg = Legislature.from_politics(pw, run_id="test-leg", rng=rng, start_iso=kw.pop("start_iso", "1947-08-16"),
                                    **kw)
    return leg, rng


# ------------------------------------------------------------------------------------------------ params and votes
def test_params_have_ids_and_canon_defaults():
    P = load()
    assert P["assembly_seats"] == 160 and P["term_years"] == 5
    assert P["state_council"]["seats"] == 37 and P["state_council"]["mode"] == "mixed"
    assert P["state_council"]["elected"] + P["state_council"]["nominated"] == 37
    assert P["session_months"] == {"spring": [2, 3], "budget": [7, 8], "winter": [11, 12]}
    assert set(P["axis_weights"]) >= {"land", "wages", "general", "citizenship"}


def test_utility_and_lines():
    P = load()
    q = np.zeros(6)
    s = np.array([0.2, 0, 0, 0, 0, 0])
    assert V.utility([0.5, 0, 0, 0, 0, 0], q, s, np.ones(6)) > 0      # moves policy toward the member
    assert V.utility([-0.5, 0, 0, 0, 0, 0], q, s, np.ones(6)) < 0


@needs_state
def test_house_from_politics(pw):
    leg, _ = fresh(pw)
    h = leg.house
    assert len(h.members) == 160 and h.gov_seats() == 140
    assert h.seats()["communist_party"] == 13 and h.seats()["muslim_league"] == 3
    names = {m.name: m for m in h.members}
    assert names["A. K. Gopalan"].party == "communist_party" and names["A. K. Gopalan"].seat == "Payyanur"
    assert sum(m.speaker for m in h.members) == 1 and len(h.voting()) == 159
    assert len(h.council) == 37 and sum(1 for c in h.council if c["kind"] == "nominated") == 15


@needs_state
def test_dead_member_is_never_named(pw):
    """A member who died in office keeps the seat's party (the by-election is run outside the World) but is never
    drawn as a mover or named as a leader (the 1953 run had O. Kunhiraman Channar, d. 1952, move a bill)."""
    leg, _ = fresh(pw)
    cpk = [m for m in leg.house.members if m.party == "communist_party" and not m.speaker and not m.minister]
    for m in cpk[1:]:
        m.dead = True
    rng = np.random.default_rng(3)
    assert {leg._member_of("communist_party", rng, backbench=True) for _ in range(20)} == {cpk[0].name}
    cpk[0].dead = True
    assert leg._member_of("communist_party", rng, backbench=True) == "a member"


@needs_state
def test_division_counts_and_lines(pw):
    leg, rng = fresh(pw)
    b = B.make({"title": "Test Bill, 1948", "shift": {"econ": 0.1}, "tags": ["land"], "controversy": 0.5})
    d = V.division(leg.house, b, leg.sq, leg.P, rng, "test", major=True)
    assert d["ayes"] + d["noes"] + d["abstentions"] + d["absent"] + d["walkout"] == 159
    assert d["lines"]["kerala_state_congress"] == "aye" and d["carried"]
    w = V.division(leg.house, b, leg.sq, leg.P, rng, "test", major=True, walkouts=("communist_party",))
    assert w["walkout"] == 13 and w["by_party"]["communist_party"]["aye"] == 0


@needs_state
def test_tie_goes_against_the_motion(pw):
    leg, rng = fresh(pw)
    h = leg.house
    b = B.make({"title": "Tie Bill, 1948", "shift": {"econ": 0.1}})
    P = dict(leg.P, attendance={"ordinary": 1.0, "major": 1.0}, rebel={"r0": 0.0, "theta": 1, "scale": 1, "cross": 0})
    voters = h.voting()
    ln = {k: "abstain" for k in h.parties}
    for i, m in enumerate(voters[:20]):
        m.party = "kerala_state_congress" if i < 10 else "communist_party"
    for m in voters[20:]:
        m.party = "independents"
    ln.update({"kerala_state_congress": "aye", "communist_party": "no", "independents": "abstain"})
    d = V.division(h, b, leg.sq, P, rng, "tie", major=True, line_override=ln, government_motion=False)
    assert d["ayes"] == d["noes"] == 10 and not d["carried"] and d["casting_vote"]


# ------------------------------------------------------------------------------------------------ the contract
@needs_state
def test_step_contract_and_events(pw):
    leg, rng = fresh(pw)
    leg.add_agenda([{"title": "Kerala Citizenship Bill, 1947", "priority": 1, "urgency": 0.9, "controversy": 0.3,
                     "tags": ["citizenship"], "shift": {"identity": 0.1}, "earliest": "1947-08"}])
    out = leg.step((1947, 8), rng, [])
    assert set(out) == {"indicators", "events", "proposals", "state"}
    assert out["indicators"]["leg_sittings"] > 0
    for e in out["events"]:
        assert {"date", "section", "marker", "text", "run_id", "importance", "links"} <= set(e)
        assert e["section"] in ("law", "politics", "draws") and e["marker"] == "(S: test-leg)"
        assert DATE_RE.match(e["date"]), e["date"]
        assert e["importance"] in ("high", "medium", "low")
    json.dumps(out["state"])                               # JSON-serialisable


@needs_state
def test_sittings_on_weekdays_in_session_months(pw):
    leg, rng = fresh(pw)
    for y, m in [(1947, mm) for mm in range(8, 13)] + [(1948, mm) for mm in range(1, 13)]:
        leg.step((y, m), rng, [])
    sess = [s for s in leg.sessions if s["dates"]]
    assert len(sess) >= 4
    for s in sess:
        for iso in s["dates"]:
            d = dt.date.fromisoformat(iso)
            assert d.weekday() < 5
            if not s["special"]:
                assert d.month in leg.P["session_months"][s["kind"]]
    assert all(iso >= "1947-08-16" for s in sess for iso in s["dates"])


@needs_state
def test_save_load_roundtrip_is_seamless(pw, tmp_path):
    a, ra = fresh(pw, seed=7)
    b, rb = fresh(pw, seed=7)
    agenda = [{"title": "Kerala Test Bill, 1947", "priority": 1, "urgency": 0.8, "controversy": 0.4, "clauses": 20,
               "tags": ["land"], "shift": {"econ": 0.1}, "earliest": "1947-08"}]
    a.add_agenda(copy.deepcopy(agenda))
    b.add_agenda(copy.deepcopy(agenda))
    ev_a, ev_b = [], []
    for m in range(8, 13):
        ev_a += [e["text"] for e in a.step((1947, m), ra, [])["events"]]
    for m in range(8, 10):
        ev_b += [e["text"] for e in b.step((1947, m), rb, [])["events"]]
    b.save(tmp_path / "leg.json")
    b2 = Legislature.load(tmp_path / "leg.json")
    for m in range(10, 13):
        ev_b += [e["text"] for e in b2.step((1947, m), rb, [])["events"]]
    assert ev_a == ev_b


@needs_state
def test_module_level_step(pw):
    leg, rng = fresh(pw)
    st = {"legislature": leg.to_dict(), "politics_signals": {"approval": 0.4, "unrest": 0.02}}
    out = step(st, (1947, 8), rng, [])
    assert out["state"]["legislature"]["house"]["approval"] == 0.4
    out2 = step(out["state"], (1947, 9), rng, [])
    assert "indicators" in out2


# ------------------------------------------------------------------------------------------------ business
@needs_state
def test_bill_becomes_act_and_budget_runs(pw):
    leg, rng = fresh(pw, first_budget_year=1948)
    leg.add_agenda([{"title": "Kerala Test Tenancy Bill, 1948", "priority": 1, "urgency": 0.7, "controversy": 0.7,
                     "clauses": 40, "tags": ["land"], "shift": {"econ": 0.2}, "earliest": "1948-02",
                     "canon_session": "1948-02"}])
    leg.set_fiscal(1948, {"label": "ME 1124", "revenue": 2000, "expenditure": 1900})
    events = []
    for y, m in [(1947, mm) for mm in range(8, 13)] + [(1948, mm) for mm in range(1, 13)]:
        events += leg.step((y, m), rng, [])["events"]
    b = leg.bills["kerala_test_tenancy_bill_1948"]
    assert b.status == "act" and b.act_no.endswith("of 1948")
    assert b.passed_iso[:7] in ("1948-02", "1948-03")          # canon session honoured
    titles = [a["title"] for a in leg.acts]
    assert any(t.startswith("Kerala Appropriation") and t.endswith("1948") for t in titles)
    assert "Kerala Finance Act 1948" in titles
    assert any("presents the budget for ME 1124" in e["text"] for e in events)
    nums = [a["no"] for a in leg.acts if a["year"] == 1948]
    assert nums == list(range(1, len(nums) + 1))                # numbered in order of assent
    isos = [a["iso"] for a in leg.acts if a["year"] == 1948]
    assert isos == sorted(isos)


@needs_state
def test_no_confidence_carried_is_a_proposal(pw):
    leg, rng = fresh(pw)
    h = leg.house
    for m in h.members:                                          # a house where the opposition has the numbers
        if m.party == "kerala_state_congress" and not m.minister and not m.speaker and rng.random() < 0.6:
            m.party = "communist_party"
            m.pos = h.parties["communist_party"]["pos"]
    for k in h.parties:
        h.parties[k]["seats"] = sum(1 for m in h.members if m.party == k)
    leg._events, leg._month_stats = [], {k: 0 for k in ("no_confidence", "divisions", "walkouts")}
    leg.session = {"stats": {"divisions": 0, "walkouts": 0}}
    leg._no_confidence("1948-02-10", rng)
    assert any(p["kind"] == "government_fall" and p["shock"]["approved"] is False for p in leg.proposals)


@needs_state
def test_ordinance_and_replacement(pw):
    leg, rng = fresh(pw)
    P = dict(leg.P)
    leg.P["ordinance_background"] = 3.0
    out = leg.step((1947, 9), rng, [])
    assert out["indicators"]["leg_ordinances"] >= 1
    o = leg.ordinances[0]
    assert o["status"] == "in_force" and o["bill"] in leg.bills
    rb = leg.bills[o["bill"]]
    assert rb.ordinance == o["title"] and rb.priority == 1


@needs_state
def test_council_abolished_and_delay(pw):
    leg, rng = fresh(pw, P_over={"state_council": {"mode": "abolished"}})
    assert leg.house.council == []
    leg2, rng2 = fresh(pw)
    b = B.make({"title": "Kerala Crown Powers Bill, 1948", "shift": {"crown": -0.5}, "tags": ["crown"],
                "controversy": 0.9})
    leg2.add_agenda([b])
    leg2.session = {"council_queue": [b.key], "stats": {}}
    leg2._events = []
    for c in leg2.house.council:                                   # a hostile Council
        c["party"], c["pos"] = "crown_nominee", [0, 0, 0, 1.0, 0, 0]
    leg2._council(b, "1948-03-01", rng2)
    assert b.council_delay_until > "1948-08-01"


# ------------------------------------------------------------------------------------------------ constitution
@needs_state
def test_constitution_proposals(pw):
    leg, rng = fresh(pw)
    cp = ConstitutionProcess(leg)
    out = cp.propose_call((1947, 11), rng, pw)
    assert abs(sum(v["p"] for v in out["call"].values()) - 1) < 1e-9
    assert abs(sum(v["p"] for v in out["form"].values()) - 1) < 1e-9
    kinds = [p["kind"] for p in leg.proposals]
    assert {"constitution_call", "constitution_form", "constitution_questions_preview"} <= set(kinds)
    assert all(p["shock"]["approved"] is False for p in leg.proposals)
    assert leg.constitution["stage"] == "call_proposed"          # nothing applied
    for q in out["questions"].values():
        assert abs(sum(q["p"].values()) - 1) < 1e-9
    assert out["form"]["elected_ca"]["size"] > 100                 # through the politics election machinery


@needs_state
def test_constitution_process_advances_only_on_approval(pw):
    leg, rng = fresh(pw)
    ConstitutionProcess(leg).propose_call((1947, 11), rng, pw)
    leg.step((1948, 1), rng, [])
    assert leg.constitution["stage"] == "call_proposed"
    leg.constitution["form_options"]["assembly_as_ca"]["duration_months"]["median"] = 6
    sh = {"engine": "legislature", "type": "constitution", "decision": "form", "value": "assembly_as_ca",
          "approved": True}
    leg.step((1948, 4), rng, [sh])
    kinds = []
    for y, m in [(1948, mm) for mm in range(5, 13)] + [(1949, mm) for mm in range(1, 13)]:
        kinds += [p["kind"] for p in leg.step((y, m), rng, [])["proposals"]]
    assert leg.constitution["sittings"] > 0
    assert "constitution_question" in kinds and "constitution_adopt" in kinds


# ------------------------------------------------------------------------------------------------ the demo
@needs_state
def test_demo_1947_48(tmp_path):
    from kerala_sim.legislature.demo_1947_48 import run
    r = run(1947, out=tmp_path, verbose=False)
    acts = {a["title"] for a in r["leg"].acts}
    for t in ("Kerala Citizenship Act 1947", "Reserve Bank of Kerala Act 1947", "Malabar and Canara Tenancy Act 1948",
              "Kerala Defence Force Act 1948", "Atomic Minerals Act 1948", "Minimum Wages Act 1948",
              "Kerala Finance Act 1948"):
        assert t in acts, t
    ten = r["leg"].bills["malabar_and_canara_tenancy_bill_1948"]
    assert ten.passed_iso[:7] in ("1948-02", "1948-03")              # canon P1: the February-March 1948 session
    kinds = {p["kind"] for p in r["proposals"]}
    assert {"constitution_call", "constitution_form"} <= kinds
    assert (tmp_path / "events.md").exists() and (tmp_path / "acts.csv").exists()

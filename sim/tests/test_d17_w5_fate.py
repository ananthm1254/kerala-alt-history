"""D17 W5: the depends_on grammar, the margin rule, reopening, the fate engine in shadow, and V2 (the shadow changes no indicator)."""
from __future__ import annotations

import csv

import pytest

from kerala_sim import paths
from kerala_sim.world import fate as F, runner as R, steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines.worldfate import WorldFate
from kerala_sim.world.twin import Twin

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
HAVE = (paths.RUNS / W1955).is_dir() and STEER.is_file()


@pytest.fixture(scope="module")
def events():
    return F.load_events()


def ev(i, dep, date="1960-01"):
    return {"id": i, "date": date, "depends_on": dep, "title": i, "place": "India"}


# ---- grammar --------------------------------------------------------------------------------------------------------------------------------------

def test_parse_every_kind():
    assert F.parse("") == [] and F.parse("none") == []
    t = F.parse("level(india.reserves_cover_weeks < 6.5)")[0]
    assert (t.kind, t.var, t.op, t.value) == ("level", "india.reserves_cover_weeks", "<", 6.5)
    t = F.parse("level(india.reserves_cover_weeks >= gap:x_threshold)")[0]
    assert t.value is None and t.gap == "x_threshold"
    t = F.parse("margin(india.election.lead_seats, 22, seats)")[0]
    assert (t.kind, t.value, t.unit) == ("margin", 22.0, "seats")
    t = F.parse("person(V. K. Krishna Menon; Union Minister for Defence)")[0]
    assert (t.name, t.office) == ("V. K. Krishna Menon", "Union Minister for Defence")
    t = F.parse("event(IND-1956-01-PL480)")[0]
    assert t.event_id == "IND-1956-01-PL480"
    assert [x.kind for x in F.parse("event(a:1) & margin(india.election.lead_seats, 5, seats)")] == ["event", "margin"]


@pytest.mark.parametrize("bad", ["level(x)", "margin(india.election.lead_seats, seats)", "maybe", "event()", "none & event(a)", "level(a.b ~ 3)"])
def test_parse_rejects(bad):
    with pytest.raises(F.GrammarError):
        F.parse(bad)


def test_validator_catches_each_mistake():
    base = {"a": ev("a", "", "1957-01"), "b": ev("b", "event(a)", "1958-01")}
    assert F.validate(base) == []
    assert F.validate({**base, "a": ev("a", "event(b)", "1957-01")}), "a cycle"
    assert F.validate({**base, "b": ev("b", "event(zz)")}), "unknown event"
    assert F.validate({**base, "b": ev("b", "event(a)", "1956-01")}), "depends on a later event"
    assert F.validate({**base, "b": ev("b", "level(nope.var < 3)")}), "unknown variable"
    assert F.validate({**base, "b": ev("b", "margin(india.reserves_cover_weeks, 3, weeks)")}), "a level variable used as a margin"
    assert F.validate({**base, "b": ev("b", "margin(india.election.lead_seats, 3, points)")}), "wrong unit"
    assert F.validate({**base, "b": ev("b", "margin(india.election.lead_seats, 0, seats)")}), "a zero margin"
    assert F.validate({**base, "b": ev("b", "person(Nobody; Nothing)")}, persons=[{"name": "X", "office": "Y"}]), "a person not in the table"
    assert F.validate({**base, "b": ev("b", "event(a)")}, sources={}) == ["b: a condition with no source"]
    assert F.validate({"b": {**base["b"], "depends_on": "margin(india.election.lead_seats, 3, seats)"}}, sources={"b": {"source": "", "depends_on": "x"}})


def test_the_event_table_is_sound(events):
    src = F.load_sources()
    persons = Twin().persons
    assert F.validate(events, persons=persons, sources=src) == []
    filled = {i for i, e in events.items() if e["depends_on"]}
    assert filled == set(src) and len(filled) == 23
    for i in filled:
        assert src[i]["source"].strip() and src[i]["why"].strip()


def test_the_table_has_only_pre_1957_replays_before_the_window(events):
    assert not [i for i, e in events.items() if e["depends_on"] and e["date"] < "1957-01"]


# ---- the margin rule ------------------------------------------------------------------------------------------------------------------------------

M = ev("e", "margin(india.election.lead_seats, 22, seats)")


@pytest.mark.parametrize("delta,status", [(0, "holds"), (-21.9, "holds"), (-22, "holds"), (-22.1, "fork"), (-500, "fork"), (+500, "holds"), (None, "holds")])
def test_a_delta_smaller_than_the_real_margin_never_forks(delta, status):
    d = {} if delta is None else {"india.election.lead_seats": delta}
    assert F.evaluate_event(M, d, {})["status"] == status


def test_a_margin_in_a_gap_never_forks():
    e = ev("e", "margin(india.election.lead_seats, gap:coalition_count, seats)")
    v = F.evaluate_event(e, {"india.election.lead_seats": -9999}, {})
    assert v["status"] == "gap" and v["terms"][0]["gap"] == "coalition_count"


def test_the_margin_rule_over_the_real_table(events):
    """For every election with a real margin: a delta of 99% of the margin never forks, 101% does."""
    n = 0
    for e in events.values():
        for t in F.parse(e["depends_on"]):
            if t.kind == "margin" and t.value:
                n += 1
                assert F.evaluate_event(e, {t.var: -0.99 * t.value}, {})["status"] == "holds", e["id"]
                assert F.evaluate_event(e, {t.var: -1.01 * t.value}, {})["status"] == "fork", e["id"]
    assert n == 13


# ---- levels, persons, events ------------------------------------------------------------------------------------------------------------------------

L = ev("l", "level(india.reserves_cover_weeks < 6)")
V = "india.reserves_cover_weeks"


def test_level_holds_fails_gaps_and_inconsistency():
    assert F.evaluate_event(L, {V: +1.0}, {V: 4.0})["status"] == "holds"          # 5 < 6
    assert F.evaluate_event(L, {V: +2.5}, {V: 4.0})["status"] == "fork"           # 6.5 is not < 6
    assert F.evaluate_event(L, {}, {V: 4.0})["status"] == "holds"                 # no delta is no change
    assert F.evaluate_event(L, {V: +9}, {})["status"] == "gap"                    # no record value: a named gap, never a fork
    assert F.evaluate_event(L, {V: +9}, {V: 7.0})["status"] == "inconsistent"     # the record itself breaks the condition
    g = ev("g", "level(india.reserves_cover_weeks < gap:t)")
    assert F.evaluate_event(g, {V: 99}, {V: 1.0})["status"] == "gap"


def test_a_fork_carries_its_evidence():
    t = F.evaluate_event(L, {V: +2.5}, {V: 4.0})["terms"][0]
    assert t["record"] == 4.0 and t["delta"] == 2.5 and t["value"] == 6.5 and t["threshold"] == 6 and "Kerala" in t["chain"]


def test_person_and_event_terms():
    p = ev("p", "person(A. K. Antony; Defence)")
    assert F.evaluate_event(p, {}, {}, absent_persons={"A. K. Antony"})["status"] == "fork"
    assert F.evaluate_event(p, {}, {}, absent_persons={"Someone Else"})["status"] == "holds"
    d = ev("d", "event(x)")
    assert F.evaluate_event(d, {}, {}, forked={"x"})["status"] == "fork"
    assert F.evaluate_event(d, {}, {}, forked={"y"})["status"] == "holds"
    both = ev("b", "event(x) & margin(india.election.lead_seats, 5, seats)")
    assert F.evaluate_event(both, {"india.election.lead_seats": -9}, {}, forked=set())["status"] == "fork"


def test_replay_when_no_condition():
    assert F.evaluate_event(ev("r", ""), {V: 1e9}, {})["status"] == "replay"


# ---- reopening ------------------------------------------------------------------------------------------------------------------------------------

CHAIN = {"a": ev("a", "margin(india.election.lead_seats, 5, seats)", "1957-02"), "b": ev("b", "event(a)", "1958-06"),
         "c": ev("c", "event(b)", "1959-01"), "d": ev("d", "", "1959-02"), "e": ev("e", "event(d)", "1960-01")}


def test_dependents_are_transitive_and_dated():
    assert F.dependents(CHAIN, "a") == ["b", "c"] and F.dependents(CHAIN, "d") == ["e"] and F.dependents(CHAIN, "c") == []


def _engine(events):
    w = WorldFate()
    w.events = events
    for i, e in events.items():
        w.by_month.setdefault(F.month_of(e), []).append(i)
    return w


def test_a_fork_reopens_what_rests_on_it_and_the_cascade_follows():
    w = _engine(CHAIN)
    m = w.check_month("1957-02", {}, deltas={"india.election.lead_seats": -6}, records={})
    assert [f["id"] for f in m["forks"]] == ["a"]
    assert [(r["id"], r["because"], r["when"], r["status"]) for r in m["reopened"]] == [("b", "a", "pending", "fork"), ("c", "a", "pending", "fork")]
    assert set(w.forked) == {"a", "b", "c"}
    later = w.check_month("1958-06", {}, deltas={}, records={})            # b falls due: already a would-be fork, not reported twice
    assert later["forks"] == [] and later["already_forked"] == ["b"]
    assert w.check_month("1959-01", {}, deltas={}, records={})["already_forked"] == ["c"]
    assert w.check_month("1959-02", {}, deltas={}, records={})["replay"] == ["d"]            # an event with no dependency on a fork replays


def test_no_fork_leaves_dependents_alone():
    w = _engine(CHAIN)
    m = w.check_month("1957-02", {}, deltas={"india.election.lead_seats": -4}, records={})
    assert m["forks"] == [] and m["reopened"] == [] and m["holds"] == ["a"] and w.forked == {}


def test_a_past_dependent_is_marked_past():
    w = _engine({**CHAIN, "a": ev("a", "margin(india.election.lead_seats, 5, seats)", "1960-02")})
    m = w.check_month("1960-02", {}, deltas={"india.election.lead_seats": -6}, records={})
    assert {r["id"]: r["when"] for r in m["reopened"]} == {"b": "past", "c": "past"}


# ---- the engine over the real table ---------------------------------------------------------------------------------------------------------------

def test_the_1957_election_forks_only_past_its_real_margin(events):
    w = _engine(events)
    assert w.check_month("1957-02", {}, deltas={"india.election.lead_seats": -122})["forks"] == []
    w = _engine(events)
    f = w.check_month("1957-02", {}, deltas={"india.election.lead_seats": -124})["forks"]
    assert [x["id"] for x in f] == ["india_general_elections:1957"] and f[0]["failing"][0]["real_margin"] == 123.0


def test_replay_of_every_month_with_no_delta_has_no_fork(events):
    """The gate in the unit: 1957 to 2028 with nothing published (and with zeros) is a pure replay."""
    for deltas in (None, {k: 0.0 for k in F.VARS}):
        w = _engine(events)
        n_due = n_gap = 0
        for y in range(1957, 2029):
            for m in range(1, 13):
                out = w.check_month(f"{y}-{m:02d}", {}, deltas=deltas, records={})
                assert out["forks"] == [] and out["reopened"] == [] and out["inconsistent"] == [], out["label"]
                n_due += len(out["due"])
                n_gap += len(out["gaps"])
        assert n_due == sum(1 for e in events.values() if e["date"] >= "1957-01") and n_gap == 8 + 1 and w.forked == {}


def test_persons_default_absent_would_fork_a_person_event(events):
    """P-2 lists every Kerala-born office-holder as absent, so a person condition forks by design; the table has none in 1957 (so no false fork)."""
    assert not [e for e in events.values() if "person(" in e["depends_on"]]
    w = _engine({"p": ev("p", "person(V. K. Krishna Menon; Defence)", "1960-01")})
    wd = {"persons": {"absent": [{"name": "V. K. Krishna Menon"}]}}
    assert [f["id"] for f in w.check_month("1960-01", wd)["forks"]] == ["p"]


# ---- the shadow engine in the World -------------------------------------------------------------------------------------------------------------

def test_engine_is_registered_off_before_1957_and_shadow_after():
    from kerala_sim.world.modes import Modes
    m = Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml")
    for y in (1947, 1952, 1956):
        assert m.resolve("worldfate", y) == "off"
    assert m.resolve("worldfate", 1957) == "shadow" and m.resolve("worldfate", 2000) == "shadow"


@pytest.mark.skipif(not HAVE, reason="needs the approved 1955 World and the scratch 1956 steering file")
@pytest.mark.xdist_group("worlddelta")
def test_v2_the_shadow_changes_no_indicator_and_1956_is_untouched():
    from conftest import d17_on
    def arm(off: bool):
        st = S.load_file(STEER)
        st["start_from"] = str(paths.RUNS / W1955)
        w = S.load_world(st, 1956, runs_root=paths.RUNS)
        if off:
            w.modes = w.modes.with_override(["worldfate"], "1947-", "off")
        recs = {}
        orig = R.step_month

        def step(world, tick, *a, **k):
            rec = orig(world, tick, *a, **k)
            recs[tick.label] = (dict(rec["indicators"]), len(rec["posts"]), rec["by_engine"]["worldfate"]["mode"], world.shadow.get("worldfate", {}).get("month"))
            return rec

        R.step_month = step
        try:
            R.run(w, S.first_label(w), "1957-03", canon_source=CanonSource(runs_root=paths.RUNS))
        finally:
            R.step_month = orig
        return recs

    on, off = d17_on("worldfate", "month", last="1957-03"), arm(True)
    assert on.keys() == off.keys()
    for lab in on:
        assert on[lab][0] == off[lab][0] and on[lab][1] == off[lab][1], lab
        assert off[lab][2] == "off"
    assert all(on[l][2] == "off" and on[l][3] is None for l in on if l < "1957-01")
    assert all(on[l][2] == "shadow" for l in on if l >= "1957-01")
    feb = on["1957-02"][3]
    assert feb["due"] == ["india_general_elections:1957"] and feb["holds"] == feb["due"] and feb["forks"] == []
    assert all(on[l][3]["forks"] == [] for l in on if l >= "1957-01")


def test_the_1966_devaluation_has_a_record_and_a_gap_threshold(events):
    rec = F.records_for(1966)
    if "india.reserves_cover_weeks" not in rec:
        pytest.skip("country_year.csv is not in WORLD_DATA")
    assert 10.0 < rec["india.reserves_cover_weeks"] < 10.9                       # 609.7 M US$ over 3,041 M US$ a year of imports, over 52 weeks
    v = F.evaluate_event(events["IND-1966-06-DEVALUATION"], {"india.reserves_cover_weeks": +50.0}, rec)
    assert v["status"] == "gap" and v["terms"][0]["record"] == rec["india.reserves_cover_weeks"]

"""T-0110: the `actors` engine (named entities, D14 steps 2 to 5). Needs the approved 1955 World (KSIM_RUNS); the 1956 steering is the
test fixture (NOT CANON). Casting changes names, not quantities, with one reported exception: seated ministers move the legislature's
session counts (leg_*)."""
import copy

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world import entities as E
from kerala_sim.world import steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import actors as A
from kerala_sim.world.runner import run

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
needs_run = pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World and the scratch steering file")


def _run(end: str, off: bool = False, seed: int = 1956, rules=None):
    w = S.load_world(S.load_file(STEER), seed, runs_root=paths.RUNS)
    if off:
        w.modes.rules.insert(0, {"years": "1956-", "engines": ["actors"], "mode": "off"})
    run(w, "1956-01", end, canon_source=CanonSource(runs_root=paths.RUNS))
    return w


@pytest.fixture(scope="module")
def year():
    return _run("1956-12")


def test_modes_and_params():
    from kerala_sim.world.modes import Modes
    m = Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml")
    assert m.resolve("actors", 1955) == "off" and m.resolve("actors", 1956) == "native"
    assert m.resolve("people", 1956) == "off"                      # folded into actors
    fb = A.cfg()["feedback"]
    assert all(v["enabled"] is False for k, v in fb.items() if k.startswith("A-"))          # U3: every channel off


def test_zipf_opening_law_fits_the_1959_factory_counts():
    z = A.cfg()["zipf"]
    rng = np.random.default_rng(1)
    s = A.zipf_sizes(rng, 200000, z)
    assert s.min() >= z["min_workers"] and s.max() <= z["max_workers"] * 1.0001
    target = 1968 / 2273                                           # share of factories under 100 workers, 1959
    assert abs((s < 100).mean() - target) < 0.01


@needs_run
def test_activation_and_sum_rule(year):
    reg = year.entities
    c = reg.counts()
    assert c["firm"]["all"] >= 28 and c["agency"]["all"] >= 34 and c["person"]["A"] <= 150
    assert E.check_registry(reg) == []
    for lab, rec in year.history.items():
        ind = rec["indicators"]
        assert ind["actors_residual_min"] >= -1e-6, lab                    # principle 1: named + residual = total, residual never negative
    blob = year.state["actors"]["month"]["sectors"]
    for s, b in blob.items():
        assert abs(b["named"] + b["residual"] - b["total"]) < 0.2 and b["named"] <= 0.6 * b["total"] + 0.2


@needs_run
def test_appointment_rule_logged_and_read_by_the_legislature(year):
    draws = [d for r in year.history.values() for d in r["draws"] if d.get("kind") == "appointment" and d["office"].startswith("office:minister")]
    assert draws and all(len(d["top"]) <= 5 and d["winner"] == d["top"][0]["id"] for d in draws)
    house = year.by_key["legislature"].leg.house
    for d in draws:
        person = year.entities.get(d["winner"])
        assert any(mb.name == person.name and mb.minister for mb in house.members), d


@needs_run
def test_casting_changes_names_not_quantities():
    on, off = _run("1956-06"), _run("1956-06", off=True)
    for lab, rec in on.history.items():
        for k, v in rec["indicators"].items():
            if k.startswith(("actors_", "leg_")):
                continue
            assert off.history[lab]["indicators"].get(k) == v, (lab, k)
    assert len(off.entities) == 0


@needs_run
def test_determinism():
    a, b = _run("1956-03"), _run("1956-03")
    assert [e.to_dict() for e in a.entities] == [e.to_dict() for e in b.entities]
    assert a.by_key["actors"].s == b.by_key["actors"].s


@needs_run
def test_handlers_cast_strike_campaign_and_act(year):
    eng = year.by_key["actors"]
    rng = np.random.default_rng(5)
    t = Tick(1956, 12)
    r = eng.handle(world=year, tick=t, event={"kind": "strike", "source": "labour", "sector": "Cashew workers, Quilon", "size": {"persons": 900, "days": 4}}, rng=rng)
    assert any(d["what"] == "strike employer" for d in r.draws)
    union = year.entities.get("org:union-cashew-workers-quilon")
    assert union is not None and union.subtype == "union" and union.history
    r = eng.handle(world=year, tick=t, event={"kind": "hartal", "source": "community", "org": "org:nss", "community": "savarna", "size": {"days": 1}}, rng=rng)
    assert any(d["what"] == "org leader" for d in r.draws) or year.entities.get("office:head-nss")
    r = eng.handle(world=year, tick=t, event={"kind": "act_passed", "source": "legislature", "title": "Test Act", "creates": {"name": "Kerala Test Board", "mandate": ["industry"]}}, rng=rng)
    assert year.entities.get("agency:kerala-test-board") is not None


@needs_run
def test_firm_sizes_and_failure_fork(year):
    eng = year.by_key["actors"]
    firms = [f for f in year.entities.by_kind("firm") if A.alive(f, "1956-12")]
    assert len(firms) >= 20 and sum(1 for f in firms if f.tier == "A") <= 20
    big = max(firms, key=lambda f: f.state["workers"])
    assert big.tier == "A"


@needs_run
def test_save_load_roundtrip(year, tmp_path):
    from kerala_sim.world.modes import Modes
    from kerala_sim.world.registry import load_engines
    from kerala_sim.world.state import World
    year.save(tmp_path)
    w2 = World.load(tmp_path, load_engines(paths.SIM / "params" / "engines.yaml"), Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml"))
    assert [e.to_dict() for e in w2.entities] == [e.to_dict() for e in year.entities]
    assert w2.by_key["actors"].s == year.by_key["actors"].s


@needs_run
def test_feedback_channels_default_off_and_bounded(year):
    eng = year.by_key["actors"]
    c = A.cfg()
    mod = year.state["actors"]["mod"]
    assert mod["lead_time_mult"] == 1.0 and mod["firm_return_add"] == 0.0 and mod["campaign_hazard_mult"] == 1.0 and mod["output_mult"] == 1.0
    on = copy.deepcopy(c)
    for k in ("A-NE1", "A-NE2", "A-NE3", "A-NE7"):
        on["feedback"][k]["enabled"] = True
    for e in year.entities.by_kind("agency"):
        e.state["capability"] = 1.0
    for e in year.entities.by_kind("firm"):
        e.traits["head_ability"] = 1.0
    m = eng.feedback(year, Tick(1956, 12), on)
    assert 0.8 <= m["lead_time_mult"] < 1.0 and 0 < m["firm_return_add"] <= 0.01 and 0.75 <= m["campaign_hazard_mult"] <= 1.25 and 1.0 <= m["output_mult"] <= 1.1


SNAP = paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "snapshots" / "1955-05" / "politics"
BYEL = paths.RUNS / "elec-1955-byelections-s1955" / "result.json"


@pytest.mark.skipif(not (SNAP.is_dir() and BYEL.is_file()), reason="needs the 1955 snapshots and the by-election result")
def test_1955_kochi_byelection_reproduces_inside_the_world_path():
    """Step 5 gate: the in-World by-election path (A.hold_byelection) gives the Kochi result of the outside run."""
    import json
    from kerala_sim.politics.world import PoliticalWorld
    want = json.loads(BYEL.read_text(encoding="utf-8"))["byelections"][0]
    pw = PoliticalWorld.load(SNAP)
    got = A.hold_byelection(pw, "Kochi", 1955, 6)
    assert got["winner"] == want["winner"] and got["party"] == want["party"]
    assert abs(got["share"] - want["share"]) < 0.0006 and abs(got["margin"] - want["margin"]) < 0.0006 and abs(got["turnout"] - want["turnout"]) < 0.0006


def test_byelection_month_arithmetic_and_art50():
    assert A.Actors._month_add("1955-02", 4) == "1955-06" and A.Actors._month_add("1955-11", 4) == "1956-03"
    be = A.cfg()["byelection"]
    # Kollam North, vacated 1955-12, term ends 1956-02: inside six months, so no by-election
    assert A.Actors._months("1956-02") - A.Actors._months("1955-12") <= be["art50_months"]


@needs_run
def test_member_death_triggers_an_inside_byelection(year):
    """A member's death (roster) opens a seat; four months later the by-election runs in the World and the roster gains the winner."""
    from kerala_sim.world.contract import Result
    eng = year.by_key["actors"]
    pw = year.by_key["politics"].pw
    seat, mem = next((s, m) for s, m in sorted(pw.members.items()) if m.get("pid") and year.entities.by_legacy(m["pid"]) is not None)
    pw.reg.loc[pw.reg.pid == mem["pid"], "status"] = "died 1956"
    res = Result()
    eng._mirror_roster(year, Tick(1956, 12), res, "test")
    assert eng.s["byel"] and eng.s["byel"][0]["seat"] == seat
    eng._byelections(year, Tick(1957, 2), res, A.cfg(), "test")
    assert eng.s["byel"]                                       # not yet: held in 1957-04
    eng._byelections(year, Tick(1957, 4), res, A.cfg(), "test")
    assert not eng.s["byel"] and any(d.get("kind") == "byelection" and d.get("seat") == seat and d.get("held") == "1957-04" for d in res.draws)
    assert pw.members[seat]["pid"] != mem["pid"]


@needs_run
def test_generated_views(year, tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("entities_views", paths.ROOT / "tools" / "entities_views.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    n = mod.write(year.entities, tmp_path)
    assert n["firm"] == len(year.entities.by_kind("firm")) and (tmp_path / "agencies.csv").is_file()
    assert (tmp_path / "firms.csv").read_text(encoding="utf-8").count("\n") == n["firm"] + 1


@needs_run
def test_leaders_read_party_heads_by_role_id(year):
    pw = year.by_key["politics"].pw
    named = 0
    for pkey in ("community_lists", "loyalist", "muslim_league"):                  # the three parties with no named head in leaders.yaml
        head = pw.leaders[pkey]["head"]
        if not head.get("pid"):                                                    # a party with no eligible sitting member stays unnamed
            continue
        named += 1
        holder = year.entities.by_legacy(head["pid"])
        assert holder is not None and any(l["to"] == f"office:party-head-{pkey.replace('_', '-')}" and not l.get("end") for l in holder.links)
        assert head["charisma"] in (0.35, 0.30, 0.40)                            # names, not quantities: the party keeps its prior charisma
    assert named >= 2


def test_leaders_hook_is_inert_without_a_reader():
    from kerala_sim.politics import leaders
    class PW:
        leaders = {}
    assert leaders.step_month(PW(), 1952, None) == []


@needs_run
def test_channels_5_6_7_wired_neutral_when_off_and_bounded_when_on(year):
    eng = year.by_key["actors"]
    mod = year.state["actors"]["mod"]
    assert mod["rbk_cover_step"] == 0.0 and mod["gov_bias"] == {} and mod["output_mult"] == 1.0
    on = copy.deepcopy(A.cfg())
    for k in ("A-NE5", "A-NE6", "A-NE7"):
        on["feedback"][k]["enabled"] = True
    for i in year.entities.by_kind("institution"):
        i.state["quality"] = 1.0
    m = eng.feedback(year, Tick(1956, 12), on)
    assert 0 < abs(m["rbk_cover_step"]) <= 0.5 and m["gov_bias"] and all(0 <= v <= 0.05 for v in m["gov_bias"].values()) and 1.0 < m["output_mult"] <= 1.1
    # the owners read them: government scores shift by the domain bias, rbk_policy shifts the cover, health scales the beds
    from kerala_sim.world import entities as EN
    year.state["actors"]["mod"] = m
    assert EN.mod(year, "rbk_cover_step", 0.0) == m["rbk_cover_step"] and EN.mod_raw(year, "gov_bias", {}) == m["gov_bias"]


@needs_run
def test_story_outcome_resignation_goes_through_the_menu_effects(year):
    """Review X4: a negotiation menu outcome with {kind: resign} makes the holder leave, raises a vacancy, and the rule fills it."""
    from kerala_sim.world.contract import Result
    eng = year.by_key["actors"]
    year.state.setdefault("negotiations", {})["resolved"] = [{"key": "story_test", "outcome": "exposed", "label": "1956-12", "year": 1956,
                                                               "effects": [{"kind": "resign", "role": "minister"}]}]
    res, vac = Result(), []
    eng._story_effects(year, Tick(1956, 12), np.random.default_rng(3), res, "test", vac)
    assert vac and vac[0][1] == "resignation" and eng.resigned()
    assert any(d.get("kind") == "story_target" for d in res.draws) and any("resigns" in e["text"] for e in res.events)
    eng._fill(year, Tick(1956, 12), np.random.default_rng(4), res, A.cfg(), "test", vac[0][0], "resignation")
    assert any(d.get("kind") == "appointment" and d["reason"] == "resignation" for d in res.draws)
    year.state["negotiations"]["resolved"] = []
    eng._story_effects(year, Tick(1956, 12), np.random.default_rng(3), Result(), "test", [])
    assert eng.resigned() == []

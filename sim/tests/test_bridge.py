"""T-0050: the event bus (item 1), the hazard bridge (item 2), the conditioning flag (item 3), and the v2 switch with
shadow twins and the handover (item 4). Toy engines for items 1, 3 and 4; the canon and the 1951 replay for item 2."""
from __future__ import annotations

import json
import sys

import pytest

from kerala_sim import paths
from kerala_sim.world import BaseEngine, Modes, Result, Tick, World, order, registry, runner
from kerala_sim.world.bridge import hazard_bus, load_event_map, unmapped_keys
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.errors import EventError, ModeError
from kerala_sim.world.events import load_taxonomy, make_event
from kerala_sim.world.kits.hazard import load_catalogue

PERIODS = str(paths.SIM / "periods")
if PERIODS not in sys.path:
    sys.path.insert(0, PERIODS)


@pytest.fixture(autouse=True)
def _restore_wpi_anchors():
    """A monthly step (econ_m, also in shadow) adds to the module-level WPI anchors. Restore them after each test, so the
    channel tests, which read the same economy, see the state they saw before this file."""
    from kerala_sim.monthly import economy_m as eco
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


def _world(engines, rules=None, default="native", versions=None, seed=1):
    engines = order.sort(engines)
    w = World(seed=seed, engines=engines, modes=Modes(rules or [], default=default), versions=versions)
    w.owner = registry.check_ownership(engines)
    w.engines = engines
    w.queue = []
    return w


# ------------------------------------------------------------------------------------------------ item 1: the bus
class Striker(BaseEngine):
    key = "soc_str"
    phase = "social"

    def __init__(self, bad=False):
        self.bad = bad

    def step(self, world, tick, due, rng):
        if tick.month != 1:
            return Result()
        if self.bad:
            return Result(bus=[{"id": "x", "kind": "strike", "size": {"persons": 1, "days": 1}}])
        ev = make_event("strike", self.key, tick, day=3, size={"persons": 500, "days": 5})
        return Result(bus=[ev])


class OpinionHandler(BaseEngine):
    key = "op_h"
    phase = "opinion"
    handles = ("strike",)

    def handle(self, world, tick, event, rng):
        return Result(indicators={"op_seen": event["id"]})

    def step(self, world, tick, due, rng):
        return Result()


class PhysicalHandler(BaseEngine):
    key = "ph_h"
    phase = "physical"
    handles = ("strike",)

    def handle(self, world, tick, event, rng):
        return Result(indicators={"ph_seen": event["id"]})

    def step(self, world, tick, due, rng):
        return Result()


class Noise(BaseEngine):
    """Draws from its own stream every month; the draws must not move when a handler is added."""
    key = "noise"
    phase = "market"

    def step(self, world, tick, due, rng):
        return Result(draws=[{"kind": "noise", "v": float(rng.random())}])


def test_bus_same_month_for_later_phase_and_next_month_for_earlier():
    w = _world([Striker(), OpinionHandler(), PhysicalHandler(), Noise()])
    rec1 = runner.step_month(w, Tick(1950, 1))
    ev_id = rec1["bus"][0]["id"]
    assert rec1["bus"][0]["kind"] == "strike"
    assert {"event": ev_id, "engine": "op_h"} in rec1["handled"]           # opinion is later than social: same month
    assert {"event": ev_id, "engine": "ph_h"} not in rec1["handled"]      # physical is earlier: next month
    assert rec1["indicators"]["op_seen"] == ev_id
    assert len(w.queue) == 1 and w.queue[0]["id"] == ev_id

    rec2 = runner.step_month(w, Tick(1950, 2))
    assert {"event": ev_id, "engine": "ph_h"} in rec2["handled"]
    assert rec2["indicators"]["ph_seen"] == ev_id
    assert "bus" not in rec2                                               # the key exists only when non-empty
    assert w.queue == []


def test_bus_items_never_enter_events_and_draws_do_not_move():
    with_h = _world([Striker(), OpinionHandler(), PhysicalHandler(), Noise()])
    without = _world([Striker(), Noise()])
    a = runner.step_month(with_h, Tick(1950, 1))
    b = runner.step_month(without, Tick(1950, 1))
    assert a["events"] == [] and b["events"] == []
    assert a["bus"] == b["bus"]
    assert a["draws"] == b["draws"]                                        # the handlers use their own stream
    assert a["draws"][0]["kind"] == "noise"


def test_bus_item_must_be_made_with_make_event():
    w = _world([Striker(bad=True)])
    with pytest.raises(EventError, match="make_event"):
        runner.step_month(w, Tick(1950, 1))


def test_bus_item_must_carry_required_size_keys():
    class Short(BaseEngine):
        key = "short"
        phase = "social"

        def step(self, world, tick, due, rng):
            ev = make_event("strike", self.key, tick, day=2, size={"persons": 5, "days": 1})
            del ev["size"]["days"]
            return Result(bus=[ev])

    w = _world([Short()])
    with pytest.raises(EventError, match="size key 'days'"):
        runner.step_month(w, Tick(1950, 1))


# ------------------------------------------------------------------------------------------------ item 2: hazards
def test_every_hazard_key_maps_or_is_unmapped():
    keys = list(load_catalogue().hazards.keys())
    emap = load_event_map()
    tax = load_taxonomy()
    unmapped = unmapped_keys(keys)
    assert set(emap) <= set(keys)                       # no stray entries
    assert unmapped == ["crown"]                        # the sovereign's illness: no fitting kind (see event_map.yaml)
    for key, e in emap.items():
        variants = e.get("variants") or {"_": e}
        for v in variants.values():
            kind = v.get("kind", e.get("kind"))
            assert kind in tax, (key, kind)
            sizes = set(v.get("size", e.get("size", {})) or {})
            assert sizes == set(tax[kind].get("size_keys", [])), (key, kind, sizes)


def test_hazard_bus_maps_strike_and_epidemic_fields():
    tick = Tick(1949, 3)
    items = hazard_bus({
        "strike": {"day": 26, "sector": "plantations (the high ranges)", "workers": 20500, "days": 10},
        "epidemic": {"day": 3, "disease": "cholera", "division": "Travancore", "deaths": 100},
        "crown": {"day": 2},
    }, tick)
    assert [i["kind"] for i in items] == ["strike", "epidemic_outbreak"]
    s, e = items
    assert s["size"] == {"persons": 20500, "days": 10} and s["sector"].startswith("plantations")
    assert s["hazard"] == "strike" and s["date"] == {"y": 1949, "m": 3, "day": 26}
    assert e["size"] == {"cases": None, "deaths": 100}
    assert e["disease"] == "cholera" and e["division"] == "Travancore"


def test_hazard_bus_variant_by_outcome_form():
    items = hazard_bus({"bank": {"day": 4, "kind": "a failure"}, "tamil": {"day": 5, "place": "Nagercoil",
                                                                       "kind": "a hartal and march"}}, Tick(1950, 1))
    assert [i["kind"] for i in items] == ["bank_failed", "hartal"]
    with pytest.raises(EventError, match="no entry"):
        hazard_bus({"bank": {"day": 4, "kind": "a rumour"}}, Tick(1950, 1))


def test_1949_import_month_canon_strike_reaches_the_bus():
    w = runner.make_world(seed=1950)
    rec = runner.step_month(w, Tick(1949, 3), canon_source=CanonSource())
    strikes = [i for i in rec.get("bus", []) if i["kind"] == "strike"]
    assert len(strikes) == 1
    assert strikes[0]["size"] == {"persons": 20500, "days": 10}
    assert strikes[0]["source"] == "hazards"


def _replay_bus_vs_outcomes(seed: int) -> int:
    """The 1951-03..05 replay from the saved 1950 World with `seed` (as y1951.load_world does). Each month's bus items
    must equal the mapped hazard outcomes one for one. Returns the number of mapped outcomes that fired."""
    import y1951 as K

    emap = load_event_map()
    w = K.load_world(seed)
    w.run_id = "world-run"
    fired = 0
    for lbl in ("1951-03", "1951-04", "1951-05"):
        y, m = map(int, lbl.split("-"))
        rec = runner.step_month(w, Tick(y, m), canon_source=CanonSource())
        outs = w.state["hazards"]["outcomes"]
        mapped = [k for k in outs if k in emap]
        bus = rec.get("bus", [])
        assert [b["hazard"] for b in bus] == mapped, (seed, lbl)
        for b in bus:
            assert b["date"]["day"] == outs[b["hazard"]]["day"], (seed, lbl)
        fired += len(mapped)
    return fired


def test_1951_replay_bus_equals_hazard_outcomes_one_for_one():
    _replay_bus_vs_outcomes(1951)                 # the approved seed (no hazard fires in these three months)


def test_1951_replay_other_seeds_fire_and_still_match():
    """The approved seed fires nothing in 1951-03..05, so the equality above is empty. Other seeds of the same
    replay do fire; the equality must hold for them too."""
    assert sum(_replay_bus_vs_outcomes(s) for s in (1952, 1953, 1954, 1955, 1956, 1957)) > 0


# ------------------------------------------------------------------------------------------------ item 3: conditioning
def test_condition_flag_on_the_matching_rule():
    rules = [
        {"years": "1949-1951", "engines": ["x"], "mode": "shadow", "condition": True},
        {"years": "1950-", "engines": "*", "mode": "native"},
    ]
    modes = Modes(rules, default="off")
    assert modes.resolve("x", 1950) == "shadow"
    assert modes.conditioned("x", 1949) and modes.conditioned("x", 1951)
    assert not modes.conditioned("x", 1952)                 # the native row has no flag
    assert not modes.conditioned("y", 1950)
    assert not modes.conditioned("x", 1948)
    w = _world([Noise()], rules=rules, default="off")
    assert w.conditioned("x", 1950) is True and w.conditioned("x", 1952) is False
    with pytest.raises(ModeError, match="condition"):
        Modes([{"years": "1950", "engines": ["x"], "mode": "native", "condition": "yes"}])


# ------------------------------------------------------------------------------------------------ item 4: v2 and twins
class Twin(BaseEngine):
    key = "tw_v2"
    phase = "physical"

    def __init__(self):
        self.count = 0

    def step(self, world, tick, due, rng):
        self.count += 1
        return Result(indicators={"tw_v2_count": self.count}, draws=[{"kind": "twin", "n": self.count}])

    def export_state(self):
        return {"count": self.count}


class Main(BaseEngine):
    key = "tw"
    phase = "physical"

    def __init__(self):
        self.count = 0
        self.handovers = 0

    def import_v2_state(self, state):
        self.count = state["count"]
        self.handovers += 1

    def step(self, world, tick, due, rng):
        self.count += 1
        return Result(indicators={"tw_count": self.count})


TWIN_RULES = [
    {"years": "1949-1951", "engines": ["tw_v2"], "mode": "shadow", "condition": True},
    {"years": "1952-", "engines": ["tw_v2"], "mode": "off"},
    {"years": "1950-1951", "engines": ["tw"], "mode": "off"},
    {"years": "1952-", "engines": ["tw"], "mode": "native"},
    {"years": "1950-", "engines": "*", "mode": "native"},
]


def test_v2_switch_and_twin_handover():
    versions = {"tw": {"v2_from": "1952-01"}}
    main, twin = Main(), Twin()
    w = _world([main, twin], rules=TWIN_RULES, default="off", versions=versions)
    assert w.v2("tw", "1951-12") is False and w.v2("tw", "1952-01") is True and w.v2("tw", Tick(1953, 5)) is True
    assert w.v2("other", "1960-01") is False
    runner.run(w, "1949-01", "1952-03")
    assert twin.count == 36                                 # shadow 1949-01..1951-12, off from 1952
    assert main.handovers == 1
    assert w.history["1952-01"]["indicators"]["tw_count"] == 37     # continues the twin's count
    assert w.history["1952-02"]["indicators"]["tw_count"] == 38
    assert w.history["1951-12"]["shadow"]["tw_v2"]["indicators"]["tw_v2_count"] == 36
    assert "tw_count" not in w.history["1951-12"]["indicators"]


def test_v2_switch_leaves_canon_facing_output_before_1952_unchanged():
    def run_one(with_twin: bool):
        engines = [Main(), Twin()] if with_twin else [Main()]
        w = _world(engines, rules=TWIN_RULES, default="off", versions={"tw": {"v2_from": "1952-01"}})
        runner.run(w, "1949-01", "1951-12")
        return w.history

    a, b = run_one(True), run_one(False)
    for lbl in a:
        for k in ("events", "draws", "proposals", "registry"):
            assert a[lbl][k] == b[lbl][k], (lbl, k)
        ia = {k: v for k, v in a[lbl]["indicators"].items()}
        ib = {k: v for k, v in b[lbl]["indicators"].items()}
        assert ia == ib, lbl


def test_v2_handover_needs_no_twin_and_empty_file_switches_nothing():
    w = _world([Main()], rules=TWIN_RULES, default="off", versions={})   # no rows: T-0051 put real rows in engine_versions.yaml
    assert w.versions == {}
    assert w.v2("tw", "2000-01") is False
    runner.run(w, "1952-01", "1952-02")                        # no twin: no handover is attempted
    assert w._v2_handed == set()


# ------------------------------------------------------------------------------------------------ item 6: the reference
def test_reference_command_runs_two_months_in_a_temp_folder(tmp_path):
    from kerala_sim.world.__main__ import main as cli
    from kerala_sim.world.diff import diff

    out = tmp_path / "phaseB-1952"
    cli(["ref", "1952", "--through", "1952-02", "--out", str(out), "--no-log"])
    assert (out / "months.json").is_file() and (out / "world" / "world.json").is_file()
    months = json.loads((out / "months.json").read_text(encoding="utf-8"))
    assert sorted(months) == ["1952-01", "1952-02"]
    assert months["1952-01"]["indicators"]["period"] == "1952-01"
    d = diff(out, out)
    assert all(len(d[k]) == 0 for k in ("only_a", "only_b", "indicators", "events_added", "events_removed",
                                        "draws_changed")), d
    # a second run into the same folder moves the first one to _superseded, never deletes it
    cli(["ref", "1952", "--through", "1952-01", "--out", str(out), "--no-log"])
    assert sorted(json.loads((out / "months.json").read_text(encoding="utf-8"))) == ["1952-01"]
    archived = list((tmp_path / "_superseded").iterdir())
    assert len(archived) == 1 and (archived[0] / "months.json").is_file()

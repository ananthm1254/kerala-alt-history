from __future__ import annotations

import pandas as pd
import pytest

import kerala_sim.runlog
from kerala_sim import paths
from kerala_sim.world import (
    BaseEngine,
    ModeError,
    Modes,
    OrderError,
    OwnershipError,
    Result,
    ShadowLeak,
    Tick,
    World,
    labels,
    make_world,
    order,
    registry,
    run,
    runner,
    step_month,
)
from kerala_sim.world.engines.toy import (
    ToyAnnual,
    ToyCanon,
    ToyClock,
    ToyLag,
    ToyRandom,
    ToyReader,
)
from kerala_sim.world.modes import parse_years
from kerala_sim.world.rng import stream


def make(engines, rules=None, default="native", seed=1) -> World:
    sorted_eng = order.sort(engines)
    modes = Modes(rules or [], default=default)
    w = World(seed=seed, engines=sorted_eng, modes=modes)
    w.owner = registry.check_ownership(sorted_eng)
    return w


def test_labels_and_tick():
    lbls = labels("1947-11", "1948-02")
    assert lbls == ["1947-11", "1947-12", "1948-01", "1948-02"]
    assert len(lbls) == 4
    with pytest.raises(ValueError):
        labels("1948-02", "1947-11")

    t = Tick(1948, 1)
    assert t.kickoff is True
    assert t.index == 5
    assert t.label == "1948-01"


def test_order_reads_and_after():
    clock = ToyClock()
    reader = ToyReader()
    sorted_eng = order.sort([reader, clock])
    assert sorted_eng == [clock, reader]

    class EngineA(BaseEngine):
        key = "a"

    class EngineB(BaseEngine):
        key = "b"
        after = ("a",)

    ea = EngineA()
    eb = EngineB()
    assert order.sort([eb, ea]) == [ea, eb]


def test_order_cycle():
    class EngA(BaseEngine):
        key = "enga"
        reads = ("engb.x",)
        writes = ("enga.x",)

    class EngB(BaseEngine):
        key = "engb"
        reads = ("enga.x",)
        writes = ("engb.x",)

    with pytest.raises(OrderError) as exc_info:
        order.sort([EngA(), EngB()])
    assert "~" in str(exc_info.value)


def test_lagged_read_breaks_cycle():
    clock = ToyClock()
    reader = ToyReader()
    lag = ToyLag()
    sorted_eng = order.sort([lag, reader, clock])
    assert len(sorted_eng) == 3

    w = make([clock, reader, lag])
    run(w, "1947-08", "1947-09", calendar_fn=lambda y, m: [])
    m1_double = w.history["1947-08"]["indicators"]["toy_double"]
    m2_prev = w.history["1947-09"]["indicators"]["toy_prev"]
    assert m2_prev == m1_double


def test_ownership_refused():
    clock = ToyClock()
    reader = ToyReader()
    w = make([clock, reader])
    w.tick = Tick(1947, 8)
    with pytest.raises(OwnershipError):
        w.put("toyclock.n", 99, writer="toyreader")


def test_bad_write_prefix():
    class BadEngine(BaseEngine):
        key = "bad"
        writes = ("other.x",)

    with pytest.raises(OwnershipError):
        registry.check_ownership([BadEngine()])


def test_shadow_isolation():
    rules = [
        {"years": "1947-1947", "engines": ["toyclock"], "mode": "shadow"},
        {"years": "1947-1947", "engines": ["toyreader"], "mode": "native"},
    ]
    w = make([ToyClock(), ToyReader()], rules=rules, default="off")
    with pytest.raises(ShadowLeak):
        run(w, "1947-08", "1947-08", calendar_fn=lambda y, m: [])

    rules_both = [
        {"years": "1947-1947", "engines": ["toyclock", "toyreader"], "mode": "shadow"},
    ]
    w2 = make([ToyClock(), ToyReader()], rules=rules_both, default="off")
    run(w2, "1947-08", "1947-08", calendar_fn=lambda y, m: [])
    assert "toyclock" not in w2.state
    assert "toyclock" in w2.shadow
    assert w2.shadow["toyclock"]["n"] == 1
    assert w2.shadow["toyreader"]["double"] == 2


def test_shadow_results_separate():
    rules = [{"years": "1947-1947", "engines": ["toyclock"], "mode": "shadow"}]
    w = make([ToyClock()], rules=rules, default="native")
    rec = step_month(w, Tick(1947, 8), dues=[])
    assert "toy_n" not in rec["indicators"]
    assert "toyclock" in rec["shadow"]
    assert rec["shadow"]["toyclock"]["indicators"]["toy_n"] == 1


def test_rng_independent_of_engine_set():
    w1 = make([ToyRandom()], default="native", seed=42)
    run(w1, "1947-08", "1947-10", calendar_fn=lambda y, m: [])
    draws1 = [rec["draws"] for rec in w1.history.values()]

    w2 = make([ToyRandom(), ToyClock()], default="native", seed=42)
    run(w2, "1947-08", "1947-10", calendar_fn=lambda y, m: [])
    draws2 = [rec["draws"] for rec in w2.history.values()]

    assert draws1 == draws2


def test_rng_carried_and_reproducible():
    w1 = make([ToyRandom()], default="native", seed=99)
    run(w1, "1947-08", "1947-09", calendar_fn=lambda y, m: [])
    d_m1 = w1.history["1947-08"]["draws"][0]["draw"]
    d_m2 = w1.history["1947-09"]["draws"][0]["draw"]
    assert d_m1 != d_m2

    w2 = make([ToyRandom()], default="native", seed=99)
    run(w2, "1947-08", "1947-09", calendar_fn=lambda y, m: [])
    assert w2.history["1947-08"]["draws"][0]["draw"] == d_m1
    assert w2.history["1947-09"]["draws"][0]["draw"] == d_m2


def test_rng_new_year_new_stream():
    seed = 123
    w = make([ToyRandom()], default="native", seed=seed)
    run(w, "1948-12", "1949-01", calendar_fn=lambda y, m: [])
    draw_jan49 = w.history["1949-01"]["draws"][0]["draw"]
    expected = float(stream(seed, 1949, "toyrandom").random())
    assert draw_jan49 == expected


def test_annual_only_january():
    ann = ToyAnnual()
    w = make([ann], default="native")
    run(w, "1948-11", "1949-02", calendar_fn=lambda y, m: [])
    assert w.get("toyannual.years", ann.key) == [1949]


def test_import_then_handover():
    ToyCanon.handovers = 0
    rules = [
        {"years": "1948-1948", "engines": ["toycanon"], "mode": "import"},
        {"years": "1949-", "engines": ["toycanon"], "mode": "native"},
    ]
    w = make([ToyCanon()], rules=rules, default="off")

    class CanonStub:
        def month(self, lbl):
            return {"v": lbl}

    run(w, "1948-11", "1949-02", canon_source=CanonStub(), calendar_fn=lambda y, m: [])
    assert [
        w.history[lbl]["indicators"]["toy_canon"]
        for lbl in ["1948-11", "1948-12", "1949-01", "1949-02"]
    ] == ["1948-11", "1948-12", "native", "native"]
    assert ToyCanon.handovers == 1


def test_import_without_source():
    rules = [{"years": "1948-1948", "engines": ["toycanon"], "mode": "import"}]
    w = make([ToyCanon()], rules=rules, default="off")
    with pytest.raises(ModeError):
        run(w, "1948-11", "1948-11", canon_source=None, calendar_fn=lambda y, m: [])


def test_off_mode_skips():
    w = make([ToyClock()], default="off")
    run(w, "1947-08", "1947-08", calendar_fn=lambda y, m: [])
    rec = w.history["1947-08"]
    assert rec["indicators"] == {"period": "1947-08"}
    assert "toyclock" not in w.state


def test_modes_parse_and_override():
    assert parse_years("1947-1949") == (1947, 1949)
    assert parse_years("1950-") == (1950, 9999)
    assert parse_years("1951") == (1951, 1951)
    assert parse_years(1951) == (1951, 1951)

    m = Modes([
        {"years": "1947-1949", "engines": "*", "mode": "shadow"},
        {"years": "1950-", "engines": "*", "mode": "native"},
    ], default="off")
    assert m.resolve("foo", 1948) == "shadow"
    assert m.resolve("foo", 1950) == "native"
    assert m.resolve("foo", 1946) == "off"

    m2 = m.with_override(["foo"], "1948", "native")
    assert m2.rules[0] == {"years": "1948", "engines": ["foo"], "mode": "native"}
    assert m2.resolve("foo", 1948) == "native"
    assert m2.resolve("bar", 1948) == "shadow"


def test_save_load_roundtrip(tmp_path):
    clock = ToyClock()
    reader = ToyReader()
    w = make([clock, reader])
    run(w, "1947-08", "1947-10", calendar_fn=lambda y, m: [])
    assert w.get("toyclock.n", clock.key) == 3
    save_folder = tmp_path / "world_saved"
    w.save(save_folder)

    clock2 = ToyClock()
    reader2 = ToyReader()
    modes2 = Modes([], default="native")
    w2 = World.load(save_folder, engines=[clock2, reader2], modes=modes2)
    assert w2.state == w.state

    run(w2, "1947-11", "1947-11", calendar_fn=lambda y, m: [])
    assert w2.history["1947-11"]["indicators"]["toy_n"] == 4
    assert w2.get("toyclock.n", clock2.key) == 4


def test_write_run_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(kerala_sim.runlog, "RUNS", tmp_path)
    rules = [
        {"years": "1947-1947", "engines": ["toyclock"], "mode": "shadow"},
    ]
    clock = ToyClock()
    w = make([clock], rules=rules, default="off")
    run(w, "1947-08", "1947-09", calendar_fn=lambda y, m: [])
    out_dir = runner.write_run(w, period="1947", tag="test", log=False, summary="test run")

    assert (out_dir / "months.json").exists()
    df = pd.read_csv(out_dir / "indicators.csv")
    assert df.columns[0] == "period"
    assert (out_dir / "proposals.json").exists()
    assert (out_dir / "summary.md").exists()
    assert (out_dir / "world" / "world.json").exists()
    assert (out_dir / "shadow" / "toyclock" / "months.json").exists()


def test_registry_yaml_loads():
    eng_yaml = paths.SIM / "params" / "engines.yaml"
    engs = [e for e in registry.load_engines(eng_yaml, include_disabled=True) if e.key.startswith("toy")]
    assert [e.key for e in engs] == [
        "toyclock",
        "toyreader",
        "toyrandom",
        "toylag",
        "toyannual",
        "toycanon",
    ]


def test_due_routing():
    from kerala_sim.calendar import Due

    stepped_dues = []

    class DueEngine(BaseEngine):
        key = "story_opinion"
        cadence = frozenset({"L"})
        calendar_keys = ("opinion",)
        writes = ("story_opinion.v",)

        def step(self, world, tick, due, rng):
            stepped_dues.extend(due)
            world.put("story_opinion.v", len(due), self.key)
            return Result()

    eng = DueEngine()
    w = make([eng])

    item_opinion = {
        "id": "op1",
        "engine": "opinion",
        "layer": "L",
        "title": "Opinion Poll",
        "section": "politics",
    }
    item_other = {
        "id": "other1",
        "engine": "money",
        "layer": "L",
        "title": "Currency note",
        "section": "finance",
    }

    step_month(w, Tick(1947, 8), dues=[Due(item_other)])
    assert len(stepped_dues) == 0
    assert w.history["1947-08"]["by_engine"]["story_opinion"]["stepped"] is False

    step_month(w, Tick(1947, 9), dues=[Due(item_opinion), Due(item_other)])
    assert len(stepped_dues) == 1
    assert stepped_dues[0].id == "op1"
    assert w.history["1947-09"]["by_engine"]["story_opinion"]["stepped"] is True

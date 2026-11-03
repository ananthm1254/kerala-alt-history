from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import runner, labels
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.kits.negotiate import (
    Menu,
    MenuFile,
    load,
    draw_menu,
    month_of,
    draw_file,
)
from kerala_sim.world.engines.negotiations import Negotiations


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


def test_load_both_files():
    mf_48 = load("1947-1948")
    assert mf_48 is not None
    assert len(mf_48.menus) == 16
    k7_48 = json.loads((paths.SIM / "runs/month-1947-1948-s1948/k7.json").read_text(encoding="utf-8"))
    assert [m.key for m in mf_48.menus] == list(k7_48.keys())

    mf_49 = load("1949")
    assert mf_49 is not None
    assert len(mf_49.menus) == 23
    k7_49 = json.loads((paths.SIM / "runs/month-1949-s1949/k7.json").read_text(encoding="utf-8"))
    assert [m.key for m in mf_49.menus] == list(k7_49.keys())


def test_load_missing_year():
    assert load("1999") is None


def test_load_rejects_bad(tmp_path):
    dup_file = tmp_path / "dup.yaml"
    dup_file.write_text(
        """
year: "dup"
menus:
  - key: foo
    title: Foo 1
    options: {a: 0.5, b: 0.5}
  - key: foo
    title: Foo 2
    options: {c: 0.5, d: 0.5}
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Duplicate menu key"):
        load("dup", folder=tmp_path)

    bad_order = tmp_path / "bad_order.yaml"
    bad_order.write_text(
        """
year: "bad_order"
menus:
  - key: first
    title: First
    options: {x: 0.5, y: 0.5}
    mods_if:
      - menu: second
        startswith: "a"
        reason: "matched"
        mult: {x: 1.2}
  - key: second
    title: Second
    options: {a: 0.5, b: 0.5}
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="not earlier"):
        load("bad_order", folder=tmp_path)


def test_replay_1949():
    mf = load("1949")
    k7_expected = json.loads((paths.SIM / "runs/month-1949-s1949/k7.json").read_text(encoding="utf-8"))
    results = draw_file(mf, np.random.default_rng(19492))
    assert results == k7_expected


def test_replay_1947_1948():
    mf = load("1947-1948")
    k7_expected = json.loads((paths.SIM / "runs/month-1947-1948-s1948/k7.json").read_text(encoding="utf-8"))
    results = draw_file(mf, np.random.default_rng(19482))
    for m in mf.menus:
        k = m.key
        rec = k7_expected[k]
        res = results[k]
        for field in ("negotiation", "probs", "draw", "outcome", "mods"):
            if field in rec:
                assert res.get(field) == rec[field]
        assert month_of(m, results) == rec["month"]


def test_mods_if(tmp_path):
    f_path = tmp_path / "test_mod.yaml"
    f_path.write_text(
        """
year: "test_mod"
menus:
  - key: m1
    title: Menu 1
    options: {opt_a: 1.0}
  - key: m2
    title: Menu 2
    options: {res_x: 0.5, res_y: 0.5}
    mods_if:
      - menu: m1
        startswith: "opt_a"
        reason: "m1 hit"
        mult: {res_x: 2.0}
  - key: m3
    title: Menu 3
    options: {res_1: 0.5, res_2: 0.5}
    mods_if:
      - menu: m1
        startswith: "opt_b"
        reason: "m1 missed"
        mult: {res_1: 2.0}
""",
        encoding="utf-8",
    )
    mf = load("test_mod", folder=tmp_path)
    res = draw_file(mf, np.random.default_rng(42))
    assert "m1 hit" in res["m2"]["mods"]
    assert res["m3"]["mods"] == {}


def test_uniform_int():
    menu = Menu(
        key="test_u",
        title="test_u",
        options={},
        mods={},
        mods_if=(),
        kind="uniform_int",
        lo=4,
        hi=29,
    )
    rng = np.random.default_rng(123)
    res = draw_menu(menu, rng, {})
    outcome_int = int(res["outcome"])
    assert 4 <= outcome_int <= 28
    assert res["probs"] == {"uniform 4-28": 1.0}
    assert res["draw"] is None


def test_engine_import():
    canon = CanonSource()
    world = runner.make_world(seed=1949, only=["canon", "negotiations"])
    runner.run(world, "1949-01", "1949-02", canon_source=canon, calendar_fn=None)
    for lbl in ("1949-01", "1949-02"):
        c_month = canon.month(lbl)
        hist = world.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]
    outcomes = world.get("negotiations.outcomes", "negotiations")
    assert outcomes["cpk_switch"] == "1949-04"
    assert outcomes["league"] == "loyal opposition, joint electorates"


def test_engine_native_with_file(tmp_path, monkeypatch):
    test_yaml = tmp_path / "1950.yaml"
    test_yaml.write_text(
        """
year: "1950"
menus:
  - key: test_c
    title: "Test Canon Menu"
    options: {yes: 0.6, no: 0.4}
    canon: true
    month: "1950-03"
  - key: test_nc
    title: "Test Non Canon Menu"
    options: {val1: 0.5, val2: 0.5}
    canon: false
""",
        encoding="utf-8",
    )
    monkeypatch.setattr(Negotiations, "FOLDER", tmp_path)
    canon = CanonSource()
    world = runner.make_world(seed=1950, only=["canon", "negotiations"])
    runner.run(world, "1947-08", "1950-04", canon_source=canon, calendar_fn=None)

    rec_03 = world.history["1950-03"]
    proposals_03 = [p for p in rec_03["proposals"] if p.get("engine") == "negotiations"]
    assert len(proposals_03) == 1
    assert proposals_03[0]["id"] == "k7-test_c-1950"

    rec_01 = world.history["1950-01"]
    draws_01 = [d for d in rec_01["draws"] if d.get("id") == "test_nc"]
    assert len(draws_01) == 1

    outcomes = world.get("negotiations.outcomes", "negotiations")
    assert "test_c" in outcomes
    assert "test_nc" in outcomes


def test_engine_native_no_file(tmp_path, monkeypatch):
    monkeypatch.setattr(Negotiations, "FOLDER", tmp_path)          # an empty menus folder: no 1950 file
    canon = CanonSource()
    world = runner.make_world(seed=1950, only=["canon", "negotiations"])
    runner.run(world, "1947-08", "1950-02", canon_source=canon, calendar_fn=None)

    for lbl in ("1950-01", "1950-02"):
        rec = world.history[lbl]
        neg_draws = [d for d in rec["draws"] if d.get("kind") == "negotiation"]
        neg_props = [p for p in rec["proposals"] if p.get("engine") == "negotiations"]
        assert len(neg_draws) == 0
        assert len(neg_props) == 0


def test_engine_save_load(tmp_path):
    eng = Negotiations()
    eng.outcomes = {"a": "opt1", "b": "opt2"}
    eng.drawn_years = {"1950"}
    eng.pending = {"1950-03": [("c", True, {"draw": 0.5, "outcome": "x"})]}
    eng._seen_runs = {"1947-08..1948-12"}
    eng.save(tmp_path)
    assert (tmp_path / "negotiations.json").is_file()

    eng2 = Negotiations()
    eng2.load(tmp_path)
    assert eng2.outcomes == eng.outcomes
    assert eng2.drawn_years == eng.drawn_years
    assert eng2.pending == {"1950-03": [["c", True, {"draw": 0.5, "outcome": "x"}]]}
    assert eng2._seen_runs == eng._seen_runs


def test_1950_file():
    """The approved 1950 menus (timeline/1950/_year.md A2): load, draw, and come back as proposals in their months."""
    mf = load("1950")
    assert len(mf.menus) == 16                     # 14 questions + 2 month draws
    for m in mf.menus:
        assert abs(sum(m.options.values()) - 1.0) < 1e-9, m.key
    world = runner.make_world(seed=1950, only=["canon", "negotiations"])
    runner.run(world, "1947-08", "1950-12", canon_source=CanonSource(), calendar_fn=None)
    props = {p["id"] for lbl in labels("1950-01", "1950-12") for p in world.history[lbl]["proposals"]
             if p.get("engine") == "negotiations"}
    canon_keys = {m.key for m in mf.menus if m.canon and m.key != "gatt"}      # gatt is known in April 1951
    void = {d["id"] for lbl in labels("1950-01", "1950-12") for d in world.history[lbl]["draws"]
            if d.get("kind") == "negotiation" and d.get("void")}
    assert props == {f"k7-{k}-1950" for k in canon_keys - void}
    assert "k7-colombo-1950" in {p["id"] for p in world.history["1950-01"]["proposals"]}


def test_requires_voids(tmp_path):
    """A-NG4: a dependent menu is drawn (same rng use) but void when its condition fails."""
    (tmp_path / "1960.yaml").write_text("""year: "1960"
seed_offset: 2
menus:
  - {key: a, title: A, options: {"yes": 0.5, "no": 0.5}}
  - {key: b, title: B, options: {"x": 1.0}, requires: {menu: a, equals: "yes"}}
  - {key: c, title: C, options: {"p": 0.5, "q": 0.5}}
""", encoding="utf-8")
    mf = load("1960", folder=tmp_path)
    seen = set()
    for seed in range(40):
        res = draw_file(mf, np.random.default_rng(seed))
        assert res["b"].get("void", False) == (res["a"]["outcome"] != "yes")
        seen.add(res["b"].get("void", False))
        plain = draw_file(load("1960", folder=tmp_path), np.random.default_rng(seed))
        assert res["c"]["draw"] == plain["c"]["draw"]
    assert seen == {True, False}
    (tmp_path / "1961.yaml").write_text("""year: "1961"
seed_offset: 2
menus:
  - {key: b, title: B, options: {"x": 1.0}, requires: {menu: a, equals: "yes"}}
""", encoding="utf-8")
    with pytest.raises(ValueError):
        load("1961", folder=tmp_path)


def test_carried_over_menu_keeps_its_effects(tmp_path, monkeypatch):
    """A-NG6: a menu from an earlier year's file that falls due after a save and load (1951's Sengulam grant, due 1952-10,
    resolved in the 1952 run) still applies its effects; before the fix its menu was looked up only in the current year's file."""
    from kerala_sim.world.contract import Tick
    (tmp_path / "1951.yaml").write_text(
        """
year: "1951"
menus:
  - key: grant_1952
    title: "A grant decided in 1952"
    options: {granted: 0.5, declined: 0.5}
    canon: true
    month: "1952-10"
    effects:
      "granted": [{kind: fact, name: the_grant, value: "granted"}]
""",
        encoding="utf-8",
    )
    monkeypatch.setattr(Negotiations, "FOLDER", tmp_path)

    class W:
        def __init__(self):
            self.state = {}

        def put(self, path, value, key):
            self.state[path] = value

        def get(self, path, reader):
            raise KeyError(path)

    eng = Negotiations()
    eng.drawn_years = {"1951", "1952"}                          # as after loading the approved end-1951 World
    eng.pending = {"1952-10": [("grant_1952", True, {"outcome": "granted", "probs": {"granted": 0.5, "declined": 0.5}})]}
    w = W()
    eng.step(w, Tick(1952, 10), [], np.random.default_rng(0))
    resolved = w.state["negotiations.resolved"]
    assert resolved and resolved[0]["effects"] == [{"kind": "fact", "name": "the_grant", "value": "granted"}]

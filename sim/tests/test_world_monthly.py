from __future__ import annotations

import json
from pathlib import Path
import pytest

from kerala_sim import paths
from kerala_sim.econ import legacy
from kerala_sim.monthly import economy_m as eco
from kerala_sim.monthly import festivals as fest_mod
from kerala_sim.world import (
    Modes,
    Tick,
    World,
    labels,
    make_world,
    order,
    parse_label,
    registry,
    runner,
)
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines.money import Money
from kerala_sim.world.engines.population import POP0, POP1, POP50, population

ORIGINAL_WPI_ANCHORS = {
    "1947-01": 290.5,
    "1947-11": 302.0,
    "1947-12": 314.2,
    "1948-07": 390.1,
    "1948-12": 376.0,
}

KEYS = ["climate", "population", "agriculture", "money"]


@pytest.fixture(autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


def test_order():
    world = make_world(seed=1, only=KEYS + ["festivals"], modes=Modes([], default="native"))
    keys = [e.key for e in world.engines]
    idx_clim = keys.index("climate")
    idx_pop = keys.index("population")
    idx_agri = keys.index("agriculture")
    idx_mon = keys.index("money")
    assert idx_clim < idx_agri
    assert idx_pop < idx_agri
    assert idx_agri < idx_mon


def test_native_parity_1947_1949():
    m48 = json.loads((paths.RUNS / "month-1947-1948-s1948" / "months.json").read_text(encoding="utf-8"))
    m49 = json.loads((paths.RUNS / "month-1949-s1949" / "months.json").read_text(encoding="utf-8"))
    canon_months = {**m48, **m49}

    modes = Modes([], default="native")
    world = make_world(seed=1, only=KEYS, modes=modes)

    for lbl in labels("1947-08", "1949-12"):
        y, m = parse_label(lbl)
        runner.step_month(world, Tick(y, m), dues=[])
        c_month = canon_months[lbl]
        assert world.state["climate"]["month"] == c_month["climate"]
        assert world.state["agriculture"]["food"] == c_month["food"]
        assert world.state["money"]["month"] == c_month["money"]


def test_native_matches_legacy():
    leg = legacy.run_1947_48()
    modes = Modes([], default="native")
    world = make_world(seed=1, only=KEYS, modes=modes)

    for lbl in labels("1947-08", "1948-12"):
        y, m = parse_label(lbl)
        runner.step_month(world, Tick(y, m), dues=[])
        leg_m = leg.months[lbl]
        assert world.state["climate"]["month"] == leg_m["climate"]
        assert world.state["agriculture"]["food"] == leg_m["food"]
        assert world.state["money"]["month"] == leg_m["money"]


def test_import_then_native_1948():
    canon = CanonSource()
    m48 = json.loads((paths.RUNS / "month-1947-1948-s1948" / "months.json").read_text(encoding="utf-8"))
    m49 = json.loads((paths.RUNS / "month-1949-s1949" / "months.json").read_text(encoding="utf-8"))
    canon_months = {**m48, **m49}

    modes_imp = Modes([{"years": "1947-1949", "engines": KEYS, "mode": "import"}])
    modes_nat = Modes([{"years": "1947-1949", "engines": KEYS, "mode": "native"}])

    world = make_world(seed=1, only=KEYS, modes=modes_imp)

    for lbl in labels("1947-08", "1948-06"):
        y, m = parse_label(lbl)
        runner.step_month(world, Tick(y, m), canon_source=canon, dues=[])

    world.modes = modes_nat

    for lbl in labels("1948-07", "1949-12"):
        y, m = parse_label(lbl)
        runner.step_month(world, Tick(y, m), canon_source=canon, dues=[])
        c_month = canon_months[lbl]
        assert world.state["climate"]["month"] == c_month["climate"]
        assert world.state["agriculture"]["food"] == c_month["food"]
        assert world.state["money"]["month"] == c_month["money"]


def test_import_then_native_1949():
    canon = CanonSource()
    m48 = json.loads((paths.RUNS / "month-1947-1948-s1948" / "months.json").read_text(encoding="utf-8"))
    m49 = json.loads((paths.RUNS / "month-1949-s1949" / "months.json").read_text(encoding="utf-8"))
    canon_months = {**m48, **m49}

    modes = Modes([
        {"years": "1947-1948", "engines": KEYS, "mode": "import"},
        {"years": "1949", "engines": KEYS, "mode": "native"},
    ])
    world = make_world(seed=1, only=KEYS, modes=modes)

    for lbl in labels("1947-08", "1949-12"):
        y, m = parse_label(lbl)
        runner.step_month(world, Tick(y, m), canon_source=canon, dues=[])
        if y == 1949:
            c_month = canon_months[lbl]
            assert world.state["climate"]["month"] == c_month["climate"]
            assert world.state["agriculture"]["food"] == c_month["food"]
            assert world.state["money"]["month"] == c_month["money"]


def test_population_formula():
    assert population(1947, 8) == POP0
    assert population(1949, 1) == POP1
    assert population(1950, 1) == POP50
    assert population(1951, 1) == POP50 * POP50 / POP1


def test_festivals_month():
    onam_date = fest_mod.onam(1949)
    assert onam_date is not None
    assert onam_date.month == 9
    world = make_world(seed=1, only=["festivals"], modes=Modes([], default="native"))
    runner.step_month(world, Tick(1949, 9), dues=[])
    f_rec = world.get("festivals.month", "festivals")
    names = [f["name"] for f in f_rec]
    assert "Onam" in names
    onam_entry = next(f for f in f_rec if f["name"] == "Onam")
    assert onam_entry["date"] == onam_date.isoformat()


def test_save_load_agriculture_money(tmp_path):
    modes = Modes([], default="native")
    world1 = make_world(seed=1, only=["population", "agriculture", "money"], modes=modes)
    for lbl in labels("1947-08", "1948-03"):
        y, m = parse_label(lbl)
        runner.step_month(world1, Tick(y, m), dues=[])

    world1.save(tmp_path / "world_save")

    eng_p = paths.SIM / "params" / "engines.yaml"
    new_engines = registry.load_engines(eng_p, only=["population", "agriculture", "money"])
    sorted_new = order.sort(new_engines)
    world2 = World.load(tmp_path / "world_save", engines=sorted_new, modes=modes)

    runner.step_month(world1, Tick(1948, 4), dues=[])
    runner.step_month(world2, Tick(1948, 4), dues=[])

    assert world1.state["agriculture"]["food"] == world2.state["agriculture"]["food"]
    assert world1.state["money"]["month"] == world2.state["money"]["month"]


def test_wpi_restored():
    assert set(eco.WPI_ANCHORS.keys()) == set(ORIGINAL_WPI_ANCHORS.keys())
    m = Money()
    m.init(None, Tick(1947, 8))
    assert "1949-03" in eco.WPI_ANCHORS

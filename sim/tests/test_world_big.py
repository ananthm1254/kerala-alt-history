from __future__ import annotations

from pathlib import Path
import pytest

from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import Modes, Tick, World, labels, parse_label, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.errors import ModeError


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


@pytest.fixture(scope="module")
def world():
    canon = CanonSource()
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
    return w


def test_order():
    world = runner.make_world(seed=1950)
    keys = [e.key for e in world.engines]
    i_econ = keys.index("econ")
    i_pol = keys.index("politics")
    i_leg = keys.index("legislature")
    i_agri = keys.index("agriculture")
    i_mon = keys.index("money")

    assert i_econ < i_pol < i_leg
    assert i_agri < i_pol
    assert i_mon < i_pol


def test_import_unchanged(world):
    canon = CanonSource()
    for lbl in labels("1947-08", "1949-12"):
        c_month = canon.month(lbl)
        hist = world.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]


def test_1950_ran(world):
    months_1950 = labels("1950-01", "1950-12")
    assert len(months_1950) == 12
    for lbl in months_1950:
        assert lbl in world.history
        pol_be = world.history[lbl]["by_engine"]["politics"]
        assert pol_be["mode"] == "native"
        assert pol_be["stepped"] is True


def test_1950_approval_range(world):
    for lbl in labels("1950-01", "1950-12"):
        appr = world.history[lbl]["indicators"]["govt_approval_pct"]
        assert 0.0 <= appr <= 100.0


def test_1950_intention(world):
    for lbl in labels("1950-01", "1950-12"):
        ind = world.history[lbl]["indicators"]
        ksc = ind["intention_ksc"]
        cpk = ind["intention_cpk"]
        assert 0.0 <= ksc <= 1.0
        assert 0.0 <= cpk <= 1.0
        assert ksc + cpk <= 1.0 + 1e-9


def test_1950_econ(world):
    assert "econ" in world.state
    assert "year" in world.state["econ"]
    assert "politics_inputs" in world.state["econ"]
    assert "growth" in world.state["econ"]["politics_inputs"]
    assert "check" in world.state["econ"]
    check = world.state["econ"]["check"]
    canon = CanonSource()
    c_b1125 = canon.run_for("1949-12").budgets()["budget_1125"]
    c_rev = c_b1125["revenue_total"]
    c_exp = c_b1125["expenditure_total"]
    b_entry = check.get("budget_1125") or check.get("ME 1125") or check.get("canon", {}).get("budget_1125")
    assert b_entry is not None
    assert b_entry["revenue_total"] == c_rev
    assert b_entry["expenditure_total"] == c_exp


def test_1950_legislature(world):
    sittings = [
        world.history[lbl]["indicators"].get("leg_sittings", 0)
        for lbl in labels("1950-01", "1950-12")
    ]
    assert any(s > 0 for s in sittings)


def test_handover_mid_span_refused():
    canon = CanonSource()
    # C11/D1 (1961 builds): engines added since this test was written have no import mode (acts, D28) and are off in the import years in
    # params/world_modes.yaml; they are off here too, so the run reaches the handover refusal under test
    from kerala_sim.world.contract import BaseEngine
    probe = runner.make_world(seed=1950)
    no_import = sorted(e.key for e in probe.engines if type(e).load_canon is BaseEngine.load_canon)
    off = [{"years": "1947-1949", "engines": no_import, "mode": "off"}] if no_import else []
    modes_imp = Modes(off + [{"years": "1947-1949", "engines": "*", "mode": "import"}])
    modes_nat = Modes([
        {"years": "1947-1949", "engines": ["politics"], "mode": "native"},
    ] + off + [
        {"years": "1947-1949", "engines": "*", "mode": "import"},
    ])

    world = runner.make_world(seed=1950, modes=modes_imp)
    for lbl in labels("1947-08", "1948-06"):
        y, m = parse_label(lbl)
        runner.step_month(world, Tick(y, m), canon_source=canon, dues=[])

    world.modes = modes_nat
    with pytest.raises(ModeError, match="politics handover only at the end of an approved span"):
        runner.step_month(world, Tick(1948, 7), canon_source=canon, dues=[])


def test_save_load(world, tmp_path):
    world.save(tmp_path)
    fresh_world = runner.make_world(seed=world.seed)
    loaded_world = World.load(tmp_path, fresh_world.engines, world.modes)
    assert loaded_world.state["politics"]["approval"] == world.state["politics"]["approval"]
    assert loaded_world.state["legislature"]["stats"] == world.state["legislature"]["stats"]

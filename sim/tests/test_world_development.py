from __future__ import annotations

import pytest
import yaml

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, label, labels, parse_label
from kerala_sim.world.engines.development import LEDGER_HEAD, Development, event_text, ledger_entry
from kerala_sim.world.engines.econ import EconAnnual
from kerala_sim.world.engines.population import PopulationDemography
from kerala_sim.world.engines.society import _policy
from kerala_sim.world.kits import development as devkit


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


def _run_through(w, start, end, canon):
    halts = []
    curr_start = start
    while True:
        runner.run(w, curr_start, end, canon_source=canon, calendar_fn=None)
        if w.halt and list(w.history.keys())[-1] < end:
            halts.append((w.halt["label"], w.halt.get("reason", "")))
            last_lbl = list(w.history.keys())[-1]
            y, m = parse_label(last_lbl)
            curr_start = label(y + 1, 1) if m == 12 else label(y, m + 1)
            w.halt = None
        else:
            break
    return halts


@pytest.fixture(scope="module")
def real_world():
    # The engine with the project parameters all null (the state when T-0029 was written; the real files were filled
    # on 2026-10-22): tests/fixtures/development_null.yaml and projects_null.yaml.
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(devkit, "PATH", paths.SIM / "tests" / "fixtures" / "development_null.yaml")
        mp.setattr(devkit, "PROJECTS_PATH", paths.SIM / "tests" / "fixtures" / "projects_null.yaml")
        w = runner.make_world(seed=1950)
        canon = CanonSource()
        halts = _run_through(w, "1947-08", "1952-12", canon)
    w._test_halts = halts
    return w


@pytest.fixture(scope="module")
def fixture_world():
    with pytest.MonkeyPatch.context() as mp:
        dev_fixture = paths.SIM / "tests" / "fixtures" / "development_test.yaml"
        proj_fixture = paths.SIM / "tests" / "fixtures" / "projects_test.yaml"
        mp.setattr(devkit, "PATH", dev_fixture)
        mp.setattr(devkit, "PROJECTS_PATH", proj_fixture)
        w = runner.make_world(seed=1950)
        canon = CanonSource()
        halts = _run_through(w, "1947-08", "1952-12", canon)
        w._test_halts = halts
    return w


def test_unchanged_before_act(real_world):
    eng_yaml = yaml.safe_load((paths.SIM / "params" / "engines.yaml").read_text(encoding="utf-8"))
    only_keys = [e["key"] for e in eng_yaml if e.get("enabled") and e["key"] != "development"]
    w3 = runner.make_world(seed=1950, only=only_keys)
    canon = CanonSource()
    _run_through(w3, "1947-08", "1951-07", canon)
    for lbl in labels("1947-08", "1951-07"):
        assert w3.history[lbl]["indicators"] == real_world.history[lbl]["indicators"]
        assert w3.history[lbl]["events"] == real_world.history[lbl]["events"]
        assert w3.history[lbl]["draws"] == real_world.history[lbl]["draws"]


def test_no_dev_indicators_before_act(real_world):
    for lbl in labels("1947-08", "1951-07"):
        inds = real_world.history[lbl]["indicators"]
        for k in inds:
            assert not k.startswith("dev_"), f"{k} found in {lbl}"
            assert not k.startswith("power_"), f"{k} found in {lbl}"
            assert k != "fund_transfer_lakh", f"fund_transfer_lakh found in {lbl}"

    for lbl in labels("1951-08", "1952-12"):
        inds = real_world.history[lbl]["indicators"]
        assert "dev_account_edu_health_lakh" in inds


def test_split_at_act(real_world):
    rec_08 = real_world.history["1951-08"]
    transfer_ind = rec_08["indicators"].get("fund_transfer_lakh")
    assert transfer_ind is not None

    comm_out = real_world.by_key["commodities"].history["1951-08"]
    transfer = comm_out["transfer_total_lakh"]
    assert abs(transfer - transfer_ind) < 0.01

    dev_eng = real_world.by_key["development"]
    accs = dev_eng.history["1951-08"]["accounts"]
    total = 30 + 30 + 10
    assert abs(accs["edu_health"] - transfer * 30 / total) < 1e-6
    assert abs(accs["industry_jv"] - transfer * 30 / total) < 1e-6
    assert abs(accs["private_credit"] - transfer * 10 / total) < 1e-6

    act_events = [
        e for e in rec_08["events"]
        if "The Kerala Development Fund Act takes effect" in e["text"]
    ]
    assert len(act_events) == 1


def test_real_nulls_do_nothing(real_world):
    for lbl in labels("1951-08", "1952-12"):
        inds = real_world.history[lbl]["indicators"]
        assert inds["dev_projects_open"] == 0
        assert inds["dev_running_cost_lakh"] == 0.0

    dev_eng = real_world.by_key["development"]
    assert dev_eng.ledger == []


def test_fixture_projects(fixture_world):
    dev_eng = fixture_world.by_key["development"]
    st_b = dev_eng.state["projects"]["plant_b"]["start_label"]
    st_c = dev_eng.state["projects"]["college_c"]["start_label"]
    assert st_b is not None and st_b >= "1951-08"
    assert st_c is not None and st_c >= "1951-08"
    assert dev_eng.state["projects"]["plant_b"]["opened_label"] == "1952-01"

    opened_c = dev_eng.state["projects"]["college_c"]["opened_label"]
    if opened_c is not None:
        assert opened_c <= "1952-12"
        for lbl in labels(opened_c, "1952-12"):
            assert fixture_world.history[lbl]["indicators"]["dev_running_cost_lakh"] >= 3.0
    else:
        # College C completes construction in 1952-01, but 1952 ordinary revenue in the econ engine
        # (2737 lakh) is below the 1951 base revenue (2873 lakh), so revenue growth room is 0 and
        # it waits for budget room through 1952-12.
        assert dev_eng.state["projects"]["college_c"]["status"] == "complete"
        assert dev_eng.state["projects"]["college_c"]["wait_budget_months"] == 12


def test_ledger_into_econ(fixture_world):
    dev_eng = fixture_world.by_key["development"]
    opened_c = dev_eng.state["projects"]["college_c"]["opened_label"]
    if opened_c is not None and opened_c <= "1952-12":
        assert any(e["id"] == "DEV-1953-running" and e["lakh"] == 3.0 for e in dev_eng.ledger)
        econ_eng = fixture_world.by_key["econ"]
        assert any(e.id == "DEV-1953-running" and e.lakh == 3.0 for e in econ_eng.model.ledger)
    else:
        assert not any(e["id"] == "DEV-1953-running" for e in dev_eng.ledger)

    for lbl, rec in fixture_world.history.items():
        for p in rec.get("proposals", []):
            assert "DEV-1953-running" not in p.get("id", "")
            assert "DEV-1953-running" not in p.get("text", "")

    # Directly verify econ engine integration with development.ledger
    class DummyWorld:
        def __init__(self, led):
            self.state = {"development": {"ledger": led}}
            self.tick = Tick(1953, 1)
            self.modes = None

        def get(self, path, reader):
            if path == "effects.ledger":
                return []
            if path == "development.ledger":
                return self.state["development"]["ledger"]
            raise KeyError(path)

        def put(self, path, val, writer):
            pass

        def mode_of(self, k, y):
            return "native"

    dw = DummyWorld([ledger_entry(1953, 3.0)])
    ec = EconAnnual()
    res = ec.step(dw, Tick(1953, 1), [], None)
    assert any(x.id == "DEV-1953-running" and x.lakh == 3.0 for x in ec.model.ledger)
    assert not any("DEV-1953-running" in p.get("text", "") for p in res.proposals)


def test_event_text():
    expected = {
        "start": "X: work begins.",
        "finance": "X: the loan is not available, and the Development Fund pays its share.",
        "waiting for the loan": "X: waiting for its loan.",
        "stalled": "X: work stalls; the account is short of money.",
        "complete": "X: construction is finished.",
        "open": "X: opens.",
        "waiting for budget room": "X: finished, but waiting for room in the budget for its running costs.",
    }
    for kind, text in expected.items():
        assert event_text({"kind": kind, "name": "X"}) == text

    with pytest.raises(ValueError):
        event_text({"kind": "unknown", "name": "X"})


def test_ledger_entry():
    actual = ledger_entry(1953, 3.04)
    expected = {
        "id": "DEV-1953-running",
        "year": 1953,
        "kind": "set_head",
        "head": LEDGER_HEAD,
        "lakh": 3.0,
        "rename_to": None,
        "title": "Running costs of the Development Fund's open schools, colleges and health centres (B4)",
        "source": "timeline/1951/_year.md part 1, B4 (a); world/engines/development.py",
    }
    assert actual == expected


def test_development_shocks():
    p = PopulationDemography()
    p.cdr_prev = 18.0
    p.dev_cut = 0.9
    shocks = p._development_shocks(1953)
    assert len(shocks) == 1
    assert abs(shocks[0]["value"] - (1.0 - 0.0009 / 0.018)) < 1e-12
    assert shocks[0]["id"] == "development-health-1953"
    assert shocks[0]["years"] == [1953]
    assert shocks[0]["target"] == "deaths_mult"
    assert shocks[0]["op"] == "mult"
    assert shocks[0]["kind"] == "sim"

    p.dev_cut = 0.0
    assert p._development_shocks(1953) == []


def test_policy_extra_rs(real_world):
    g = real_world.by_key["population"].groups_by_year[1951]["next"]
    p0 = _policy(g, 0.0)
    p_def = _policy(g)
    assert p0 == p_def

    p_extra = _policy(g, 1e6)
    pop_total = sum(sum(g[d].values()) for d in g)
    assert abs(sum(p_extra[d]["state_rs"] - p0[d]["state_rs"] for d in g) - 1e6) < 1e-6
    for d in g:
        pop_d = sum(g[d].values())
        expected_add = 1e6 * pop_d / pop_total
        actual_add = p_extra[d]["state_rs"] - p0[d]["state_rs"]
        assert abs(actual_add - expected_add) < 1e-6

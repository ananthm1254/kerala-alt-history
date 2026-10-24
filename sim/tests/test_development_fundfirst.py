from __future__ import annotations

import copy
import math
import numpy as np
import pytest
import yaml

from kerala_sim.paths import SIM
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import label, labels, parse_label
from kerala_sim.world.engines.development import event_text
from kerala_sim.world.kits import development as devkit
from kerala_sim.world.kits import hazard as hazard_kit

FIXTURE_DEV = SIM / "tests" / "fixtures" / "development_test.yaml"
FIXTURE_FUNDFIRST = SIM / "tests" / "fixtures" / "projects_fundfirst_test.yaml"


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


def test_starts_without_waiting():
    cfg = devkit.load(FIXTURE_DEV, FIXTURE_FUNDFIRST)
    st = devkit.new_state(cfg)
    rng = np.random.default_rng(42)
    st, out = devkit.month_step(cfg, st, "1951-08", 100.0, {}, None, None, rng)
    pst = st["projects"]["dam_f"]
    assert pst["status"] == "building"
    assert abs(pst["fund_need"] - 120.0) < 1e-9
    assert pst["finance"] == {"0": "pending"}
    waiting_events = [e for e in out["events"] if e.get("id") == "dam_f" and e.get("kind") == "waiting for finance"]
    assert len(waiting_events) == 1
    assert waiting_events[0]["source"] == "world_bank"


def test_repaid_when_secured():
    cfg = devkit.load(FIXTURE_DEV, FIXTURE_FUNDFIRST)
    st = devkit.new_state(cfg)
    rng = np.random.default_rng(42)
    for lbl in labels("1951-08", "1952-03"):
        st, out = devkit.month_step(cfg, st, lbl, 100.0, {}, None, None, rng)

    prev_balance = st["accounts"]["industry_jv"]
    st, out = devkit.month_step(cfg, st, "1952-04", 100.0, {"wb": "yes"}, None, None, rng)

    repaid_events = [e for e in out["events"] if e["kind"] == "repaid"]
    assert len(repaid_events) == 1
    assert abs(repaid_events[0]["amount"] - 48.0) < 1e-9
    assert repaid_events[0]["source"] == "world_bank"
    assert abs(out["reimbursed_lakh"] - 48.0) < 1e-9

    credited = out["credited"]["industry_jv"]
    spent = out["spent_lakh"]["industry_jv"]
    diff = st["accounts"]["industry_jv"] - prev_balance
    assert abs(diff - (credited - spent + 48.0)) < 1e-9

    assert len(st["loans"]) == 1
    loan = st["loans"][0]
    assert loan["project"] == "dam_f"
    assert abs(loan["principal"] - 48.0) < 1e-9
    assert loan["start_year"] == 1952


def test_refused_no_repay():
    cfg = devkit.load(FIXTURE_DEV, FIXTURE_FUNDFIRST)
    st = devkit.new_state(cfg)
    rng = np.random.default_rng(42)
    for lbl in labels("1951-08", "1951-12"):
        st, out = devkit.month_step(cfg, st, lbl, 100.0, {}, None, None, rng)

    st, out = devkit.month_step(cfg, st, "1952-01", 100.0, {"wb": "no"}, None, None, rng)
    assert st["projects"]["dam_f"]["finance"]["0"] == "refused"
    assert not any(e["kind"] == "repaid" for e in out["events"])
    assert len(st["loans"]) == 0
    assert abs(out["reimbursed_lakh"] - 0.0) < 1e-9
    refused_events = [e for e in out["events"] if e.get("id") == "dam_f" and e.get("kind") == "finance refused"]
    assert len(refused_events) == 1


def test_timeout():
    cfg = devkit.load(FIXTURE_DEV, FIXTURE_FUNDFIRST)
    st = devkit.new_state(cfg)
    rng = np.random.default_rng(42)
    months = labels("1951-08", "1953-08")  # 25 months
    assert len(months) == 25
    for lbl in months[:-1]:
        st, out = devkit.month_step(cfg, st, lbl, 100.0, {}, None, None, rng)
        assert st["projects"]["dam_f"]["finance"]["0"] == "pending"

    st, out = devkit.month_step(cfg, st, months[-1], 100.0, {}, None, None, rng)
    assert st["projects"]["dam_f"]["finance"]["0"] == "refused"
    refused_events = [e for e in out["events"] if e.get("id") == "dam_f" and e.get("kind") == "finance refused"]
    assert len(refused_events) == 1


def test_old_projects_unchanged():
    fixture_finance = SIM / "tests" / "fixtures" / "projects_finance_test.yaml"
    cfg = devkit.load(FIXTURE_DEV, fixture_finance)
    # verify both_secured
    st = devkit.new_state(cfg)
    rng = np.random.default_rng(42)
    st, out = devkit.month_step(cfg, st, "1951-08", 100.0, {"wb": "yes", "cc": "yes"}, None, None, rng)
    assert st["projects"]["dam_x"]["status"] == "building"
    assert abs(st["projects"]["dam_x"]["fund_need"] - 48.0) < 1e-9
    assert len(st["loans"]) == 1
    assert abs(st["loans"][0]["principal"] - 48.0) < 1e-9
    assert abs(out["external_secured_lakh"] - 72.0) < 1e-9
    assert abs(out["reimbursed_lakh"] - 0.0) < 1e-9
    assert out["strikes"] == []

    # verify one_refused
    st = devkit.new_state(cfg)
    rng = np.random.default_rng(42)
    st, out = devkit.month_step(cfg, st, "1951-08", 100.0, {"wb": "yes", "cc": "no"}, None, None, rng)
    assert st["projects"]["dam_x"]["status"] == "building"
    assert abs(st["projects"]["dam_x"]["fund_need"] - 72.0) < 1e-9
    assert len(st["loans"]) == 1
    assert abs(st["loans"][0]["principal"] - 48.0) < 1e-9
    assert abs(out["external_secured_lakh"] - 48.0) < 1e-9


def test_no_draws_without_block():
    cfg = devkit.load(FIXTURE_DEV, FIXTURE_FUNDFIRST)
    assert "plant_strikes" not in cfg
    st = devkit.new_state(cfg)
    st["projects"]["plant_x"]["status"] = "open"
    st["projects"]["dam_f"]["status"] = "building"
    st["projects"]["dam_f"]["fund_need"] = 120.0
    st["projects"]["dam_f"]["months_total"] = 12

    rng1 = np.random.default_rng(12345)
    rng2 = np.random.default_rng(12345)

    st, out = devkit.month_step(cfg, st, "1951-10", 100.0, {}, None, None, rng1)
    assert out["strikes"] == []
    assert rng1.random() == rng2.random()


def test_strike_stops_output():
    cfg_base = devkit.load(FIXTURE_DEV, FIXTURE_FUNDFIRST)

    cfg_strike = copy.deepcopy(cfg_base)
    cfg_strike["plant_strikes"] = {"factor": 1.0, "base_pa": 1e9}
    st = devkit.new_state(cfg_strike)
    st["projects"]["plant_x"]["status"] = "open"
    st["projects"]["dam_f"]["status"] = "building"
    st["projects"]["dam_f"]["fund_need"] = 120.0
    st["projects"]["dam_f"]["months_total"] = 12
    rng = np.random.default_rng(42)
    st, out = devkit.month_step(cfg_strike, st, "1951-10", 100.0, {}, None, None, rng)
    assert out["industry_output"]["plant_x"] == 0.0
    assert out["strikes"] == ["plant_x"]
    strike_events = [e for e in out["events"] if e["kind"] == "strike"]
    assert len(strike_events) == 1
    assert strike_events[0]["id"] == "plant_x"

    cfg_no_strike = copy.deepcopy(cfg_base)
    cfg_no_strike["plant_strikes"] = {"factor": 1.0, "base_pa": 0.0}
    st2 = devkit.new_state(cfg_no_strike)
    st2["projects"]["plant_x"]["status"] = "open"
    st2["projects"]["dam_f"]["status"] = "building"
    st2["projects"]["dam_f"]["fund_need"] = 120.0
    st2["projects"]["dam_f"]["months_total"] = 12
    rng2 = np.random.default_rng(42)
    st2, out2 = devkit.month_step(cfg_no_strike, st2, "1951-10", 100.0, {}, None, None, rng2)
    assert out2["industry_output"]["plant_x"] == 100.0
    assert out2["strikes"] == []
    assert not any(e["kind"] == "strike" for e in out2["events"])


def test_strike_mult_from_hazards():
    w = runner.make_world(seed=1950)
    canon = CanonSource()
    recorded = []
    orig_step = w.by_key["hazards"].step

    def wrapped_step(world, tick, due, rng):
        res = orig_step(world, tick, due, rng)
        sm = world.get("hazards.strike_mult", "hazards")
        ctx_copy = dict(w.by_key["hazards"].ctx)
        recorded.append((tick.label, tick.year, tick.month, sm, ctx_copy))
        return res

    w.by_key["hazards"].step = wrapped_step
    _run_through(w, "1947-08", "1951-09", canon)

    assert len(recorded) > 0
    hazard_spec = w.by_key["hazards"].cat.hazards["strike"]
    for lbl, y, m, sm, ctx in recorded:
        assert sm > 0.0, f"hazards.strike_mult is not > 0 in {lbl}"
        mm = hazard_kit.multipliers(hazard_spec, ctx, y, m)
        expected = float(math.prod(mm.values()))
        assert abs(sm - expected) < 1e-9, f"Mismatch in {lbl}: {sm} vs {expected}"


def test_unchanged_before_act(tmp_path, monkeypatch):
    canon = CanonSource()
    w_with = runner.make_world(seed=1950)
    _run_through(w_with, "1947-08", "1951-07", canon)

    dev_yaml = yaml.safe_load(devkit.PATH.read_text(encoding="utf-8"))
    dev_yaml.pop("plant_strikes", None)
    dev_no_strikes = tmp_path / "development_no_strikes.yaml"
    dev_no_strikes.write_text(yaml.dump(dev_yaml), encoding="utf-8")

    proj_yaml = yaml.safe_load(devkit.PROJECTS_PATH.read_text(encoding="utf-8"))
    for p in proj_yaml.get("projects", []):
        p.pop("start_before_finance", None)
    proj_no_fundfirst = tmp_path / "projects_no_fundfirst.yaml"
    proj_no_fundfirst.write_text(yaml.dump(proj_yaml), encoding="utf-8")

    monkeypatch.setattr(devkit, "PATH", dev_no_strikes)
    monkeypatch.setattr(devkit, "PROJECTS_PATH", proj_no_fundfirst)

    w_without = runner.make_world(seed=1950)
    _run_through(w_without, "1947-08", "1951-07", canon)

    for lbl in labels("1947-08", "1951-07"):
        assert w_with.history[lbl]["indicators"] == w_without.history[lbl]["indicators"]
        assert w_with.history[lbl]["events"] == w_without.history[lbl]["events"]
        assert w_with.history[lbl]["draws"] == w_without.history[lbl]["draws"]
        assert w_with.history[lbl]["proposals"] == w_without.history[lbl]["proposals"]


def test_event_texts():
    ev_repaid = {"kind": "repaid", "name": "X", "source": "world_bank", "amount": 48.0}
    assert event_text(ev_repaid) == "X: the World Bank repays the Development Fund Rs 48 lakh, its share of the cost."

    ev_strike = {"kind": "strike", "name": "X"}
    assert event_text(ev_strike) == "X: a strike stops work for the month."

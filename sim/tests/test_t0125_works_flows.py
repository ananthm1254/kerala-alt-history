"""T-0125 steps 2-3 (G2, C1): a new works' output, jobs, exports and inputs reach the flows the economy reads; the thermal unit adds MW and burns coal."""
from __future__ import annotations

import copy

import pytest

from kerala_sim.world.kits import development as dk


def _cfg(extra_projects):
    cfg = dk.load()
    cfg = copy.deepcopy(cfg)
    cfg["projects"] = list(extra_projects)
    return cfg


def _open(cfg, pid, label="1960-01"):
    st = dk.new_state(cfg)
    st["projects"][pid]["status"] = "open"
    st["projects"][pid]["opened_label"] = label
    return st


TOY = {"id": "toy_mill", "name": "Toy", "account": "industry_jv", "kind": "factory", "start": "1957-01", "cost_lakh": 100.0, "build_months": 12,
       "fund_share": 1.0, "output_lakh": 120.0, "jobs": 600, "power_need_mw": 2.0, "ramp_months": 12, "export_share": 0.5,
       "export_good": "tyres", "export_dest": {"west": 0.5, "india": 0.5},
       "inputs": {"rubber_t": 1200, "cotton_t": 600, "cotton_price_rs_t": 1700, "cotton_fact": "cotton_clause", "cotton_ok": ["granted"], "cotton_abroad_premium": 0.15}}


def test_a_project_online_adds_output_jobs_exports_and_inputs_with_a_ramp():
    cfg = _cfg([TOY])
    st = _open(cfg, "toy_mill", "1960-01")
    first = dk.project_flows(cfg, st, "1960-01", 1.0, set(), None, {})
    full = dk.project_flows(cfg, st, "1961-06", 1.0, set(), None, {})
    assert full["output_lakh"] == pytest.approx(10.0)                    # 120 lakh a year over 12
    assert first["output_lakh"] == pytest.approx(10.0 / 12.0)            # first month of a 12-month ramp
    assert full["jobs"] == pytest.approx(600.0)
    assert full["exports"]["tyres"]["west"] == pytest.approx(2.5) and full["exports"]["tyres"]["india"] == pytest.approx(2.5)
    assert full["rubber_t"] == pytest.approx(100.0)                      # 1,200 t a year
    assert full["cotton_t"] == pytest.approx(50.0)


def test_power_short_and_a_strike_cut_the_output():
    cfg = _cfg([TOY])
    st = _open(cfg, "toy_mill", "1959-01")
    half = dk.project_flows(cfg, st, "1961-06", 0.5, set(), None, {})
    struck = dk.project_flows(cfg, st, "1961-06", 1.0, {"toy_mill"}, None, {})
    assert half["output_lakh"] == pytest.approx(5.0) and struck["output_lakh"] == 0.0


def test_cotton_comes_from_india_under_the_clause_else_dearer_abroad():
    cfg = _cfg([TOY])
    st = _open(cfg, "toy_mill", "1959-01")
    yes = dk.project_flows(cfg, st, "1961-06", 1.0, set(), None, {"cotton_clause": "granted"})
    no = dk.project_flows(cfg, st, "1961-06", 1.0, set(), None, {"cotton_clause": "refused"})
    assert yes["cotton_india_lakh"] == pytest.approx(50 * 1700 / 1e5) and yes["cotton_abroad_lakh"] == 0.0
    assert no["cotton_india_lakh"] == 0.0 and no["cotton_abroad_lakh"] == pytest.approx(50 * 1700 / 1e5 * 1.15)


def test_a_project_not_online_adds_nothing():
    cfg = _cfg([TOY])
    st = dk.new_state(cfg)
    fl = dk.project_flows(cfg, st, "1961-06", 1.0, set(), None, {})
    assert fl["output_lakh"] == 0.0 and fl["jobs"] == 0.0 and fl["exports"] == {}


def test_thermal_unit_adds_mw_and_burns_more_coal_when_hydro_is_short():
    th = {"id": "toy_th", "name": "Toy thermal", "account": "industry_jv", "kind": "thermal", "start": "1957-07", "cost_lakh": 300.0, "build_months": 48,
          "fund_share": 1.0, "power_mw": 30.0}
    cfg = _cfg([th])
    cfg["thermal"] = {"coal_kg_per_kwh": 0.544, "coal_rs_per_t": 46.0, "min_cf": 0.25, "dry_months": [2, 3, 4, 5], "dry_hydro_factor": 0.6}
    st0 = dk.new_state(cfg)
    assert "thermal_mw" in dk.power_balance(cfg, st0, "1961-01") and dk.power_balance(cfg, st0, "1961-01")["thermal_mw"] == 0.0
    st = _open(cfg, "toy_th", "1961-01")
    pw = dk.power_balance(cfg, st, "1961-06")
    assert pw["thermal_mw"] == 30.0
    wet = dk.thermal_dispatch(cfg, pw, 8)
    dry = dk.thermal_dispatch(cfg, pw, 3)
    assert dry["coal_t"] >= wet["coal_t"] >= 30.0 * 0.25 * 1000 * 730 * 0.544 / 1000 - 1e-6      # never below the floor load
    assert wet["coal_lakh"] == pytest.approx(wet["coal_t"] * 46.0 / 1e5)
    full = dk.thermal_dispatch({**cfg, "thermal": {**cfg["thermal"], "min_cf": 1.0}}, pw, 8)
    assert full["coal_t"] == pytest.approx(30.0 * 1000 * 730 * 0.544 / 1000)                     # 11,914 t a month at full load


def test_no_thermal_project_leaves_the_power_record_unchanged():
    cfg = dk.live_cfg(dk.load(), "1956-06")                 # the 1957 rows have active_from 1957-01, so a 1956 month does not see them
    st = dk.new_state(cfg)
    assert "thermal_mw" not in dk.power_balance(cfg, st, "1956-06")

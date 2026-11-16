"""D21 F3: the Annual Plan (A-PF-P1..P4): the set_capital ledger line and the budget's arithmetic."""
from __future__ import annotations

import numpy as np

from kerala_sim.econ import ledger
from kerala_sim.econ.fiscal import FiscalState
from kerala_sim.world.engines.government import Government
from test_government_b import T, W


def _fs():
    z = np.zeros(1)
    return FiscalState(year=1960, head={"land revenue": np.array([10.0]), "customs, excise and stamps": z.copy(), "income and sales taxes": z.copy(), "state enterprises": z.copy()}, spend={"a": np.array([8.0])}, interest=z.copy(), capital=np.array([2.0]),
                       capital_items={ledger.ANNUAL_PLAN_HEAD: np.array([1.5]), "committed": np.array([0.5])}, debt=np.array([50.0]),
                       effort=z.copy(), base={}, ct=z.copy(), gap=z.copy(), gdp=np.array([100.0]))


def test_set_capital_replaces_the_placeholder_line_and_the_debt_takes_the_difference():
    fs = _fs()
    e = ledger.Entry(id="AP", year=1960, kind="set_capital", head=ledger.ANNUAL_PLAN_HEAD, lakh=400.0)
    notes = ledger.apply(fs, 1960, [e])
    assert np.allclose(fs.capital, [4.5]) and np.allclose(fs.capital_items[ledger.ANNUAL_PLAN_HEAD], [4.0])
    assert np.allclose(fs.debt, [52.5]) and abs(notes[0]["delta_lakh"] - 250.0) < 1e-9
    assert fs.notes.get("annual_plan") is True


def _gov(spent=None):
    g = Government()
    g.plan = {"id": "second", "start": "1958-08", "end": "1963-07", "outlay_lakh": 19200.0, "core_lakh": 15700.0,
              "shares": {"social": 0.33, "industry": 0.345, "works": 0.325}}
    if spent is not None:
        g.plan["spent_lakh"] = spent
    return g


def _doc():
    return {"heads": {"schools and the university": 600.0, "public works": 400.0}, "spending_lakh": 2000.0, "deficit_lakh": 0.0}


def test_annual_plan_phases_the_core_counts_earlier_months_and_nets_the_development_fund():
    g, doc, rows = _gov(), _doc(), []
    w = W({"~development.month": {"spent_lakh": {"x": 50.0}}})
    rec = g._annual_plan(w, T("1959-07"), 2000.0, doc, rows)
    # 12 of 60 months counted on schedule: 15700 x 0.2 = 3140 spent; (15700 - 3140) / 4 budgets = 3140 phased; dev 600
    assert abs(rec["phased"] - 3140.0) < 0.01 and rec["dev"] == 600.0
    # credit 0.2 x 3140 = 628 (no reserve in this Plan... the reserve is only in plans with a core: here core 15700 has no reserve_lakh)
    # resources: revenue surplus 0 + 0.25 x 2000 + 628 = 1128 < own need 2540
    assert rec["T"] == 1128.0 and rec["credit"] == 628.0 and g.plan_credit_draw == 628.0 and rec["shortfall"] == 1412.0
    assert abs(rec["cap"] - 789.6) < 0.01 and abs(rec["rev_part"] - 338.4) < 0.01
    cap = [r for r in rows if r["kind"] == "set_capital"]
    assert cap[0]["year"] == 1960 and cap[0]["lakh"] == 789.6
    assert abs(sum(r["lakh"] for r in rows if r["kind"] == "add_to_head") - 338.4) < 0.02
    assert doc["deficit_lakh"] == 1128.0 and abs(g.plan["spent_lakh"] - (3140.0 + 1728.0)) < 0.01


def test_the_reserve_is_released_only_as_far_as_the_credits_come():
    g = _gov()
    g.plan["reserve_lakh"] = 3500.0
    w = W({"~development.month": {"spent_lakh": {}}})
    doc = _doc()
    doc["spending_lakh"] = 0.0                     # a large surplus: resources do not bind
    rec = g._annual_plan(w, T("1959-07"), 4000.0, doc, [])
    # core phase 3140; credit 628; the reserve's phase 3500 / 4 = 875 is capped at the credit: 628
    assert abs(rec["phased"] - 3768.0) < 0.01 and rec["T"] == 3768.0 and abs(g.plan["reserve_spent_lakh"] - 628.0) < 0.01


def test_the_plan_credit_is_drawn_monthly_and_serviced():
    g = Government()
    g.ext = {"stock": 0.0, "interest_annual": 0.0}
    g.financing = {"start": "1959-08", "left": 12, "external_m": 10.0, "market_m": 0.0, "wm_m": 0.0, "adhoc_m": 0.0, "rate": 0.05}
    # twelve draws of 10 in 1960; each month pays a month's interest at 3% on the stock before that month's draw: 10 x 66 x 0.03 / 12 = 1.65, less amortisation
    assert abs(g.debt_service_lakh(1960) - 1.65) < 0.05


def test_the_next_budget_adds_only_the_increase_of_plan_revenue_spending_and_a_holiday_repeats(monkeypatch):
    from kerala_sim.world.kits import plan as plan_kit
    c = plan_kit.cfg()
    c2 = {**c, "annual_plan": {k: v for k, v in c["annual_plan"].items() if k not in ("successor", "credit")}}
    monkeypatch.setattr(plan_kit, "cfg", lambda: c2)
    g = _gov()
    w = W({"~development.month": {"spent_lakh": {}}})
    g._annual_plan(w, T("1959-07"), 2000.0, _doc(), [])
    rows = []
    g._annual_plan(w, T("1960-07"), 2000.0, _doc(), rows)
    assert not [r for r in rows if r["kind"] == "add_to_head"]      # the same T: no increase
    rows, doc = [], _doc()
    rec = g._annual_plan(w, T("1963-07"), 2000.0, doc, rows)       # 1963-07 is the last month; 1964-07 is a holiday
    rows, doc = [], _doc()
    rec2 = g._annual_plan(w, T("1964-07"), 2000.0, doc, rows)
    assert rec2["holiday"] and rec2["T"] == rec["T"] and doc["deficit_lakh"] == rec["cap"]


def test_off_before_the_from_month():
    assert _gov()._annual_plan(W({}), T("1958-07"), 2000.0, _doc(), []) is None


def test_with_no_steered_successor_the_board_drafts_the_next_plan_at_a_share_of_gdp():
    g = Government()
    g.plan = {"id": "first", "start": "1953-08", "end": "1958-07", "outlay_lakh": 7751.0, "shares": {"social": 0.3, "industry": 0.3, "works": 0.4}}
    res = type("R", (), {"bus": [], "assumptions": []})()
    rec = g._annual_plan(W({}), T("1959-07"), 700.0, _doc(), [], res)
    # GDP fallback 700 / 0.07 = 10000 lakh; outlay 0.05 x 10000 x 5 = 2500; 1958-08..1963-07
    assert g.plan["start"] == "1958-08" and g.plan["end"] == "1963-07" and g.plan["outlay_lakh"] == 2500.0
    assert g.plan["title"] == "Second Five-Year Plan" and rec is not None and "A-PF-P5" in res.assumptions


def test_the_capital_line_is_split_by_head_of_development_and_sums_to_it():
    g = _gov()
    rec = g._annual_plan(W({"~development.month": {"spent_lakh": {}}}), T("1959-07"), 2000.0, _doc(), [])
    assert abs(sum(rec["by_head"].values()) - rec["cap"]) < 0.05
    assert rec["by_head"]["transport"] > 0 and rec["by_head"]["education"] > rec["by_head"]["housing_other"]


def test_schemes_buy_units_at_unit_cost_and_add_them_after_the_lag():
    from kerala_sim.world.engines.capacity import Capacity
    c = Capacity()
    beds0 = c.heads["beds"]["stock"]
    bud = {"label": "1959-07", "annual_plan": {"year": 1960, "by_head": {"health": 120.0, "transport": 12.0, "education": 0.0}}}
    w = W({"government.budget": bud})
    for mth in range(1, 13):
        c._schemes(w, T(f"1960-{mth:02d}"), 430.0)
    # roads: 12 / 12 per month x 1.0 / 1.0 = 1 mile a month, 18-month lag: none yet; beds: 120/12 x 0.6 / 0.08 = 75 a month, 24-month lag
    assert c.schemes["built"] == {} and abs(c.schemes["queue"][0]["units"] - 75.0) < 1e-9
    for mth in range(1, 13):
        c._schemes(w, T(f"1961-{mth:02d}"), 430.0)
    for mth in range(1, 13):
        c._schemes(w, T(f"1962-{mth:02d}"), 430.0)
    assert abs(c.schemes["built"]["road_miles"] - 12.0) < 1e-6 and abs(c.schemes["built"]["beds"] - 900.0) < 1e-6
    assert abs(c.heads["beds"]["stock"] - beds0 - 900.0) < 1e-6
    assert abs(c.schemes["built"]["dispensaries"] - 120 * 0.4 / 1.0) < 1e-6


def test_levers_pause_the_plan_and_tilt_its_heads():
    g = _gov()
    g._lev = {"fiscal.plan.pace": 0.5, "fiscal.plan.tilt.transport": 3.0, "fiscal.plan.credit_share": 0.0}
    doc = _doc()
    doc["spending_lakh"] = 0.0
    rec = g._annual_plan(W({"~development.month": {"spent_lakh": {}}}), T("1959-07"), 10000.0, doc, [])
    assert abs(rec["phased"] - 1570.0) < 0.01 and rec["credit"] == 0.0
    base = _gov()._annual_plan(W({"~development.month": {"spent_lakh": {}}}), T("1959-07"), 10000.0, {**_doc(), "spending_lakh": 0.0}, [])
    assert rec["by_head"]["transport"] / rec["cap"] > base["by_head"]["transport"] / base["cap"]
    g2 = _gov()
    g2._lev = {"fiscal.plan.on": 0}
    assert g2._annual_plan(W({}), T("1959-07"), 10000.0, _doc(), []) is None

"""Economic engine E1 tests (fiscal, external, labour, households, firms2, migration, pipeline, feeds, backtest).
Run from sim/:  ../.venv/Scripts/python -m pytest tests/test_econ_e1.py -q"""
import json

import numpy as np
import pytest

from kerala_sim.econ import (accounts, backtest, benchmark, external, feeds, firms2, fiscal, households, labour, migration,
                             pipeline)


@pytest.fixture(scope="module")
def sov():
    return pipeline.run("sovereign", 1948, 1952, D=3, seed=7)


@pytest.fixture(scope="module")
def real():
    return pipeline.run("real", 1960, 1970, D=2, seed=1)


# ------------------------------------------------------------------------------------------------ E1-2 fiscal
def test_1948_budget_reproduced_exactly():
    cal, fs = fiscal.calibrate_sovereign()
    b = fiscal.budget(fs)
    ref = json.loads(benchmark.BUDGET.read_text(encoding="utf-8"))
    for head, v in ref["revenue"].items():
        assert b.revenue[head] == pytest.approx(v, rel=1e-12)
    for head, v in ref["expenditure"].items():
        assert b.expenditure[head] == pytest.approx(v, rel=1e-12)
    assert b.revenue_total == pytest.approx(ref["revenue_total"], rel=1e-12)
    assert b.expenditure_total == pytest.approx(ref["expenditure_total"], rel=1e-12)
    assert b.capital_total == pytest.approx(ref["capital_total"], rel=1e-12)
    assert b.overall == pytest.approx(ref["overall"], rel=1e-9)
    assert b.label == "ME 1124"


def test_1949_budget_document(sov):
    m = pipeline.run("sovereign", 1948, 1949)
    b = feeds.budget_document(m, 1949)
    inp = b.inputs()
    assert b.label == "ME 1125" and inp["unit"] == "lakh" and set(inp) >= {"label", "revenue", "expenditure", "heads"}
    assert inp["revenue"] == pytest.approx(sum(inp["heads"].values()))
    assert any("2nd of 10 instalments" in k for k in b.capital)
    assert "Kerala budget ME 1125" in b.text()


def test_debt_follows_deficit(sov):
    for y in range(1949, 1953):
        d = sov.states[y]["debt"] - sov.states[y - 1]["debt"]
        assert np.allclose(d, -sov.states[y]["overall_balance"], atol=1e-9)


def test_central_transfers_only_in_real_mode(sov, real):
    assert sov.states[1951]["central_transfers"].max() == 0.0
    assert real.states[1965]["central_transfers"].min() > 0.0


# ------------------------------------------------------------------------------------------------ E1-3 external
def test_bop_identity_and_reserves(sov):
    for y in range(1949, 1953):
        s, p = sov.states[y], sov.states[y - 1]
        assert np.allclose(s["reserves"] - p["reserves"], s["current_account"] + s["capital_account"], atol=1e-9)
        assert np.allclose(s["notes"], s["reserves"])            # currency board
    assert sov.states[1948]["reserves"][0] == pytest.approx(19.6)


def test_exports_partner_split_adds_up(sov):
    s = sov.states[1950]
    assert np.allclose(s["exports"].sum(axis=1), s["exports_total"])
    assert np.allclose(s["exports_partner"].sum(axis=1), s["exports_total"])
    assert (s["imports"] > 0).all()


def test_crisis_is_only_a_proposal():
    cal = external.calibrate("sovereign")
    D = 1
    va = np.tile(benchmark.build().state["gva_nat"][0], (D, 1))
    ex = external.initial(cal, va, va.sum(axis=1))
    ex.reserves = np.array([0.1])
    ctx = {"va": va, "Y": va.sum(axis=1), "C": np.array([470.0]), "G": np.array([21.0]), "I": np.array([38.0]),
           "remit": np.zeros(1), "ct": np.zeros(1), "deficit": np.zeros(1), "interest": np.zeros(1), "other_net": np.zeros(1)}
    s = external.step(cal, ex, 1950, ctx, np.random.default_rng(0))
    assert s.crisis[0] and s.proposals and "proposed" in s.proposals[0]["status"]


# ------------------------------------------------------------------------------------------------ E1-4 labour, households
def test_households_cells_add_to_income(real):
    s = real.states[1970]
    assert np.allclose(s["hh_income"].sum(axis=(1, 2)), real.hh.income_total)
    assert 0 < s["gini"].mean() < 0.6 and 0 < s["poverty"].mean() < 100


def test_household_saving_matches_sam(sov):
    s = sov.states[1952]
    nl_h = s["saving"][:, 0] - s["investment"][:, 0]
    assert np.allclose(nl_h, sov.hh.saving, atol=1e-8)


def test_labour_queue_and_wages(real):
    s = real.states[1965]
    assert (s["unemployed"] >= 0).all() and (s["labour_force"] > s["employment"].sum(axis=2)).all()
    assert (s["wage"] >= 0).all() and s["wage"].max() > 0


def test_quintile_shares_sum_to_one():
    q = [float(households._phi(households._Z[i + 1] - 0.55) - households._phi(households._Z[i] - 0.55)) for i in range(5)]
    assert sum(q) == pytest.approx(1.0) and q == sorted(q)


# ------------------------------------------------------------------------------------------------ E1-5 firms, migration
def test_firms_seed_matches_canon_1947():
    st = firms2.seed_1948()
    row = firms2.canon_row_1947()
    t = firms2.totals(st)
    assert t["n_groups"] == int(row.n_groups) == 469
    # the saved sectors.json is rounded to 0.01 lakh, the yearly csv is not: totals match to that rounding
    assert t["state_share"] == pytest.approx(row.state_share, rel=1e-4)
    assert t["employment"] == pytest.approx(row.employment, rel=1e-4)
    assert t["modern_K"] == pytest.approx(row.modern_K, rel=1e-4)
    # a Kerala-owned lakh is held by exactly one group
    for s in st["K"]:
        assert sum(g["K"].get(s, 0.0) for g in st["groups"] if g["alive"]) == pytest.approx(st["K"][s]["kerala"], rel=1e-6, abs=1e-6)


def test_firms_step_runs():
    st = firms2.seed_1948()
    r = firms2.step(st, 1948, 9920.0, 0.45, 1.0, np.random.default_rng(1))
    assert r["modern_K"] > 0 and st["year"] == 1949 and 0.4 < r["state_share"] < 0.7


def test_migration_access_cuts_outflow():
    par = migration.load_params()
    Y, pop, w = np.array([464.0]), 16500.0, np.array([1.0])
    s0 = migration.initial(par, 1, Y, pop, w)
    a = migration.step(par, s0, 1948, Y, pop, w)
    b = migration.step(par, s0, 1949, Y, pop, w)
    assert b.outflow[0] < a.outflow[0] and a.remittances[0] > 0
    assert (migration.gulf_flow(1980, 1) == 0).all()


# ------------------------------------------------------------------------------------------------ pipeline and feeds
def test_pipeline_invariants_every_year(sov, real):
    for m in (sov, real):
        prev = None
        for y in sorted(m.states):
            accounts.check_all(m.states[y], prev if y > min(m.states) else None)
            prev = m.states[y]


def test_draw_shapes_and_central_draw(sov):
    s = sov.states[1952]
    assert s["gdp"].shape == (3,) and s["poverty"].shape == (3, 1)
    solo = pipeline.run("sovereign", 1948, 1952, D=1, seed=7)
    assert solo.states[1952]["gdp"][0] == pytest.approx(s["gdp"][0])      # draw 0 is the central path


def test_feeds(sov):
    pi = feeds.politics_inputs(sov.states, 1951)
    assert {"growth", "inflation", "food", "unemployment"} <= set(pi)
    assert feeds.demography_shocks(sov.states, 1951) == []
    df = feeds.indicators_frame(sov.states)
    assert list(df.year) == list(range(1948, 1953)) and df.gdp_crore.iloc[0] == pytest.approx(464.19, abs=0.01)
    dg = feeds.division_gdp(sov.states[1950])
    assert set(dg) == {"travancore", "cochin", "malabar", "canara"}


def test_sovereign_base_year_is_the_approved_benchmark(sov):
    s = sov.states[1948]
    bm = benchmark.build()
    assert np.allclose(s["gva_nat"][0], bm.state["gva_nat"][0])
    assert s["gdp"][0] == pytest.approx(464.1897, abs=1e-3)


def test_backtest_bars_are_design_bars():
    tg = backtest.targets()
    assert tg.loc["KL_SDP_G_1960-61/1970-71", "value"] == pytest.approx(3.83)
    assert backtest.cagr(__import__("pandas").Series({1960: 100.0, 1970: 200.0}), 1960, 1970) == pytest.approx(7.177, abs=1e-3)

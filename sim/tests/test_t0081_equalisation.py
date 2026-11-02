"""Tests for T-0081 item 4: the food price-equalisation account (C2), review round 2."""
import pytest

from kerala_sim import paths
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.kits import deficit as dk
from kerala_sim.world.kits import ration as rt
from kerala_sim.world.runner import step_month


def _halt_ok(w):
    if w.halt:
        if str(w.halt.get("reason", "")).startswith("general election held"):
            w.halt = None
        else:
            pytest.fail(f"Unexpected halt: {w.halt}")


def test_kit_cheap_year_credits_the_account_and_lowers_the_deficit_line():
    line, drawn, bal = rt.equalisation_step(balance=0.0, subsidy_lakh=0.0, margin_lakh=120.0)
    assert line == -120.0                      # the margin is cash: a negative budget line lowers the deficit by it
    assert drawn == 0.0 and bal == 120.0
    line, drawn, bal = rt.equalisation_step(balance=bal, subsidy_lakh=0.0, margin_lakh=80.0)
    assert line == -80.0 and bal == 200.0


def test_kit_dear_year_draws_the_account_before_the_budget():
    line, drawn, bal = rt.equalisation_step(balance=200.0, subsidy_lakh=75.0, margin_lakh=0.0)
    assert drawn == 75.0 and line == 0.0 and bal == 125.0
    line, drawn, bal = rt.equalisation_step(balance=bal, subsidy_lakh=175.0, margin_lakh=0.0)
    assert drawn == 125.0 and line == 50.0 and bal == 0.0         # the remainder falls on the budget
    line, drawn, bal = rt.equalisation_step(balance=0.0, subsidy_lakh=40.0, margin_lakh=0.0)
    assert (line, drawn, bal) == (40.0, 0.0, 0.0)                  # an empty account changes nothing


def test_the_unused_helper_is_gone():
    assert not hasattr(dk, "apply_equalisation_to_subsidy")


def test_waterfall_never_spends_the_ring_fenced_balance():
    common = dict(deficit_lakh=500.0, cover_months=None, revenue_lakh=1000.0, spending_lakh=1200.0, market_capacity_lakh=0.0)
    free = dk.waterfall_deposits(gov_deposits_lakh=800.0, **common)
    assert free["deposits"] == 500.0                                # buffer is one month of spending = 100: 700 available, 500 needed
    fenced = dk.waterfall_deposits(gov_deposits_lakh=800.0, ring_fenced_lakh=600.0, **common)
    assert fenced["deposits"] == 100.0                              # 800 - 600 ring-fenced - 100 buffer
    assert fenced["deposits"] + 600.0 + 100.0 <= 800.0
    none_left = dk.waterfall_deposits(gov_deposits_lakh=800.0, ring_fenced_lakh=900.0, **common)
    assert none_left["deposits"] == 0.0                             # the account exceeds the deposits: nothing is spendable
    assert none_left["market"] + none_left["ways_and_means"] + none_left["monetised"] + none_left["unfunded"] == pytest.approx(500.0)


def test_month_line_margin_and_subsidy():
    line_sub = rt.month_line(100000.0, 0.45, True, 15.0, 600.0, 0.0)
    assert line_sub["subsidy_lakh"] > 0.0 and line_sub["margin_lakh"] == 0.0
    line_mar = rt.month_line(100000.0, 0.45, True, 35.0, 600.0, 0.0)
    assert line_mar["subsidy_lakh"] == 0.0 and line_mar["margin_lakh"] > 0.0


def test_agent_ration_cut_sees_account():
    """A-EQ3: a cut of the issue price counts its fiscal cost net of the account balance."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    gov = w.by_key["government"]
    cut_ins = [{"param": "food.ration.issue_price", "delta": -1.0}]
    gov.equalisation_account_lakh = 0.0
    base_gain = gov._ration_gain(w, cut_ins)
    assert base_gain < -100.0
    gov.equalisation_account_lakh = 50.0
    assert gov._ration_gain(w, cut_ins) == pytest.approx(base_gain + 50.0)
    gov.equalisation_account_lakh = abs(base_gain) + 10.0
    assert gov._ration_gain(w, cut_ins) == 0.0


def test_dear_year_budget_draws_the_account_first():
    """In the 1953-07 budget (a dear year: subsidy about Rs 385 lakh) a balance of Rs 200 lakh pays first and only the rest is in the budget."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    gov = w.by_key["government"]
    for lbl in labels("1953-01", "1953-06"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
    gov.equalisation_account_lakh = 200.0
    step_month(w, Tick(1953, 7), canon_source=src)
    r = w.state["government"]["budget"]["ration"]
    assert r["gross_subsidy_lakh"] > 300.0
    assert r["drawn_from_account_lakh"] == pytest.approx(200.0)
    assert r["subsidy_lakh"] == pytest.approx(r["gross_subsidy_lakh"] - 200.0, abs=0.01)
    assert r["econ_line_lakh"] == pytest.approx(r["gross_subsidy_lakh"], abs=0.01)         # the economy sees the whole subsidy
    assert gov.equalisation_account_lakh == pytest.approx(0.0)


@pytest.fixture(scope="module")
def run_1953_1956():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    out = {"budgets": {}, "max_gap": 0.0, "deposits": {}}
    for lbl in labels("1953-01", "1956-12"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
        _halt_ok(w)
        led = w.by_key["ledger"].ledger
        if led is not None:
            out["max_gap"] = max(out["max_gap"], max(abs(v) for v in led.i3_gaps(lbl).values()))
        b = w.state.get("government", {}).get("budget") or {}
        if b.get("label") == lbl:
            out["budgets"][lbl] = dict(b)
            out["deposits"][lbl] = (w.state.get("rbk", {}).get("sheet") or {}).get("gov_deposits_lakh")
    out["gov"] = w.by_key["government"]
    return out


def test_cheap_year_margin_is_cash_that_lowers_the_deficit(run_1953_1956):
    cheap = [b for b in run_1953_1956["budgets"].values() if (b.get("ration") or {}).get("margin_lakh", 0.0) > 0]
    assert cheap, "no cheap year in 1953-1956"
    for b in cheap:
        r = b["ration"]
        assert r["subsidy_lakh"] == pytest.approx(-r["margin_lakh"])                  # the line is the margin, with the opposite sign
        assert r["econ_line_lakh"] == pytest.approx(-r["margin_lakh"])                # and the economy's ledger carries the same flow
        assert b["deficit_lakh"] == pytest.approx(b["spending_lakh"] - b["revenue_lakh"], abs=0.01)
        floored_deficit = b["deficit_lakh"] + r["margin_lakh"]                        # what the first build would have shown
        assert b["deficit_lakh"] < floored_deficit
        assert r["equalisation_account_lakh"] > 0.0


def test_the_waterfall_never_spends_the_ring_fenced_balance_in_the_run(run_1953_1956):
    for lbl, b in run_1953_1956["budgets"].items():
        acct = b.get("equalisation_account_lakh", 0.0)
        dep = run_1953_1956["deposits"][lbl]
        if acct > 0 and dep is not None:
            assert b["waterfall"]["deposits"] <= max(0.0, dep - acct) + 1e-6


def test_i3_holds_in_1953_1956_single_seed(run_1953_1956):
    assert run_1953_1956["max_gap"] < 1e-4
    assert run_1953_1956["gov"].equalisation_account_lakh >= 0.0

"""T-0099: the food department's trading account (A-RT9): ration sales and home procurement posted from 1956-01."""
from __future__ import annotations

import pytest

from kerala_sim.world import accounts as A
from kerala_sim.world.engines.agriculture import ration_trading_posts
from kerala_sim.world.ledger import Ledger, load_leg_spec

SPEC = load_leg_spec()
CASH = SPEC["cash_share"]["value"]
Q, ISSUE, COST = 61342.6, 20.32, 18.5533
SALE = Q * 26.8 * ISSUE / 1e5


def _by_kind(posts):
    return {p["kind"]: p for p in posts}


def test_no_imports_both_posts():
    got = _by_kind(ration_trading_posts(Q, 0.0, ISSUE, COST))
    assert got["sales:ration"]["amount_lakh"] == pytest.approx(SALE, abs=1e-5)
    assert got["trade:ration_procurement"]["amount_lakh"] == pytest.approx(Q * 26.8 * COST / 1e5, abs=1e-5)
    p = got["trade:ration_procurement"]
    assert (p["frm"], p["to"], p["sector"]) == ("gov", "firm", "rice_food")
    assert (got["sales:ration"]["frm"], got["sales:ration"]["to"]) == ("hh", "gov")


def test_imports_reduce_procurement_only():
    got = _by_kind(ration_trading_posts(Q, 60000.0, ISSUE, COST))
    assert got["sales:ration"]["amount_lakh"] == pytest.approx(SALE, abs=1e-5)
    assert got["trade:ration_procurement"]["amount_lakh"] == pytest.approx((Q - 60000.0) * 26.8 * COST / 1e5, abs=1e-5)


def test_imports_above_quantity_no_procurement():
    got = _by_kind(ration_trading_posts(Q, Q + 1000.0, ISSUE, COST))
    assert set(got) == {"sales:ration"}


def test_zero_quantity_no_posts():
    assert ration_trading_posts(0.0, 0.0, ISSUE, COST) == []


def _ledger() -> Ledger:
    opening = [
        {"institution": "rbk", "sub": "main", "instrument": "reserves", "amount_lakh": 5000.0, "side": "asset"},
        {"institution": "row", "sub": "main", "instrument": "reserves", "amount_lakh": 5000.0, "side": "liability"},
        {"institution": "hh", "sub": "main", "instrument": "deposits", "amount_lakh": 5000.0, "side": "asset"},
        {"institution": "bank", "sub": "main", "instrument": "deposits", "amount_lakh": 5000.0, "side": "liability"},
        {"institution": "rbk", "sub": "main", "instrument": "currency", "amount_lakh": 300.0, "side": "liability"},
        {"institution": "hh", "sub": "main", "instrument": "currency", "amount_lakh": 300.0, "side": "asset"},
    ]
    led = Ledger(opening=opening)
    led.set_legs(SPEC)
    return led


def _closed(led, label="1956-01"):
    led.check(label)
    gaps = led.i3_gaps(label)
    assert {k: v for k, v in gaps.items() if abs(v) > 1e-9} == {}, gaps
    assert led.missing_legs(label) == {}


def test_sale_moves_notes_and_deposits():
    led = _ledger()
    before_rbk, before_gov_dep = led.balance("rbk", "currency"), led.balance("rbk", "deposits", sub="gov_treasury")
    led.apply([{"kind": "sales:ration", "frm": "hh", "to": "gov", "amount_lakh": 100.0}], "1956-01")
    assert led.balance("hh", "currency") == pytest.approx(300.0 - 100.0 * CASH)
    assert led.balance("hh", "deposits") == pytest.approx(5000.0 - 100.0 * (1 - CASH))
    # A-RB-3 (T-0105): from 1956-01 the treasury holds no notes: the notes are retired at the Reserve Bank and the treasury is credited there
    assert led.balance("gov", "currency") == pytest.approx(0.0)
    assert led.balance("rbk", "currency") == pytest.approx(before_rbk - 100.0 * CASH)
    assert led.balance("rbk", "deposits", sub="gov_treasury") == pytest.approx(before_gov_dep + 100.0)


def test_sale_and_procurement_close():
    led = _ledger()
    for p in ({"kind": "sales:ration", "frm": "hh", "to": "gov", "amount_lakh": 100.0},
              {"kind": "trade:ration_procurement", "frm": "gov", "to": "firm", "sector": "rice_food", "amount_lakh": 100.0}):
        led.apply([p], "1956-01")
    _closed(led)


def test_procurement_credits_firm_deposits():
    led = _ledger()
    led.apply([{"kind": "trade:ration_procurement", "frm": "gov", "to": "firm", "sector": "rice_food", "amount_lakh": 100.0}], "1956-01")
    assert led.balance("firm", "deposits") == pytest.approx(100.0 * (1.0 - CASH))     # A-FL-10 (T-0108): the cash share is paid in notes from 1956-01
    assert led.balance("firm", "currency") == pytest.approx(100.0 * CASH)
    assert led.missing_legs("1956-01") == {}


def test_accounts_classification():
    assert A.blocks_of("sales:ration") == ("income", "government")
    assert A.blocks_of("trade:ration_procurement") == ("government",)
    base = [{"kind": "gov_purchase:x", "frm": "gov", "to": "firm", "amount_lakh": 7.0}]
    extra = [{"kind": "sales:ration", "frm": "hh", "to": "gov", "amount_lakh": 50.0},
             {"kind": "trade:ration_procurement", "frm": "gov", "to": "firm", "sector": "rice_food", "amount_lakh": 100.0}]
    a0 = A.month_accounts({"label": "1956-01", "posts": base, "indicators": {}})
    a1 = A.month_accounts({"label": "1956-01", "posts": base + extra, "indicators": {}})
    assert a1["unclassified"] == {}
    assert a1["expenditure"]["government"] == a0["expenditure"]["government"] == pytest.approx(7.0)

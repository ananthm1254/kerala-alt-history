"""T-0101: the Development Fund's bank-side legs and the deposit accounts squared at 1956-01 (pure tests, no World)."""
from __future__ import annotations

import pytest

from kerala_sim.world.engines import development as dev
from kerala_sim.world.ledger import Ledger, deposit_gaps, square_deposit_posts

LABEL = "1956-01"


def _e(inst, sub, instr, amt, side):
    return {"institution": inst, "sub": sub, "instrument": instr, "amount_lakh": amt, "side": side}


def _open(main_gap=1778.8, treasury_gap=-500.0, fund_gap=-1278.8) -> Ledger:
    """Holders' deposits above/below the issuers' by the given gaps (they sum to zero)."""
    bank_main = 50000.0
    holders = bank_main + main_gap
    gov_treasury = 3000.0
    rbk_gt = gov_treasury - treasury_gap
    fund_gov = 4000.0
    bank_fund = fund_gov - fund_gap
    rows = [
        _e("bank", "main", "deposits", bank_main, "liability"),
        _e("hh", "main", "deposits", holders * 0.6, "asset"),
        _e("firm", "main", "deposits", holders * 0.3, "asset"),
        _e("se", "main", "deposits", holders * 0.1, "asset"),
        _e("gov", "treasury", "deposits", gov_treasury, "asset"),
        _e("rbk", "gov_treasury", "deposits", rbk_gt, "liability"),
        _e("gov", "edu_health", "deposits", fund_gov * 0.5, "asset"),
        _e("gov", "industry_jv", "deposits", fund_gov * 0.5, "asset"),
        _e("bank", "development_fund", "deposits", bank_fund, "liability"),
        _e("bank", "at_rbk", "reserves", 9000.0, "asset"),
        _e("rbk", "bank_balances", "reserves", 9000.0, "liability"),
    ]
    return Ledger(opening=rows)


def _gaps_zero(led):
    g = deposit_gaps(led)
    assert all(abs(v) < 1e-6 for v in g.values()), g


def test_opening_gaps_are_the_december_ones():
    g = deposit_gaps(_open())
    assert g["main"] == pytest.approx(1778.8)
    assert g["treasury"] == pytest.approx(-500.0)
    assert g["development_fund"] == pytest.approx(-1278.8)


def test_square_zeroes_gaps_and_keeps_nfa_and_is_idempotent():
    led = _open()
    nfa = led.net_financial_assets()
    posts = square_deposit_posts(led)
    assert posts and all(p["kind"] == "rebase:deposit_accounts" for p in posts)
    led.apply(posts, label=LABEL)
    _gaps_zero(led)
    after = led.net_financial_assets()
    assert all(abs(after[k] - nfa[k]) < 1e-6 for k in nfa)
    assert square_deposit_posts(led) == []


def test_swapped_sign_case():
    led = _open(main_gap=-700.0, treasury_gap=400.0, fund_gap=300.0)
    nfa = led.net_financial_assets()
    posts = square_deposit_posts(led)
    assert all(p["amount_lakh"] > 0 for p in posts)
    led.apply(posts, label=LABEL)
    _gaps_zero(led)
    after = led.net_financial_assets()
    assert all(abs(after[k] - nfa[k]) < 1e-6 for k in nfa)


def test_zero_gaps_give_no_posts():
    assert square_deposit_posts(_open(0.0, 0.0, 0.0)) == []


OUT = {
    "credited": {}, "events": [],
    "recap_lakh": 100.0,
    "spent_lakh": {"edu_health": 40.0, "industry_jv": 60.0, "private_credit": 0.0},
    "private": {"lent": 25.0, "repaid": 10.0, "interest": 2.0, "defaults": 0.0},
}


def test_flag_on_adds_the_bank_legs():
    on = dev.account_posts(OUT, {}, True)
    kinds = [p["kind"] for p in on]
    assert kinds.count("dev_deposit:spend_bank") == 2
    for k in ("dev_deposit:private_lend_bank", "dev_deposit:private_receipts_bank",
              "dev_deposit:recap_issuer", "dev_deposit:recap_reserves"):
        assert kinds.count(k) == 1, k
    recap = next(p for p in on if p["kind"] == "dev_deposit:recap_issuer")
    assert (recap["frm"], recap["to"], recap["sub"]) == ("rbk", "bank", {"frm_sub": "gov_treasury", "to_sub": "development_fund"})
    rec = next(p for p in on if p["kind"] == "dev_deposit:private_receipts_bank")
    assert rec["amount_lakh"] == pytest.approx(12.0) and rec["sub"] == {"frm_sub": "main", "to_sub": "development_fund"}


def test_flag_off_is_what_it_was():
    off = dev.account_posts(OUT, {})
    assert off == dev.account_posts(OUT, {}, False)
    on = dev.account_posts(OUT, {}, True)
    assert [p for p in on if not p["kind"].endswith(("_bank", "recap_issuer", "recap_reserves"))] == off


def test_flagged_posts_keep_squared_ledger_squared():
    led = _open()
    led.apply(square_deposit_posts(led), label=LABEL)
    led.apply(dev.account_posts(OUT, {}, True), label="1956-02")
    _gaps_zero(led)

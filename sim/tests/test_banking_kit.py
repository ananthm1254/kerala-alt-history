"""T-0056 item 2: the banking kit (kits/banking.py) on params/banking.yaml. Pure rules: no World."""
from __future__ import annotations

import csv

import pytest

from kerala_sim import paths
from kerala_sim.world.kits import banking as bk

CFG = bk.load()


def test_credit_target_is_the_opening_ratio():
    # A-BK-1: 53.62% of the deposits (R-B1 [W] all-reporting 1950, the opening sheet's A-LD1 ratio), inside the [S] scheduled range 50.5-60.3%
    assert CFG["cd_ratio"]["value"] == pytest.approx(0.5362)
    assert 0.505 <= CFG["cd_ratio"]["value"] <= 0.603
    lo, hi = CFG["cd_ratio"]["low_high"]
    assert lo <= CFG["cd_ratio"]["value"] <= hi
    assert bk.cd_target(4929.58, CFG) == pytest.approx(2643.24, abs=0.01)        # the opening loans of ledger_opening.yaml


def test_the_csv_carries_the_same_ratio():
    rows = {(r["series"], r["period"]): float(r["value"]) for r in csv.DictReader((paths.SIM / "data" / "manual" / "banking_1948_1956.csv").open(encoding="utf-8"))}
    ratio = rows[("bank_credit_all_reporting", "1950-12")] / rows[("bank_deposits_all_reporting", "1950-12")]
    assert ratio == pytest.approx(CFG["cd_ratio"]["value"], abs=1e-4)
    s_ratio = rows[("bank_credit_scheduled", "1950-12")] / rows[("bank_deposits_scheduled", "1950-12")]
    assert s_ratio == pytest.approx(0.5046, abs=1e-3)                            # the [S] 50.5% of December 1950


def test_loans_close_a_quarter_of_the_gap_a_month():
    L = bk.next_loans(2000.0, 4000.0, CFG)
    target = bk.cd_target(4000.0, CFG)
    assert L == pytest.approx(2000.0 + 0.25 * (target - 2000.0))


def test_panic_lowers_the_target_and_decays():
    assert bk.cd_target(4000.0, CFG, panic=0.4) < bk.cd_target(4000.0, CFG)
    assert bk.cd_target(4000.0, CFG, panic=0.4) == pytest.approx(bk.cd_target(4000.0, CFG) * (1 - 0.5 * 0.4))
    book = bk.BankBook(panic=0.8)
    bk.decay_panic(book, CFG)
    assert book.panic == pytest.approx(0.68)
    bk.add_panic(book, CFG, 0.5)
    assert book.panic == 1.0                                                      # capped


def test_credit_index_is_one_on_the_rule_and_falls_when_loans_do():
    assert bk.credit_index(bk.cd_target(4000.0, CFG), 4000.0, CFG) == pytest.approx(1.0)
    assert bk.credit_index(0.5 * bk.cd_target(4000.0, CFG), 4000.0, CFG) == pytest.approx(0.5)


def test_failure_hazard_at_the_reference_capital_is_the_annual_rate():
    ref = CFG["small_banks"]["capital_ratio_ref"]["value"]
    p = bk.failure_prob_month(CFG, ref)
    assert 1 - (1 - p) ** 12 == pytest.approx(CFG["small_banks"]["failure_rate_year"]["value"])
    assert bk.failure_prob_month(CFG, ref / 2) == pytest.approx(4 * p)           # hazard_power 2
    assert bk.failure_prob_month(CFG, 1e-9) == CFG["small_banks"]["p_month_cap"]  # capped


def test_expected_failures_are_of_the_order_of_the_flagged_check():
    # 136 small banks x 3% a year = 4.1 a year; the flagged 123 suspensions in 1926-52 are 4.6 a year (R-B-X part 2): an order-of-size check only
    s = CFG["small_banks"]
    expected = s["count"] * s["failure_rate_year"]["value"]
    check = CFG["checks"]["suspensions_tc_1926_52"] / 27.0
    assert 0.5 <= expected / check <= 2.0
    assert (s["count"], s["of_total"]) == (136, 163)                              # R-B1 [W], the 1954 survey


def test_capital_is_built_by_margin_and_eaten_by_losses():
    book = bk.opening_book(CFG, 4929.58, 2643.24)
    assert book.n_small_open == 136
    small_loans = 2643.24 * CFG["small_banks"]["deposit_share"]["value"]
    assert bk.capital_ratio(book, small_loans) == pytest.approx(CFG["small_banks"]["capital_ratio_ref"]["value"])
    # at the reference the payout rule holds the capital at the reference (the retained margin more than covers the losses)
    c0 = book.small_capital
    bk.step_capital(book, CFG, small_loans, 0.055)
    assert book.small_capital == pytest.approx(c0)
    # below the reference the banks keep the whole margin: 2.5% less a 1% annual loss, over twelve
    book.small_capital = 0.5 * c0
    bk.step_capital(book, CFG, small_loans, 0.055)
    assert book.small_capital == pytest.approx(0.5 * c0 + small_loans * (0.025 * 1.0 - 0.01) / 12.0)
    book.small_capital = 0.0
    assert bk.failure_prob_month(CFG, bk.capital_ratio(book, small_loans)) == CFG["small_banks"]["p_month_cap"]


def test_the_retained_margin_covers_the_loan_losses_at_the_reference():
    s = CFG["small_banks"]
    assert s["retain"]["value"] * CFG["lending_spread"]["value"] >= s["loan_loss_year"]["value"]


def test_a_failure_scales_the_groups_capital_and_share_and_leaves_the_ratio():
    book = bk.opening_book(CFG, 4929.58, 2643.24)
    loans = 2643.24
    r0 = bk.capital_ratio(book, loans * bk.share(book, CFG))
    bk.fail_banks(book, CFG, 1)
    assert book.n_small_open == 135
    assert book.small_share == pytest.approx(0.20 * 135 / 136)
    assert book.small_capital == pytest.approx(0.15 * 2643.24 * 0.20 * 135 / 136)
    assert bk.capital_ratio(book, loans * bk.share(book, CFG)) == pytest.approx(r0)
    assert bk.mean_small_liabilities(CFG, 4929.58, book) == pytest.approx(4929.58 * 0.20 / 136)    # the mean bank is unchanged
    old = bk.BankBook(n_small_open=136, small_capital=10.0)                                         # a book saved before T-0065
    assert bk.share(old, CFG) == pytest.approx(0.20)


@pytest.mark.parametrize("seed", [1952, 7, 2024])
def test_twenty_years_on_the_1952_book_keep_the_ratio_and_the_count(seed):
    """The review's finding 1: the capital ratio ran down and the hazard fed on itself. 20 years of the money engine's failure block on the 1952
    book (deposits 4,929.58 and loans 2,643.24 lakh, growing 3% a year). Bars: the capital ratio ends within 10% of its reference and never
    below 90% of it (loan growth dilutes it, the retained margin rebuilds it); the failures over the 20 years are within 4 sigma of the constant-hazard binomial (136 banks at 3% a year, no entry), so
    the hazard did not run away (no entry, so the constant hazard itself leaves about 74 of 136 open; a collapse would show as failures far above that band)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    dep, loans = 4929.58, 2643.24
    book = bk.opening_book(CFG, dep, loans)
    ref = CFG["small_banks"]["capital_ratio_ref"]["value"]
    lowest = 1.0
    for _ in range(240):
        dep *= 1.03 ** (1 / 12)
        loans *= 1.03 ** (1 / 12)
        bk.decay_panic(book, CFG)
        sl = loans * bk.share(book, CFG)
        p = bk.failure_prob_month(CFG, bk.capital_ratio(book, sl))
        n = int(rng.binomial(book.n_small_open, p))
        for _ in range(n):
            liab = bk.mean_small_liabilities(CFG, dep, book)
            bk.fail_banks(book, CFG, 1)
            bk.add_panic(book, CFG, liab / dep)
        bk.step_capital(book, CFG, loans * bk.share(book, CFG), 0.055)
        lowest = min(lowest, bk.capital_ratio(book, loans * bk.share(book, CFG)) / ref)
    final = bk.capital_ratio(book, loans * bk.share(book, CFG)) / ref
    p_year = CFG["small_banks"]["failure_rate_year"]["value"]
    p20 = 1 - (1 - p_year) ** 20
    mean, sd = 136 * p20, (136 * p20 * (1 - p20)) ** 0.5
    assert 0.9 <= final <= 1.1 and lowest >= 0.9
    assert abs((136 - book.n_small_open) - mean) <= 4 * sd


def test_rates():
    assert bk.lending_rate(0.03, CFG) == pytest.approx(0.055)
    assert bk.deposit_rate(0.03, CFG) == pytest.approx(0.02)
    assert bk.deposit_rate(0.005, CFG) == 0.0


def test_book_round_trips():
    book = bk.BankBook(n_small_open=120, small_capital=55.5, small_share=0.17, panic=0.1, failed_total=3, lost_total_lakh=9.5)
    assert bk.BankBook.from_plain(book.to_plain()) == book


def test_every_parameter_row_is_weak_with_a_range():
    for key in ("cd_ratio", "adjust_per_month", "lending_spread", "deposit_rate_gap", "panic_k"):
        assert CFG[key]["weak"] is True and len(CFG[key]["low_high"]) == 2
    for key in ("failure_rate_year", "loan_loss_year", "loss_rate", "retain_short", "deposit_share", "capital_ratio_ref", "hazard_power", "retain", "run_prob_after_failure"):
        row = CFG["small_banks"][key]
        assert row["weak"] is True and row["low_high"][0] <= row["value"] <= row["low_high"][1]
    for key in ("panic_per_share", "panic_decay"):
        row = CFG[key]
        assert row["weak"] is True and row["low_high"][0] <= row["value"] <= row["low_high"][1]

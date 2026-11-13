"""T-0113 steps 1 to 3: the investment register (D16 4.1): pure-function tests (no World), then the shadow proof and the live month against the approved 1955 World."""
import pytest

from kerala_sim import paths  # noqa: F401
from kerala_sim.world import accounts as A, investment as I, phase567

CFG = phase567.block("phase5")


def _inp(**kw):
    base = {"development_lakh": 18.0, "state_lakh": 1.0, "treasury_capital_lakh": 25.0, "large_spend": {"modern_mfg": 2.0, "plantations": 1.0}, "light_new_units": 2.0,
            "light_jobs_per_unit": 30.0, "planting_lakh": 21.0, "surplus": {"rice_food": 400.0, "other_traditional": 100.0}, "credit_rel": 1.0, "new_persons": 30000.0}
    base.update(kw)
    return base


def test_every_row_finance_sums_to_amount():
    rows = I.month_rows(_inp(), CFG)
    assert rows
    for r in rows:
        assert sum(r["finance"].values()) == pytest.approx(r["amount_lakh"], rel=1e-12)
        assert r["asset_sector"]


def test_year_is_the_sum_of_the_months():
    months = [I.summarise(I.month_rows(_inp(new_persons=1000.0 * k), CFG)) for k in range(1, 13)]
    year = I.merge_months(months)
    assert year["total_lakh"] == pytest.approx(sum(m["total_lakh"] for m in months), rel=1e-12)
    assert year["by_investor"]["housing"] == pytest.approx(sum(m["by_investor"]["housing"] for m in months), rel=1e-12)
    assert year["months"] == 12


def test_posts_are_current_flows_and_cover_the_register_less_imports_and_existing():
    rows = I.month_rows(_inp(), CFG)
    posts = I.post_rows(rows)
    for p in posts:
        assert A.is_current(p) and A.blocks_of(p["kind"]) == ("expenditure",)
    s = I.summarise(rows)
    existing = sum(r["amount_lakh"] for r in rows if r["posted_by"] == "existing")
    imported = sum(r["amount_lakh"] for r in rows if r["goods"] == "machinery_import" and r["posted_by"] == "register")
    assert sum(p["amount_lakh"] for p in posts) == pytest.approx(s["total_lakh"] - existing - imported, abs=1e-3)
    assert s["posted_new_lakh"] == pytest.approx(sum(p["amount_lakh"] for p in posts), abs=1e-3)


def test_treasury_row_is_net_of_what_is_already_posted():
    a = I.summarise(I.month_rows(_inp(treasury_capital_lakh=25.0), CFG))["by_investor"]
    assert a["treasury"] == pytest.approx(25.0 - 18.0 - 1.0)
    b = I.summarise(I.month_rows(_inp(treasury_capital_lakh=10.0), CFG))["by_investor"]
    assert "treasury" not in b                                      # never negative


def test_credit_index_moves_the_small_enterprise_row():
    lo = I.summarise(I.month_rows(_inp(credit_rel=0.8), CFG))["by_investor"]["small_enterprise"]
    hi = I.summarise(I.month_rows(_inp(credit_rel=1.2), CFG))["by_investor"]["small_enterprise"]
    assert hi > lo


def test_accounts_count_the_register_only_when_live():
    posts = [{"kind": "consumption:rice", "frm": "hh", "to": "firm", "sector": "rice_food", "amount_lakh": 100.0},
             {"kind": "investment:housing", "frm": "hh", "to": "firm", "sector": "construction_utilities", "amount_lakh": 10.0},
             {"kind": "gov_purchase:development", "frm": "gov", "to": "firm", "amount_lakh": 5.0}]
    sm = {"sectors": {"rice_food": {"value_lakh": 130.0}}}
    off = A.month_accounts({"posts": posts, "indicators": {}}, channels={"econ_m.sector_month": sm, "investment.month": {"live": False, "total_lakh": 15.0}})
    on = A.month_accounts({"posts": posts, "indicators": {}}, channels={"econ_m.sector_month": sm, "investment.month": {"live": True, "total_lakh": 15.0}})
    assert off["expenditure"]["investment"] == 0.0 and off["expenditure"]["consumption"] == 100.0       # the household's investment payment is not consumption
    assert on["expenditure"]["investment"] == pytest.approx(15.0)                                       # 10 posted + 5 reclassified works
    assert on["expenditure"]["government"] == pytest.approx(0.0)
    assert on["expenditure"]["not_posted"] == pytest.approx(130.0 - 115.0)

"""T-0113 D16 4.2 (phase 5 step 2): finance sources on every register row, credit that answers demand, share issues posted. Pure functions first, then the World
(1957, phase 5 live): loans never exceed the ceiling; a run (panic) lowers the credit index and then investment; share issues leave the books balanced."""
import pytest

from kerala_sim.world import investment as inv, phase567
from kerala_sim.world.kits import banking as bk

from test_phase5_world import HAVE, run_arm

CFG = phase567.block("phase5")
FIN = CFG["finance"]


def _inp():
    return {"development_lakh": 20.0, "state_lakh": 1.0, "treasury_capital_lakh": 100.0, "large_spend": {"modern_mfg": 12.0, "cashew": 3.0}, "light_new_units": 2.0, "light_jobs_per_unit": 30.0,
            "planting_lakh": 21.0, "surplus": {"rice_food": 900.0, "other_traditional": 500.0}, "credit_rel": 1.0, "new_persons": 5000.0}


def test_every_investor_has_sources_summing_to_one():
    for inv_name, src in FIN["sources"].items():
        assert abs(sum(src.values()) - 1.0) < 1e-9, inv_name
    assert set(FIN["sources"]) >= set(inv.PAYER)


def test_row_finance_sums_to_amount_and_housing_is_household_money():
    rows = inv.month_rows(_inp(), CFG)
    for r in rows:
        assert abs(sum(r["finance"].values()) - r["amount_lakh"]) < 1e-9
    assert all(set(r["finance"]) == {"own_funds"} for r in rows if r["investor"] == "housing")
    assert inv.bank_financed(rows) > 0.0
    sp = inv.share_posts(rows)
    assert len(sp) == 1 and sp[0]["frm"] == "hh" and sp[0]["instrument"] == "equity"
    assert abs(sp[0]["amount_lakh"] - sum(r["finance"].get("share_issue", 0.0) for r in rows)) < 1e-5


def test_supply_never_exceeds_the_ceiling_and_falls_with_deposits_and_panic():
    bcfg = bk.load()
    base = bk.loan_supply(FIN, bcfg, 8000.0, 0.0, 0.2, 0.15, 0.03, 2000.0)
    assert base <= FIN["ceiling"] * 8000.0 - 2000.0 + 1e-9
    assert bk.loan_supply(FIN, bcfg, 6400.0, 0.0, 0.2, 0.15, 0.03, 2000.0) < base          # deposits fall
    assert bk.loan_supply(FIN, bcfg, 8000.0, 0.5, 0.2, 0.15, 0.03, 2000.0) < base           # panic
    assert bk.loan_supply(FIN, bcfg, 8000.0, 0.0, 0.2, 0.05, 0.03, 2000.0) < base           # small banks' capital short
    assert bk.loan_supply(FIN, bcfg, 8000.0, 0.0, 0.2, 0.15, 0.05, 2000.0) < base           # the Reserve Bank's rate up
    assert bk.loan_supply(FIN, bcfg, 8000.0, 0.0, 0.2, 0.15, 0.03, 4000.0) < base           # the treasury borrows more of the deposits
    assert bk.loan_supply(FIN, bcfg, 100.0, 1.0, 0.2, 0.15, 0.03, 4000.0) == 0.0
    d1 = bk.loan_demand(FIN, 50000.0, 300.0, 0.055)
    assert bk.loan_demand(FIN, 50000.0, 300.0, 0.035) > d1 > bk.loan_demand(FIN, 40000.0, 300.0, 0.055)
    assert bk.next_term_stock(0.0, 100.0, FIN) == 100.0 and bk.next_term_stock(600.0, 0.0, FIN) < 600.0


pytestmark_world = pytest.mark.skipif(not HAVE, reason="needs the approved 1955 World")


@pytestmark_world
def test_world_loans_within_ceiling_and_a_run_lowers_credit_then_investment():
    live = run_arm("live", {"live_from": 1957})
    assert live["halt"] is None
    for lab, c in live["credit"].items():
        if lab >= "1957-01":
            assert c["bank_loans_lakh"] <= FIN["ceiling"] * c["p5_dep_ledger"] + 1e-6, lab
            assert 0.0 <= c["credit_fill"] <= 1.0
    run = run_arm("live_run", {"live_from": 1957}, hook=_run_hook)
    assert run["halt"] is None
    assert run["credit"]["1957-06"]["credit_index"] < live["credit"]["1957-06"]["credit_index"]
    assert run["credit"]["1957-09"]["bank_loans_lakh"] < live["credit"]["1957-09"]["bank_loans_lakh"]
    small = lambda arm, m: sum(v for k, v in arm["inv"][m]["by_investor"].items() if k == "small_enterprise")
    assert sum(small(run, m) for m in ("1957-06", "1957-07", "1957-08")) < sum(small(live, m) for m in ("1957-06", "1957-07", "1957-08"))


def _run_hook(world, tick):
    if tick.label == "1957-04":
        world.by_key["money"].pending.append(["run", 1500.0])           # a run on the banks of Rs 1,500 lakh of deposits (about 18%)


@pytestmark_world
def test_world_share_issues_posted_and_books_balance():
    live = run_arm("live", {"live_from": 1957})
    eq = live["state"]["investment"]["year"]["finance"]
    assert eq["share_issue"] > 0.0 and eq["bank_credit"] > 0.0 and eq["own_funds"] > 0.0
    assert all(not v for v in live["legs"].values())

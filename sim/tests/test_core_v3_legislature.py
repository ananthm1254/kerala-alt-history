"""Domain 2: the wrapped legislature kernel and the Acts effects contract in v3: a tax bill passes and is collected from the next month (C7 via an
Act); a failed bill changes nothing; set_param steering; determinism; invariants."""
import numpy as np
import pytest

from kerala_sim.core_v3.tick import build

SALES_BILL = {"id": "sales_tax_1962", "title": "Kerala General Sales Tax (Amendment)", "introduce": "1962-01", "controversy": 0.2,
              "effects": [{"type": "set_param", "param": "tax.sales.rate", "value": 0.07}]}
LOST_BILL = {"id": "lost_1962", "title": "Kerala Contested Levy", "introduce": "1962-01", "controversy": 1.0, "shift": {"econ": -1.0, "land": 1.0},
             "effects": [{"type": "set_param", "param": "tax.sales.rate", "value": 0.20}]}


def run(bills, months=18, steer=None):
    sim = build(legislature=True)
    for b in bills:
        sim.legislature.introduce(b)
    if steer:
        sim.legislature.steer(sim, steer)
    return sim, sim.run(months)


@pytest.fixture(scope="module")
def tax_run():
    return run([SALES_BILL, LOST_BILL])


def test_a_tax_bill_passes_and_is_collected_from_the_following_month(tax_run):
    sim, h = tax_run
    reg = {r["id"]: r for r in sim.legislature.register}
    assert "sales_tax_1962" in reg
    eff = reg["sales_tax_1962"]["effects"][0]
    assert eff["state"] == "applied"
    lab = [r["label"] for r in h]
    i = next(i for i, r in enumerate(h) if r["assess"]["sales"] > 0 and sim.levers.at("tax.sales.rate", r["label"]) == 0.07)
    first = i                                                       # the first month assessed at the new rate
    assert h[first]["assess"]["sales"] / h[first - 1]["assess"]["sales"] > 1.2
    # C7: cash lags assessment by a month; the month the rate is first assessed, the cash is still the old rate's
    assert h[first]["tax_ind_cash"] == pytest.approx(h[first - 1]["tax_ind_cash"], rel=0.25)
    assert h[first + 1]["tax_ind_cash"] > h[first]["tax_ind_cash"]


def test_a_failed_bill_changes_nothing(tax_run):
    sim, h = tax_run
    st = sim.state.hist["leg_status"]
    assert st["v3-lost_1962"] != "act"
    assert sim.levers.at("tax.sales.rate", "1962-12") == 0.07          # only the passed bill moved it (1963-04 then has the dated 0.075), the lost bill 0.20 never did
    assert all(sim.levers.at("tax.sales.rate", r["label"]) < 0.2 for r in h)
    assert "lost_1962" not in {r["id"] for r in sim.legislature.register}


def test_steering_set_param():
    sim, h = run([], months=6, steer={"set_param": [{"id": "SP1", "set_param": "tax.sales.rate", "value": 0.06, "from": "1962-03"}]})
    assert sim.levers.at("tax.sales.rate", "1962-02") == 0.05 and sim.levers.at("tax.sales.rate", "1962-03") == 0.06


def test_unowned_effects_are_held():      # V3-246: a switch whose link no v3 lever carries and a build no mechanism carries stay held (logged); mapped ones act (test_core_v3_legeffects.py)
    b = {"id": "held_1962", "title": "Held Effects", "introduce": "1962-01",
         "effects": [{"type": "switch", "link": "justice.links.channels"}, {"type": "set_param", "param": "nonexistent.lever", "value": 1}, {"type": "build", "id": "B-x"}]}
    sim, _ = run([b], months=14)
    rec = [r for r in sim.legislature.register if r["id"] == "held_1962"]
    assert rec and all(f["state"].startswith("held") for f in rec[0]["effects"])


def test_programme_adds_plan_spending():
    b = {"id": "prog_1962", "title": "Rural Works", "introduce": "1962-01",
         "effects": [{"type": "programme", "name": "Rural works", "head": "Rural works", "annual_lakh": 600, "build_up_years": 2}]}
    sim, h = run([b], months=30)
    assert sim.legislature.bodies and sim.state.hist["acts_spend"] > 0


def test_determinism_and_invariants():
    a = run([SALES_BILL], months=14)[1]
    b = run([SALES_BILL], months=14)[1]
    assert [r["gdp"] for r in a] == [r["gdp"] for r in b]
    for r in a:
        for k in ("I-1", "I-2", "I-3", "I-4"):
            assert abs(r["checks"][k]) < 1e-9

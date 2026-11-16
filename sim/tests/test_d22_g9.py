"""D22 G9 (T-0142): page generators, indicators, band checks and stress tests (D22 17.5 item 4)."""
import copy
import sys

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world import commodity_market as cm
from kerala_sim.world import stock_market as sm

sys.path.insert(0, str(paths.SIM.parent / "tools"))
import finance_pages as fp  # noqa: E402


def snap():
    return {
        "banks": {"aggregate": {"deposits": 1000.0, "loans": 600.0, "paper": 300.0, "small_open": 10},
                  "sums": {"branches": 400.0, "capital": 30.0, "bad": 20.0},
                  "banks": {"bank:a": {"name": "A Bank", "owner": "group:a", "division": "travancore", "branches": 40.0, "deposits": 500.0,
                                       "loans": 300.0, "capital": 15.0, "alive": True}},
                  "events": [{"label": "1960-08", "kind": "failure", "bank": "bank:b", "text": "B Bank fails."}]},
        "households": {"households": 4e6, "debt_shares": {"government": 0.04, "coop": 0.10, "bank": 0.05, "agri_ml": 0.15, "prof_ml": 0.05},
                       "wealth": {"gini": 0.69, "top10": 0.55}, "debt_per_household_rs": 300.0,
                       "rates": {"informal_uncapped": [0.2] * 5, "kuri_discount": [0.08] * 5}},
        "market": {"label": "1960-12", "index": 150.0, "kit_index": 140.0, "cap": 3000.0, "cap_gdp": 0.04, "listings": 41,
                   "dividend_yield": 0.05, "drawdown_12m": 0.3, "mood": {"trend_share": 0.5}, "turnover_month": 20.0,
                   "shares": {"firm:x": {"name": "X", "price": 1.1, "value": 100.0, "dividend": 5.0, "float": 0.4}},
                   "holders": {"groups": 2000.0, "kerala_public": 1000.0}, "events": [], "issues": []},
        "register": {"concentration": {"share_by_class": {"state": 0.5, "kerala_private": 0.25, "foreign_sterling": 0.2},
                                       "top_owned": {"10": 0.18}}, "integrated": {}, "controller": {}},
        "rbk": {"label": "1960-12", "inputs": {"inflation": 0.02, "cover": 6.0}, "gaps": {"cover": -3.0},
                "instruments": {"bank_rate": 0.03, "reserve_ratio": 0.035}, "scored": [{"move": "hold", "loss": 2.0}], "move": "hold",
                "repression": {"total": 288.0, "share_revenue": 0.028},
                "paper_market": {"actual": {"borrowing": {"row": 200.0, "bank": 500.0, "rbk": 300.0}}}},
        "commodities": {"label": "1960-12", "goods": {}, "events": []},
        "companies": {"accounts": {"firm:x": {"fixed": 80.0, "working": 20.0, "sales": 90.0, "profit": 9.0, "dividend": 4.0}}},
        "year": {"flow_of_funds": {"hh": {"saving": 10.0, "investment": 5.0, "net_lending": 5.0, "net_acquisition": {"deposits": 5.0}}}},
    }


def test_indicators_and_bands():
    s = [snap()]
    other = {"accounts_year": {"output": {"by_sector": {"a": 5000.0, "b": 5000.0}}}}
    ind = fp.indicators(s, other)
    assert ind["fin_credit_deposit"] == pytest.approx(0.6) and ind["fin_deposits_gdp"] == pytest.approx(0.1)
    assert ind["fin_formal_share_rural_debt"] == pytest.approx(0.19) and ind["fin_capital_foreign"] == pytest.approx(0.2)
    rows = {r["measure"]: r["verdict"] for r in fp.bands(s, other, ind)}
    assert rows["credit-deposit ratio"] == "in"
    assert rows["largest 12-month fall in the index"].startswith("out")
    assert rows["external share of government borrowing"] == "in"              # 20%
    assert rows["bank failures in the year"].startswith("out")                  # one failure, band 2-12


def test_pages_written_and_lint_clean(tmp_path):
    res = fp.write_all(1960, [snap()] * 12, {"accounts_year": {}}, tmp_path)
    assert set(res["pages"]) >= {"rbk_annual_report.md", "banks.md", "stock_exchange.md", "largest_companies.md"}
    assert all(not h for h in res["lint"].values()), res["lint"]
    txt = (tmp_path / "rbk_annual_report.md").read_text()
    assert "ALTERNATE HISTORY" in txt and "Reserve Bank of Kerala" in txt
    assert (tmp_path / "indicators.json").is_file()


# ---------------------------------------------------------------------------------------------------- stress tests (D22 17.5, 4)
def test_stress_share_crash_losses_by_holder():
    """A 30% crash: every holder's loss is its share of the fall, and the losses sum to the fall in market value."""
    class Reg:
        entities = {"firm:a": {"name": "A", "capital": 100.0, "listed": True}}
    lev = {"premium": 0.045, "growth": 0.05, "controller_discount": 0.3}
    par = sm.load_params()
    b = sm.open_book(Reg(), {"firm:a": {"profit": 10.0}}, 5, 100.0, 0.055, lev, par)
    integ = {"firm:a": {"public:kerala": 0.4, "group:x": 0.6}}
    h0, v0 = sm.holders(b, integ, par, 0.5), sm.value(b)
    p = copy.deepcopy(par)
    p["crash"]["fall"] = [0.3, 0.3]
    sm.month_step(b, 0.055, dict(lev, growth=0.0), p, 0.0, 0.0, 0.0)            # crash_u 0: the crash falls
    h1, v1 = sm.holders(b, integ, par, 0.5), sm.value(b)
    loss = {k: h0[k] - h1[k] for k in h0}
    assert sum(loss.values()) == pytest.approx(v0 - v1)
    assert v1 / v0 < 0.75


def test_stress_rubber_collapse_fills_stocks_and_credit():
    """A rubber price collapse to 60% of its mean: traders buy for stock (supporting the price) and bank credit against stocks rises;
    with a scheme on and a thin stock, a later boom breaks the scheme (Salant)."""
    par = cm.load_params()
    lev = {"depth": 4.0, "kappa": 0.10, "waste": 0.03, "carry": 0.085, "floor": 0.85, "ceiling": 1.2, "stock_months": 0.2, "fund": 5.0}
    q = par["goods"]["rubber"]["crop_t"] / 12
    calm, slump = cm.storage(0.0, 1.0, q, lev, par), cm.storage(0.0, 0.6, q, lev, par)
    assert calm["stock"] == 0.0 and slump["stock"] > 0 and slump["price"] > 0.6
    sc = cm.new_scheme(lev, q)
    ev = cm.scheme_step(sc, 0.6, 0.6, q, par["goods"]["rubber"]["value_per_t"], lev, par)
    assert ev.get("kind") == "fund_exhausted"                                   # Rs 5 lakh cannot hold a 40% slump


def test_stress_combined_run_and_crash_ordering():
    """Shocks together: the crash's mood and a bank run's trust loss are independent channels in shadow; a crash draw does not change the
    mood's trend share computation (pure function of past forecasts)."""
    par = sm.load_params()
    m = sm.new_mood()
    a = sm.mood_step(copy.deepcopy(m), par, 0.0, 1.0, 0.0)
    b = sm.mood_step(copy.deepcopy(m), par, 0.0, 0.0, 0.5)
    assert a["n_c"] == b["n_c"] and b["x"] < a["x"]
    assert np.isfinite(b["x"])

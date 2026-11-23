"""V3-239 to V3-244: the ownership layer for every sector (own.on) and the plantation grants (crop.pl.grants.on).
collab/core-v3/MALAYSIA-POLICIES.md ("Checked and designed" item 1, "Update (2026-11-23): foreign ownership for every sector").
Off is bit-identical to commit d38f482b for 60 months, plain and with shocks seed 7 (GDP, CPI, cover compared with ==): checked by hand in a throwaway worktree and recorded in
ASSUMPTIONS.md (V3-239). With both on and no lever moved the path is also identical to d38f482b (the layers do nothing until a lever moves). In the tree: on and off
are compared here, never pinned constants."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.state import SECTORS
from kerala_sim.core_v3.tick import build

PL = SECTORS.index("plantations")
MM = SECTORS.index("modern_mfg")


def run(months, sets=(), **kw):
    lv = Levers.load()
    for name, val, frm in sets:
        lv.set(name, val, frm)
    sim = build(levers=lv, **kw)
    rows = []
    for _ in range(months):
        r = sim.step()
        m = sim.m
        rows.append({"label": sim.state.label, "gdp": r["gdp"], "cpi": r["cpi"], "cover": r["cover"], "res": r["reserves"], "fdep": r["firm_dep"], "gdep": r["gov_dep"], "nl": r["gov_nl"],
                     "checks": r["checks"], "own": dict(m["own"]) if "own" in m else None, "crop": dict(m["crop"]) if "crop" in m else None, "tr": float(m["transfers"]),
                     "posts": list(m["posts"])})
    return sim, rows


OFF = (("own.on", 0.0, "1961-12"), ("crop.pl.grants.on", 0.0, "1961-12"))
SALE = [{"sector": "plantations", "owner": "eu", "share": 0.5, "date": "1964-01", "mult": 5.0, "buyer": "domestic"}]


@pytest.fixture(scope="module")
def base():
    return run(40)


def same(a, b, keys=("gdp", "cpi", "cover")):
    return all(x[k] == y[k] for x, y in zip(a, b) for k in keys)


def test_on_equals_off_without_a_lever_and_off_is_the_old_path(base):
    _, off = run(40, OFF)
    assert same(base[1], off)                                  # both on and no lever set: the layers do nothing
    _, off_sh = run(24, OFF, shocks=True, seed=7)
    _, on_sh = run(24, shocks=True, seed=7)
    assert same(off_sh, on_sh)
    assert all(r["own"] is None for r in off)                  # off: nothing is published


def test_ledger_checks_hold_with_a_sale(base):
    _, rows = run(40, [("own.sale", SALE, "1961-12")])
    for r in rows:
        assert all(abs(v) < 1e-6 for v in r["checks"].values() if isinstance(v, float)), r["label"]


def test_sale_to_domestic_groups_costs_deposits_and_reserves_then_keeps_profit(base):
    sim, rows = run(40, [("own.sale", SALE, "1961-12")])
    b = base[1]
    i = [r["label"] for r in rows].index("1964-01")
    assert same(rows[:i], b[:i])                               # nothing moves before the sale
    log = sim.state.hist["own"]["log"]
    assert len(log) == 1 and log[0]["buyer"] == "domestic" and abs(log[0]["share"] - 0.5 * 0.4385) < 1e-9
    price = log[0]["price"]
    paid = sum(r["own"]["sale_paid_dom"] for r in rows)
    assert paid == pytest.approx(price, rel=1e-9)              # 12 instalments make the price (the sale month is the first)
    assert rows[i]["own"]["sale_paid_dom"] > 0
    assert rows[i + 3]["fdep"] < b[i + 3]["fdep"]              # firm deposits fall by what the buyers pay abroad
    assert rows[i + 3]["res"] < b[i + 3]["res"]                # reserves fall
    # the profit the sold share would have sent abroad now stays: the outflow falls (a negative net outflow, from row to firm)
    assert all(r["own"]["profit_eu"] < 0 for r in rows[i:])
    assert all(r["own"]["profit_eu"] == 0.0 for r in rows[:i])
    after = rows[i + 14]                                       # instalments finished: only the lower profit outflow remains
    assert after["own"]["sale_paid_dom"] == 0.0 and after["own"]["row_net"] < base[1][i + 14]["own"]["row_net"]
    assert rows[i + 14]["own"]["eu_share"][PL] == pytest.approx(0.5 * 0.4385, abs=1e-9)


def test_sale_to_the_state_pays_from_the_budget_and_brings_the_profit_home(base):
    row = dict(SALE[0], buyer="state")
    sim, rows = run(40, [("own.sale", [row], "1961-12")])
    b = base[1]
    i = [r["label"] for r in rows].index("1964-01")
    assert rows[i]["own"]["sale_paid_state"] > 0 and rows[i]["own"]["sale_paid_dom"] == 0.0
    assert rows[i + 14]["own"]["state_receipt"] > 0            # the profit share is now non-tax revenue
    assert rows[i + 14]["own"]["profit_eu"] == 0.0             # none stays with the firms: it goes to the government
    assert min(r["nl"] for r in rows[i:i + 12]) < min(r["nl"] for r in b[i:i + 12])        # the budget is worse in the payment year
    assert rows[i + 3]["res"] < b[i + 3]["res"]


def test_a_rise_in_the_foreign_share_sends_profit_out(base):
    _, rows = run(40, [("own.foreign_share.modern_mfg", 0.20, "1963-01")])
    b = base[1]
    i = [r["label"] for r in rows].index("1963-01")
    assert rows[i]["own"]["profit_eu"] > 0 and rows[i - 1]["own"]["profit_eu"] == 0.0
    assert rows[i + 1]["res"] < b[i + 1]["res"] and rows[i + 2]["res"] < b[i + 2]["res"]          # the outflow shows at once (later months carry the licence and credit feedback)
    assert sum(r["own"]["profit_eu"] for r in rows[i:i + 12]) > 100.0
    assert rows[i + 1]["own"]["eu_share"][MM] == pytest.approx(0.20)
    _, rows_in = run(30, [("own.india_share.cashew", 0.30, "1963-01")])
    assert rows_in[14]["own"]["profit_in"] > 0 and rows_in[14]["own"]["profit_eu"] == 0.0


def test_cap_sells_the_excess_to_domestic_groups():
    sim, rows = run(30, [("own.cap", 0.10, "1963-01")])
    assert rows[14]["own"]["eu_share"][PL] + rows[14]["own"]["in_share"][PL] == pytest.approx(0.10, abs=1e-9)
    assert rows[14]["own"]["eu_share"][SECTORS.index("coconut_coir")] == pytest.approx(0.10, abs=1e-9)
    assert any(q["owner"] for q in sim.state.hist["own"]["log"])


def test_new_fdi_profit_is_one_outflow_and_is_allocated_by_sector(base):
    b = base[1]
    r = b[30]["own"]
    assert r["fdi_profit"] > 0 and r["profit_eu"] == 0.0 and r["fdi_share"][MM] > 0
    assert r["fdi_profit"] == pytest.approx(sum(p[3] for p in b[30]["posts"] if p[0] == "transfer:fdi_repat"), rel=1e-12)
    _, off = run(31, OFF)
    assert [p for p in off[30]["posts"] if p[0] == "transfer:fdi_repat"] == [p for p in b[30]["posts"] if p[0] == "transfer:fdi_repat"]


@pytest.fixture(scope="module")
def grants():
    base_ = run(144)
    new = run(144, [("crop.pl.rubber.newplant_ha", 2000.0, "1961-12")])
    rep = run(144, [("crop.pl.rubber.replant_ha", 2000.0, "1961-12")])
    return base_[1], new[1], rep[1]


def test_grants_off_is_the_old_path():
    _, off = run(24, OFF + (("crop.pl.rubber.newplant_ha", 2000.0, "1961-12"),))
    _, on0 = run(24, (("own.on", 0.0, "1961-12"),))
    assert same(off, on0)                                       # with the switch off the lever does nothing


def test_new_planting_grant_raises_area_and_later_output_and_costs_the_budget(grants):
    b, n, _ = grants
    assert n[11]["crop"]["pl_area_ha"]["rubber"] > b[11]["crop"]["pl_area_ha"]["rubber"] + 1900.0        # about 2,000 ha added in the first year
    assert n[143]["crop"]["pl_area_ha"]["rubber"] > b[143]["crop"]["pl_area_ha"]["rubber"] + 20000.0
    assert n[143]["crop"]["pl_tonnes"]["rubber"] > b[143]["crop"]["pl_tonnes"]["rubber"]              # the new trees bear after the maturity age
    assert n[30]["crop"]["pl_tonnes"]["rubber"] == pytest.approx(b[30]["crop"]["pl_tonnes"]["rubber"], rel=0.01)    # not before
    year = sum(r["crop"]["grant_lakh"] for r in n[:12])
    assert year == pytest.approx(2000.0 * 1000.0 / 1.0e5, rel=1e-9)                                  # 2,000 ha x Rs 1,000
    assert n[0]["tr"] - b[0]["tr"] == pytest.approx(n[0]["crop"]["grant_lakh"], abs=1e-9)             # the grant is transfers to households, the month it is paid


def test_replanting_grant_costs_budget_and_lifts_later_output(grants):
    b, _, r = grants
    assert r[0]["crop"]["grant_lakh"] > 0 and r[0]["tr"] > b[0]["tr"]
    assert r[0]["crop"]["pl_area_ha"]["rubber"] == pytest.approx(b[0]["crop"]["pl_area_ha"]["rubber"], rel=1e-6)    # replanting replaces trees: area is unchanged
    assert r[143]["crop"]["pl_tonnes"]["rubber"] > b[143]["crop"]["pl_tonnes"]["rubber"]              # the young trees bear later

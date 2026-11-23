"""V3-249: the sliding-scale windfall export duty and the Commodity Stabilisation Fund (export.slide.on). Off is bit-identical to the commit before (checked by hand in a
throwaway worktree, ASSUMPTIONS.md V3-249); in the tree on and off are compared here."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def run(months, sets=(), **kw):
    lv = Levers.load()
    for name, val in sets:
        lv.set(name, val, "1961-12")
    sim = build(levers=lv, **kw)
    rows = []
    for _ in range(months):
        r = sim.step()
        rows.append({"label": sim.state.label, "gdp": r["gdp"], "cpi": r["cpi"], "cover": r["cover"], "checks": r["checks"], "slide": dict(sim.m.get("slide") or {}),
                     "gfund": sim.ledger.p("gov", "fund"), "rfund": sim.ledger.p("rbk", "fund"), "tr": float(sim.m["transfers"]), "gdep": r["gov_dep"],
                     "posts": [p for p in sim.m["posts"] if p[0] == "tax:windfall_duty"]})
    return sim, rows


OFF = (("export.slide.on", 0.0),)


def test_off_leaves_the_fund_and_on_neutral_cutover():
    _, off = run(6, OFF)
    _, on = run(6)
    assert all(r["slide"] == {} for r in off) and all(abs(r["gfund"] - off[0]["gfund"]) < 1e-12 for r in off)
    assert abs(on[0]["gdp"] / off[0]["gdp"] - 1.0) < 1e-3 and abs(on[0]["cpi"] / off[0]["cpi"] - 1.0) < 1e-3     # the cutover release is 4 lakh in 20,000 a month


def test_release_pays_growers_from_the_fund_and_ledger_holds():
    _, on = run(24)
    assert on[0]["slide"]["release"] > 0 and on[0]["gfund"] < 67.27
    assert all(abs(r["gfund"] + r["rfund"]) < 1e-9 and r["gfund"] >= -1e-9 for r in on)             # the fund is a claim of the treasury on the RBK, never negative
    for r in on:
        assert all(abs(v) < 1e-6 for v in r["checks"].values() if isinstance(v, float)), r["label"]
    paid = sum(r["slide"]["release"] for r in on)
    assert abs((67.27 - on[-1]["gfund"]) - (paid - sum(r["slide"]["to_fund"] for r in on))) < 0.05


def test_duty_on_price_above_base_goes_to_fund_and_revenue():
    _, on = run(18, (("export.slide.base", [0.5, 0.5, 0.5, 0.0, 0.0]),))
    r = on[5]
    assert r["slide"]["duty"] > 0 and r["posts"] and abs(r["posts"][0][3] - r["slide"]["duty"]) < 1e-9
    assert abs(r["slide"]["to_fund"] - 0.3 * r["slide"]["duty"]) < 1e-9
    _, lo = run(18, (("export.slide.base", [0.5, 0.5, 0.5, 0.0, 0.0]), ("export.slide.rate", [0.0, 0.0, 0.0, 0.0, 0.0])))
    assert lo[5]["slide"]["duty"] == 0.0
    assert on[5]["gfund"] > lo[5]["gfund"]


def test_release_only_after_months_below_and_never_more_than_the_fund():
    _, a = run(14, (("export.slide.release_after", 99),))
    assert all(r["slide"]["release"] == 0.0 for r in a)
    _, b = run(30)
    assert all(r["slide"]["fund"] >= -1e-9 for r in b)


def test_shocks_run_keyed():
    _, a = run(18, shocks=True, seed=7)
    _, b = run(18, shocks=True, seed=7)
    assert [r["gfund"] for r in a] == [r["gfund"] for r in b]


def test_effective_duty_is_published_and_deflation_changes_the_base():
    sim, a = run(18, (("export.slide.base", [0.5, 0.5, 0.5, 0.0, 0.0]),))
    assert a[5]["slide"]["eff"][0] > 0 and a[5]["slide"]["eff"][0] <= 0.5 and a[5]["slide"]["eff"][4] == 0.0
    _, d = run(30, (("export.slide.deflate", 0.0),))
    _, e = run(30)
    assert [r["slide"]["base"].tolist() for r in d] != [r["slide"]["base"].tolist() for r in e]

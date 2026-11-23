"""V3-250: export credit and the export promotion stock (export.credit.on, export.promo.on). Off is bit-identical to the commit before (checked by hand in a throwaway
worktree, ASSUMPTIONS.md V3-250); in the tree on and off are compared here."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

OFF = (("export.credit.on", 0.0), ("export.promo.on", 0.0), ("fish.on", 0), ("wp.on", 0))      # V3-257/259: the fisheries and world-prices cores also publish xs_mult


def run(months, sets=(), **kw):
    lv = Levers.load()
    for name, val, *frm in sets:
        lv.set(name, val, frm[0] if frm else "1961-12")
    sim = build(levers=lv, **kw)
    rows = []
    for _ in range(months):
        r = sim.step()
        rows.append({"label": sim.state.label, "gdp": r["gdp"], "cpi": r["cpi"], "cover": r["cover"], "checks": r["checks"], "X": sim.m["X_s"].copy(), "es": dict(sim.m.get("export_support") or {}),
                     "xm": sim.m.get("xs_mult"), "Gp": float(sim.m["G_purch"])})
    return sim, rows


def test_off_computes_nothing_and_cutover_is_neutral():
    _, off = run(4, OFF)
    _, on = run(4)
    assert all(r["xm"] is None and r["es"] == {} for r in off)
    assert abs(on[0]["gdp"] / off[0]["gdp"] - 1.0) < 1e-3
    assert np.all(np.abs(on[0]["xm"] - 1.0) < 0.01)                                           # month 1 moves by one month of board spending and the credit ratio only


def test_promotion_stock_builds_saturates_and_raises_exports_of_the_promoted_sectors():
    _, a = run(48, (("export.promo.annual_lakh", 30.0, "1962-03"), ("export.credit.on", 0.0)))
    _, b = run(48, (("export.credit.on", 0.0),))
    assert a[-1]["es"]["stock"] > b[-1]["es"]["stock"] > 0 and a[-1]["es"]["x"] < 1.0
    assert a[-1]["xm"][2] > 1.02 and abs(b[-1]["xm"][2] - 1.0) < 1e-3 and a[-1]["xm"][0] == 1.0     # coir; the cutover budget holds the stock, so the share holds; rice untouched
    assert a[10]["es"]["extra_spend"] > 0 and b[5]["es"]["extra_spend"] == 0.0                  # only the budget above the cutover level is new spending
    assert a[10]["Gp"] > b[10]["Gp"]
    _, off = run(48, OFF)
    assert a[-1]["X"][2] > b[-1]["X"][2]


def test_credit_pays_the_concession_and_raises_exports_and_ledger_holds():
    sim, on = run(30, (("export.promo.on", 0.0),))
    assert all(r["es"]["relief"] > 0 and r["es"]["scale"] <= 1.0 for r in on)
    for r in on:
        assert all(abs(v) < 1e-6 for v in r["checks"].values() if isinstance(v, float)), r["label"]
    _, z = run(30, (("export.promo.on", 0.0), ("export.credit.gap_cut", 0.0, "1963-01")))
    assert z[-1]["es"]["relief"] == 0.0 and z[5]["es"]["relief"] > 0
    assert on[-1]["xm"][2] > z[-1]["xm"][2]
    _, low = run(12, (("export.promo.on", 0.0), ("export.credit.ceiling_share", 0.01)))
    assert low[-1]["es"]["scale"] < on[11]["es"]["scale"]


def test_shocks_run_keyed():
    _, a = run(14, shocks=True, seed=7)
    _, b = run(14, shocks=True, seed=7)
    assert [r["X"].tolist() for r in a] == [r["X"].tolist() for r in b]

"""V3-248: the urban core's rural-to-town overlay written into the cohort array (urban.writeback.on). Off is bit-identical to the commit before (checked by hand in a throwaway
worktree, ASSUMPTIONS.md V3-248); in the tree on and off are compared here."""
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
        n = sim.state.pop.n.sum(axis=(2, 3, 4))
        rows.append({"label": sim.state.label, "gdp": r["gdp"], "cpi": r["cpi"], "cover": r["cover"], "checks": r["checks"], "pop": r["pop"], "n": n.copy(),
                     "ushare": float(n[:, 1:].sum() / n.sum()), "pub": sim.m["urban"]["share"], "mig": sim.m["urban"]["net_migration"].copy(), "wb": dict(sim.m.get("urban_wb") or {}),
                     "dep": float(sim.state.cells.deposits.sum()), "cells": float(sim.state.cells.persons.sum()), "bands": float(sim.state.pop.n.sum())})
    return sim, rows


@pytest.fixture(scope="module")
def on():
    return run(38)


@pytest.fixture(scope="module")
def off():
    return run(38, (("urban.writeback.on", 0.0),))


def test_off_has_no_writeback_and_cutover_is_neutral(on, off):
    assert all(r["wb"] == {} for r in off[1])
    assert on[1][0]["gdp"] == off[1][0]["gdp"]
    assert all(r["wb"] == {} for r in on[1][:12])                 # the first move is written at the second January


def test_on_moves_the_cohort_by_the_overlay_zero_sum_and_the_urban_share_agrees(on, off):
    a = [r for r in on[1] if r["label"] == "1963-01"][0]
    b = [r for r in off[1] if r["label"] == "1963-01"][0]
    assert a["wb"]["moved"] > 1000.0
    d = a["n"].sum(axis=1) - b["n"].sum(axis=1)                  # slot totals, on against off
    assert abs(d.sum()) < 0.001 * a["pop"]                       # zero-sum (births feedback only)
    assert np.corrcoef(d, b["mig"])[0, 1] > 0.98 and abs(abs(d).sum() / abs(b["mig"]).sum() - 1.0) < 0.05
    z = on[1][-1]
    assert abs(z["ushare"] - z["pub"]) < abs(off[1][-1]["ushare"] - off[1][-1]["pub"])        # the cohort's urban share is closer to the published one
    assert z["ushare"] > off[1][-1]["ushare"]
    assert abs(z["pub"] - off[1][-1]["pub"]) < 2e-3               # the model's own urban share does not change (no double count)


def test_all_population_views_agree_and_ledger_holds(on):
    for r in on[1]:
        assert abs(r["cells"] - r["bands"]) / r["bands"] < 1e-9
        assert all(abs(v) < 1e-6 for v in r["checks"].values() if isinstance(v, float)), r["label"]


def test_migrants_are_younger_than_the_slot(on):
    sim = on[0]
    n = sim.state.pop.n                                           # (80, 3, 21, 2, 5)
    age = np.arange(21)
    urb = n[:, 1:].sum(axis=(0, 1, 3, 4)); rur = n[:, 0].sum(axis=(0, 2, 3))
    assert (urb * age).sum() / urb.sum() < (rur * age).sum() / rur.sum()


def test_flat_weights_and_shocks_keyed():
    _, a = run(26, (("urban.wb.age_w", [1, 1, 1, 1, 1]), ("urban.wb.sex_w", [1, 1])))
    _, b = run(26)
    ja, jb = ([r for r in x if r["label"] == "1963-01"][0]["wb"]["moved"] for x in (a, b))
    assert ja > 0 and jb > 0
    _, c = run(14, shocks=True, seed=7)
    _, d = run(14, shocks=True, seed=7)
    assert [r["pop"] for r in c] == [r["pop"] for r in d]

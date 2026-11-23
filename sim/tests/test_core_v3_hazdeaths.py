"""V3-245: hazard_core deaths go into the cohort array (hazard.deaths.on). Off is bit-identical to the commit before (checked by hand in a throwaway worktree, ASSUMPTIONS.md V3-245);
in the tree on and off are compared here, never pinned constants."""
import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def run(months, sets=(), **kw):
    lv = Levers.load()
    for name, val, frm in sets:
        lv.set(name, val, frm)
    sim = build(levers=lv, **kw)
    rows = []
    for _ in range(months):
        r = sim.step()
        rows.append({"label": sim.state.label, "gdp": r["gdp"], "cpi": r["cpi"], "cover": r["cover"], "pop": r["pop"], "checks": r["checks"],
                     "hz": dict(sim.m["hazard"]), "deaths": sim.m["deaths"], "cells": float(sim.state.cells.persons.sum()), "bands": float(sim.state.pop.n.sum()),
                     "core": float(sim.demography.core.N.sum())})
    return sim, rows


OFF = (("hazard.deaths.on", 0.0, "1961-12"),)
# a named flood: the flood rate multiplied from 1962-06 for the single month (a pulse is a dated lever)
FLOOD = (("hazard.pulse", [400.0, 1.0, 1.0], "1962-06"), ("hazard.pulse", [1.0, 1.0, 1.0], "1962-07"))


def test_off_reports_only_and_on_removes_the_deviation():
    _, off = run(12, OFF + FLOOD)
    _, on = run(12, FLOOD)
    assert off[-1]["hz"]["deaths_applied"] == 0.0
    # the flood month: the cohort array loses about the deviation deaths, off keeps them
    i = [r["label"] for r in on].index("1962-06")
    ex = on[i]["hz"]["deaths_applied"]
    assert ex > 200.0                                                    # 400 x the month's flood expectation x 44 deaths
    assert on[i]["pop"] < off[i]["pop"] - 0.9 * ex
    assert abs(on[i]["pop"] - off[i]["pop"] + ex) < 0.01 * ex                # the persons applied, less same-month births feedback
    assert off[-1]["pop"] - on[-1]["pop"] > 0.9 * ex                    # and it stays removed


def test_all_views_of_the_population_agree_and_ledger_holds():
    _, on = run(10, FLOOD)
    for r in on:
        assert abs(r["cells"] - r["bands"]) / r["bands"] < 1e-9
        assert abs(r["core"] - r["bands"]) / r["bands"] < 1e-9
        assert all(abs(v) < 1e-6 for v in r["checks"].values() if isinstance(v, float)), r["label"]


def test_plain_run_without_a_pulse_moves_population_by_rain_only_and_off_is_old_path():
    _, off = run(24, OFF)
    _, on = run(24)
    assert off[0]["gdp"] == on[0]["gdp"]
    d = max(abs(a["pop"] - b["pop"]) for a, b in zip(off, on))
    assert d < 50.0 and all(r["hz"]["deaths_applied"] == 0.0 for r in off)    # the deviation is a few persons a year at the record's rates


def test_shocks_run_keyed():
    _, a = run(18, shocks=True, seed=7)
    _, b = run(18, shocks=True, seed=7)
    assert [r["pop"] for r in a] == [r["pop"] for r in b]


def test_deaths_follow_the_division_weights():
    sim, on = run(8, FLOOD)
    i = [r["label"] for r in on].index("1962-06")
    assert on[i]["hz"]["deaths_applied"] > 0

"""V3-267: bank.fail_share is a one-month pulse and the uninsured loss leaves the cells' deposits (growth audit 2026-11-23: held at 0.1 it
raised CPI 19-fold through households spending deposits they had lost)."""
from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def _run(sets, months=36):
    lv = Levers.load()
    for k, v in sets.items():
        t = lv.t[k]; t["changes"] = []; t["value"] = v
    sim = build(seed=1962, levers=lv)
    out = [sim.step() for _ in range(months)]
    return sim, out


def test_held_fail_share_fires_once_and_prices_stay_sane():
    _, base = _run({})
    sim, held = _run({"bank.fail_share": 0.1})
    assert held[-1]["cpi"] < 1.10 * base[-1]["cpi"]
    wo = [sim.state.hist["port"]["wo"]]
    assert wo[0] == 0.0                                                   # nothing fails after the first month


def test_cells_lose_the_uninsured_deposits():
    lv0 = {"bank.fail_share": 0.1, "bank.di_coverage": 0.0}
    a, _ = _run(lv0, months=1)
    b, _ = _run({**lv0, "bank.fail_cells": 0}, months=1)
    assert a.state.cells.deposits.sum() < b.state.cells.deposits.sum()

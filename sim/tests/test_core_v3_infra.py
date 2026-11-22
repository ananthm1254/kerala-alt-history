"""Infrastructure core (V3-104 to V3-108; GROWTH-3.md section 3): off is the old path, cutover neutrality, power rationing cuts output, Plan completions and the works add
stock, under-maintenance wears condition, congestion cuts exports, the stability bound, the ledger invariants (checked inside every step)."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def lv(**kw):
    v = Levers.load()
    for k, val in kw.items():
        k = k.replace("__", ".")
        v.t[k]["changes"] = []
        v.set(k, val, "1961-12")
    return v


def run(n, levers=None):
    sim = build(levers=levers or Levers.load(), seed=1962)
    rec = []
    for _ in range(n):
        r = sim.step()
        rec.append((float(r["gdp"]), dict(sim.m["infra"]) if "infra" in sim.m else None))
    return sim, rec


def test_off_computes_nothing():
    sim, rec = run(6, lv(infra__on=0))
    assert all(x[1] is None for x in rec)


def test_cutover_month_is_neutral():
    a = run(1)[1][0][0]
    b = run(1, lv(infra__on=0))[1][0][0]
    assert abs(a - b) / b < 1e-12


def test_stocks_grow_with_plan_and_works():
    sim, rec = run(84)
    I0, I1 = rec[0][1], rec[-1][1]
    assert I1["mw"] > I0["mw"] + 45.0                                  # Neriamangalam's 45 MW (works) and the Plan's and outside additions
    assert I1["roads_km"] > I0["roads_km"] and I1["nia"] >= I0["nia"] * 0.95


def test_power_shortage_cuts_industrial_output_and_priority_protects_domestic():
    sim, rec = run(60, lv(infra__ext=[0.0, 0.0, 0.08, 0.003, 0.03, 0.02, 0.03, 0.06], infra__split8=[0.0, 0.1, 0, 0, 0, 0.5, 0.3, 0.1]))
    I = rec[-1][1]
    assert I["rho_ind"] < 0.9 and I["rho_dom"] >= I["rho_ind"]         # the cut falls on industry first
    base = run(60)[1][-1][0]
    assert rec[-1][0] < base


def test_under_maintenance_wears_condition_and_the_bound_holds():
    sim, _ = run(36, lv(infra__maint=[0.0] * 8))
    assert float(sim.infra.cond.min()) < 1.0
    worst = 1.0 - (1.0 - np.minimum(sim.infra.dep * (1.0 + sim.infra.psi), 0.95)) ** (1.0 / 12.0)
    assert worst.max() < 0.05


def test_port_congestion_cuts_exports():
    sim, rec = run(48, lv(infra__ext=[0.06, 0.05, 0.08, 0.003, 0.0, 0.02, 0.03, 0.06], infra__split9=[0, 0, 0.8, 0.2, 0, 0, 0, 0], infra__port__u0=0.9))
    assert min(x[1]["f_port"] for x in rec) < 1.0


def test_irrigation_rel_feeds_hyv():
    sim0, _ = run(84, lv(infra__eps_irr_yield=0.0))
    sim1, _ = run(84, lv(infra__eps_irr_yield=0.0, hyv__eps_irr=0.0))
    assert sim0.state.hist["hyv_share"][1968] != sim1.state.hist["hyv_share"][1968] or sim0.state.hist["infra_irr_rel"] == 1.0

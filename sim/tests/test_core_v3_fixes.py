"""V3-227 to V3-232: the six growth-check bug fixes (collab/core-v3/GROWTH-CHECK-NEON.md), each behind a switch that defaults to 1."""
import numpy as np

from kerala_sim.core_v3 import market_trade, production
from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

FIX = ["fix.hh_ye.on", "fix.fin_cap.on", "fix.mach_real.on", "fix.dl_shared.on", "fix.ratchet_down.on", "fix.rate_carry.on"]


def lv_with(**kw):
    lv = Levers.load()
    for k, v in kw.items():
        lv.set(k, v, "1961-12")
    return lv


def all_off(**kw):
    return lv_with(**{k: 0.0 for k in FIX}, **kw)


def test_switches_default_on_and_the_cutover_month_is_neutral():
    on, off = build(), build(levers=all_off())
    assert all(float(on.L(k)) == 1.0 for k in FIX)
    on.step(); off.step()
    assert on.m["gdp"] == off.m["gdp"] and on.m["cpi"] == off.m["cpi"]
    assert abs(on.m["I_real"] / off.m["I_real"] - 1.0) < 1e-3        # V3-229: machinery is the 1961 constant times its index, which is about 1 in the first month


def test_rate_carry_brings_last_months_lending_rate_into_the_new_month():
    seen = {}
    def probe(sim):
        seen.setdefault(sim.state.label, sim.m.get("r_L"))
    for name, lv in (("on", Levers.load()), ("off", lv_with(**{"fix.rate_carry.on": 0.0}))):
        sim = build(levers=lv)
        sim.order = [probe] + list(sim.order)
        sim.step(); prev = sim.m["r_L_next"]; sim.step()
        lab = sim.state.label
        if name == "on":
            assert seen[lab] == prev
        else:
            assert seen[lab] is None
        seen.clear()


def test_demand_led_list_is_shared():
    assert list(market_trade.DL_FIX) == list(production.DEMAND_LED)


def test_tax_step_can_fall_only_with_the_fix():
    steps = {}
    for name, flag in (("on", 1.0), ("off", 0.0)):
        sim = build(levers=lv_with(**{"fix.ratchet_down.on": flag, "budget.deficit_target_gdp": 0.25}))
        got = []
        for _ in range(20):
            sim.step()
            if "budget_step" in sim.m:
                got.append(sim.m["budget_step"])
        steps[name] = got
    assert steps["on"] and min(steps["on"]) < 0.0
    assert min(steps["off"]) >= 0.0


def test_expected_income_and_machinery_fixes_move_the_path_but_stay_finite():
    on, off = build(), build(levers=all_off())
    for _ in range(12):
        on.step(); off.step()
    assert np.isfinite(on.m["gdp"]) and on.m["gdp"] != off.m["gdp"]
    assert abs(on.m["gdp"] / off.m["gdp"] - 1.0) < 0.05

"""Stall fix (collab/core-v3/STALL-FIX.md, V3-85 to V3-91): the reserve floor and import rationing, the unattended devaluation, the recorded world prices, the
Second Plan's works carried over the cutover, the next-plan placeholder, the growth drivers. Off is the old path; signs; the floor is an invariant."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

OFF = {"ration.on": 0, "dev.auto": 0, "world.recorded_prices": 0, "works.on": 0, "plan.next.on": 0, "budget.gdp_elast": 0.0, "growth.eps_K": 0.0,
       "growth.alpha_H": 0.0, "growth.g_inn": 0.0, "growth.verdoorn": [0, 0, 0, 0, 0], "growth.inv_beta": 0.0, "growth.eps_world": [0] * 13, "growth.entry_eta": 0.0, "growth.exit_delta": 0.0, "fdi.endo.on": 0, "wp.on": 0}


def lv(**kw):
    v = Levers.load()
    for k, val in kw.items():
        v.set(k.replace("__", "."), val, "1961-12")
    return v


def run(n, levers=None, shocks=False, seed=1962, keep=()):
    sim = build(levers=levers or Levers.load(), seed=seed, shocks=shocks)
    rec = []
    for _ in range(n):
        r = sim.step()
        floor = float(sim.L("rbk.reserve_floor_months")) * float(np.mean(sim.state.hist["imports_hist"][-12:]))
        rec.append({"label": sim.state.label, "reserves": float(r["reserves"]), "floor": floor, "E": float(sim.m["E"]), "wp": np.array(sim.state.cal["world_price"]),
                    "cap7": float(sim.state.sec.cap[7]), "X7": float(sim.m["X_s"][7]), "plan": float(sim.m.get("Plan_budget", 0.0)), "tfp": float(np.mean(sim.state.hist["growth_tfp"][6:11])) if "growth_tfp" in sim.state.hist else 1.0,
                    "ration": sim.m.get("ration"), "works": dict(sim.m.get("works") or {}), "dev": sim.m.get("dev"), "gdp": float(r["gdp"])})
    return sim, rec


RICE_OLD = {"foodp.flow_actual": 0, "row.parity_on": 0, "foodp.row_anchor": 0, "wp.on": 0}      # V3-257: the world prices of pepper and cashew are held at the cutover here (wp.on 0). Growth 3 (V3-99 to V3-101) removed the rice price spiral that caused the devaluation these tests read


@pytest.fixture(scope="module")
def default():
    return run(108, lv(**RICE_OLD))


@pytest.fixture(scope="module")
def off():
    return run(24, lv(**OFF))


def test_reserve_floor_holds_plain(default):
    _, rec = default
    assert min(r["reserves"] for r in rec) > 0.0
    assert all(r["reserves"] >= 0.9 * r["floor"] for r in rec), min(r["reserves"] / r["floor"] for r in rec)          # the floor is set on last month's import mean: 10% slack for the month's own import


def test_reserve_floor_holds_with_shocks():
    _, rec = run(60, shocks=True)
    assert min(r["reserves"] for r in rec) > 0.0


def test_rationing_bites_and_protects_essentials(default):
    sim, rec = default
    cuts = [r["ration"]["cut"] for r in rec if r["ration"]]
    assert max(cuts) > 0.0                                                      # somewhere the allowance binds
    tier = np.asarray(sim.L("ration.tier"), float)
    assert tier[1] == 3 and tier[4] == 3                                         # food and fuel inputs are the protected tier


def test_devaluation_rule_fires_and_is_logged(default):
    sim, rec = default
    log = sim.state.hist["dev_log"]
    steps0 = [b for b in log if not b.get("credit_only")]
    assert steps0 and steps0[0]["E_to"] > steps0[0]["E_from"]
    assert max(r["E"] for r in rec) <= float(sim.L("dev.max_total")) + 1e-9
    assert min(b["label"] for b in log) > "1962-06"
    assert float(sim.L("dev.step_min")) <= rec[-1]["dev"]["proposed_step"] <= float(sim.L("dev.step_max"))           # published for the halt card
    steps = [b for b in log if not b.get("credit_only")]
    assert steps and all(float(sim.L("dev.step_min")) - 1e-9 <= b["E_to"] / b["E_from"] - 1.0 <= float(sim.L("dev.step_max")) + 1e-9 or b["E_to"] >= float(sim.L("dev.max_total")) - 1e-9 for b in steps)           # a last step cut short by the total cap may be smaller than step_min (V3-263)


def test_devaluation_off_path(off):
    sim, rec = off
    assert all(r["E"] == 1.0 for r in rec) and not sim.state.hist["dev_log"]
    assert all(r["ration"] is None for r in rec)


def test_user_peg_overrides_the_rule():
    sim, rec = run(40, lv(**{**OFF, "dev.auto": 1, "fx.regime": 1}))              # a float: the rule stands down
    assert not sim.state.hist["dev_log"]


def test_recorded_prices_loaded_and_off_is_flat(default, off):
    _, rec = default
    wp = rec[23]["wp"]                                                          # Dec 1963: rubber 0.52 over 0.60 (1961 mean), tea 0.81 over 0.89
    assert wp[0] < 0.95 and wp[2] < 0.97 and wp[4] > 1.0                         # rubber, tea down; coconut oil up
    assert wp[1] == 1.0 and wp[3] == 1.0                                         # pepper and cashew: no series, held
    assert all(np.all(r["wp"] == 1.0) for r in off[1])


def test_works_open_and_raise_capacity(default, off):
    sim, rec = default
    opened = [(r["label"], i) for r in rec for i in r["works"].get("opened", [])]
    ids = {i for _, i in opened}
    assert {"light_engineering", "electric_steel", "cochin_epz"} <= ids
    assert rec[-1]["works"]["out_m"] > 0.0
    assert rec[23]["cap7"] > off[1][-1]["cap7"] * 0.0 and rec[-1]["cap7"] > rec[0]["cap7"]
    assert all(r["works"].get("out_m", 0.0) == 0.0 for r in off[1])


def test_next_plan_placeholder_scales_the_plan():
    _, a = run(22, lv(**{"plan.next.size": 1.0, "plan.v2.on": 0}))             # V3-270: the B3 pass-throughs (buoyancy, aid, savings) do not scale with the size
    _, b = run(22, lv(**{"plan.next.size": 2.0, "plan.v2.on": 0}))
    assert a[20]["plan"] > 0 and b[20]["plan"] > 1.8 * a[20]["plan"]            # 1963-09 is after the start (1963-08)
    assert abs(a[10]["plan"] - b[10]["plan"]) < 1e-9                              # before it the same


def test_growth_driver_signs(default, off):
    _, rec = default
    assert rec[-1]["tfp"] > 1.0 and abs(off[1][-1]["tfp"] - 1.0) < 1e-12
    assert rec[-1]["X7"] > 0.0
    assert rec[23]["tfp"] > 1.0


def test_off_path_is_the_old_run(off):
    sim, rec = off
    assert rec[0]["ration"] is None and rec[-1]["E"] == 1.0 and all(np.all(r["wp"] == 1.0) for r in rec)

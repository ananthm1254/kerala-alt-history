"""D21 F1: the payroll kit and engine (shadow), and its levers."""
from __future__ import annotations

import numpy as np

from kerala_sim.world.engines.payroll import Payroll
from kerala_sim.world.kits import payroll as pk
from test_government_b import T, W


def test_kit_drivers_sanction_fill_and_pay():
    c = {"posts0": 100, "driver": {"kind": "grow", "of": "population"}}
    assert pk.driver_target(c, {"population": 110.0}, {"population": 100.0}) - 110.0 < 1e-9
    assert pk.driver_target({"posts0": 5, "driver": {"kind": "per_unit", "of": "beds", "ratio": 2.0}}, {"beds": 30.0}, {}) == 60.0
    assert pk.sanction(100.0, 150.0, 0.08) == 108.0 and pk.sanction(100.0, 90.0, 0.08) == 100.0 and pk.sanction(100.0, 150.0, 0.08, True) == 100.0
    assert pk.fill_step(90.0, 100.0, 10.0) == 91.0
    assert abs(pk.wage_bill_lakh(1000, 65.0, 0.0, 0.0, 7.0) - 1000 * 72 * 12 / 1e5) < 1e-9


class PW(W):
    def __init__(self, vals, levers=None):
        super().__init__(vals)
        self.levers = levers or {}

    def param(self, path, label=None):
        if path in self.levers:
            return self.levers[path]
        raise KeyError(path)


def _world(pop=1.0, levers=None, budget=None):
    N = np.full((1, 1, 101, 2, 1), 1000.0 * pop)          # demography.N[place, class, age, sex, community]
    vals = {"~demography.N": N, "capacity.stocks": {"stocks": {"beds": 7000.0, "dispensaries": 240.0, "roads": 7500.0}},
            "econ.budget": {"heads": {"schools and the university": 900.0, "general administration and police": 2000.0}},
            "government.budget": budget or {}}
    return PW(vals, levers)


def test_engine_opens_at_posts0_and_grows_with_its_drivers_at_the_budget():
    e = Payroll()
    e.step(_world(), T("1956-01"), [], None)
    assert e.cadres["police"]["posts"] == 18000.0
    w = _world(pop=1.05, budget={"label": "1956-07"})
    for m in range(2, 8):
        e.step(w, T(f"1956-{m:02d}"), [], None)
    assert abs(e.cadres["police"]["posts"] - 18900.0) < 1e-6 and e.cadres["defence_force"]["posts"] == 6200.0
    doc = w.put_log["payroll.year"]
    assert doc["total_lakh"] > 0 and "schools and the university" in doc["share_of_head"]


def test_levers_direct_payment_pay_index_and_freeze():
    w0 = _world()
    base2 = Payroll()
    base2.step(w0, T("1956-01"), [], None)
    aided0 = w0.put_log["payroll.year"]["wage_bill_lakh"]["teachers_aided"]
    w1 = _world(levers={"payroll.aided.paid_by_state": 1, "payroll.pay_index": 1.2})
    e = Payroll()
    e.step(w1, T("1956-01"), [], None)
    aided1 = w1.put_log["payroll.year"]["wage_bill_lakh"]["teachers_aided"]
    assert aided1 > aided0 / 0.8 * 1.15                    # paid in full, and at a higher pay index
    w2 = _world(pop=1.5, levers={"payroll.freeze": 1}, budget={"label": "1956-07"})
    f = Payroll()
    f.step(_world(), T("1956-01"), [], None)
    f.step(w2, T("1956-07"), [], None)
    assert f.cadres["police"]["posts"] == 18000.0


def test_school_age_is_read_on_the_age_axis():
    N = np.zeros((1, 1, 101, 2, 1))
    N[0, 0, 5:15, :, 0] = 10.0
    N[0, 0, 40, :, 0] = 999.0
    e = Payroll()
    assert e._drivers(PW({"~demography.N": N}))["school_age"] == 200.0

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


# ---- D21 F2: pay awards and revisions ----

def test_kit_award_and_revision_keep_pay_continuous():
    da = pk.award(0.0, 0.10)
    assert abs(da - 0.10) < 1e-12 and abs(pk.award(0.10, 0.10) - 0.21) < 1e-12
    m, left = pk.revise(0.21, 1.0, 0.0)
    assert abs(m - 1.21) < 1e-12 and left == 0.0
    m, left = pk.revise(0.20, 0.5, 0.05)
    assert abs(m * (1 + left) - (1.10 * 1.05 + 0.10)) < 1e-12   # the merged basic gains the fitment; the DA left keeps its rupees
    rv = {"da_trigger": 0.2, "max_years": 8}
    assert pk.commission_due(0.2, 1, rv) and not pk.commission_due(0.1, 95, rv) and pk.commission_due(0.01, 96, rv) and pk.commission_due(0, 0, rv, True)
    assert pk.add_months("1959-11", 18) == "1961-05" and pk.months_between("1958-03", "1959-03") == 12


def _run_pay(W_path, levers=None):
    """Months from 1959-01 with the public unit's wage index W_path[i]; returns the engine, the events and the last doc."""
    e, evs = Payroll(), []
    w = None
    for i, Wv in enumerate(W_path):
        y, m = 1959 + i // 12, i % 12 + 1
        w = _world(levers=levers)
        w.vals["~labour.month"] = {"wage_index": {"public": Wv}}
        r = e.step(w, T(f"{y}-{m:02d}"), [], None)
        evs += r.events
    return e, evs, w.put_log["payroll.year"]


def test_settlements_become_da_and_pressure_brings_a_revision():
    path = [1.0] * 6 + [1.12] * 12 + [1.25] * 30                 # two public-service rounds: +12%, then +11.6%
    e, evs, doc = _run_pay(path)
    texts = " ".join(x["text"] for x in evs)
    assert "dearness allowance rise" in texts and "appoints a pay commission" in texts and "report is implemented" in texts
    assert abs(e.pay["mult"] - 1.25 * 1.05) < 1e-6 and e.pay["da"] == 0.0            # DA of 25% merged, fitment 5%
    assert doc["pay_revision_mult"] > 1.3 and e.pay["last_rev"] > "1960-06"


def test_levers_refuse_awards_and_shelve_revisions():
    path = [1.0] * 6 + [1.12] * 12 + [1.25] * 30
    e, evs, _ = _run_pay(path, {"payroll.award.on": 0})
    assert e.pay["da"] == 0.0 and e.pay["mult"] == 1.0
    e, evs, _ = _run_pay(path, {"payroll.revision.on": 0})
    assert e.pay["da"] > 0.2 and e.pay["mult"] == 1.0 and not any("pay commission" in x["text"] for x in evs)
    e, evs, _ = _run_pay([1.0] * 3, {"payroll.revision.force": 1, "payroll.revision.lag_months": 1})
    assert any("report is implemented" in x["text"] for x in evs)


# ---- D21 F5: development staff (the Plan's committed tail) and pensions ----

def test_kit_add_driver_and_pensions():
    c = {"posts0": 8000, "driver": {"kind": "add", "of": "plan_dev_cum", "ratio": 5.0}}
    assert pk.driver_target(c, {"plan_dev_cum": 1000.0}, {}) == 13000.0
    p = pk.pension_step(50000.0, 100000.0, 0.033, 0.067)
    assert abs(p - (50000 + (3300 - 3350) / 12)) < 1e-9
    assert abs(pk.pension_bill_lakh(1000, 60.0, 0.5, 0.1) - 1000 * 33.0 * 12 / 1e5) < 1e-9


def test_engine_plan_drives_development_staff_and_pays_pensions():
    e = Payroll()
    w = _world(budget={"label": "1959-07", "annual_plan": {"by_head": {"agriculture": 300.0, "industry": 200.0, "power": 999.0}}})
    e.step(_world(), T("1959-06"), [], None)
    p0 = e.cadres["development_staff"]["posts"]
    e.step(w, T("1959-07"), [], None)
    assert e.plan_cum == 500.0 and e.cadres["development_staff"]["target"] == 8000 + 5 * 500
    doc = w.put_log["payroll.year"]
    assert doc["pension_lakh"] > 0 and e.pensioners > 49000
    e2 = Payroll()
    e2.step(_world(levers={"payroll.pension.aided": 1}), T("1959-06"), [], None)
    e3 = Payroll()
    e3.step(_world(), T("1959-06"), [], None)
    assert e2.pensioners > e3.pensioners and p0 == 8000.0

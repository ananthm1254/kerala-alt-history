"""Education core (collab/core-v3/HEALTH-EDUCATION.md, V3-79 to V3-82): off is the old path, month 1 is neutral, the signs of enrolment, the literacy stock's conservation, the pay deviation."""
import numpy as np
import pytest

from kerala_sim.core_v3.education_core import lit_scale
from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state


def lv(on=1, **kw):
    v = Levers.load()
    v.set("education.on", on, "1961-12")
    v.set("payroll.on", 0, "1961-12")                                       # V3-254: these tests are about the education core's own pay deviation, which the payroll core carries when on
    for k, (val, frm) in kw.items():
        v.set(k.replace("__", "."), val, frm)
    return v


@pytest.fixture(scope="module")
def runs():
    on = build(levers=lv(1), state=load_state())
    off = build(levers=lv(0), state=load_state())
    out = {"on": [], "off": []}
    for _ in range(24):
        out["on"].append(on.step())
        out["off"].append(off.step())
    return on, off, out


def test_off_is_the_old_path(runs):
    _, off, _ = runs
    assert off.m["education"]["acting"] is False and "edu_lit_ratio" not in off.m and lit_scale(off) == 1.0
    assert off.m["education"]["lit5"] > 0.5


def test_cutover_is_neutral(runs):
    _, _, o = runs
    a, b = o["on"][0], o["off"][0]
    for k in ("gdp", "cpi", "pop", "cover"):
        assert abs(a[k] - b[k]) <= 1e-4 * abs(b[k]) + 1e-12, k


def test_literacy_ratio_is_lagged_and_read(runs):
    on, off, _ = runs
    assert lit_scale(on) > 1.0 and lit_scale(off) == 1.0
    assert on.m["education"]["lit_ratio"] > 1.0


def test_ledger_checks_stay_small(runs):
    _, _, o = runs
    worst = max(abs(v) for r in o["on"] for k, v in r["checks"].items() if isinstance(v, float) and k != "negative")
    assert worst < 1e-6


def test_literacy_stock_is_conserved_and_bounded(runs):
    on, _, _ = runs
    f = on.m["education"]["flow"]
    assert abs(f["dX"] - (f["entry"] + f["campaign"] - f["death"])) < 1e-6 * on.education.LIT.sum()      # no phantom literacy
    assert np.all(on.education.LIT >= 0) and np.all(on.education.LIT <= on.education.n_prev * (1 + 1e-9))
    assert on.m["education"]["lit5_f"] < on.m["education"]["lit5_m"]
    assert 0.5 < on.m["education"]["lit5"] < 0.6


def test_campaign_adds_literates_and_nothing_else_does_it_by_jump():
    plain = build(levers=lv(1), state=load_state())
    camp = build(levers=lv(1, education__campaign=(0.2, "1962-01")), state=load_state())
    for _ in range(12):
        plain.step()
        camp.step()
    assert camp.m["education"]["lit5"] > plain.m["education"]["lit5"] + 0.01
    assert plain.m["education"]["flow"]["campaign"] == 0.0 and plain.m["education"]["lit5"] - 0.5435 < 0.01


def _june_p(**kw):
    sim = build(levers=lv(1, **kw), state=load_state())
    for _ in range(6):
        sim.step()                                                                  # month 6 = 1962-06
    return sim.education


def test_fees_and_child_labour_cut_enrolment_and_parents_literacy_raises_it():
    base = _june_p()
    fee = _june_p(education__fee=({"lp": 0.0, "up": 0.0, "hs": 15.0}, "1962-01"))
    wage = _june_p(education__child_wage_mult=(1.5, "1962-01"))
    assert fee.p_des[2].mean() < base.p_des[2].mean() - 0.002
    assert wage.p_des[1].mean() < base.p_des[1].mean() - 0.01 and wage.p_des[0].mean() < base.p_des[0].mean()
    assert wage.p_des[1].mean() - wage.p0[1].mean() < 0 and abs(base.p_des[1].mean() - base.p0[1].mean()) < 0.01
    assert base.p[2].mean() >= 0.01 and np.all(base.p_des <= 1.0) and np.all(base.p_des >= 0.0)


def test_teacher_pool_and_seats_bind():
    base = build(levers=lv(1), state=load_state())
    nopool = build(levers=lv(1, education__ttc_mult=(0.0, "1962-01")), state=load_state())
    tight = build(levers=lv(1, education__seat_slack=(0.5, "1962-01")), state=load_state())
    for _ in range(48):
        base.step()
        nopool.step()
        tight.step()
    assert nopool.education.T.sum() < base.education.T.sum() * 0.985              # the 24-month training lag then an empty pool
    assert tight.m["education"]["enrol"]["lp"] < base.m["education"]["enrol"]["lp"] * 0.8      # seats ration enrolment
    assert tight.m["education"]["q"][0] > base.m["education"]["q"][0]              # fewer pupils per teacher: quality up (the cost is places)


def test_parity_agitation_and_pay_deviation():
    base = build(levers=lv(1), state=load_state())
    par = build(levers=lv(1, education__pi_parity=(1.0, "1962-01"), education__rho_appt=(0.9, "1962-01")), state=load_state())
    for _ in range(3):
        base.step()
        par.step()
    assert par.m["education"]["pay_extra"] > base.m["education"]["pay_extra"]
    assert par.m["education"]["apol_sum"] > 0.15 and par.m["education"]["aided_days"] < 1.0 and base.m["education"]["apol_sum"] == 0.0
    # on: the deviation joins the public wage bill; off: it does not
    off = build(levers=lv(0, education__pi_parity=(1.0, "1962-01")), state=load_state())
    for _ in range(3):
        off.step()
    assert "edu_pay_extra" not in off.m and "edu_pay_extra" in par.m
    assert par.m["W_pub"] > base.m["W_pub"]


def test_graduate_unemployment_rises_when_seats_outgrow_jobs():
    L = lv(1, education__seat_growth=({"arts": 0.5, "tech": 0.04, "med": 0.05}, "1962-01"))
    for k in ("plan.v2.on", "cap.v2.on", "credit.term.on", "infra.prod.on", "labour.pool.on", "gate.skill_resp.on"):    # V3-268 to V3-274: the growth blocks raise output fast enough to absorb the seats; this test is about the education core alone
        L.set(k, 0, "1961-12")
    sim = build(levers=L, state=load_state())
    u0 = sim.education.u["q2"]
    for _ in range(60):
        sim.step()
    assert sim.m["education"]["u"]["q2"] > u0

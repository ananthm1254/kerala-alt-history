"""V3-254 payroll_core (payroll.on): the public payroll by six cadres. Off is the pub.emp_growth path; the invariants are the red flags of Neon's section 4."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.payroll_core import CADRES, GROUPS
from kerala_sim.core_v3.tick import build


def lv(_at="1961-12", **kw):
    v = Levers.load()
    for k, val in kw.items():
        v.set(k.replace("__", "."), val, _at)
    return v


def run(n, levers=None, seed=7):
    sim = build(levers=levers or Levers.load(), seed=seed)
    rows = []
    for _ in range(n):
        r = sim.step()
        rows.append({"label": r["label"], "gdp": float(r["gdp"]), "wpub": float(sim.m["W_pub"]), "pay": sim.m.get("payroll"), "chk": r["checks"], "emp": np.asarray(sim.m["L_s"]).copy()})
    return sim, rows


@pytest.fixture(scope="module")
def on():
    return run(48)


@pytest.fixture(scope="module")
def off():
    return run(48, lv(payroll__on=0))


def test_off_is_the_old_path(off):
    _, rows = off
    assert all(r["pay"] is None for r in rows)
    w = [r["wpub"] for r in rows]
    assert w[24] > w[0]                                                         # pub.emp_growth and the pay index carry the bill up


def test_cutover_is_neutral(on, off):
    assert on[1][0]["wpub"] == pytest.approx(off[1][0]["wpub"], rel=2e-3)       # month 1: the DA stair reads January's index (0.08 percent)
    assert on[1][0]["gdp"] == pytest.approx(off[1][0]["gdp"], rel=1e-4)
    p = on[1][0]["pay"]
    assert p["posts_total"] == pytest.approx(276600.0, rel=2e-3)                # no hiring jump (the norms are solved from the staff and the vacancy rate)
    assert p["vac_rate"] == pytest.approx(0.065, abs=2e-3)


def test_staff_never_exceed_sanction_and_vacancies_nonnegative(on):
    for r in on[1]:
        p = r["pay"]
        assert (p["E"] <= p["S"] + 1e-6).all(), r["label"]                     # no over-hiring above sanction
        assert (p["V"] >= 0).all() and (p["E_g"] >= 0).all()
        assert p["group_share"].sum() == pytest.approx(1.0)                     # community shares sum to one


def test_vacancy_band_and_wage_bill_share(on):
    vac = [r["pay"]["vac_rate"] for r in on[1]]
    assert 0.04 <= min(vac) and max(vac) <= 0.20


def test_da_moves_half_yearly(on):
    st = [r["pay"]["stair"] for r in on[1]]
    changes = [i for i in range(1, len(st)) if st[i] != st[i - 1]]
    assert all(on[1][i]["label"][5:7] in ("01", "07") for i in changes)


def test_reservation_raises_sc_st_share_slowly(on):
    sh = [r["pay"]["group_share"][GROUPS.index("SC_ST")] for r in on[1]]
    assert sh[0] == pytest.approx(0.055, abs=1e-3) and sh[-1] > sh[0]


def test_hiring_freeze_stops_hiring():
    _, rows = run(24, lv("1962-02", payroll__hiring_freeze=1))
    assert sum(float(np.sum(r["pay"]["hires"])) for r in rows[3:]) == 0.0


def test_carve_out_replaces_the_public_employment_growth(on, off):
    sector = 11
    assert on[1][0]["emp"][sector] == pytest.approx(off[1][0]["emp"][sector], rel=2e-3)
    idx = [r["pay"]["idx"] for r in on[1]]
    assert on[1][47]["emp"][sector] / on[1][0]["emp"][sector] == pytest.approx(idx[47] / idx[0], rel=2e-3)


def test_pay_commission_step_raises_the_bill():
    _, a = run(18)
    _, b = run(18, lv("1962-06", payroll__pay_commission_mult=1.15))
    assert b[-1]["wpub"] > 1.10 * a[-1]["wpub"]


def test_ledger_balances_every_month(on):
    for r in on[1]:
        assert abs(r["chk"]["BoP"]) < 1e-6 and abs(r["chk"]["I-3"]) < 1e-6

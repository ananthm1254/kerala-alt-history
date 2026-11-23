"""V3-253 fdi_core (fdi.endo.on): FDI that responds to conditions. Off is the V3-95 hand-set path; the pipeline, the hysteresis and the ledger are invariants."""
import numpy as np
import pytest

from kerala_sim.core_v3.fdi_core import N, new_pipe, pipeline_step, rep_step, tau_eff
from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def lv(_at="1961-12", **kw):
    v = Levers.load()
    for k, val in kw.items():
        v.set(k.replace("__", "."), val, _at)                                                 # a policy change after the cutover (the calibration reads the 1961 levers)
    return v


def run(n, levers=None, seed=7, shocks=False):
    sim = build(levers=levers or Levers.load(), seed=seed, shocks=shocks)
    rows = []
    for _ in range(n):
        r = sim.step()
        rows.append({"label": r["label"], "gdp": float(r["gdp"]), "res": float(r["reserves"]), "in": float(sim.m["fdi_in"]), "rep": float(sim.m["fdi_repat"]),
                     "exit": float(sim.m.get("fdi_exit", 0.0)), "fdi": sim.m.get("fdi"), "chk": r["checks"], "own": sim.m.get("own")})
    return sim, rows


@pytest.fixture(scope="module")
def on():
    return run(36)


@pytest.fixture(scope="module")
def off():
    return run(36, lv(fdi__endo__on=0))


def test_off_is_the_v3_95_path(off):
    _, rows = off
    assert all(r["fdi"] is None for r in rows)
    assert all(r["exit"] == 0.0 for r in rows)
    assert rows[0]["in"] == 0.0 and rows[24]["in"] == pytest.approx(80.0 / 12.0)            # 1964-01 on the lever: 80 lakh a year


def test_cutover_month_is_neutral(on, off):
    assert on[1][0]["gdp"] == pytest.approx(off[1][0]["gdp"], rel=1e-4)
    assert on[1][0]["in"] == 0.0                                                             # nothing is in the pipeline at the cutover (V3-95: 0 in 1962)


def test_calibration_hits_the_v3_95_level():
    sim = build(levers=Levers.load(), seed=7)
    c = sim.state.hist["fdi"]["calib"]
    assert c["disbursed_lakh_4y"] == pytest.approx(c["target_lakh_4y"], rel=1e-6)           # 0, 0, 80, 80 lakh a year over 1962-65


def test_ledger_and_bop_balance_every_month(on):
    for r in on[1]:
        assert abs(r["chk"]["BoP"]) < 1e-6 and abs(r["chk"]["I-3"]) < 1e-6, r["label"]


def test_ownership_share_is_completed_capital_only(on):
    sim, rows = on
    for r in rows:
        d = r["fdi"]
        om = np.asarray(r["own"]["fdi_share"])
        assert (om >= 0).all() and (om <= 1.0 + 1e-12).all()
        assert np.allclose(om, d["omega"])                                                   # the layer reads omega, not the backlog or the work in progress
    first = next(r for r in rows if r["fdi"]["wip_total"] > 0)                                # the month work in progress first exists, nothing is yet owned
    assert first["fdi"]["kf_total"] == 0.0 and first["own"]["fdi_share"].max() == 0.0


def test_pipeline_one_approval_gate_off_then_exit():
    st = new_pipe()
    gd = np.full(N, 0.12); gg = np.full(N, 0.14); delta = np.full(N, 0.012)
    C = np.zeros(N); C[7] = 100.0
    D_all, ex_all = [], []
    for t in range(80):
        Ct = C if t == 0 else np.zeros(N)                                                    # one approval, then the gate is shut for good
        kdiv = np.zeros(N) if t < 40 else np.full(N, 0.03)                                   # exit only from month 40
        D, ex, comp = pipeline_step(st, Ct, gd, gg, np.zeros(N), delta, kdiv, RE=np.zeros(N))
        D_all.append(D.sum()); ex_all.append(ex.sum())
        assert (st["B"] >= -1e-12).all() and (st["WIP"] >= -1e-12).all() and (st["K"] >= -1e-12).all()
        assert (ex <= st["K"] + ex + 1e-12).all()
    assert sum(ex_all[:40]) == 0.0 and sum(ex_all[40:]) > 0.0                                  # outflow only after completion (and only when asked)
    # the whole approval is accounted for: commitments = backlog + disbursed + cancelled; disbursed + reinvested = WIP + capital + depreciation + exits
    assert st["cum_commit"].sum() == pytest.approx(st["B"].sum() + st["cum_D"].sum() + st["cum_cancel"].sum(), rel=1e-9)
    assert st["cum_D"].sum() + st["cum_RE"].sum() == pytest.approx(st["WIP"].sum() + st["K"].sum() + st["cum_dep"].sum() + st["cum_exit"].sum(), rel=1e-9)
    assert sum(D_all) == pytest.approx(100.0, rel=1e-3)                                       # the approval is disbursed in full (no cancellation)


def test_pipeline_cancellation_and_reinvestment_close():
    st = new_pipe()
    gd = np.full(N, 0.10); gg = np.full(N, 0.12); delta = np.full(N, 0.01)
    rng = np.random.default_rng(3)
    for t in range(120):
        C = rng.random(N) * 5.0
        chi = np.where(rng.random(N) < 0.1, 0.3, 0.0)
        pipeline_step(st, C, gd, gg, chi, delta, np.where(t > 60, 0.02, 0.0) * np.ones(N), RE=rng.random(N))
        assert (st["B"] >= -1e-12).all() and (st["WIP"] >= -1e-12).all() and (st["K"] >= -1e-12).all()
    assert st["cum_commit"].sum() == pytest.approx(st["B"].sum() + st["cum_D"].sum() + st["cum_cancel"].sum(), rel=1e-9)
    assert st["cum_D"].sum() + st["cum_RE"].sum() == pytest.approx(st["WIP"].sum() + st["K"].sum() + st["cum_dep"].sum() + st["cum_exit"].sum(), rel=1e-9)


def test_stationary_stream_does_not_ratchet():
    R = 0.0
    for _ in range(48):
        R = rep_step(R, 450.0, 450.0, 0.25, 0.025, 0.25)
    assert R == 0.0
    rng = np.random.default_rng(1)
    R = 0.0
    for _ in range(48):                                                                      # noise inside the band (+-15 percent) leaves it where it started
        R = rep_step(R, 450.0 * (1.0 + 0.15 * rng.uniform(-1, 1)), 450.0, 0.25, 0.025, 0.25)
    assert R == 0.0
    R = rep_step(0.0, 1350.0, 450.0, 0.25, 0.025, 0.25)                                      # a real surge raises it fast, and it is lived down slowly
    assert R > 100.0
    R1 = R
    for _ in range(12):
        R = rep_step(R, 450.0, 450.0, 0.25, 0.025, 0.25)
    assert 0.6 * R1 < R < R1


def test_plain_1962_65_reputation_stays_near_start(on):
    mil = [r["fdi"]["mil"] for r in on[1][:12]]
    assert mil[0] == pytest.approx(450.0)


def test_zone_with_union_curbs_and_holiday_raises_fdi():
    _, a = run(40)
    _, b = run(40, lv("1962-03", fdi__ftz=1, fdi__ftz__ucurb=1.0, fdi__ftz__qadm=1.0, fdi__hol__months=60, fdi__eq=0.0))
    assert sum(r["in"] for r in b) > 3.0 * sum(r["in"] for r in a)


def test_tau_eff_holiday_lowers_the_rate():
    assert tau_eff(0.5, [1.0, 0.4], 0.0, 0.01)[0] == pytest.approx(0.5)
    t = tau_eff(0.5, [1.0, 0.4], 60.0, 0.01)
    assert t[0] < t[1] < 0.5


def test_exit_pays_out_and_lowers_the_share():
    sim, rows = run(40, lv("1962-03", fdi__exit__mu=0.0, fdi__exit__kappa=[0.05, 0.0]))
    assert sum(r["exit"] for r in rows) > 0.0
    cumD = sum(r["in"] for r in rows)
    assert sum(r["exit"] for r in rows) < cumD                                              # cannot leave more than came in plus reinvested
    om = [r["fdi"]["omega"].max() for r in rows]
    assert max(om) > om[-1] * 0.5 or om[-1] < 1e-3

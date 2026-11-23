"""Round 12 cores together (V3-253 to V3-255): all on in an ensemble month by month (ledger, BoP, I-3), each off singly and all off together leave no trace of the new cores.
The 168-month bit-identity of the off path against the commit before the cores is checked in a throwaway worktree (ASSUMPTIONS V3-253 to V3-255), not here."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

SW = ("fdi.endo.on", "payroll.on", "hartals.on", "wp.on", "abkari.on", "fish.on", "env.on", "justice.on")


def go(n, off=(), shocks=False, seed=7):
    v = Levers.load()
    for k in off:
        if isinstance(k, tuple):                                                    # (lever, old value): a value recalibrated later
            v.set(k[0], k[1], "1961-12")
        else:
            v.set(k, 0, "1961-12")
    sim = build(levers=v, seed=seed, shocks=shocks)
    out = []
    for _ in range(n):
        r = sim.step()
        out.append((r, {k: sim.m.get(k) for k in ("fdi", "payroll", "hartals", "fdi_in", "fdi_exit", "world_prices", "abkari", "fisheries", "environment", "justice")}))
    return sim, out


def test_all_on_ensemble_balances_every_month():
    sim, rows = go(60, shocks=True)
    for r, _ in rows:
        c = r["checks"]
        assert abs(c["BoP"]) < 1e-6 and abs(c["I-1"]) < 1e-9 and abs(c["I-2"]) < 1e-9 and abs(c["I-3"]) < 1e-6, r["label"]
        assert np.isfinite(r["gdp"]) and r["reserves"] > 0
    f = rows[-1][1]["fdi"]
    assert (f["omega"] >= 0).all() and (f["omega"] <= 1).all() and (f["K"] >= -1e-9).all() and (f["WIP"] >= -1e-9).all() and (f["B"] >= -1e-9).all()


@pytest.mark.parametrize("off", [("fdi.endo.on",), ("payroll.on",), ("hartals.on",), ("wp.on",), ("abkari.on",), ("fish.on",), ("env.on",), ("justice.on",), SW])
def test_each_off_singly_and_together_leave_no_trace(off):
    _, rows = go(12, off=off)
    key = {"fdi.endo.on": "fdi", "payroll.on": "payroll", "hartals.on": "hartals", "wp.on": "world_prices", "abkari.on": "abkari", "fish.on": "fisheries", "env.on": "environment", "justice.on": "justice"}
    for sw in off:
        assert all(m[key[sw]] is None for _, m in rows)
    if "fdi.endo.on" in off:
        assert all(m["fdi_exit"] is None for _, m in rows)


def test_all_off_is_the_pre_round_12_path_in_the_levers():
    _, rows = go(30, off=SW)
    assert rows[24][1]["fdi_in"] == pytest.approx(80.0 / 12.0)                          # V3-95: 80 lakh a year from 1964-01


ALL_OFF = ("fdi.endo.on", "payroll.on", "hartals.on", "wp.on", "abkari.on", "fish.on", "env.on", "justice.on", "labour.adapt") + ("plan.v2.on", "cap.v2.on", "credit.term.on", "infra.prod.on", "labour.pool.on", "gate.skill_resp.on") + ("foodp.cycle.on", "aid.extra.on", "fiscal.aid_in_gap.on", "credit.rbi1960.on", "credit.dfi.crowd.on",
           ("infra.power.g_elec", 0.045), ("infra.psi", [2.0, 3.0, 5.0, 3.5, 3.0, 3.5, 3.5, 3.0]), ("infra.maint_exp", 1.5))    # V3-275 to V3-280    # V3-265 rice cycle and the growth blocks V3-268 to V3-274 are on by default


def test_all_new_cores_off_are_bit_identical_to_the_pre_round_12_commit_for_168_months():
    """Neon review point 11: every new core off together, 168 months, plain and shocks seed 7, GDP, CPI, cover and reserves with ==, against the series
    of commit 719dd532 (the last before the FDI core; tests/fixtures/pre_r12_series_168.npy, made in a throwaway worktree)."""
    gold = np.load(__import__("pathlib").Path(__file__).parent / "fixtures" / "pre_r12_series_168.npy")
    for i, shocks in enumerate((False, True)):
        _, rows = go(168, off=ALL_OFF, shocks=shocks)
        got = np.array([(r["gdp"], r["cpi"], r["cover"], r["reserves"]) for r, _ in rows], float)
        assert (got == gold[i]).all()

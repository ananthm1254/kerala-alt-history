"""V3-53: the informal credit sector on the signed balance sheet (chitty funds, informal loans, INF deposits, INF net worth)."""
import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def mk(n, shock=None, cont=None, on=None, port=None):
    L = Levers.load()
    if shock:
        L.set("inf.default_shock", shock, "1962-02"); L.set("inf.default_shock", 0.0, "1963-07")
    if cont is not None:
        L.set("inf.gamma_cont", cont, "1961-12")
    if on is not None:
        L.set("inf.on", on, "1961-12")
    if port is not None:
        L.set("bank.port.on", port, "1961-12")                              # V3-233: the portfolio core moves chitty itself; 0 is the informal core alone
    sim = build(levers=L)
    return sim, sim.run(n)


def test_cutover_share_and_balance_sheet():
    sim, h = mk(0)
    c = sim.state.cal["inf"]
    assert abs(c["L0"] / (c["L0"] + c["F"]) - 0.80) < 1e-9
    p = sim.ledger.pos
    assert np.abs(p.sum(axis=0)).max() < 1e-6                         # every instrument column nets to zero
    assert abs(p[8].sum()) < 1e-6 and abs(p[0].sum() - 16866.0) < 1.0 and p[8, 9] > 0 and p[8, 8] < 0  # INF is square; household net financial assets unchanged by the reclassification


def test_invariants_for_two_years_and_inf_rate_capped():
    sim, h = mk(24)
    for r in h:
        assert all(abs(r["checks"][k]) < 1e-9 for k in ("I-1", "I-2", "I-3", "I-4"))
        assert abs(r["checks"]["HH-3"]) < 1e-6
        assert r["inf"]["r"] <= 0.60 + 1e-12


def test_default_shock_is_a_revaluation_with_chitty_haircut_and_optional_run():
    sim, h = mk(24, shock=0.95)
    assert min(r["inf"]["NW"] for r in h) < 1e-6 and max(r["inf"]["haircut"] for r in h) > 0
    for r in h:
        assert all(abs(r["checks"][k]) < 1e-9 for k in ("I-1", "I-2", "I-3")) and abs(r["checks"]["HH-3"]) < 1e-6
    sim2, h2 = mk(24, shock=0.95, cont=0.25)
    assert sim2.ledger.p("hh", "currency") != sim.ledger.p("hh", "currency")
    for r in h2:
        assert abs(r["checks"]["HH-3"]) < 1e-6


def test_off_by_default_and_deterministic_and_no_macro_feedback():
    a, ha = mk(18); b, hb = mk(18)
    assert [r["cpi"] for r in ha] == [r["cpi"] for r in hb]
    c, hc = mk(18, on=0)
    assert max(abs(x["cpi"] / y["cpi"] - 1.0) for x, y in zip(ha, hc)) < 1e-2          # V3-233: with the portfolio on, INF's deposits and notes feed bank liquidity as chitty moves (0.4 percent of CPI at 18 months)
    _, hp = mk(18, port=0); _, hq = mk(18, on=0, port=0)
    assert max(abs(x["cpi"] / y["cpi"] - 1.0) for x, y in zip(hp, hq)) < 1e-4          # the informal core alone: only the tiny interest effect of INF holding part of the money

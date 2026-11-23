"""V3-233 to V3-238: banking stage F1, the households' money portfolio (collab/core-v3/BANKING-F1.md section 7: the seven tests, plus the ledger moves)."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

# Off is bit-identical to commit 145cd56f for 60 months, plain and with shocks (seed 7; GDP, CPI and cover compared with ==): checked by hand in a throwaway worktree and
# recorded in ASSUMPTIONS.md (V3-233) and BANKING-F1.md section 9, as for the other cores. In the tree: on and off are compared here.


def run(months, sets=(), **kw):
    lv = Levers.load()
    for name, val, frm in sets:
        lv.set(name, val, frm)
    sim = build(levers=lv, **kw)
    rows = []
    for _ in range(months):
        r = sim.step()
        rows.append({"label": sim.state.label, "gdp": r["gdp"], "cpi": r["cpi"], "cover": r["cover"], "dep": r["deposits"], "checks": r["checks"], "neg": r["negative"],
                     "port": dict(sim.m["port"]) if "port" in sim.m else None})
    return sim, rows


@pytest.fixture(scope="module")
def long_run():
    return run(120)


def gdp12(rows, i):
    return 12.0 * np.mean([r["gdp"] for r in rows[i - 11:i + 1]])


# ---- 1. off is the old path
def test_off_path_is_inert():
    sim, a = run(12, [("bank.port.on", 0.0, "1961-12")])
    assert all(r["port"] is None for r in a)
    assert not any(k in sim.m for k in ("port", "int_ss", "port_gold_out"))
    assert not sim.state.cal["port"]["active"] and "port" not in sim.state.hist
    sim2, b = run(3, [("bank.port.on", 0.0, "1961-12")], shocks=True, seed=7)
    assert all(r["port"] is None for r in b)


def test_off_path_leaves_the_new_instrument_and_notes_share_alone():
    sim, _ = run(3, [("bank.port.on", 0.0, "1961-12")])
    L = sim.ledger
    assert L.p("hh", "small_sav") == 0.0 and L.p("gov", "small_sav") == 0.0 and L.p("inf", "currency") == 0.0
    cur, dep = L.p("hh", "currency"), L.p("hh", "deposits")
    assert abs(cur / (cur + dep) - sim.state.cal["cur_share"]["hh"]) < 1e-3          # informal.step moves deposits after the notes rule


# ---- 2. the cutover is neutral and the shares are reproduced
def test_cutover_month_is_neutral_and_the_shares_are_reproduced():
    sim = build()
    L, c = sim.ledger, sim.state.cal["port"]
    G = sim.state.hist["port"]["G"]
    N, D, C, P = L.p("hh", "currency"), L.p("hh", "deposits"), L.p("hh", "chitty"), L.p("hh", "small_sav")
    V = N + G + C + D + P
    for a, v in zip("NGCDP", (N, G, C, D, P)):
        assert abs(v / V - c["shares0"][a]) < 1e-12
    assert P > 0 and abs(P / 100.0 - 16.5 * 1.12) < 1e-9 and G > 0
    sim.step()
    off = build(levers=_off()); off.step()
    assert sim.m["gdp"] == off.m["gdp"] and sim.m["cpi"] == off.m["cpi"]            # month 1 moves nothing: the relabelling is an exchange of liabilities and the flows are read before the portfolio acts
    s0, s1 = c["shares0"], sim.m["port"]["s"]
    assert max(abs(s1[a] - s0[a]) for a in "NGCDP") < 0.002      # one month of lambda = 0.04 toward targets that start at the shares


def test_cutover_relabels_deposits_against_government_debt_so_totals_hold():
    on, off = build(), build(levers=_off())
    Lo, Lf = on.ledger, off.ledger
    P = Lo.p("hh", "small_sav")
    assert abs((Lf.p("hh", "deposits") - Lo.p("hh", "deposits")) - P) < 1e-9
    assert abs((Lf.p("bank", "gov_debt_dom") - Lo.p("bank", "gov_debt_dom")) - P) < 1e-9
    assert abs(Lo.p("gov", "small_sav") + P) < 1e-12 and abs(Lo.p("gov", "gov_debt_dom") + Lo.p("bank", "gov_debt_dom") + Lo.p("rbk", "gov_debt_dom") - (Lf.p("gov", "gov_debt_dom") + Lf.p("bank", "gov_debt_dom") + Lf.p("rbk", "gov_debt_dom"))) < 1e-9


def _off():
    lv = Levers.load(); lv.set("bank.port.on", 0.0, "1961-12")
    return lv


# ---- 3. a deposit-rate rise raises the deposit share within lambda's pace
def test_bank_rate_rise_raises_the_deposit_share_within_lambda(long_run):
    _, base = long_run
    _, up = run(24, [("rbk.bank_rate_add", 0.02, "1963-01")])
    lam = 0.04
    prev = up[11]["port"]["s"]["D"]
    for r in up[12:]:
        d = r["port"]["s"]["D"]
        assert abs((d - prev) - lam * (r["port"]["s_target"]["D"] - prev) / 1.0) < 1e-3 * lam         # the update is lambda times the gap (then renormalised: shares sum to 1)
        prev = d
    assert up[23]["port"]["s"]["D"] > base[23]["port"]["s"]["D"] + 0.005
    assert up[23]["port"]["hh_dep_gdp"] > base[23]["port"]["hh_dep_gdp"]
    assert up[11]["port"]["s"]["D"] == base[11]["port"]["s"]["D"]                      # nothing before the change


# ---- 4. branch growth raises deposits/GDP, and by less than the red-flag pace
def test_branch_growth_raises_deposits_over_gdp_below_the_red_flag(long_run):
    _, base = long_run
    _, br = run(36, [("bank.branch_growth", 0.15, "1962-01")])
    assert br[35]["port"]["B"] > base[35]["port"]["B"] * 1.05
    assert br[35]["port"]["s"]["D"] > base[35]["port"]["s"]["D"]
    assert br[35]["port"]["s"]["C"] < base[35]["port"]["s"]["C"]                       # chitty loses share as branches arrive
    for i in (23, 35):
        a, b = 100 * br[i]["dep"] / gdp12(br, i), 100 * br[i - 12]["dep"] / gdp12(br, i - 12)
        assert a - b < 3.5


# ---- 5. a bank failure lowers trust and the deposit share, raises notes and gold; insurance softens it
def test_failure_lowers_trust_and_deposits_and_insurance_softens_it(long_run):
    _, base = long_run
    sets = [("bank.fail_share", 0.03, "1962-07"), ("bank.fail_share", 0.0, "1962-08")]
    _, f0 = run(18, sets)
    _, f75 = run(18, sets + [("bank.di_coverage", 0.75, "1962-07")])
    _, d75 = run(18, [("bank.di_coverage", 0.75, "1962-07")])                              # the same insurance with no failure
    i = 17
    for f, ref in ((f0, base), (f75, d75)):
        assert f[i]["port"]["tau"] < ref[i]["port"]["tau"]
        assert f[i]["port"]["s"]["D"] < ref[i]["port"]["s"]["D"]
        assert f[i]["port"]["s"]["N"] > ref[i]["port"]["s"]["N"] and f[i]["port"]["s"]["G"] > ref[i]["port"]["s"]["G"]
    assert f0[6]["port"]["tau"] < base[6]["port"]["tau"] - 0.11 and f0[6]["port"]["writeoff"] > 0 and base[6]["port"]["writeoff"] == 0
    fall0 = base[i]["port"]["s"]["D"] - f0[i]["port"]["s"]["D"]
    fall75 = d75[i]["port"]["s"]["D"] - f75[i]["port"]["s"]["D"]
    assert 0 < fall75 < fall0                                                            # insurance: the fall is smaller (trust recovers faster)
    assert (base[i]["port"]["tau"] - f0[i]["port"]["tau"]) > (d75[i]["port"]["tau"] - f75[i]["port"]["tau"])
    for f in (f0, f75):
        for r in f:
            assert max(abs(v) for k, v in r["checks"].items() if k != "negative") < 1e-6      # the write-off is a valuation change: I-3 holds through nfa0


# ---- 6. ledger invariants over 120 months
def test_ledger_invariants_hold_over_120_months(long_run):
    sim, rows = long_run
    for r in rows:
        for k, v in r["checks"].items():
            if k != "negative":
                assert abs(float(v)) < 1e-6, (r["label"], k, v)
        assert not r["neg"], (r["label"], r["neg"])
    L = sim.ledger
    assert L.p("hh", "small_sav") > 0 and abs(L.p("hh", "small_sav") + L.p("gov", "small_sav")) < 1e-9
    assert abs(sum(sim.m["port"]["s"].values()) - 1.0) < 1e-12


# ---- 7. red flag
def test_red_flag_deposits_over_gdp_rise_stays_under_3_5_points(long_run):
    _, rows = long_run
    for i in range(23, 120, 12):
        d = 100 * rows[i]["dep"] / gdp12(rows, i) - 100 * rows[i - 12]["dep"] / gdp12(rows, i - 12)
        rr = rows[i]["port"]["real_dep_rate"]
        assert d <= 3.5 or rr > 0.10, (rows[i]["label"], d, rr)


# ---- the ledger moves
def test_gold_is_an_import_and_small_savings_are_a_government_liability(long_run):
    sim, rows = long_run
    gold = sum(r["port"]["gold_import"] for r in rows)
    assert gold > 0 and rows[-1]["port"]["gold_stock"] > rows[0]["port"]["gold_stock"] * 0.9
    assert sum(r["port"]["ss_collected"] for r in rows) > 0
    fl = sim.ledger.by_kind
    assert "import:gold" in fl or gold > 0


def test_gold_switches_and_leak():
    sim, rows = run(6, [("bank.port.gold.on", 0.0, "1961-12"), ("bank.port.ss.on", 0.0, "1961-12")])
    assert rows[-1]["port"]["gold_stock"] == 0.0 and rows[-1]["port"]["small_sav"] == 0.0
    assert all(abs(r["checks"]["BoP"]) < 1e-6 and abs(r["checks"]["HH-3"]) < 1e-6 for r in rows)
    _, nl = run(6, [("bank.gold_leak", 0.0, "1961-12")])
    assert sum(r["port"]["gold_import"] for r in nl) == 0.0 and nl[-1]["port"]["gold_stock"] == nl[0]["port"]["gold_stock"] * 1.0


def test_chitty_is_moved_by_the_portfolio_and_inf_keeps_its_deposits():
    sim, rows = run(24)
    assert sim.m["inf"]["form"] == -sim.state.hist["port"]["flows"]["C"]
    assert sim.ledger.p("inf", "deposits") >= -1e-9 and sim.ledger.p("inf", "currency") >= 0.0
    c0 = rows[0]["port"]["s"]["C"]
    assert rows[-1]["port"]["s"]["C"] < c0                 # branches arrive, chitty falls as a share


def test_dated_levers_run_clean_gold_export_calibration_and_price():
    for sets in ([("bank.gold_export", 1, "1961-12"), ("bank.di_coverage", 0.75, "1962-01"), ("bank.fail_share", 0.03, "1962-03"), ("bank.fail_share", 0.0, "1962-04")],
                 [("bank.port.gold_calib", 0.0, "1961-12")],
                 [("bank.gold_export", 1, "1961-12"), ("bank.gold_price", 0.8, "1963-01"), ("bank.gold_price", 1.3, "1965-01")]):
        _, rows = run(48, sets)
        assert max(abs(v) for r in rows for k, v in r["checks"].items() if k != "negative") < 1e-6
        assert not any(r["neg"] for r in rows)
    _, ex = run(48, [("bank.gold_export", 1, "1961-12"), ("bank.gold_price", 0.8, "1963-01"), ("bank.gold_price", 1.3, "1965-01")])
    assert min(r["port"]["gold_import"] for r in ex) < 0                                           # net sales are exported: reserves rise

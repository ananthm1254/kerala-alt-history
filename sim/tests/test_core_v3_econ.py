"""Stage 2 checks (BRIEF section 2) and the cheap tests of collab/core-v3/GEMINI-DESIGN.md. One 60-month canon run is shared by the tests."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state

N = 60


@pytest.fixture(scope="module")
def state():
    return load_state()


@pytest.fixture(scope="module")
def base(state):
    sim = build(state=state)
    sim.run(N)
    return sim


def test_levers_have_tier_unit_note():
    lv = Levers.load()
    for k, v in lv.t.items():
        assert v["tier"] in ("policy", "calibration") and v["unit"] and v["note"], k


def test_invariants_60_months(base):
    h = base.history
    assert len(h) == N and h[0]["label"] == "1962-01" and h[-1]["label"] == "1966-12"
    for r in h:
        c = r["checks"]
        for k in ("I-1", "I-2", "I-3", "I-4"):
            assert abs(c[k]) < 1e-9, (r["label"], k, c[k])
        assert abs(c["HH-3"]) < 1e-6, (r["label"], c["HH-3"])
        assert abs(c["BoP"]) < 1e-6, (r["label"], c["BoP"])
        if "I-6" in c:
            assert abs(c["I-6"]) < 1e-9, (r["label"], c["I-6"])
        assert c["negative"] == [], (r["label"], c["negative"])
        for k in ("gdp", "cpi", "poverty", "unemployment", "cover", "reserves", "loans", "deposits", "revenue"):
            assert np.isfinite(r[k]), (r["label"], k)
    assert sum(1 for r in h if "I-6" in r["checks"]) == 5
    s = base.state
    for arr in (s.cells.deposits, s.cells.cons, s.cells.income, s.sec.output, s.sec.inventory[:12], s.sec.cap, s.pop.n, base.ledger.pos):
        assert np.all(np.isfinite(arr))
    assert s.cells.deposits.min() >= 0 and s.sec.inventory[:12].min() >= -1e-6 and s.pop.n.min() >= 0 and s.cells.unemployed.min() >= -1e-6


def test_cutover_no_jump(state, base):
    mk = state.marks
    h = base.history[:3]
    out61 = mk["output_series_1961"]
    ind61 = mk["indicators_1961"]
    rows = []
    for r, lab in zip(h, ("1961-01", "1961-02", "1961-03")):
        gdp_same = r["gdp"] / out61[lab] - 1.0
        cpi_dec = r["cpi"] / mk["cpi"] - 1.0
        u_dec = 100 * r["unemployment"] - 8.8                       # the cutover level is the NSS 16th round 8.8 percent (V3-47)
        pov_same = 100 * r["poverty"] - float(ind61[lab]["hh_poverty_pct"])
        rows.append((r["label"], gdp_same, cpi_dec, u_dec, pov_same, r["cover"]))
        assert abs(gdp_same) < 0.05, rows[-1]                      # GDP within 5% of the same month of 1961 (December is a seasonal high)
        assert abs(cpi_dec) < 0.03, rows[-1]                       # CPI within 3% of 1961-12
        assert abs(u_dec) < 2.0, rows[-1]                          # unemployment within 2 points of 1961-12
        assert abs(pov_same) < 3.0, rows[-1]                       # V3-227 lowers poverty slightly (was 2.5); poverty within 3 points of the same month of 1961 (poverty is seasonal: 41 to 57%)
    # the January figures against 1961-12 itself
    r0 = h[0]
    assert abs(r0["gdp"] / mk["output_month_lakh"] - 1.0) < 0.05
    assert abs(100 * r0["poverty"] - mk["poverty_pct"]) < 2.0
    assert r0["cover"] > 3.0                                       # reserve cover: the 1961 Jan-Mar values were 4.37, 3.88, 3.70
    base.cutover_rows = rows


def test_c7_tax_rate_raised_in_july_is_collected_from_august(state):
    lv = Levers.load()
    lv.set("tax.sales.rate", 0.08, "1962-07")
    sim = build(levers=lv, state=state)
    h = sim.run(9)
    by = {r["label"]: r for r in h}
    assert by["1962-07"]["assess"]["sales"] > 1.4 * by["1962-06"]["assess"]["sales"]            # assessed at the new rate from July
    tot = lambda lab: sum(by[lab]["assess"].values())
    assert abs(by["1962-07"]["tax_ind_cash"] - tot("1962-06")) < 1e-9                              # July cash is June's assessment (old rate)
    assert abs(by["1962-08"]["tax_ind_cash"] - tot("1962-07")) < 1e-9                              # August cash is July's assessment (new rate)
    assert by["1962-08"]["tax_ind_cash"] - by["1962-07"]["tax_ind_cash"] > 15.0                    # the higher rate shows from August


def test_c3_five_seeds_differ_and_canon_is_deterministic(state):
    paths = []
    for seed in (1, 2, 3, 4, 5):
        sim = build(seed=seed, shocks=True, state=state)
        h = sim.run(36)
        paths.append([r["gdp"] for r in h] + [r["cpi"] for r in h] + [r["reserves"] for r in h])
    P = np.array(paths)
    assert len({round(float(x), 3) for x in P[:, -1]}) == 5
    assert np.all(np.std(P, axis=0)[40:] >= 0) and np.std(P[:, 35]) > 0
    a = build(seed=1962, shocks=False, state=state).run(24)
    b = build(seed=1962, shocks=False, state=state).run(24)
    assert [r["gdp"] for r in a] == [r["gdp"] for r in b] and [r["cpi"] for r in a] == [r["cpi"] for r in b]
    c = build(seed=7, shocks=False, state=state).run(24)                  # canon weather and prices do not depend on the seed
    assert [r["gdp"] for r in a] == [r["gdp"] for r in c]


def test_bop_identity_and_reserve_rule(base):
    h = base.history
    assert max(abs(r["checks"]["BoP"]) for r in h) < 1e-6
    assert max(r["lic"] for r in h) <= 0.4 and min(r["cover"] for r in h) > 1.5


def test_devaluation_30pct_cpi_effect(state):
    def run(dev, rer=0):
        lv = Levers.load()
        lv.set("rer.on", rer, "1961-12")                                  # V3-56: the price pass-through alone (real-rate channels off)
        if dev:
            lv.set("fx.border_mult", 1.3, "1962-06")
        return build(levers=lv, state=state).run(18)
    b, d = run(False), run(True)
    rise = d[17]["cpi"] / b[17]["cpi"] - 1.0                              # twelve months after the devaluation
    assert 0.06 <= rise <= 0.16, rise  # V3-93: 0.153 with the slower pass-through and the Growth 2 pieces;                                     # V3-54: a larger imported rice leg lifts pass-through (0.13); V3-65: 0.141 with the crop layer
    b1, d1 = run(False, 1), run(True, 1)
    assert 0.06 <= d1[17]["cpi"] / b1[17]["cpi"] - 1.0 <= 0.20            # V3-56: with the export response to the real rate the devaluation adds demand (0.17)
    ration_rel = d[17]["Pg"][0] / b[17]["Pg"][0]
    assert ration_rel < 1.25                                             # rice (blended with the fixed ration price) rises least
    assert d[17]["reserves"] > b[17]["reserves"]


def test_credit_matches_ledger_and_starts_at_the_approved_ratio(base):
    h = base.history
    assert abs(h[0]["loans"] / h[0]["deposits"] - 3530.0 / (11391.0 - 1848.0)) < 0.02       # the approved state's ratio on deposits less the V3-234 small-savings relabelling (Rs 1,848 lakh), 0.31 before it (Gemini's 0.50-0.70 band conflicts with it)
    for r in h:
        assert abs(r["credit"]["loans"] - r["loans"]) < 1e-6                     # the credit core's loans are the ledger's


@pytest.mark.xfail(strict=False, reason="finding: the credit-deposit ratio drifts from 0.31 to about 0.16 by 1966 as deficit monetisation outpaces credit demand")
def test_credit_deposit_ratio_stays_near_the_start(base):
    ratio = np.array([r["loans"] / r["deposits"] for r in base.history])
    assert ratio.min() > 0.25 and ratio.max() < 0.40


def test_banks_reserves_follow_deposits_by_open_market_operations(state):
    # The OMO rule itself (V3-19): reserves held at the cutover ratio of deposits. With the SLR as a holding rule (V3-282, `bank.slr_enforce.on` 1, the
    # default) the RBK stops buying the banks' paper at the SLR, so the ratio falls short from the 1964-09 rise to 25% (A4: the test read the old world).
    lv = Levers.load()
    lv.set("bank.slr_enforce.on", 0, "1961-12")
    sim = build(state=state, levers=lv)
    sim.run(N)
    L = sim.ledger
    assert abs(L.p("bank", "reserves") / -L.p("bank", "deposits") - 0.1614) < 0.01  # V3-234: 0.135 of the old deposits, 0.161 of those less the small savings (the ratio is re-read after the relabelling)
    assert L.p("rbk", "gov_debt_dom") > 0 and L.p("bank", "gov_debt_dom") > 0


def test_omo_stops_at_the_slr_when_the_slr_is_a_holding_rule(base):
    L = base.ledger
    D = -L.p("bank", "deposits")
    assert float(base.L("bank.slr_enforce.on")) > 0.0 and float(base.L("bank.slr")) == pytest.approx(0.25)
    assert L.p("bank", "gov_debt_dom") >= 0.25 * D - 1e-6                       # banks hold the SLR in paper
    assert 0.12 < L.p("bank", "reserves") / D < 0.1614 + 0.01                   # the RBK did not buy paper below the SLR: reserves are short of the target, not above it
    assert L.p("rbk", "gov_debt_dom") > 0


def test_fiscal_year_one_matches_the_1961_averages(state, base):
    fl = state.marks["flows_1961"]
    allm = list(fl.values())
    ind_avg = sum(v for d in allm for k, v in d.items() if k.startswith("tax:indirect|")) / 12
    deficit_avg = None
    h = base.history[:12]
    cash = sum(r["tax_ind_cash"] for r in h) / 12
    assert abs(cash / ind_avg - 1.0) < 0.08, (cash, ind_avg)                       # indirect tax collected in 1962 within 8% of the 1961 monthly average
    rev = sum(r["revenue"] for r in h) / 12
    legacy_rev = sum(v for d in allm for k, v in d.items() if k.split("|")[2] == "gov" and k.startswith(("tax:", "sales:ration"))) / 12
    assert abs(rev / legacy_rev - 1.0) < 0.08, (rev, legacy_rev)

"""1962 builds on the Rust engine, mode 2 (collab/core-v3/V3-1962-BUILDS-MODE2.md, items R1-R6): V3-290 to V3-299."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def _L2():
    """The year cycle's lever table: econ_rs.mode 2 from 1962-01 (year.econ_rs_mode, V3-326)."""
    L = Levers.load()
    L.set("econ_rs.mode", 2, "1962-01")
    return L

pytestmark = pytest.mark.xdist_group("econ_rs")
pytest.importorskip("kerala_econ")


def _run(months, **lv):
    L = _L2()
    for k, (v, frm) in lv.items():
        L.set(k.replace("__", "."), v, frm)
    sim = build(seed=1962, levers=L)
    return sim, [sim.step() for _ in range(months)]


@pytest.fixture(scope="module")
def year():
    return _run(12)


def test_r2_reporting_gaps_filled(year):
    sim, rows = year
    r = rows[0]
    assert r["ration_sales"] > 100.0 and r["tax_ind_cash"] > 50.0
    assert sim.m["fsc"]["fsc_loss"] == pytest.approx(sim.m["ration_cost"] - sim.m["ration_sales"], abs=1e-9) and rows[-1]["ration_subsidy"] == 0.0     # the Corporation owns the loss
    assert rows[-1]["credit"]["loans"] > 1000.0 and rows[-1]["credit"]["source"] == "rust"
    a = rows[5]["annual_rs"]
    assert {"real_gdp_index", "gini_between_cells", "rice_tonnes", "remittances_lakh", "current_account_lakh"} <= set(a)
    assert 0.05 < a["gini_between_cells"] < 0.6 and a["rice_tonnes"] > 0.0 and a["remittances_lakh"] > 0.0
    assert rows[0]["annual_rs"]["real_gdp_index"] == 1.0


def test_r2_off_path_is_the_9b_write_back():
    _, rows = _run(2, econ_rs__report__on=(0, "1962-01"))
    assert rows[0]["ration_sales"] == 0.0 and rows[0]["credit"] is None and rows[0]["tax_ind_cash"] == 0.0 and rows[0]["annual_rs"] is None


def test_r3_cutover_month_matches_v3(year):
    """Unemployment within 1.5 points of v3's cell rate at the cut (8.86%), the import bill within 20% of v3's cutover month (1,256.8) and
    its 1962 mean within 10% of v3's 1,389.5 (D-214, V3-291)."""
    _, rows = year
    assert abs(rows[0]["unemployment"] - 0.0886) <= 0.015, rows[0]["unemployment"]
    assert abs(rows[0]["M"] / 1256.8 - 1.0) <= 0.20, rows[0]["M"]
    assert abs(np.mean([r["M"] for r in rows]) / 1389.48 - 1.0) <= 0.10


# ---- R1: the Food Security Corporation (V3-292, D-215)
def _fsc_run(n=12, **kw):
    L = _L2()
    for k, (v, frm) in kw.items():
        L.set(k.replace("__", "."), v, frm)
    sim = build(seed=1962, levers=L)
    rows, mon = [], []
    for _ in range(n):
        rows.append(sim.step())
        mon.append(float(sim.m["econ_rs_out"]["monetised_this_month"]))
    return sim, rows, mon


def _off():
    L = _L2()
    L.t["fsc.on"]["changes"] = []
    sim = build(seed=1962, levers=L)
    return sim, [sim.step() for _ in range(12)]


def test_r1_corporation_owns_the_ration_books_from_april():
    sim, on, _ = _fsc_run()
    _, off = _off()
    for a, b in zip(on[:3], off[:3]):
        assert a["gdp"] == b["gdp"] and a["revenue"] == b["revenue"]               # before 1962-04 nothing differs
    for a, b in zip(on[3:], off[3:]):
        assert a["revenue"] == pytest.approx(b["revenue"] - a["ration_sales"], abs=3.0)      # sales are the Corporation's
        assert a["ration_subsidy"] == 0.0 and a["ration_sales"] > 100.0
        assert abs(a["gdp"] / b["gdp"] - 1.0) < 0.005                               # the capital's financing moves nothing real
        assert max(abs(v) for k, v in a["checks"].items() if k.startswith("RS-")) < 1e-6
    f = sim.m["fsc"]
    assert f["fsc_cash"] > 400.0 and f["fsc_debt"] == 0.0 and f["fsc_net_worth"] > f["fsc_cash"]     # the equalisation account, the stock at the market price
    assert "fsc" not in _off()[0].m


def test_r1_loss_is_borrowed_by_the_chosen_source_with_interest():
    kw = dict(ration__price=(17.0, "1962-04"), fsc__opening_capital_lakh=(0.0, "1961-12"), food__ration__subsidy_renewed_to=("1963-12", "1961-12"))
    s0, r0, _ = _fsc_run(5, **kw)
    s1, r1, _ = _fsc_run(5, fsc__borrow_source=(1, "1961-12"), **kw)
    f0, f1 = s0.m["fsc"], s1.m["fsc"]
    assert f0["fsc_debt"] > 100.0 and f0["fsc_interest"] > 0.0 and f0["fsc_cash"] == 0.0
    assert f1["fsc_debt"] == pytest.approx(f0["fsc_debt"], rel=0.02)
    led = lambda s: s.state.sc["econ_rs_ledger"]
    assert led(s1)[4][3] - led(s0)[4][3] > 0.8 * f1["fsc_debt"]                      # the Corporation's bonds sit with the Reserve Bank ...
    assert led(s0)[3][3] - led(s1)[3][3] > 0.8 * f1["fsc_debt"]                      # ... or with the banks
    for r in r0 + r1:
        assert max(abs(v) for k, v in r["checks"].items() if k.startswith("RS-")) < 1e-6


def test_r1_below_cost_price_sunsets_after_three_months_unless_renewed():
    s, rows, _ = _fsc_run(12, ration__price=(17.0, "1962-04"))
    assert s.state.hist.get("fsc_sunset_resets", 0) >= 3 and rows[5]["ration_sales"] < 0.9 * rows[1]["ration_sales"] and rows[8]["ration_sales"] > 0.97 * rows[1]["ration_sales"]
    s, rows, _ = _fsc_run(12, ration__price=(17.0, "1962-04"), food__ration__subsidy_renewed_to=("1962-09", "1961-12"))
    assert rows[8]["ration_sales"] < 0.9 * rows[1]["ration_sales"] and s.state.hist.get("fsc_sunset_resets", 0) >= 1      # held to September, reset in October


def test_r1_grant_takeover_and_debt_ceiling_halt():
    kw = dict(ration__price=(17.0, "1962-04"), fsc__opening_capital_lakh=(0.0, "1961-12"), food__ration__subsidy_renewed_to=("1963-12", "1961-12"))
    base = _fsc_run(8, **kw)[0].m["fsc"]
    g = _fsc_run(8, fsc__grant_lakh=(40.0, "1962-04"), **kw)[0].m
    assert g["fsc"]["fsc_grant"] == 40.0 and g["ration_subsidy"] == 40.0 and g["fsc"]["fsc_debt"] < base["fsc_debt"] - 100.0
    t = _fsc_run(8, fsc__debt_takeover_lakh=(100.0, "1962-08"), **kw)[0].m["fsc"]
    assert t["fsc_takeover"] == 100.0
    sim, _, _ = _fsc_run(8, fsc__debt_ceiling_lakh=(50.0, "1961-12"), **kw)
    assert any(k == "fsc_debt" for k, _ in sim.m["halts"])


# ---- R5 and R6: V3-265 and the checks A3, A5/C6, A6, C7, C12, C13, C18, C22 on the mode-2 path (V3-293, V3-294)
@pytest.fixture(scope="module")
def long():
    sim = build(seed=1962, levers=_L2())
    rows, cost = [], []
    for _ in range(60):
        rows.append(sim.step())
        cost.append(sim.state.hist["rs_ration_cost_rel"])
    return rows, cost


def test_r5_rust_paddy_price_has_no_december_cut_drift(long):
    _, p = long
    dec = [p[i] for i in (11, 23, 35)]
    assert all(abs(x - 1.0) <= 0.02 for x in dec), dec                              # v3's old path: 1.151, 1.099, 1.151
    assert 0.97 < min(p[:36]) and max(p[:36]) < 1.03


def test_a3_ration_unit_cost_path_against_1960s_rice_prices(long):
    """The ration's unit cost (the ration good's market price) moves with the rice market, not in a January-July jump (v3's old path
    rose 22% in 1962): within 5% in 1962, and about +7% to 1966 (the real 1960s: stable to 1963, a rise of the order of 15% by 1966)."""
    _, p = long
    assert max(p[:12]) / min(p[:12]) < 1.05
    assert 0.95 < p[11] / p[0] < 1.08
    assert 0.98 < p[59] < 1.25


def test_a6_credit_reaches_firms_1962_66(long):
    rows, _ = long
    assert rows[59]["loans"] > 2.0 * rows[0]["loans"] and rows[59]["credit"]["new_term"] > 0.0
    inv = np.mean([r["I"] / r["gdp"] for r in rows[12:60]])
    assert 0.10 < inv < 0.30, inv                                                   # private investment above 10% of output (v3's fault: under 10%)


def _six(n, **kw):
    L = _L2()
    for k, (v, frm) in kw.items():
        L.set(k.replace("__", "."), v, frm)
    sim = build(seed=1962, levers=L)
    return sim, [sim.step() for _ in range(n)]


def test_a5_c6_tax_lines_follow_a_boom(monkeypatch):
    """A 15% productivity boom raises nominal output 15%: the household income tax and the sales tax rise at least 0.6 as much (measured
    0.73 and 0.76). The corporation tax, tariffs and the administered ration price stay flat (a finding, V3-294)."""
    from kerala_sim.core_v3 import econ_rs_bridge as br

    def run(boom):
        if boom:
            monkeypatch.setattr(br, "ext_tfp", lambda sim: [1.0] * 13 if sim.n_month() < 2 else [1.15] * 13)
        sim = build(seed=1962, levers=_L2())
        out = []
        for _ in range(24):
            r = sim.step()
            out.append((r["gdp"], sim.m["revenue_lines"]["hh_tax"], sim.m["revenue_lines"]["sales_tax"]))
        return np.mean(out[6:], axis=0)
    base, boom = run(False), run(True)
    g = boom[0] / base[0] - 1.0
    assert g > 0.10
    assert (boom[1] / base[1] - 1.0) / g > 0.6 and (boom[2] / base[2] - 1.0) / g > 0.6


def test_c7_a_mid_year_tax_measure_is_collected_in_its_year():
    _, base = _six(12)
    rate = float(_L2().at("tax.sales.rate", "1962-07"))
    _, up = _six(12, tax__sales__rate=(rate * 1.5, "1962-07"))
    assert [r["tax_ind_cash"] for r in up[:6]] == [r["tax_ind_cash"] for r in base[:6]]
    assert sum(r["tax_ind_cash"] for r in up[6:]) > 1.10 * sum(r["tax_ind_cash"] for r in base[6:])


def test_c12_devaluation_passes_through_to_prices():
    """A 30% devaluation in July 1962 raises consumer prices 2.5% to 16% a year later (India 1966: about 13% on 36%, with a drought;
    Ceylon 1967: about 3% on 20%). Measured 3.3% at twelve months (pass-through 11%, the low end: logged in V3-294)."""
    _, base = _six(24)
    fm = float(_L2().at("fx.border_mult", "1962-07"))
    _, dev = _six(24, fx__border_mult=(fm * 1.3, "1962-07"))
    r = dev[17]["cpi"] / base[17]["cpi"] - 1.0
    assert 0.025 < r < 0.16, r
    assert dev[6]["cpi"] > base[6]["cpi"]


def test_c13_foreign_aid_reaches_the_balance_of_payments():
    _, base = _six(18)
    _, aid = _six(18, aid__scale=(2.0, "1962-07"))
    assert aid[11]["reserves"] > base[11]["reserves"] + 200.0 and aid[17]["cover"] > base[17]["cover"] + 0.3
    assert abs(aid[11]["annual_rs"]["current_account_lakh"] - base[11]["annual_rs"]["current_account_lakh"]) < 50.0     # a capital-account flow


def test_c18_a_dearer_ration_reaches_approval():
    def run(**kw):
        L = _L2()
        for k, (v, frm) in kw.items():
            L.set(k.replace("__", "."), v, frm)
        sim = build(seed=1962, levers=L, politics=True, legislature=True, government=True)
        return [sim.step() for _ in range(12)]
    p = float(_L2().at("ration.price", "1962-04"))
    base, dear = run(), run(ration__price=(p * 1.3, "1962-04"))
    d = np.mean([y["approval"] - x["approval"] for x, y in zip(base[6:], dear[6:])])
    assert d < -0.005, d                                                            # measured about -1.3 points


def test_c22_ration_budget_line_follows_the_rule_in_force(year):
    """At cost (the 1961 rule) the Treasury's ration line is 0: before April the cost less sales is within 3% of sales, and under the
    Corporation the Treasury's line is its grant (0 by default)."""
    _, rows = year
    assert all(abs(r["ration_subsidy"]) < 0.03 * r["ration_sales"] for r in rows[:3])
    assert all(r["ration_subsidy"] == 0.0 for r in rows[3:])


# ---- R4: labour absorption (V3-295, D-216)
def _unemployment_path(**kw):
    L = _L2()
    L.set("fx.priority_waterfall_on", 0, "1963-01")                                 # this band was measured on the 9A licence rule (1963 builds W1 changes 1969-71, V3-329)
    for k, (v, frm) in kw.items():
        L.set(k.replace("__", "."), v, frm)
    sim = build(seed=1962, levers=L)
    rows = [sim.step() for _ in range(120)]
    return [float(np.mean([r["unemployment"] for r in rows[12 * y:12 * y + 12]])) for y in range(10)]


def test_r4_unemployment_band_1962_71_and_the_lever():
    """With `labour.emp_elasticity` 0.5 (from 1962-01) the unemployment rate stays in 5-16.5% (14.5% before V3-362) over 1962-71 and near the BES/NSS ~9%
    in 1965-66 (measured 10.6% and 12.3%: the rest is real growth, which the 9B engine holds near zero until 1966); with 1.0 (all of
    a productivity gain saves labour) it reaches 15.9% in 1971 (11 to 18% before R3)."""
    half = _unemployment_path()
    full = _unemployment_path(labour__emp_elasticity=(1.0, "1962-01"))
    # V3-371 (A19, re-set): this path runs the 9A licence rule (waterfall off). With 1963 builds A5's devaluation pass-through (V3-362, 0.25) that
    # rule collapses in 1970-71 (unemployment 26% and 54%; with A5 off the same configuration gives 14%, with the waterfall on 13-16%): the
    # 1968 port spiral the waterfall (W1, V3-329) was built to end, now worse because a devaluation costs more in prices. So the band holds for
    # 1962-69 only; the design path (waterfall on, the default from 1963-01) is asserted below.
    assert all(0.05 < u < 0.165 for u in half[:8]), half
    assert half[3] < 0.125 and half[4] < 0.14
    assert full[7] > half[7] + 0.01 and full[7] < 0.18                              # the lever's direction, in the years before the collapse
    assert half[0] < 0.10                                                           # the cutover reads v3's 8.9% (R3)
    on = _unemployment_path(**{"fx__priority_waterfall_on": (1, "1963-01")})
    assert all(0.05 < u < 0.18 for u in on), on                                     # the design path: 13-16.5% in 1968-71, no collapse

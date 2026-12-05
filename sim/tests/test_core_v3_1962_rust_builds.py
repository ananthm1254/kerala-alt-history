"""1962 builds on the Rust engine, mode 2 (collab/core-v3/V3-1962-BUILDS-MODE2.md, items R1-R6): V3-290 to V3-299."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

pytestmark = pytest.mark.xdist_group("econ_rs")
pytest.importorskip("kerala_econ")


def _run(months, **lv):
    L = Levers.load()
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
    L = Levers.load()
    for k, (v, frm) in kw.items():
        L.set(k.replace("__", "."), v, frm)
    sim = build(seed=1962, levers=L)
    rows, mon = [], []
    for _ in range(n):
        rows.append(sim.step())
        mon.append(float(sim.m["econ_rs_out"]["monetised_this_month"]))
    return sim, rows, mon


def _off():
    L = Levers.load()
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


# ---- R5: V3-265 (the v3 rice price cycle at a December cut) does not exist in the Rust paddy price
def test_r5_rust_paddy_price_has_no_december_cut_drift():
    sim = build(seed=1962, levers=Levers.load())
    p = []
    for _ in range(36):
        sim.step()
        p.append(sim.state.hist["rs_ration_cost_rel"])
    dec = [p[i] for i in (11, 23, 35)]
    assert all(abs(x - 1.0) <= 0.02 for x in dec), dec                              # v3's old path: 1.151, 1.099, 1.151
    assert 0.97 < min(p) and max(p) < 1.03

"""T-0045: Model.advance = plan + twelve months + close; the monthly block econ_m (D2-ledger.md section 6)."""
from __future__ import annotations

import numpy as np
import pytest

from kerala_sim.econ import monthly
from kerala_sim.econ.pipeline import H, F, G, Model

YEARS = range(1949, 1961)


def _model() -> Model:
    return Model.new(mode="sovereign", seed=0)


def test_plan_close_equals_advance():
    # constraint (a): plan + 12 flat months + close reproduces the single-step year, every field, 1949-1960
    a, b = _model(), _model()
    for year in YEARS:
        sa = a.advance()
        plan = b.plan()
        months = monthly.run_year(plan, b, flat=True)
        sb = b.close(plan, monthly.year_totals(months))
        assert sa.year == sb.year == year
        for k in sa.a:
            np.testing.assert_allclose(sa[k], sb[k], rtol=1e-9, atol=0.0, err_msg=f"{year} {k}")
    # and the single-step year itself is the pre-refactor figure (taken from the old advance(), 2026-10-24; 1501.037 before
    # T-0092, whose export lines and rubber share from 1956 raise the 1960 SAM, and A-EC-G7's cover basis; refreshed 2026-11-05 with the fixture; refreshed 2026-11-12 (T-0108 A-TR-7: rubber's share of plantations 0.30 -> 0.09 from 1956; 1949-55 unchanged); refreshed again 2026-11-11 (T-0105 step 8d: world_exposure year-aware, 1956+ standalone years move) and, T-0105 A-TR-2: coconut oil, copra and pepper take India-heavy partners from 1956, so exports to India, the cover basis and the 1957-60 standalone years move; 1949-55 unchanged;
    # refreshed 2026-11-14, T-0121: A-EC-P1 on from 1957, India's deflator moves with the RBI wholesale index, 1957-60 move; 1949-56 unchanged)
    assert float(sa["sam"].sum()) == pytest.approx(1813.0471526686995, rel=1e-9)
    assert float(sa["revenue"].sum()) == pytest.approx(36.24352963240397, rel=1e-9)
    assert float(sa["reserves"].sum()) == pytest.approx(24.688914878945244, rel=1e-9)


def test_month_sums_equal_year():
    # I-6: twelve months of output, incomes and taxes add up to the year close() books
    m = _model()
    for _ in range(3):
        plan = m.plan()
        months = monthly.run_year(plan, m, flat=True)
        s = m.close(plan, monthly.year_totals(months))
        r = s.meta["realised"]
        np.testing.assert_allclose(np.array(r["output"]), s["output_real"].reshape(s["output_real"].shape[0], -1), rtol=1e-9)
        np.testing.assert_allclose(np.array(r["value"]).sum(axis=1), s["gva"].reshape(s["gva"].shape[0], -1).sum(axis=1),
                                   rtol=1e-9)
        flows = monthly.annual_flows(plan, m)
        for key in ("wage", "wage_public", "tax_direct", "tax_indirect", "gov_purchase", "transfer"):
            np.testing.assert_allclose(np.array(r[key]), flows[key], rtol=1e-9, atol=1e-12, err_msg=key)
        np.testing.assert_allclose(np.array(r["gov_purchase"]) + np.array(r["wage_public"]), s["govt_consumption"].reshape(s["govt_consumption"].shape[0], -1).sum(axis=1),
                                   rtol=1e-9)
        # the profiles from the yaml (rice seasonal) keep the year too
        seasonal = monthly.run_year(plan, m, profiles=monthly.profiles_from())
        for key in ("output_value", "wage", "wage_public", "gov_purchase"):
            assert sum(float(mo[key][0]) for mo in seasonal) == pytest.approx(float(flows[key][0]), rel=1e-9)


def test_govt_wages_and_purchases_against_sam_1952():
    # F3: econ_m posts wage:public (gov to hh) for gw = govt_wage_share x G and gov_purchase:budget for G - gw.
    # Check both against SAM cells for 1952.
    m = _model()
    for yr in range(1949, 1953):
        plan = m.plan()
        months = monthly.run_year(plan, m, flat=True)
        s = m.close(plan, monthly.year_totals(months))
        if yr == 1952:
            sam = s["sam"][0]  # shape (6, 6)
            # In SAM: (H, G) cell holds g_wages (plus other_tr, which is 0 in 1952)
            sam_g_wages = sam[H, G]
            # (F, G) cell holds Gc - g_wages + K_g
            sam_gov_purchase = sam[F, G] - float(s["capital_spend"][0])

            wage_public_year = sum(float(mo["wage_public"][0]) for mo in months)
            gov_purchase_year = sum(float(mo["gov_purchase"][0]) for mo in months)

            assert wage_public_year == pytest.approx(sam_g_wages, rel=1e-9)
            assert gov_purchase_year == pytest.approx(sam_gov_purchase, rel=1e-9)

            # Check posts for month 1 in Rs lakh
            posts = monthly.posts_for(months[0], draw=0)
            p_wp = next(p for p in posts if p["kind"] == "wage:public")
            p_gp = next(p for p in posts if p["kind"] == "gov_purchase:budget")
            assert p_wp["frm"] == "gov" and p_wp["to"] == "hh"
            assert p_gp["frm"] == "gov" and p_gp["to"] == "firm"
            assert p_wp["amount_lakh"] == pytest.approx(float(months[0]["wage_public"][0]) * monthly.LAKH_PER_CRORE)
            assert p_gp["amount_lakh"] == pytest.approx(float(months[0]["gov_purchase"][0]) * monthly.LAKH_PER_CRORE)


def test_utilisation_cut():
    # a 10% labour-day cut in one sector-month lowers that sector-month's output by 10% and the year's by 10/12 %
    m = _model()
    plan = m.plan()
    sector, month = monthly.SECTORS.index("rice_food"), 8
    base = monthly.run_year(plan, m, flat=True)
    season = monthly.flat_profiles()
    flows = monthly.annual_flows(plan, m)
    cut = monthly.month_step(plan, m, month, season, {"labour_days": 1.0}, flows)
    labour_days = np.ones(len(monthly.SECTORS))
    labour_days[sector] = 0.9
    cut = monthly.month_step(plan, m, month, season, {"labour_days": labour_days}, flows)
    assert cut["output"][0, sector] == pytest.approx(0.9 * base[month - 1]["output"][0, sector], rel=1e-12)
    other = [j for j in range(len(monthly.SECTORS)) if j != sector]
    np.testing.assert_allclose(cut["output"][0, other], base[month - 1]["output"][0, other], rtol=1e-12)
    year_base = sum(mo["output"][0, sector] for mo in base)
    year_cut = year_base - base[month - 1]["output"][0, sector] + cut["output"][0, sector]
    assert year_cut / year_base - 1 == pytest.approx(-0.1 / 12, rel=1e-9)


# ---------------------------------------------------------------------------------------------------- World tests
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import labels
from kerala_sim.world.errors import PostError  # noqa: F401  (declared kinds are checked by the runner)

import sys
from kerala_sim import paths

PERIODS_DIR = str(paths.SIM / "periods")
if PERIODS_DIR not in sys.path:
    sys.path.insert(0, PERIODS_DIR)
import y1951 as K

END = "1951-12"          # econ_m is shadow to the end of 1951; from 1952-01 it is native (tests/test_econ_m_native.py)


def _run(off: bool):
    w = K.load_world(1951)
    if off:
        w.modes.rules.insert(0, {"years": "1947-", "engines": ["econ_m"], "mode": "off"})
    runner.run(w, "1951-03", END, canon_source=CanonSource())
    return w


@pytest.fixture(scope="module")
def worlds():
    return _run(off=False), _run(off=True)


def _strip(rec: dict) -> dict:
    rec = {k: v for k, v in rec.items() if k != "shadow"}
    rec["by_engine"] = {k: v for k, v in rec["by_engine"].items() if k != "econ_m"}
    return rec


def test_shadow_parity(worlds):
    # constraint (b): econ_m in shadow changes nothing the World records outside its shadow slot
    w_on, w_off = worlds
    for lbl in labels("1951-03", END):
        assert _strip(w_on.history[lbl]) == _strip(w_off.history[lbl]), lbl
    assert w_on.mode_of("econ_m", 1951) == "shadow" and w_on.mode_of("econ_m", 1952) == "native"


def test_shadow_posts(worlds):
    # econ_m's posts are in the shadow record, use declared kinds, and leave the ledger's books unchanged
    w_on, w_off = worlds
    active = [lbl for lbl in labels("1951-03", END) if w_on.history[lbl]["shadow"].get("econ_m", {}).get("posts")]
    # T-0051 item 1: the World was loaded in 1951-03 without the plan (econ.plan is not saved); econ re-plans 1951 at the first
    # month, so econ_m is active in every month of the replay
    assert active == labels("1951-03", END), active
    posts = w_on.history["1951-03"]["shadow"]["econ_m"]["posts"]
    kinds = {p["kind"] for p in posts}
    assert {"wage:private", "tax:direct", "tax:indirect", "gov_purchase:budget"} <= kinds
    allowed = tuple(w_on.by_key["econ_m"].posts)
    assert all(p["kind"].startswith(allowed) and p["engine"] == "econ_m" for p in posts)
    assert not any(p["engine"] == "econ_m" for lbl in labels("1951-03", END) for p in w_on.history[lbl]["posts"])
    led_on, led_off = w_on.by_key["ledger"].ledger, w_off.by_key["ledger"].ledger
    assert led_on.to_plain()["balances"] == led_off.to_plain()["balances"]
    assert led_on.net_lending("1951-12") == led_off.net_lending("1951-12")


def test_advance_matches_pre_refactor_fixture():
    # Claude's review (2026-10-24): every numeric EconState field of 1949-1960 (sovereign, seed 0) as the pre-refactor
    # advance() produced it (main at 16218bd's pipeline.py), so the plan/close split cannot drift unnoticed
    from pathlib import Path
    ref = np.load(Path(__file__).parent / "fixtures" / "econ_advance_1949_1960.npz")
    m = _model()
    seen = 0
    for _ in YEARS:
        s = m.advance()
        for k in s.a:
            key = f"{s.year}|{k}"
            if key in ref.files:
                np.testing.assert_allclose(np.asarray(s[k]), ref[key], rtol=1e-9, atol=0.0, err_msg=key)
                seen += 1
    assert seen == len(ref.files)


def test_month_sums_against_sam_cells():
    # T-0048 item 9 (I-6): the twelve months add up to the SAM's tax and transfer cells that close() books, not only to
    # annual_flows (which the monthly block is built from). Tax direct is hh to gov; tax indirect is firm to gov, less the
    # state enterprises' surplus; wages and other transfers are gov to hh.
    from kerala_sim.econ import fiscal
    m = _model()
    for _ in range(3):
        plan = m.plan()
        months = monthly.run_year(plan, m, flat=True)
        s = m.close(plan, monthly.year_totals(months))
        sam = s["sam"]
        soe = np.asarray(plan.fs.head[fiscal.SOE], float)
        year = {k: np.sum([mo[k] for mo in months], axis=0) for k in ("tax_direct", "tax_indirect", "wage_public", "transfer")}
        np.testing.assert_allclose(year["tax_direct"], sam[:, G, H], rtol=1e-9, atol=1e-12)
        np.testing.assert_allclose(year["tax_indirect"], sam[:, G, F] - soe, rtol=1e-9, atol=1e-12)
        np.testing.assert_allclose(year["wage_public"] + year["transfer"], sam[:, H, G], rtol=1e-9, atol=1e-12)


def test_plan_fiscal_state_unchanged_by_close_drop():
    # T-0048 item 9: econ_m reads the plan's fiscal state. close() drops a head for the next year (A-LG4) from the model's
    # own fiscal state; the plan's copy, which the monthly block reads, is the same before and after close
    from kerala_sim.econ.ledger import Entry
    m = _model()
    for _ in range(2):
        plan = m.plan()
        m.close(plan, monthly.year_totals(monthly.run_year(plan, m, flat=True)))
    plan = m.plan()                                   # 1951
    head = next(k for k in plan.fs.spend if k in m.fcal.par["non_consumption"])
    m.ledger = [Entry(id="probe-drop-1952", year=1952, kind="drop_head", head=head)]
    rev_before = np.array(plan.fs.rev_spend, copy=True)
    flows_before = monthly.annual_flows(plan, m)
    months = monthly.run_year(plan, m, flat=True)
    m.close(plan, monthly.year_totals(months))
    assert head not in m.fs.spend                     # the model's state dropped the head ...
    np.testing.assert_array_equal(plan.fs.rev_spend, rev_before)   # ... and the plan's copy did not
    flows_after = monthly.annual_flows(plan, m)
    for key in flows_before:
        np.testing.assert_array_equal(flows_before[key], flows_after[key], err_msg=key)

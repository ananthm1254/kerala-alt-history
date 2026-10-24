"""T-0045: Model.advance = plan + twelve months + close; the monthly block econ_m (D2-ledger.md section 6)."""
from __future__ import annotations

import numpy as np
import pytest

from kerala_sim.econ import monthly
from kerala_sim.econ.pipeline import Model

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
    # and the single-step year itself is the pre-refactor figure (taken from the old advance(), 2026-10-24)
    assert float(sa["sam"].sum()) == pytest.approx(1501.0370007100162, rel=1e-9)
    assert float(sa["revenue"].sum()) == pytest.approx(31.581473157529114, rel=1e-9)
    assert float(sa["reserves"].sum()) == pytest.approx(27.224274544886757, rel=1e-9)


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
        for key in ("wage", "tax_direct", "tax_indirect", "gov_purchase", "transfer"):
            np.testing.assert_allclose(np.array(r[key]), flows[key], rtol=1e-9, atol=1e-12, err_msg=key)
        np.testing.assert_allclose(np.array(r["gov_purchase"]), s["govt_consumption"].reshape(s["govt_consumption"].shape[0], -1).sum(axis=1),
                                   rtol=1e-9)
        # the profiles from the yaml (rice seasonal) keep the year too
        seasonal = monthly.run_year(plan, m, profiles=monthly.profiles_from())
        for key in ("output_value", "wage", "gov_purchase"):
            assert sum(float(mo[key][0]) for mo in seasonal) == pytest.approx(float(flows[key][0]), rel=1e-9)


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

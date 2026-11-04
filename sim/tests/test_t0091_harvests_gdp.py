"""T-0091 (A-EC-G5): the year's realised farm output scales the crop sectors in the annual accounts.

`realised` holds `econ.monthly.year_totals` of the months econ_m posted: per sector `output` (D, S, real output in the
plan's units) and `value` (D, S, Rs crore), plus the flows and `months` (how many months the sums cover). From model year
`realised_from` (9999 in the standalone model, 1956 in the World) `Model.close` multiplies the plan's Y of rice_food,
cashew and coconut_coir by realised output / planned output before the accounts are assembled; Yn, the demand residual C
and yrel move with the crop value added.
"""
from __future__ import annotations

import numpy as np
import pytest

from kerala_sim.econ import monthly, pipeline
from kerala_sim.econ.pipeline import IX, Model

CROPS = ("rice_food", "cashew", "coconut_coir")
J = IX["rice_food"]


def _pair(upto: int):
    """Two models of the same seed and state at year `upto` (both advanced the same way)."""
    a, b = Model.new(mode="sovereign", seed=0), Model.new(mode="sovereign", seed=0)
    while a.core.year < upto:
        a.advance()
        b.advance()
    return a, b


def _year(m: Model):
    """plan + twelve flat months + close, the way advance() does it."""
    plan = m.plan()
    return plan, monthly.year_totals(monthly.run_year(plan, m, flat=True))


def _growth(prev, state) -> float:
    return float(pipeline.annual({prev.year: prev, state.year: state})["real_growth_pct"].iloc[-1])


def test_default_realised_from_keeps_todays_year():
    # A-EC-G5: with the standalone default (9999) a realised dict changes nothing: the annual state is today's, field by
    # field to 1e-9, even with the crop sectors 10% above plan
    c, t = _pair(1955)
    plan_c = c.plan()
    s_c = c.close(plan_c, monthly.year_totals(monthly.run_year(plan_c, c, flat=True)))
    plan_t, realised = _year(t)
    realised["output"][0][J] *= 1.1
    assert int(t.pp["realised_from"]) == 9999
    s_t = t.close(plan_t, realised)
    for k in s_c.a:
        np.testing.assert_allclose(s_c[k], s_t[k], rtol=1e-9, atol=0.0, err_msg=k)
    np.testing.assert_allclose(s_c["gdp"], s_t["gdp"], rtol=1e-9, atol=0.0)
    assert _growth(c.states[1954], s_c) == pytest.approx(_growth(t.states[1954], s_t), rel=1e-9)


def test_rice_harvest_moves_growth_by_the_sector_share():
    # A +10% rice_food harvest raises real growth by the rice sector's share of GDP x 10%, and GDP by the crop's value
    # added; the other sectors' volumes, TFP and capital do not move, and poverty falls with the higher income
    c, t = _pair(1955)
    plan_c = c.plan()
    s_c = c.close(plan_c, monthly.year_totals(monthly.run_year(plan_c, c, flat=True)))
    plan_t, realised = _year(t)
    Y_plan = float(plan_t.core.Y[0, J])
    realised["output"][0][J] *= 1.1
    t.pp["realised_from"] = plan_t.year
    s_t = t.close(plan_t, realised)
    # the level: the crop's extra value added, at the plan's prices
    d_gdp = float((plan_t.core.P[0, J] * 0.1 * Y_plan))
    assert float(s_t["gdp"][0] - s_c["gdp"][0]) == pytest.approx(d_gdp, rel=1e-12)
    np.testing.assert_allclose(s_t["gva"][:, 0, J] / s_c["gva"][:, 0, J], 1.1, rtol=1e-12)
    # the other sectors, TFP and capital are the plan's
    for k in ("output_real", "capacity", "capital", "tfp", "employment"):
        np.testing.assert_allclose(np.delete(s_t[k], J, axis=2), np.delete(s_c[k], J, axis=2), rtol=1e-12, err_msg=k)
    # real growth, chained on last year's prices (exact: the delta is last year's priced extra output over last year's GVA)
    prev = c.states[plan_t.year - 1]
    g_c, g_t = _growth(prev, s_c), _growth(prev, s_t)
    expected = 100.0 * float(prev["price"][0, J] * 0.1 * Y_plan) / float(prev["gva_nat"][0].sum())
    assert g_t - g_c == pytest.approx(expected, rel=1e-9)
    # ... which is the current year's rice share x 10% to within 5%: the share is at this year's GVA and prices, the
    # growth is deflated by last year's, and the income feedback moves C (not the other sectors' volumes)
    share = float(s_c["gva"][0, 0, J] / s_c["gva"][0, 0].sum())
    assert g_t - g_c == pytest.approx(100.0 * share * 0.1, rel=0.05)
    assert float(s_t["poverty"][0, 0]) < float(s_c["poverty"][0, 0])


def test_year_before_realised_from_is_unchanged():
    # A year before `realised_from` is the plan's, even with a realised dict in hand (the approved 1950-55 years)
    c, t = _pair(1955)
    plan_c = c.plan()
    s_c = c.close(plan_c, monthly.year_totals(monthly.run_year(plan_c, c, flat=True)))
    t.pp["realised_from"] = 1960
    plan_t, realised = _year(t)
    realised["output"][0][J] *= 1.1
    s_t = t.close(plan_t, realised)
    for k in s_c.a:
        np.testing.assert_allclose(s_c[k], s_t[k], rtol=1e-9, atol=0.0, err_msg=k)


def test_partial_year_is_not_scaled():
    # a World loaded inside a year posts only the months that follow; a part-year realised dict must not shrink the year
    c, t = _pair(1955)
    plan_c = c.plan()
    s_c = c.close(plan_c, monthly.year_totals(monthly.run_year(plan_c, c, flat=True)))
    plan_t, realised = _year(t)
    for j in range(len(monthly.SECTORS)):
        realised["output"][0][j] *= 0.5
    realised["months"] = 6
    t.pp["realised_from"] = plan_t.year
    s_t = t.close(plan_t, realised)
    for k in s_c.a:
        np.testing.assert_allclose(s_c[k], s_t[k], rtol=1e-9, atol=0.0, err_msg=k)


def test_world_sets_realised_from_1956():
    # the World's econ engine reads `realised_from` from world_adapters.yaml (1956); the standalone model keeps 9999
    from kerala_sim.world.engines.econ import EconAnnual
    eng = EconAnnual()
    eng._ensure_model(1949)
    assert int(eng.model.pp["realised_from"]) == 1956
    assert int(Model.new(mode="sovereign", seed=0).pp["realised_from"]) == 9999


def test_rebuilt_model_replays_the_realised_harvest(tmp_path):
    # A-EC-G5b: a World load rebuilds the econ model from 1948 with flat months; the stored crop ratios make the
    # replayed year the realised one, so next year's growth is measured from the harvest actually reaped
    from kerala_sim.world.engines.econ import EconAnnual
    store: dict = {}
    _, t = _pair(1954)
    t.crop_ratio, t.pp["realised_from"] = store, 1955
    plan_t, realised = _year(t)
    realised["output"][0][J] *= 1.1
    s_live = t.close(plan_t, realised)
    assert store[1955][0][0] == pytest.approx(1.1, rel=1e-12)
    eng = EconAnnual()
    eng.crop_ratio = store
    eng.save(tmp_path)
    eng2 = EconAnnual()
    eng2.load(tmp_path)
    r = Model.new(mode="sovereign", seed=0)
    r.crop_ratio, r.pp["realised_from"] = eng2.crop_ratio, 1955
    while r.core.year < 1955:
        r.advance()
    np.testing.assert_allclose(r.states[1955]["gdp"], s_live["gdp"], rtol=1e-12)

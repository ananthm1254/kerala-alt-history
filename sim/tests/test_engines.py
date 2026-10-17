"""Unit tests for the simulation framework. Run from sim/:  ../.venv/Scripts/python -m pytest tests -q"""
import numpy as np
import pytest

from kerala_sim import data, params, shocks
from kerala_sim.engines import climate, demography as dm, economy as ec, military as mil


def test_census_loads_and_is_sorted():
    c = data.census("travancore", "high")
    assert c.year.is_monotonic_increasing
    assert int(c[c.year == 1941].total.iloc[0]) == 6070018


def test_rainfall_1924_is_flood():
    s = climate.series([1924], np.random.default_rng(0))
    assert s.source.iloc[0] == "real" and bool(s.flood.iloc[0])


def test_climate_bootstrap_is_reproducible():
    a = climate.series(range(1757, 1800), np.random.default_rng(42))
    b = climate.series(range(1757, 1800), np.random.default_rng(42))
    assert a.equals(b)
    assert a.source.str.startswith("bootstrap").all()


def test_famine_years_draw_from_drought_pool():
    _, drought, _ = climate.pools()
    s = climate.series([1791, 1792, 1876], np.random.default_rng(1))
    assert all(int(x.split(":")[1]) in drought for x in s.source)


def test_demography_step_accounting():
    p = dm.DemogParams()
    d = dm.Division("travancore", {"hindu": 1e6, "christian": 1e5, "muslim": 5e4}, 0.0)
    before = d.total
    fl = dm.step(d, 1850, p, [])
    assert d.total == pytest.approx(before + fl["births"] - fl["deaths"])


def test_back_projection_inverts_projection():
    p = params.demography()
    d = dm.Division("x", {"hindu": 1e6, "christian": 0.0, "muslim": 0.0}, 0.0)
    q = dm.DemogParams(**{**p.__dict__, "f": (0.0, 0.0, 0.0), "conv_units": ()})
    dm.project({"x": d}, range(1800, 1850), q)
    back = dm.back_project(d.total, 1850, 1800, 0.0, q)
    assert back == pytest.approx(1e6, rel=1e-9)


def test_public_health_index_lowers_mortality():
    p = params.demography()
    assert p.cdr(1900, 1.0) < p.cdr(1900, 0.0)


def test_shock_apply_mult_and_add():
    s = [{"id": "a", "years": [1800], "engine": "demography", "target": "deaths_mult", "value": 2.0},
         {"id": "b", "years": {"from": 1800, "to": 1801}, "engine": "demography", "target": "excess_mortality",
          "op": "add", "value": 0.01, "divisions": ["malabar"]}]
    assert shocks.apply(1.0, s, "demography", "deaths_mult", 1800) == 2.0
    assert shocks.apply(0.0, s, "demography", "excess_mortality", 1801, "malabar") == 0.01
    assert shocks.apply(0.0, s, "demography", "excess_mortality", 1801, "cochin") == 0.0


def test_real_shocks_file_valid():
    s = shocks.load(["real"])
    assert {x["id"] for x in s} >= {"famine-1876-78", "influenza-1918"}


def test_military_symmetry():
    p = params.military()
    a = {"regular": 5000, "irregular": 20000}
    b = {"regular": 3000, "irregular": 0, "european_led": True}
    assert mil.p_win(a, b, p) + mil.p_win(b, a, p) == pytest.approx(1.0)


def test_fortification_helps_defender():
    p = params.military()
    a = {"regular": 10000}
    assert mil.p_win(a, {"regular": 5000, "fortified": True}, p) < mil.p_win(a, {"regular": 5000}, p)


def test_revenue_scales_with_population_and_prices():
    p = params.fiscal()
    assert ec.revenue(2e6, 1810, p) == pytest.approx(2 * ec.revenue(1e6, 1810, p))
    assert ec.revenue(1e6, 1810, p) == pytest.approx(p.rho * 1e6)


def test_rice_index_monotone_in_drought():
    assert ec.rice_output_index(-0.3) < ec.rice_output_index(-0.1) < ec.rice_output_index(0.0)
    assert ec.rice_output_index(0.6) < ec.rice_output_index(0.3)


def test_epidemic_shock_scales_with_phi():
    s = [{"id": "flu", "years": [1918], "engine": "demography", "target": "excess_mortality",
          "op": "add", "value": 0.08, "phi_scaling": 0.6}]
    p = dm.DemogParams()
    hi = dm.Division("a", {"hindu": 1e6, "christian": 0.0, "muslim": 0.0}, 1.0)
    lo = dm.Division("b", {"hindu": 1e6, "christian": 0.0, "muslim": 0.0}, 0.0)
    assert dm.step(hi, 1918, p, s)["cdr"] - p.cdr(1918, 1.0) == pytest.approx(0.08 * 0.4)
    assert dm.step(lo, 1918, p, s)["cdr"] - p.cdr(1918, 0.0) == pytest.approx(0.08)


def test_unrest_poisson_scales_with_tenure():
    import numpy as np
    import pandas as pd
    from kerala_sim.engines import unrest
    df = pd.DataFrame({"year": [1840] * 21, "participants": [10] * 21, "rebels_killed": [9] * 21, "victims_killed": [2] * 21})
    p = unrest.fit(df, reference={})
    assert abs(unrest.era_rate(p, 1840) - 1.0) < 1e-9
    rng = np.random.default_rng(0)
    n_full = sum(len(unrest.year_outbreaks(p, 1840, rng, 1.0)) for _ in range(2000))
    n_low = sum(len(unrest.year_outbreaks(p, 1840, rng, 0.3)) for _ in range(2000))
    assert 1800 < n_full < 2200 and 500 < n_low < 700

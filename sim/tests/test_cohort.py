from __future__ import annotations

import sys
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parent.parent
if str(SIM_DIR) not in sys.path:
    sys.path.insert(0, str(SIM_DIR))

import numpy as np
import pytest

from kerala_sim.world.kits.cohort import (
    A,
    Cohort,
    MonthOut,
    Rates,
    asfr_from_tfr,
    life_expectancy,
    mx_from_e0,
)
from backtests import bt_cohort


def test_identity_closes():
    """Random N (P=3, C=2), random rates, out and inn: the identity to 1e-9, 24 months."""
    rng = np.random.default_rng(42)
    P, C = 3, 2
    N0 = rng.uniform(500, 2000, (P, A, 2, C))
    c = Cohort(N0)

    rates = Rates(
        asfr=rng.uniform(0.01, 0.15, (P, 7, C)),
        mx=rng.uniform(0.001, 0.05, (P, A, 2, C)),
    )

    for m in range(24):
        N_before = c.N.copy()
        out_rate = rng.uniform(0.001, 0.01, (P, A, 2, C))
        inn = rng.uniform(1.0, 10.0, (P, A, 2, C))
        mo = c.step_month(rates, out_rate=out_rate, inn=inn)
        N_after = c.N.copy()

        expected = (
            N_before.sum()
            - mo.deaths.sum()
            + mo.births.sum()
            - mo.out.sum()
            + mo.inn.sum()
        )
        rel_diff = abs(N_after.sum() - expected) / expected
        assert rel_diff < 1e-9


def test_ageing_moves_everyone():
    """No deaths, births or migration: after 12 months the age-0 cohort sits in age 1
    (within 1e-12 of the original total of age 0 spread as the uniform rule implies)."""
    N0 = np.zeros((1, A, 2, 1), dtype=np.float64)
    init_pop = 1200.0
    N0[0, 0, :, 0] = init_pop / 2.0
    c = Cohort(N0)

    rates = Rates(
        asfr=np.zeros((1, 7, 1)),
        mx=np.zeros((1, A, 2, 1)),
    )

    for m in range(12):
        c.step_month(rates)

    # 1. Total population strictly conserved to within 1e-12
    assert abs(c.total() - init_pop) < 1e-12

    # 2. Mean age has advanced by exactly 1.0 year (sits in age 1 with uniform rule spread)
    ages = np.arange(A)[:, None, None]
    mean_age = np.sum(ages * c.N[0, :, :, :]) / c.total()
    assert abs(mean_age - 1.0) < 1e-12

    # 3. Spread: age 1 has the peak, age 0 and age 2 have expected dispersion from monthly 1/12 rule
    # (11/12)^12 ~ 0.352 remains in age 0; ~0.384 in age 1; ~0.192 in age 2
    assert c.N[0, 1, 0, 0] > 0.0
    assert c.N[0, 1, 1, 0] > 0.0


def test_zero_rates_stationary_total():
    """mx=0, asfr=0: total constant."""
    rng = np.random.default_rng(123)
    N0 = rng.uniform(10, 500, (2, A, 2, 3))
    c = Cohort(N0)
    init_tot = c.total()

    rates = Rates(
        asfr=np.zeros((2, 7, 3)),
        mx=np.zeros((2, A, 2, 3)),
    )

    for m in range(12):
        c.step_month(rates)

    assert c.total() == pytest.approx(init_tot, rel=1e-12)


def test_asfr_from_tfr():
    """5 * sum == tfr."""
    shape = np.array([0.05, 0.20, 0.25, 0.15, 0.10, 0.04, 0.01])
    tfr = 2.85
    asfr = asfr_from_tfr(tfr, shape)
    assert abs(5.0 * asfr.sum() - tfr) < 1e-12


def test_mx_from_e0():
    """life_expectancy(mx_from_e0(60, 0, std)) within 0.01 of 60."""
    # Synthetic standard mx schedule increasing with age
    std = 0.002 * np.exp(np.linspace(0.0, 4.0, A))
    mx_scaled = mx_from_e0(60.0, 0, std)
    achieved_e0 = life_expectancy(mx_scaled)
    assert abs(achieved_e0 - 60.0) <= 0.01


def test_broadcast_mults():
    """mort_mult of shape (P,1,1,1) works; place 0 with mult 2 has more deaths."""
    P = 2
    N0 = np.full((P, A, 2, 1), 1000.0, dtype=np.float64)
    c = Cohort(N0)

    rates = Rates(
        asfr=np.full((P, 7, 1), 0.05),
        mx=np.full((P, A, 2, 1), 0.01),
    )

    mort_mult = np.array([[[[2.0]]], [[[1.0]]]])  # shape (2, 1, 1, 1)
    mo = c.step_month(rates, mort_mult=mort_mult)

    assert mo.deaths.shape == (P, A, 2, 1)
    # Place 0 with multiplier 2.0 has strictly more deaths than place 1 with 1.0
    assert mo.deaths[0].sum() > mo.deaths[1].sum()


def test_plain_roundtrip():
    rng = np.random.default_rng(999)
    N0 = rng.uniform(0.0, 100.0, (2, A, 2, 2))
    c = Cohort(N0)
    d = c.to_plain()
    c2 = Cohort.from_plain(d)
    assert c == c2
    assert np.allclose(c.N, c2.N)


def test_backtest_runs():
    """bt_cohort.run(quick=True) (1951-1961 only) returns a dict with B1/B2 keys."""
    res = bt_cohort.run(quick=True)
    assert isinstance(res, dict)
    assert "B1" in res
    assert "B2" in res
    assert "summary" in res

"""T-0054 item 1: the disease kit (kits/disease.py), pure functions on arrays."""
import numpy as np
import pytest

from kerala_sim.world.kits import disease as dk

B = 5
CFR = np.array([0.3, 0.2, 0.2, 0.25, 0.35])


def _focus(n=6000.0, e0=3.0):
    S = np.full((1, B), n / B)
    E = np.zeros((1, B)); E[0, 2] = e0; S[0, 2] -= e0
    return S, E, np.zeros((1, B)), np.zeros((1, B))


def _run(beta, months=12, **kw):
    S, E, I, R = _focus()
    cases = deaths = 0.0
    for _ in range(months):
        S, E, I, R, c, d = dk.seir_step(S, E, I, R, np.array([beta]), 15.0, 6.0, CFR, pop0=np.array([6000.0]), **kw)
        cases += c.sum(); deaths += d.sum()
    return S, E, I, R, cases, deaths


def test_seir_conserves_people():
    S, E, I, R, cases, deaths = _run(1.35 * 6.0)
    assert S.sum() + E.sum() + I.sum() + R.sum() + deaths == pytest.approx(6000.0, rel=1e-9)   # the 3 seeds came out of S
    assert deaths > 0 and cases >= deaths


def test_seir_final_size_follows_r0():
    # R0 below 1: the focus dies out small; above 1 it grows to the final size 1 - exp(-R0 z)
    small = _run(0.8 * 6.0)[4]
    big = _run(1.5 * 6.0)[4]
    assert small < 30 and big > 1500
    z = 0.583                                           # z = 1 - exp(-1.5 z)
    assert big / 6000.0 == pytest.approx(z, abs=0.03)


def test_seir_deaths_are_cfr_of_the_recovered_flow():
    S, E, I, R, cases, deaths = _run(1.5 * 6.0)
    assert deaths == pytest.approx(cases * float((CFR * np.array([1, 1, 1, 1, 1])).mean()), rel=0.06)


def test_imports_move_susceptibles_to_exposed():
    S, E, I, R = (np.full((2, B), 10.0), np.zeros((2, B)), np.zeros((2, B)), np.zeros((2, B)))
    imp = np.zeros((2, B)); imp[1, 2] = 4.0
    S2, E2, *_ = dk.seir_step(S, E, I, R, np.array([0.0, 0.0]), 15.0, 6.0, CFR, imp, substeps=1)
    assert S2[1, 2] == pytest.approx(6.0) and E2[1, 2] + 0 <= 4.0 and S2[0].sum() == pytest.approx(50.0)


def test_beta_is_seasonal_and_follows_rain_and_sanitation():
    base = dk.beta_for(1.35, 6.0)
    assert dk.beta_for(1.35, 6.0, season=1.5) == pytest.approx(1.5 * base)
    wet = dk.beta_for(1.35, 6.0, rain=dk.rain_mult(1.3, 0.5))
    assert wet > base                                                              # C04
    assert dk.beta_for(1.35, 6.0, sanitation=0.2, sanitation_effect=1.0) < base    # U04, first part
    assert dk.rain_mult(100.0, 0.5) == 2.0 and dk.rain_mult(0.0, 0.5) == 0.5       # bounded


def test_vaccination_lowers_the_susceptible_pool():
    S0, R0 = dk.seed_focus(6000.0, np.ones(B), 0.0, 0.95)
    S1, R1 = dk.seed_focus(6000.0, np.ones(B), 0.65, 0.95)
    assert S0.sum() == pytest.approx(6000.0) and S1.sum() == pytest.approx(6000.0 * (1 - 0.65 * 0.95))
    assert S1.sum() + R1.sum() == pytest.approx(6000.0)


def test_malaria_relaxes_to_the_spray_level():
    r = np.ones(4)
    eq = dk.malaria_eq(np.ones(4), 0.9, np.array([1.0, 1.0, 0.0, 0.5]))
    assert eq == pytest.approx([0.1, 0.1, 1.0, 0.55])
    for _ in range(60):
        r = dk.malaria_step(r, eq, 6.0)
    assert r == pytest.approx(eq, rel=1e-3)
    assert dk.malaria_step(np.ones(4), eq, 6.0)[0] == pytest.approx(1 - (1 - np.exp(-1 / 6)) * 0.9)


def test_malaria_mult_is_one_at_the_status_quo_and_follows_prevalence():
    r0 = np.array([0.1, 0.1, 0.1, 1.0])
    om = dk.malaria_weights(np.array([0.3, 0.14, 0.12, 0.10, 0.08]), np.array([0.1, 0.05, 0.12, 0.03]), r0)
    assert dk.malaria_mult(om, r0, r0) == pytest.approx(np.ones((4, 5)))
    up = dk.malaria_mult(om, 2 * r0, r0)
    assert (up > 1).all() and up[2, 0] == pytest.approx(1 + om[2, 0])              # doubled prevalence adds omega
    assert (dk.malaria_mult(om, 0 * r0, r0) < 1).all()                              # no malaria removes its deaths


def test_other_causes_fall_with_capacity_and_the_cdr_cut():
    cap = np.array([0.8, 0.8, 0.3, 0.3])
    assert dk.other_mult(0.0, 17.8, cap, cap, 0.15) == pytest.approx(np.ones(4))
    assert dk.other_mult(0.89, 17.8, cap, cap, 0.15) == pytest.approx(np.full(4, 0.95))        # a 5% cut
    assert (dk.other_mult(0.0, 17.8, cap * 1.5, cap, 0.15) < 1).all()


def test_epidemic_mult_and_the_combination():
    ep = dk.epidemic_mult(np.zeros((4, B)), np.full((4, B), 1e6), np.full((4, B), 0.02))
    assert ep == pytest.approx(np.ones((4, B)))
    d = np.zeros((4, B)); d[1, 0] = 100.0                                          # 100 deaths in a month among 100,000 infants
    ep = dk.epidemic_mult(d, np.full((4, B), 1e5), np.full((4, B), 0.05))
    assert ep[1, 0] == pytest.approx(1 + (100 * 12 / 1e5) / 0.05)
    out = dk.mort_mult(np.full((4, B), 1.1), np.full(4, 0.9), np.full((4, B), 1.2))
    assert out == pytest.approx(np.full((4, B), 1.1 * 0.9 * 1.2))
    ages = dk.expand_bands(out, [[0, 5], [5, 15], [15, 45], [45, 60], [60, 101]])
    assert ages.shape == (4, 101) and ages[2, 100] == pytest.approx(1.188)


def test_solve_beta_mult_reaches_a_target_and_flags_one_out_of_reach():
    f = lambda m: 1000.0 * m * m
    m, ok = dk.solve_beta_mult(f, 400.0, (0.5, 3.0))
    assert ok and m == pytest.approx(np.sqrt(0.4), rel=1e-6)
    m, ok = dk.solve_beta_mult(f, 1e7, (0.5, 3.0))
    assert not ok and m == 3.0
    m, ok = dk.solve_beta_mult(f, 1.0, (0.5, 3.0))
    assert not ok and m == 0.5

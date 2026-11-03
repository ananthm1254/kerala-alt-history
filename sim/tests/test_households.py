"""Household cells v2 (T-0083/T-0084, D13): the LES kit, the econ 15-cell view, the invariants HH-1..3 over a 1952 replay, shadow == off for the approved
years, and the native hand-over to politics in early 1954."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from kerala_sim.econ import households as eh
from kerala_sim.world import runner, steer
from kerala_sim.world.engines import households as hh
from kerala_sim.world.kits import les
from kerala_sim.world.runner import CanonSource


def _run(year, first=None, last=None, off=False):
    st = steer.load(year)
    w = steer.load_world(st)
    w.run_id = "world-run"
    if off:
        w.modes = w.modes.with_override(["households"], "1947-", "off")
    runner.run(w, first or steer.first_label(w), last or steer.default_end(st), canon_source=CanonSource())
    return w


def test_les_moments_match_monte_carlo():
    rng = np.random.default_rng(1)
    y, sg, s = 20.0, 0.5, 8.0
    x = np.exp(les.mu_of(y, sg) + sg * rng.standard_normal(2_000_000))
    F, below, above, short = les.floor_moments(s, y, sg)
    assert abs(F - (x < s).mean()) < 2e-3
    assert abs(below - (x * (x < s)).mean()) < 0.02
    assert abs(above - np.maximum(x - s, 0).mean()) < 0.03
    assert abs(short - np.maximum(s - x, 0).mean()) < 0.02


def test_les_split_conserves_income():
    y, sg, s, beta = np.array([5.0, 20.0]), np.array([0.5, 0.5]), 8.0, np.array([0.9, 0.9])
    sp = les.les_split(s, y, sg, beta, np.array([0.0, 0.0]))
    assert sp["unmet"][0] > 0 and sp["unmet"][1] >= 0
    sp2 = les.les_split(s, y, sg, beta, np.array([1e9, 1e9]))
    assert np.allclose(sp2["unmet"], 0.0)
    assert np.all(sp2["draw"] <= sp2["short"] + 1e-12)


def test_flat_inputs_reproduce_econs_15_cells_to_1e9():
    eng = hh.Households()
    D, U, C, K = eng.D, eng.U, eng.C, eng.K
    sigma = 0.55
    comm = np.array([0.2, 0.25, 0.15, 0.22, 0.18])                      # savarna, avarna, dalit, christian, muslim
    n = np.tile(np.repeat(comm, K) / K, D * U) * 1e6
    y = np.full(n.shape, 20.0)
    sg = np.full(n.shape, sigma)
    income = y * n / 1e5
    cidx = np.tile(np.repeat(np.arange(C), K), D * U)
    got = eng._econ_view(n, y, sg, income, cidx)
    q = np.array([float(eh._phi(eh._Z[i + 1] - sigma) - eh._phi(eh._Z[i] - sigma)) for i in range(5)])
    cell = np.array([comm[:3].sum(), comm[3], comm[4]])
    want = income.sum() * q[:, None] * cell[None, :]
    assert np.abs(got - want).max() < 1e-9 * income.sum()


def test_invariants_hold_over_a_year_of_shadow_replay():
    w = _run(1953, "1953-01", "1953-12")
    rows = [r["shadow"]["households"]["indicators"] for r in w.history.values()]
    assert len(rows) == 12
    for r in rows:
        assert r["hh_check_1"] < 1e-6 and r["hh_check_2"] < 1e-6 and r["hh_check_3"] < 1e-6
        assert 0.9 < r["hh_kappa"] < 1.2
    month = w.shadow["households"]["month"]
    assert month["checks"]["kappa_clipped"] is False and not month["checks"]["overdraft_lakh"]
    assert sum(w.shadow["households"]["econ_view"][q][c] for q in range(5) for c in range(3)) == pytest.approx(month["income_lakh"], rel=1e-9)


@pytest.mark.parametrize("year", [1952, 1953])
def test_shadow_years_equal_the_engine_off(year):
    """Shadow writes records nothing reads: the whole history of the approved years is the same with the engine off."""
    import copy
    from test_parity_1951 import normalise
    a, b = (normalise(_run(year, off=o).history, "x") for o in (True, False))
    for r in a.values():
        r["by_engine"].pop("households", None)
    for r in b.values():
        r["by_engine"].pop("households", None)
    assert a == b


def test_native_1954_hands_over_to_politics():
    w = _run(1954, "1954-01", "1954-03")
    pol = w.by_key["politics"]
    assert getattr(pol, "_hh_applied", None) is not None            # D-HH-4: the class shares were applied
    ind = w.history["1954-03"]["indicators"]
    assert ind["hh_check_1"] < 1e-6 and ind["hh_check_2"] < 1e-6 and ind["hh_check_3"] < 1e-6
    W = pol.pw.E.W
    assert np.isfinite(W).all() and (W >= 0).all()

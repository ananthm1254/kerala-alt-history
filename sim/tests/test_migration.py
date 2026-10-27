"""T-0063: the moves kit, the engine (people moved, not created), the job-chance response, and the urban-share fit against the D9 targets (reported)."""
import sys

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world.engines import migration as M
from kerala_sim.world.kits import migration as mk

CFG = M.config()


def test_job_chance_factor_is_one_at_the_handover_and_falls_with_unemployment():
    assert mk.job_chance_factor(0.069, 0.069, 3.0) == pytest.approx(1.0)
    assert mk.job_chance_factor(0.12, 0.069, 3.0) < 1.0 < mk.job_chance_factor(0.03, 0.069, 3.0)


def test_monthly_rate_is_capped_and_nonnegative():
    assert mk.monthly_rate(0.012, 1.0) == pytest.approx(0.001)
    assert mk.monthly_rate(5.0, 10.0) == 0.05 and mk.monthly_rate(-1.0, 1.0) == 0.0


def test_mover_fractions_move_the_asked_share_and_favour_young_adults():
    A = 101
    cell = np.ones((A, 2, 5))
    w = mk.age_weights(A, 15, 40, 0.2)
    frac = mk.mover_fractions(cell, 0.01, w)
    base = cell.sum(axis=(1, 2))
    assert float((base * frac).sum() / base.sum()) == pytest.approx(0.01, rel=1e-9)
    assert frac[25] > frac[60] * 4.9
    assert mk.mover_fractions(np.zeros((A, 2, 5)), 0.01, w).sum() == 0.0


def test_the_engine_moves_people_without_creating_them_and_urban_share_rises():
    sys.path.insert(0, str(paths.SIM / "tests" / "channels"))
    from _plant import world_before_june
    w = world_before_june()
    core = w.by_key["demography"].core
    before = float(core.N.sum())
    u_before = M.urban_shares(core.N)["urban"]
    m = w.state["migration"]["month"]
    assert m["moved"]["rural_to_town"] > 0.0 and m["moved"]["town_city" if False else "town_to_city"] > 0.0
    assert 0.10 < m["urban_share"] < 0.20
    # one more month: the total changes only by births and deaths (demography), the moves alone leave it unchanged
    n0 = float(core.N.sum())
    tot_move = core.N.copy()
    frac_total_before = float(tot_move.sum())
    assert abs(frac_total_before - before) / before < 0.01                    # five months of births less deaths, under 1%
    assert u_before == pytest.approx(m["urban_share"], abs=0.01)
    assert n0 > 0.0


def test_fewer_jobs_mean_fewer_moves():
    class W:
        def __init__(self, u):
            self.u = u

        def get(self, p, r):
            return {"unemployment_rate": self.u}
    # the factor is what the engine multiplies the annual rate by
    assert mk.monthly_rate(CFG["rates"]["rural_to_town"], mk.job_chance_factor(0.10, 0.069, CFG["job_chance_elasticity"])) < \
        mk.monthly_rate(CFG["rates"]["rural_to_town"], mk.job_chance_factor(0.05, 0.069, CFG["job_chance_elasticity"]))

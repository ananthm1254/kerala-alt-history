"""Domain 3b: the legacy cohort kernel steps population; 1962-66 within 0.5 percent of v3trial-legacy (demog_pop_m, December)."""
import json
from pathlib import Path

import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

LEG = Path(__file__).resolve().parents[1] / "core_v3_out" / "v3trial-legacy.json"
LEGACY_DEC_M = {1962: 23.3568, 1963: 23.8236, 1964: 24.2904, 1965: 24.7577, 1966: 25.2245}      # v3trial-legacy demog_pop_m, December


@pytest.fixture(scope="module")
def run():
    lv = Levers.load()
    for k in ("health.fp_index", "health.campaign"):                                    # V3-206: the legacy population is the flat 1961 levels; the real family-planning path is the default now
        lv.t[k]["changes"] = []
    sim = build(levers=lv)
    return sim, sim.run(60)


def test_population_within_half_a_percent_each_year(run):
    _, h = run
    for y, ref in LEGACY_DEC_M.items():
        pop = h[(y - 1962) * 12 + 11]["pop"] / 1e6
        assert abs(pop / ref - 1.0) < 0.005, (y, pop, ref)


def test_cells_follow_the_kernel(run):
    sim, h = run
    assert abs(sim.state.cells.persons.sum() / sim.state.pop.n.sum() - 1.0) < 1e-9
    assert abs(sim.state.pop.n.sum() / sim.demography.core.N.sum() - 1.0) < 1e-9


def test_determinism():
    a, b = build().run(14), build().run(14)
    assert [r["pop"] for r in a] == [r["pop"] for r in b]

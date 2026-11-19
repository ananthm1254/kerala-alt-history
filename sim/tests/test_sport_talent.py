"""K9 sport talent (sim/design/D41 section 3C): the opening P(medal), talent rising with income, the Games calendar, the championship
link's opening, and that the engine never draws on the World's generator."""
import copy

import numpy as np

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import sport_talent as sg


class FakeWorld:
    def __init__(self, gdp=700.0):
        self.by_key, self.lag, self.out = {}, {}, {}
        self.state = {"population.total": 1.6e7, "~econ.year": {"gdp_crore": gdp, "cpi": 1.0}, "~society.literacy": 0.47,
                      "health.mort_mult": np.ones((4, 5))}

    def get(self, key, who):
        if key not in self.state:
            raise KeyError(key)
        return self.state[key]

    def put(self, key, value, who):
        self.out.setdefault(key, []).append(value)


def _run(e, w, y, m, g=None):
    orig = sg.par
    p = copy.deepcopy(sg.base())
    sg.par = lambda world, label: p
    try:
        e.step(w, Tick(year=y, month=m), [], g or np.random.default_rng(1))
    finally:
        sg.par = orig


def test_calendar_finds_rome_1960():
    assert any(g == "olympics_summer" for g, _ in sg.games_in(1960, 8))


def test_opening_p_medal_is_the_lever():
    e, w = sg.SportTalent(), FakeWorld()
    _run(e, w, 1959, 1)
    assert e.st["T"] == e.st["T0"]
    assert all(v == 0.0 for v in w.out["sport_talent.year"][0]["championship_elo_delta"].values())


def test_talent_rises_with_income_and_never_uses_world_rng():
    e = sg.SportTalent()
    _run(e, FakeWorld(), 1959, 1)
    g = np.random.default_rng(3)
    s0 = copy.deepcopy(g.bit_generator.state)
    w = FakeWorld(gdp=1400.0)
    _run(e, w, 1960, 1, g)
    _run(e, w, 1960, 8, g)
    assert w.out["sport_talent.month"][-1]["rating_delta"]["athletics"] > 0
    assert g.bit_generator.state == s0
    assert w.out["sport_talent.month"][-1]["games"]

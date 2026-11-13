"""T-0114 (1956 decision 4): from 1957-01 a dead member's seat leaves its party's count and the house size
(A-LG-D3), and a Speaker made a minister leaves the chair with a drawn successor (A-LG-D4). Off before the switch."""
import numpy as np
import pytest

from kerala_sim.legislature import Legislature
from kerala_sim.legislature.house import House
from kerala_sim.paths import RUNS, STATE
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.legislature import LegislatureMonthly

STATE_DIR = RUNS / "pol-1946-backfill-s1946"
pytestmark = pytest.mark.skipif(not (STATE_DIR / "state.json").exists(), reason="run the 1946 back-fill first")


@pytest.fixture(scope="module")
def pw():
    return PoliticalWorld.load(STATE_DIR, STATE / "politicians.csv")


def leg_of(pw):
    return Legislature.from_politics(pw, run_id="t0114", rng=np.random.default_rng(1))


def test_vacant_seat_counts_only_with_the_rule(pw):
    h = leg_of(pw).house
    g0, n0 = h.gov_seats(), h.size()
    mb = next(m for m in h.members if m.party in h.gov and not m.speaker)
    mb.dead = True
    assert h.gov_seats() == g0 and h.size() == n0 == 160          # before 1957: the seat keeps its party
    assert "vacancy_rule" not in h.to_dict()                        # saved Worlds before the switch compare equal
    h.set_vacancy_rule(True)
    assert h.gov_seats() == g0 - 1 and h.size() == 159
    assert h.parties[mb.party]["seats"] == h.seats()[mb.party]
    h2 = House.from_dict(h.to_dict())
    assert h2.vacancy_rule and h2.size() == 159


def test_speaker_made_minister_leaves_the_chair_from_1957(pw):
    eng = LegislatureMonthly()
    eng.leg = leg_of(pw)
    h = eng.leg.house
    sp = next(m for m in h.members if m.speaker)
    sp.minister = "Law"
    assert eng._vacancies(None, Tick(1956, 12), np.random.default_rng(0), None) == []
    assert h.speaker_pid == sp.pid                                  # off before the switch
    ev = eng._vacancies(None, Tick(1957, 1), np.random.default_rng(0), None)
    new = next(m for m in h.members if m.speaker)
    assert new.pid != sp.pid and new.party in h.gov and not new.minister and h.speaker_pid == new.pid
    assert sum(m.speaker for m in h.members) == 1
    assert any(e["section"] == "draws" and "A-LG-D4" in e["text"] for e in ev)
    assert h.vacancy_rule
    assert eng._vacancies(None, Tick(1957, 2), np.random.default_rng(0), None) == []   # settled: no second draw

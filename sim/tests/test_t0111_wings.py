"""T-0111 step 4: wings, wing tension in the split hazard, the breakaway wing."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import wings
from kerala_sim.politics.world import PoliticalWorld

STATE = paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "world_approved" / "politics"
pytestmark = pytest.mark.skipif(not (STATE / "state.json").is_file(), reason="the approved 1955 politics state is not on disk")


@pytest.fixture
def pw():
    w = PoliticalWorld.load(STATE)
    wings.seed_wings(w, "1956-01")
    w.year = 1956.0
    return w


class Rng:
    def random(self):
        return 0.0


def test_tension_and_gate(pw):
    ksc = pw.party("kerala_state_congress")
    assert wings.tension(pw, ksc) > 0 and wings.tension(pw, pw.party("communist_party")) == 0
    h = wings.hazard(pw, ksc)
    assert h > 0
    pw.year = 1955.0
    assert wings.hazard(pw, ksc) == 0.0                                   # nothing before 1956


def test_bump_after_defeat_or_leader_loss(pw):
    ksc = pw.party("kerala_state_congress")
    h0 = wings.hazard(pw, ksc)
    pw.note_bump("kerala_state_congress")
    assert abs(wings.hazard(pw, ksc) - h0 * (1 + wings.cfg()["bump_mult"])) < 1e-12
    pw.year = 1957.5                                                       # more than a year later
    assert abs(wings.hazard(pw, ksc) - h0) < 1e-12


def test_split_names_the_breakaway_wing(pw):
    assert wings.breakaway(pw.party("kerala_state_congress")) == "socialist"
    pw._adapt_and_hazards(1.0, Rng())
    sp = [p for p in pw.proposals if p["kind"] == "party_split" and p["shock"]["party"] == "kerala_state_congress"]
    assert sp and sp[0]["shock"]["wing"] == "socialist" and "socialist wing" in sp[0]["text"]


def test_no_wing_term_before_1956():
    w = PoliticalWorld.load(STATE)
    w.year = 1955.0
    w._adapt_and_hazards(1.0, Rng())
    assert all("wing" not in p["shock"] for p in w.proposals if p["kind"] == "party_split")


def test_wing_bump_round_trips(pw, tmp_path):
    pw.note_bump("kerala_state_congress")
    pw.save(tmp_path)
    w = PoliticalWorld.load(tmp_path)
    assert w.wing_bump == {"kerala_state_congress": 1956.0} and w.party("kerala_state_congress").wings["socialist"]["share"] == 0.2

"""T-0111: the TTNC renames itself (party_rename) from 1956-01; 1955 keeps the old name."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import election
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.world import steer as ST

STATE = paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "world_approved" / "politics"
pytestmark = pytest.mark.skipif(not (STATE / "state.json").is_file(), reason="the approved 1955 politics state is not on disk")


def test_party_rename_bridge_and_results():
    base = {"year": 1956, "seeds": {"canon": 1}, "status": "draft", "bridge": True}
    sh = {"id": "R1", "engine": "politics", "value": {"type": "party_rename", "label": "1956-01", "party": "ttnc", "name": "Tamizh Makkal Katchi", "short": "TMK"}}
    ST.validate({**base, "shocks": [sh]})
    with pytest.raises(ST.SteerError):
        ST.validate({**base, "shocks": [{"id": "R2", "engine": "politics", "value": {"type": "party_rename", "label": "1956-01", "party": "ttnc"}}]})
    pw0 = PoliticalWorld.load(STATE)
    a = pw0.copy()                                                  # the 1955 state: the old name in results
    assert election.run(a, 1955, np.random.default_rng(1), mc=0, registry=False)["parties"]["ttnc"]["name"] == "Travancore Tamil Nadu Congress"
    b = pw0.copy()
    b.apply_shock({"id": "R1", "engine": "politics", "type": "party_rename", "party": "ttnc", "name": "Tamizh Makkal Katchi", "short": "TMK", "years": [1956]},
                  1956, None, force=True)
    res = election.run(b, 1956, np.random.default_rng(1), mc=0, registry=False)
    assert b.party("ttnc").key == "ttnc" and res["parties"]["ttnc"]["name"] == "Tamizh Makkal Katchi" and b.party("ttnc").short == "TMK"

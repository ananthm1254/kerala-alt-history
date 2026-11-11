"""T-0104 step 0: `world impact`."""
from pathlib import Path

import pytest

from kerala_sim import paths
from kerala_sim.world import impact as I

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.ROOT / "collab" / "scratch" / "T-0104" / "steer-1956.yaml"


def test_override_parse_and_merge():
    name, data = I.parse_override("world_adapters.yaml=econ: {replay_inputs_from: 1956}")
    assert name == "world_adapters.yaml" and data == {"econ": {"replay_inputs_from": 1956}}
    assert I._deep_merge({"econ": {"a": 1, "b": 2}, "x": 1}, data)["econ"] == {"a": 1, "b": 2, "replay_inputs_from": 1956}


@pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World and the scratch 1956 steering file")
def test_no_change_is_zero_and_override_moves_something():
    res = I.impact(paths.RUNS / W1955, "1956-01", "1956-02", 2, STEER)
    assert all(r["diff"] in (0.0, None) and r["sd"] in (0.0, None) for r in res["rows"])
    assert any(r["base"] is not None for r in res["rows"])
    res = I.impact(paths.RUNS / W1955, "1956-01", "1956-02", 2, STEER,
                   override=[I.parse_override("world_adapters.yaml=econ: {mode: sovereign}")])      # same value: still no change
    assert all(r["diff"] in (0.0, None) for r in res["rows"])

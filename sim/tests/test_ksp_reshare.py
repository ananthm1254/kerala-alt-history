"""A-PO-W6 (user 2026-11-15): the Kerala Socialist Party's support is local, about 10% of the Congress vote, large in its own seats."""
import pathlib

import numpy as np
import pytest
import yaml

from kerala_sim.politics import wings
from kerala_sim.politics.world import PoliticalWorld

SIM = pathlib.Path(__file__).resolve().parents[1]
APPROVED = SIM / "runs" / "world-1956-01_1956-12-steer-s1956" / "world_approved" / "politics"


@pytest.mark.skipif(not APPROVED.exists(), reason="approved 1956 world not present")
def test_reshare_local_and_ten_percent():
    pw = PoliticalWorld.load(APPROVED)
    spec = yaml.safe_load((SIM / "params" / "world_adapters.yaml").read_text())["politics"]["reshares"][0]
    out = wings.reshare(pw, spec)
    assert out["before"] > 0.18 and abs(out["after"] - 0.10) < 1e-3
    assert out["vote_before"] > 0.18 and abs(out["vote_after"] - 0.10) < 0.005
    assert out["base_max"] > 2 * out["district"] > 2 * 2 * out["else"]
    names = list(pw.E.seats["name"])
    W = pw.E.W
    ksp, ksc = pw.PID["kerala_socialist_party"], pw.PID["kerala_state_congress"]
    f = (ksp * W).sum((1, 2, 3)) / ((ksp + ksc) * W).sum((1, 2, 3))
    base = [names.index(s) for s in spec["base_seats"]]
    assert f[base].min() > 0.3 and np.median(f) < 0.06

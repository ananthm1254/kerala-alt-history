from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml

from kerala_sim import paths, runlog
from kerala_sim.world import steer

SIM_TESTS = str(Path(__file__).resolve().parent)
if SIM_TESTS not in sys.path:
    sys.path.insert(0, SIM_TESTS)


def test_steer_schema(tmp_path):
    for year in (1950, 1951):
        data = steer.load(year)
        assert data["year"] == year
        assert data["seeds"]["canon"] == year
    # an unknown top-level key, a bad status and a bad election month all raise
    bad = steer.load(1951)
    bad["bogus"] = 1
    with pytest.raises(steer.SteerError, match="bogus"):
        steer.validate(bad, 1951)
    bad = steer.load(1951)
    bad["status"] = "final"
    with pytest.raises(steer.SteerError, match="status"):
        steer.validate(bad, 1951)
    bad = steer.load(1951)
    bad["elections"]["1951"]["month"] = "February"
    with pytest.raises(steer.SteerError, match="month"):
        steer.validate(bad, 1951)
    # a file with a misspelt key fails when loaded from disk
    p = tmp_path / "1951.yaml"
    raw = yaml.safe_load(paths.SIM.joinpath("steer", "1951.yaml").read_text(encoding="utf-8"))
    raw["reseeed"] = True
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(steer.SteerError, match="reseeed"):
        steer.load_file(p, 1951)

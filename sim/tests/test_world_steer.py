from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

from kerala_sim import paths, runlog
from kerala_sim.world import runner, steer
from kerala_sim.world.canon import CanonSource

SIM_TESTS = str(Path(__file__).resolve().parent)
if SIM_TESTS not in sys.path:
    sys.path.insert(0, SIM_TESTS)

from test_parity_1951 import APPROVED, comparable, normalise  # noqa: E402  (the parity harness, unchanged)

START_WORLD = "world-1947-08_1951-02-month-1950-s1950"
PROPOSAL_RUNS = ("world-1947-08_1951-02-month-1950-s1950", "world-1951-03_1951-12-month-1951-s1951")


def _copy_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


@pytest.fixture
def runs_tmp(tmp_path, monkeypatch):
    """Point the run folder at tmp_path/runs, and copy in the inputs the commands read: the 1950 World (start_from),
    the proposals of the two 1950-51 runs (decisions), and the 1951 run's world (approve). The sim/runs folder is
    only read."""
    runs = tmp_path / "runs"
    runs.mkdir()
    monkeypatch.setattr(paths, "RUNS", runs)
    monkeypatch.setattr(runlog, "RUNS", runs)
    real = paths.SIM / "runs"
    _copy_tree(real / START_WORLD / "world", runs / START_WORLD / "world")
    for name in PROPOSAL_RUNS:
        (runs / name).mkdir(parents=True, exist_ok=True)
        shutil.copy(real / name / "proposals.json", runs / name / "proposals.json")
    # the engines read the 1948-49 preview files from the runs folder when they are imported and loaded
    for name, file in (("kickoff-1948-preview-s1948", "kickoff.json"), ("kickoff-1949-preview-s1949", "kickoff.json"),
                       ("kickoff-1949-preview-s1949", "society.json")):
        (runs / name).mkdir(parents=True, exist_ok=True)
        shutil.copy(real / name / file, runs / name / file)
    _copy_tree(APPROVED / "world", runs / APPROVED.name / "world")
    shutil.copy(APPROVED / "months.json", runs / APPROVED.name / "months.json")
    return runs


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


def test_run_1951_parity(runs_tmp):
    approved = json.loads((APPROVED / "months.json").read_text(encoding="utf-8"))
    # in memory: the steering World run as y1951_run.py does it (run_id "world-run"), through the parity harness
    w = steer.load_world(steer.load(1951))
    w.run_id = "world-run"
    runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())
    comp = comparable(normalise(w.history, APPROVED.name), approved)
    assert comp == approved
    # the command: a new run id under the temporary runs folder, with monthly snapshots
    world, out = runner.run_steer(steer.load(1951), log=False)
    assert out.name == "world-1951-03_1951-12-steer-s1951"
    assert not (out / "snapshots" / "1951-02").exists()
    assert (out / "snapshots" / "1951-03" / "world.json").is_file()
    assert (out / "snapshots" / "1951-03" / "streams.json").is_file()
    assert (out / "snapshots" / "1951-12" / "world.json").is_file()
    # the written months are the approved ones except for the run id stamped into events (write_run's rewrite)
    disk = json.loads((out / "months.json").read_text(encoding="utf-8").replace(out.name, APPROVED.name))
    assert comparable(disk, approved) == approved
    df_new = pd.read_csv(out / "indicators.csv")
    df_approved = pd.read_csv(APPROVED / "indicators.csv")
    pd.testing.assert_frame_equal(df_new[df_approved.columns], df_approved, check_exact=True)
    with pytest.raises(FileExistsError):
        runner.run_steer(steer.load(1951), log=False)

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

# D2 (1961 builds): these tests replay the canon runs, which live in the main checkout's runs folder and are not all in git (the 1948
# budget document, runs/month-1947-1948-s1948/budget_1124.json, is not); in a fresh worktree they are skipped with the reason, not failed.
pytestmark = pytest.mark.skipif(not (paths.RUNS / "month-1947-1948-s1948" / "budget_1124.json").is_file(),
                                reason="needs the canon runs folder (runs/month-1947-1948-s1948/budget_1124.json is untracked): run from the main checkout")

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


def _files(folder: Path) -> list[str]:
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file())


def same_world(ref: Path, new: Path) -> list[str]:
    """Constraint (b) of T-0042: the new World folder reproduces the approved one. Returns the extra files it has (they
    must lie under engines the approved world.json does not list as initialised). Raises AssertionError otherwise.
    - every approved file exists in the new folder;
    - extra files only under engines not in the approved `initialised`;
    - .json files equal after json.load, except: top-level keys the approved file lacks must be empty ([] or {}), and
      the lists initialised, imported and handed_over are compared as sets; legislature/legislature_state.json equal;
    - .csv equal as tables (same columns and rows, numbers to 1e-12 relative); .npz arrays equal; other files byte-equal.
    """
    import numpy as np
    ref_files, new_files = _files(ref), _files(new)
    missing = sorted(set(ref_files) - set(new_files))
    assert not missing, f"files missing from the new World: {missing}"
    init = set(json.loads((ref / "world.json").read_text(encoding="utf-8"))["initialised"])
    extra = sorted(set(new_files) - set(ref_files))
    for f in extra:
        assert f.split("/")[0] not in init, f"extra file under an initialised engine: {f}"
    for f in ref_files:
        a, b = ref / f, new / f
        if f == "legislature/legislature_state.json":
            assert json.loads(a.read_text(encoding="utf-8")) == json.loads(b.read_text(encoding="utf-8")), f
        elif f.endswith(".json"):
            ja = json.loads(a.read_text(encoding="utf-8"))
            jb = json.loads(b.read_text(encoding="utf-8"))
            if isinstance(ja, dict) and isinstance(jb, dict):
                for k in [k for k in jb if k not in ja]:
                    # `lag` (World.lag, saved since T-0054) is newer than the approved 1951 World, which never stored it
                    assert jb[k] in ([], {}) or (f == "world.json" and k == "lag"), f"{f}: key '{k}' is not in the approved file and not empty"
                    del jb[k]
                for k in ("initialised", "imported", "handed_over"):
                    if k in ja and k in jb:
                        assert set(ja.pop(k)) == set(jb.pop(k)), f"{f}: {k} differs as a set"
            assert ja == jb, f
        elif f.endswith(".csv"):
            da, db = pd.read_csv(a), pd.read_csv(b)
            assert list(da.columns) == list(db.columns), f
            pd.testing.assert_frame_equal(da, db, check_exact=False, rtol=1e-12, atol=0, check_dtype=False)
        elif f.endswith(".npz"):
            with np.load(a) as A, np.load(b) as B:
                assert sorted(A.files) == sorted(B.files), f
                for k in A.files:
                    assert np.array_equal(A[k], B[k]), f"{f}: {k}"
        else:
            assert a.read_bytes() == b.read_bytes(), f
    return extra


def test_approve_1951_parity(runs_tmp):
    dst = steer.approve(steer.load(1951), run_id=APPROVED.name)
    assert dst == runs_tmp / APPROVED.name / "world_approved"
    extra = same_world(APPROVED / "world_approved", dst)
    assert "params/tree.json" in extra        # same_world checked every extra lies under an engine newer than the run
                                              # (params; ledger since T-0041)
    # the approved run itself is not touched by the command
    assert not (APPROVED / "world_approved" / "params").exists()
    with pytest.raises(FileExistsError):
        steer.approve(steer.load(1951), run_id=APPROVED.name)


def test_kickoff_small(runs_tmp):
    from kerala_sim.world.ensemble import kickoff
    out = kickoff(1951, mc=2, end="1951-06", procs=1, log=False)
    assert out == runs_tmp / "kickoff-1951-s1951"
    ens = pd.read_csv(out / "ensemble.csv")
    assert sorted(ens["seed"].unique()) == [1951, 1952]
    assert sorted(ens["month"].unique()) == [f"1951-{m:02d}" for m in range(3, 7)]
    assert {"govt_approval_pct"} <= set(ens["indicator"])
    assert json.loads((out / "alarms.json").read_text(encoding="utf-8")) == []
    seeds = json.loads((out / "seeds.json").read_text(encoding="utf-8"))
    assert [s["seed"] for s in seeds] == [1951, 1952] and all(s["last"] == "1951-06" for s in seeds)
    decisions = json.loads((out / "decisions.json").read_text(encoding="utf-8"))
    assert all(d.get("kind") == "negotiation" or d.get("proposal") or d.get("importance") in ("major", "critical")
               for d in decisions)
    from kerala_sim.world.propose import build
    text = build(1951)
    assert text.startswith("## Year proposal (generated)") and "### 5. Alarms" in text
    with pytest.raises(FileExistsError):
        kickoff(1951, mc=2, end="1951-06", procs=1, log=False)


def test_snapshots_and_rollback(runs_tmp):
    # run 1951 to August with monthly snapshots (World.save and streams.json), without the directive
    _, out = runner.run_steer(steer.load(1951), end="1951-08", log=False)
    assert out.name == "world-1951-03_1951-08-steer-s1951"
    for m in ("1951-03", "1951-04", "1951-05", "1951-06", "1951-07", "1951-08"):
        assert (out / "snapshots" / m / "world.json").is_file()
        assert (out / "snapshots" / m / "streams.json").is_file()
    orig = json.loads((out / "months.json").read_text(encoding="utf-8"))
    # roll back to June with a pin on the Mahe talks (menu month 1951-10): the months before June are the original's,
    # the months to August draw what the original drew (the pin resolves in October), and the pinned outcome is there
    pinned = "a treaty of cession signed within the year"
    st = steer.load(1951)
    st["directives"] = [{"id": "S51-1", "pin": "k7.mahe_talks", "outcome": pinned, "reason": "test"}]
    steer.validate(st, 1951)
    _, out2 = runner.rollback(st, "1951-06", out.name, "S51-1", log=False)
    assert out2.name == "world-1951-06_1951-12-rollback-S51-1-s1951"
    new = json.loads((out2 / "months.json").read_text(encoding="utf-8"))
    for m in ("1951-03", "1951-04", "1951-05"):
        assert new[m] == orig[m]
    for m in ("1951-06", "1951-07", "1951-08"):
        assert new[m]["indicators"] == orig[m]["indicators"], m
    draws = [d for m in new for d in new[m]["draws"] if d.get("id") == "mahe_talks"]
    assert len(draws) == 1 and draws[0]["outcome"] == pinned and draws[0].get("pinned") is True
    assert (out2 / f"diff_{out.name}.md").is_file()
    # a directive that is not in the steering file, or is not a pin, is an error
    with pytest.raises(steer.SteerError):
        runner.rollback(st, "1951-06", out.name, "S51-9", log=False)

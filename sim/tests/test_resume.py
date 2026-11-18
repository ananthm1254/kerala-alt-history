"""Pause and resume (A-RS-1): a halted steering run carried on from its halt equals a full rerun with the edited file."""
from __future__ import annotations

import copy
import json

import pytest

from kerala_sim import paths, runlog
from kerala_sim.world import runner, steer as S
from kerala_sim.world.diff import diff as diff_runs

APPROVED = "world-1958-01_1958-12-steer-s1958"
pytestmark = pytest.mark.skipif(not (paths.RUNS / APPROVED / "world_approved" / "world.json").is_file(),
                                reason="approved 1958 World not present")
END = "1959-03"


@pytest.fixture()
def runs(tmp_path, monkeypatch):
    for d in paths.RUNS.iterdir():               # the engines read other canon runs; new runs are written here, not in runs/
        if d.name not in ("scratch", "LOG.md"):
            (tmp_path / d.name).symlink_to(d)
    monkeypatch.setattr(paths, "RUNS", tmp_path)
    monkeypatch.setattr(runlog, "RUNS", tmp_path)
    return tmp_path


def _steer(**parl):
    return {"year": 1959, "seeds": {"canon": 1959}, "start_from": f"{APPROVED}/world_approved", "reseed": True, "clear_halt": True,
            "autonomy": {"autonomous": False}, "parliament": {"role": {"as": "leader_of_house", "from": "1959-01"}, **parl}}


def _months(folder):
    return json.loads((folder / "months.json").read_text(encoding="utf-8"))


def test_resume_equals_full_rerun(runs):
    a = _steer()
    w, out = runner.run_steer(a, end=END, log=False)
    assert w.halt and w.halt["engine"] == "legislature" and w.halt["label"] == "1959-02"
    brief = next(p for p in json.loads((out / "proposals.json").read_text()) if p.get("kind") == "parliament_halt")["brief"]
    bill = next(r["bill"] for r in brief["order_paper"] if r["next"] == "introduce")

    # 1. the session halt answered, with a mark: halts again inside February, at the marked stage
    b = _steer(sessions={"1959-spring": {"accepted": True, "marks": [{"bill": bill, "stage": "introduce"}]}})
    w, out, src = runner.resume_steer(b, run_dir=out, log=False)
    assert src.name == "_archive_world-1959-steer-s1959-r1" and src.is_dir()
    assert w.halt and w.halt["label"] == "1959-02" and "marked stage" in w.halt["reason"]
    assert list(_months(out)) == ["1959-01", "1959-02"]

    # 2. the mark answered: runs to the end
    c = copy.deepcopy(b)
    c["parliament"]["sessions"]["1959-spring"]["decisions"] = {f"{bill}:introduce": "concede"}
    w, out, src = runner.resume_steer(c, run_dir=out, log=False)
    assert src.name.endswith("-r2") and w.halt is None
    assert list(_months(out)) == ["1959-01", "1959-02", "1959-03"]
    assert json.loads((out / "resumed.json").read_text())["at"] == "1959-02"

    # 3. a full run of the final file gives the same history
    resumed = out.rename(out.parent / "resumed")
    w2, full = runner.run_steer(c, end=END, log=False)
    assert w2.halt is None
    d = diff_runs(resumed, full)
    assert not d.get("only_a") and not d.get("only_b"), d
    ma, mb = _months(resumed), _months(full)
    for lbl in mb:
        assert ma[lbl]["indicators"] == mb[lbl]["indicators"], lbl
        assert [e["text"] for e in ma[lbl]["events"]] == [e["text"] for e in mb[lbl]["events"]], lbl
    assert (resumed / "indicators.csv").read_text() == (full / "indicators.csv").read_text()


def test_resume_refuses(runs):
    a = _steer()
    w, out = runner.run_steer(a, end="1959-02", log=False)
    with pytest.raises(S.SteerError):
        runner.resume_steer({**a, "reseed": False}, run_dir=out, log=False)      # a kickoff key changed
    b = _steer(sessions={"1959-spring": {"accepted": True}})
    w, out, _ = runner.resume_steer(b, run_dir=out, log=False)
    assert w.halt is None
    assert not (out / "pause.pkl").exists()
    with pytest.raises(S.SteerError):
        runner.resume_steer(b, run_dir=out, log=False)                            # not halted


def test_resume_refuses_changed_code(runs, monkeypatch):
    w, out = runner.run_steer(_steer(), end="1959-02", log=False)
    assert (out / "pause.pkl").is_file()
    monkeypatch.setattr(runner, "code_fingerprint", lambda: "changed")
    with pytest.raises(S.SteerError):
        runner.resume_steer(_steer(sessions={"1959-spring": {"accepted": True}}), run_dir=out, log=False)
    assert out.is_dir()                                                          # nothing archived

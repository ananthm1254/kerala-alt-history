"""B6: the look-ahead carries a halted run in memory to a later month and writes nothing into the runs folder."""
from __future__ import annotations

import pytest

from kerala_sim import paths, runlog
from kerala_sim.world import runner
from kerala_sim.world.lookahead import lookahead, summary_md

from conftest import link_runs

APPROVED = "world-1959-01_1959-12-steer-s1959"
pytestmark = pytest.mark.skipif(not (paths.RUNS / APPROVED / "world_approved" / "world.json").is_file(),
                                reason="approved 1959 World not present")


@pytest.fixture()
def runs(tmp_path, monkeypatch):
    link_runs(paths.RUNS, tmp_path)
    monkeypatch.setattr(paths, "RUNS", tmp_path)
    monkeypatch.setattr(runlog, "RUNS", tmp_path)
    return tmp_path


def test_lookahead_from_a_halt_writes_nothing(runs):
    st = {"year": 1960, "seeds": {"canon": 1960}, "start_from": f"{APPROVED}/world_approved", "reseed": True, "clear_halt": True,
          "autonomy": {"autonomous": False}, "parliament": {"role": {"as": "leader_of_house", "from": "1960-01"}}}
    w, out = runner.run_steer(st, end="1960-04", log=False)
    assert w.halt and w.halt["label"] == "1960-02"
    before = sorted(p.name for p in runs.iterdir())
    files = sorted(str(p.relative_to(out)) for p in out.rglob("*"))
    res = lookahead(1960, "1960-04", steer=st, run_dir=out)
    assert list(res["months"]) == ["1960-02", "1960-03", "1960-04"] and "stopped" not in res
    assert res["halt"]["engine"] == "legislature"
    assert any(r["order_paper"] for r in res["months"].values())
    assert sorted(p.name for p in runs.iterdir()) == before                       # no new run, no archive
    assert sorted(str(p.relative_to(out)) for p in out.rglob("*")) == files      # the halted run untouched (pause kept)
    assert (out / "pause.pkl").is_file()
    assert "Look-ahead" in summary_md(res)

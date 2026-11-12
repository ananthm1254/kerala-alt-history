"""T-0107: world check's review.md (kerala_sim/world/review.py)."""
import json
from pathlib import Path

import pytest

from kerala_sim import paths
from kerala_sim.world import review as R

RUN = paths.RUNS / "world-1955-01_1955-12-steer-s1955"
needs_run = pytest.mark.skipif(not (RUN / "months.json").is_file(), reason="needs the approved 1955 run (KSIM_RUNS)")


def _fake_run(tmp_path: Path) -> Path:
    run = tmp_path / "world-1956-01_1956-12-steer-s1956"
    (run / "world").mkdir(parents=True)
    (run / "world" / "world.json").write_text("{}", encoding="utf-8")
    (run / "world" / "politics").mkdir()
    (run / "world" / "politics" / "politicians.csv").write_text(
        "pid,name,status\nP1,Late Person,died 1955\nP2,Other Person,died 1956\nP3,Alive Person,active\n", encoding="utf-8")
    months = {
        "1956-01": {"events": [{"text": "Late Person opens a bridge."}, {"text": "Alive Person speaks."}], "indicators": {"a": 1, "b": 2}},
        "1956-02": {"events": [{"text": "Other Person dies in Kollam."}], "indicators": {"a": 1, "b": 3}},
        "1956-03": {"events": [{"text": "Other Person chairs a board."}, {"text": "The funeral of Late Person is recalled."}], "indicators": {"a": 1, "b": 4}},
    }
    (run / "months.json").write_text(json.dumps(months), encoding="utf-8")
    (run / "indicators.csv").write_text("period,a,b\n1956-01,1,2\n1956-02,1,3\n1956-03,1,4\n", encoding="utf-8")
    return run


def test_dead_names(tmp_path):
    run = _fake_run(tmp_path)
    hits = R.dead_names(run, R._months(run))
    got = {(h["name"], h["label"]) for h in hits}
    assert ("Late Person", "1956-01") in got                  # died the year before, appears in a later event
    assert ("Other Person", "1956-03") in got                 # same-year death fixed by its own event in February
    assert ("Late Person", "1956-03") not in got              # a funeral mention is not a revival
    assert not any(h["name"] == "Alive Person" for h in hits)


def test_flat_columns_ignores_listed(tmp_path):
    run = _fake_run(tmp_path)
    assert R.flat_columns(run, [], None)["monthly_flat"] == ["a"]
    assert R.flat_columns(run, [{"kind": "flat_ok", "flat": ["a"]}], None)["monthly_flat"] == []


@needs_run
def test_1955_known_findings(tmp_path):
    md, counts = R.review(RUN)
    assert counts["flat_monthly"] == 33                       # the 33 monthly flat columns of the 1955 run
    assert counts["menu_facts_missing"] == 0
    assert "Not built: waits for R4" in md and "## 8." in md

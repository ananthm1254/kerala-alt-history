from __future__ import annotations

import json
from pathlib import Path
import pandas as pd
import pytest

import kerala_sim.runlog
from kerala_sim import paths
from kerala_sim.world import (
    Modes,
    labels,
    make_world,
    runner,
)
from kerala_sim.world.__main__ import parse_span
from kerala_sim.world.canon import CanonSource


def test_spans_and_cover():
    canon = CanonSource()
    assert len(canon.spans()) == 2
    assert canon.covers("1947-08")
    assert canon.covers("1949-12")
    assert not canon.covers("1947-07")
    assert not canon.covers("1950-01")
    assert canon.first_label() == "1947-08"
    assert canon.last_canon_label() == "1949-12"
    assert canon.last_label("1948-03") == "1948-12"


def test_month_outside_raises():
    canon = CanonSource()
    with pytest.raises(KeyError):
        canon.month("1950-01")


def test_overlap_rejected(tmp_path):
    bad_yaml = tmp_path / "bad_spans.yaml"
    bad_yaml.write_text(
        '- {span: "1947-08..1948-12", month: "m1"}\n'
        '- {span: "1948-10..1949-12", month: "m2"}\n',
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        CanonSource(path=bad_yaml)


def test_canon_month_fields():
    canon = CanonSource()
    cm = canon.month("1949-03")
    assert len(cm.record.keys()) == 10
    assert cm.indicators_row is not None
    assert cm.indicators_row["period"] == "1949-03"
    assert cm.leg_indicators is not None
    assert cm.leg_indicators["month"] == "1949-03"
    assert len(cm.leg_events) > 0
    assert all(ev.get("period") == "1949-03" for ev in cm.leg_events)


def test_run_files():
    canon = CanonSource()
    run = canon.run_for("1948-05")
    assert isinstance(run.k7(), dict) and len(run.k7()) > 0
    assert "budget_1124" in run.budgets()
    assert run.politics_dir().is_dir()
    assert run.legislature_state() is not None and run.legislature_state().is_file()


def test_import_reproduces_1947_48():
    canon = CanonSource()
    world = make_world(seed=1948, only=["canon"])
    runner.run(world, "1947-08", "1948-12", canon_source=canon, calendar_fn=lambda y, m: [])
    for lbl in labels("1947-08", "1948-12"):
        h_rec = world.history[lbl]
        c_rec = canon.month(lbl).record
        assert json.loads(json.dumps(h_rec["events"])) == json.loads(json.dumps(c_rec["events"]))
        assert json.loads(json.dumps(h_rec["draws"])) == json.loads(json.dumps(c_rec["draws"]))
        assert json.loads(json.dumps(h_rec["indicators"])) == json.loads(json.dumps(c_rec["indicators"]))


def test_import_reproduces_1949():
    canon = CanonSource()
    world = make_world(seed=1949, only=["canon"])
    runner.run(world, "1949-01", "1949-12", canon_source=canon, calendar_fn=lambda y, m: [])
    for lbl in labels("1949-01", "1949-12"):
        h_rec = world.history[lbl]
        c_rec = canon.month(lbl).record
        assert json.loads(json.dumps(h_rec["events"])) == json.loads(json.dumps(c_rec["events"]))
        assert json.loads(json.dumps(h_rec["draws"])) == json.loads(json.dumps(c_rec["draws"]))
        assert json.loads(json.dumps(h_rec["indicators"])) == json.loads(json.dumps(c_rec["indicators"]))


def test_import_across_spans():
    canon = CanonSource()
    world = make_world(seed=1948, only=["canon"])
    runner.run(world, "1948-11", "1949-02", canon_source=canon, calendar_fn=lambda y, m: [])
    for lbl in labels("1948-11", "1949-02"):
        h_rec = world.history[lbl]
        c_rec = canon.month(lbl).record
        assert json.loads(json.dumps(h_rec["events"])) == json.loads(json.dumps(c_rec["events"]))
        assert json.loads(json.dumps(h_rec["draws"])) == json.loads(json.dumps(c_rec["draws"]))
        assert json.loads(json.dumps(h_rec["indicators"])) == json.loads(json.dumps(c_rec["indicators"]))


def test_write_run_matches_canon_files(tmp_path, monkeypatch):
    canon = CanonSource(runs_root=paths.RUNS)
    monkeypatch.setattr(kerala_sim.runlog, "RUNS", tmp_path)

    world = make_world(seed=1949, only=["canon"])
    runner.run(world, "1949-01", "1949-12", canon_source=canon, calendar_fn=lambda y, m: [])
    out_dir = runner.write_run(world, period="1949", log=False)

    written_months = json.loads((out_dir / "months.json").read_text(encoding="utf-8"))
    canon_run = canon.run_for("1949-01")
    canon_months = json.loads((canon_run.month_dir / "months.json").read_text(encoding="utf-8"))

    for lbl in labels("1949-01", "1949-12"):
        rec = dict(written_months[lbl])
        for k in ("by_engine", "proposals", "registry"):
            rec.pop(k, None)
        c_rec = canon_months[lbl]
        assert rec["events"] == c_rec["events"]
        assert rec["draws"] == c_rec["draws"]
        assert rec["indicators"] == c_rec["indicators"]

    written_df = pd.read_csv(out_dir / "indicators.csv")
    canon_df = pd.read_csv(canon_run.month_dir / "indicators.csv")
    pd.testing.assert_frame_equal(written_df[canon_df.columns], canon_df, check_dtype=False)


def test_native_canon_is_empty():
    modes = Modes([{"years": "1950", "engines": ["canon"], "mode": "native"}])
    world = make_world(seed=1950, only=["canon"], modes=modes)
    runner.run(world, "1950-01", "1950-01", calendar_fn=lambda y, m: [])
    rec = world.history["1950-01"]
    assert rec["events"] == []
    assert rec["indicators"] == {"period": "1950-01"}


def test_parse_span():
    assert parse_span("1949") == ("1949-01", "1949-12")
    assert parse_span("1947-08..1948-12") == ("1947-08", "1948-12")
    assert parse_span("1948-03") == ("1948-03", "1948-03")
    assert parse_span("1947") == ("1947-08", "1947-12")

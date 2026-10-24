from __future__ import annotations

from pathlib import Path
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import Tick, labels, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world import news
from kerala_sim.world.engines.politics import Politics


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


@pytest.fixture(scope="module")
def runs():
    canon = CanonSource()
    res = {}
    for s in (1950, 1951):
        w = runner.make_world(seed=s)
        runner.run(w, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
        res[s] = w
    return res


def test_load():
    cfg = news.load()
    assert "hazards" in cfg
    assert len(cfg["hazards"]) == 13
    haz_p = paths.SIM / "params" / "hazards.yaml"
    haz_data = yaml.safe_load(haz_p.read_text(encoding="utf-8"))
    haz_keys = {h["key"] for h in haz_data["hazards"]}
    assert set(cfg["hazards"].keys()) == haz_keys - {"crown"}
    assert "crown" not in cfg["hazards"]


def test_load_rejects(tmp_path):
    # unknown issue -> ValueError
    bad_issue = """
hazards:
  strike: {months: 3, grievance: {unknown_issue: 0.05}}
"""
    p1 = tmp_path / "bad_issue.yaml"
    p1.write_text(bad_issue, encoding="utf-8")
    with pytest.raises(ValueError, match="Unknown issue"):
        news.load(p1)

    # unknown community -> ValueError
    bad_comm = """
hazards:
  strike: {months: 3, target: {community: [unknown_comm]}}
"""
    p2 = tmp_path / "bad_comm.yaml"
    p2.write_text(bad_comm, encoding="utf-8")
    with pytest.raises(ValueError, match="Unknown target value for 'community'"):
        news.load(p2)

    # months 0 -> ValueError
    bad_months = """
hazards:
  strike: {months: 0, approval: -0.01}
"""
    p3 = tmp_path / "bad_months.yaml"
    p3.write_text(bad_months, encoding="utf-8")
    with pytest.raises(ValueError, match="'months' must be an integer >= 1"):
        news.load(p3)


def test_from_hazards():
    cfg = news.load()
    outcomes = {"strike": {"day": 10}, "crown": {"day": 15}}
    items = news.from_hazards(outcomes, cfg, "1950-03")
    assert len(items) == 1
    item = items[0]
    assert item["source"] == "hazard:strike:1950-03"
    assert item["left"] == 6              # strike: 6 months since the 1950 approval (x2)
    assert "months" not in item["event"]
    assert "grievance" in item["event"]
    assert "approval" in item["event"]
    assert "target" in item["event"]


def test_dated_for(tmp_path):
    cfg = {
        "dated": [
            {"label": "1950-03", "months": 2, "approval": -0.01},
            {"label": "1950-04", "months": 1, "approval": -0.02},
        ]
    }
    items = news.dated_for("1950-03", cfg)
    assert len(items) == 1
    assert items[0]["source"] == "dated:1950-03:0"
    assert items[0]["left"] == 2
    assert items[0]["event"] == {"approval": -0.01}
    assert "months" not in items[0]["event"]


def test_import_unchanged(runs):
    canon = CanonSource()
    world = runs[1950]
    for lbl in labels("1947-08", "1949-12"):
        c_month = canon.month(lbl)
        hist = world.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]


def test_no_news_from_canon(runs):
    for s in (1950, 1951):
        assert runs[s].history["1950-01"]["indicators"]["news_active"] == 0


def test_news_lag(runs):
    w = runs[1951]
    # Find the first 1950 month M with a fired non-crown hazard
    first_m = None
    for lbl in labels("1950-01", "1950-12"):
        evs = [
            e for e in w.history[lbl]["events"]
            if e.get("engine") == "hazards" and e.get("hazard") != "crown"
        ]
        if evs:
            first_m = lbl
            break
    assert first_m == "1950-02"
    assert w.history[first_m]["indicators"]["news_active"] == 0
    all_labels = labels("1950-01", "1950-12")
    next_m = all_labels[all_labels.index(first_m) + 1]
    assert w.history[next_m]["indicators"]["news_active"] >= 1


def test_news_moves_approval(runs):
    appr_1950 = runs[1950].history["1950-12"]["indicators"]["govt_approval_pct"]
    appr_1951 = runs[1951].history["1950-12"]["indicators"]["govt_approval_pct"]
    print(f"govt_approval_pct 1950-12: seed 1950 = {appr_1950}, seed 1951 = {appr_1951}")
    assert appr_1950 != appr_1951


def test_news_expires():
    pol = Politics()
    pol.news_active = [{"source": "test", "event": {"approval": -0.01}, "left": 2}]

    ev1 = pol._active_news_tick()
    assert len(ev1) == 1
    assert len(pol.news_active) == 1
    assert pol.news_active[0]["left"] == 1

    ev2 = pol._active_news_tick()
    assert len(ev2) == 1
    assert len(pol.news_active) == 0

    ev3 = pol._active_news_tick()
    assert len(ev3) == 0
    assert len(pol.news_active) == 0


def test_dated_news_applied(tmp_path, monkeypatch, runs):
    p_cfg = tmp_path / "politics_news.yaml"
    cfg = yaml.safe_load(news.PATH.read_text(encoding="utf-8"))
    cfg["dated"] = [
        {"label": "1950-03", "months": 2, "approval": -0.05, "source": "test"}
    ]
    p_cfg.write_text(yaml.safe_dump(cfg), encoding="utf-8")

    monkeypatch.setattr(Politics, "NEWS_PATH", p_cfg)
    canon = CanonSource()
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1950-06", canon_source=canon, calendar_fn=None)

    appr_mod = w.history["1950-04"]["indicators"]["govt_approval_pct"]
    appr_plain = runs[1950].history["1950-04"]["indicators"]["govt_approval_pct"]
    assert appr_mod < appr_plain


def test_save_load_news(tmp_path):
    pol = Politics()
    pol.news_active = [
        {"source": "hazard:strike:1950-03", "event": {"approval": -0.01}, "left": 2}
    ]
    pol.save(tmp_path)
    pol2 = Politics()
    pol2.load(tmp_path)
    assert pol2.news_active == pol.news_active

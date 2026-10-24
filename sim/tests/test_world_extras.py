from __future__ import annotations

from pathlib import Path
import pytest
import yaml

from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import Tick, World, labels, parse_label, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines.sport import Sport, rebuild_sport_1949_12
from kerala_sim.world.engines.people import People
from kerala_sim.world.engines.flows import Flows


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


@pytest.fixture(scope="module")
def run():
    canon = CanonSource()
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
    return w


def test_import_unchanged(run):
    canon = CanonSource()
    for lbl in labels("1947-08", "1949-12"):
        c_month = canon.month(lbl)
        hist = run.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]


def test_league_rebuilt_matches_canon():
    league, rounds = rebuild_sport_1949_12()
    canon = CanonSource()
    ref = canon.month("1949-12").record["league"]["table"]
    assert [list(x) for x in league.standings()] == [list(x) for x in ref]


def test_season_completes(run):
    evs = run.history["1950-04"]["events"]
    assert any("win the 1949–50 Kerala Football League with" in e["text"] for e in evs)
    sport = run.by_key["sport"]
    table = sport.tables["1950-04"]
    assert len(table) == 8
    assert all(stats["P"] == 14 for _, stats in table)


def test_championship(run):
    evs = [e for e in run.history["1950-05"]["events"] if e.get("engine") == "sport"]
    assert len(evs) == 1
    text = evs[0]["text"]
    assert "Thrissur" in text
    divisions = {"Malabar", "Travancore", "Cochin", "Canara"}
    assert any(d in text for d in divisions)


def test_new_season(run):
    table = run.state["sport"]["league"]["table"]
    assert len(table) == 8
    assert all(stats["P"] == 5 for _, stats in table)


def test_people_draws(run):
    for lbl in labels("1950-01", "1950-12"):
        draws = run.history[lbl]["draws"]
        pkp_draws = [d for d in draws if d.get("kind") == "people" and "P. Krishna Pillai" in d.get("title", "")]
        assert len(pkp_draws) == 1


def test_people_proposal(tmp_path, monkeypatch):
    p_dir = tmp_path / "people"
    p_dir.mkdir(parents=True, exist_ok=True)
    yaml_content = """people:
  - {name: "P. Krishna Pillai", kind: life_table, q: 1000000.0, role: "secretary of the Communist Party of Kerala",
     note: "test", event: "**[[P. Krishna Pillai]]**, secretary of the Communist Party of Kerala, dies (life-table draw).",
     importance: high, section: people, proposal: true}
"""
    (p_dir / "1950.yaml").write_text(yaml_content, encoding="utf-8")
    monkeypatch.setattr(People, "FOLDER", p_dir)

    canon = CanonSource()
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)

    props = w.history["1950-01"]["proposals"]
    death_props = [p for p in props if p.get("engine") == "people" and p.get("kind") == "death"]
    assert len(death_props) == 1
    assert death_props[0]["id"] == "death-p-krishna-pillai-1950-01"
    assert death_props[0]["text"] == "**[[P. Krishna Pillai]]**, secretary of the Communist Party of Kerala, dies (life-table draw)."

    evs = [e for e in w.history["1950-01"]["events"] if e.get("engine") == "people"]
    assert len(evs) == 0

    for lbl in labels("1950-02", "1950-12"):
        draws = w.history[lbl]["draws"]
        pkp_draws = [d for d in draws if d.get("kind") == "people" and "P. Krishna Pillai" in d.get("title", "")]
        assert len(pkp_draws) == 0


def test_flows(run):
    evs_09 = [e for e in run.history["1950-09"]["events"] if e.get("engine") == "flows"]
    assert len(evs_09) == 1
    assert "Hajj" in evs_09[0]["text"]

    evs_12 = [e for e in run.history["1950-12"]["events"] if e.get("engine") == "flows"]
    assert len(evs_12) == 4

    flows_year = run.state["flows"]["year"]
    assert len(flows_year) == 5
    for k, v in flows_year.items():
        assert v % 10 == 0


def test_save_load(tmp_path):
    # Sport
    sport = Sport()
    canon = CanonSource()
    sport.handover(None, Tick(1950, 1), canon)
    sport_dir = tmp_path / "sport"
    sport.save(sport_dir)
    sport2 = Sport()
    sport2.load(sport_dir)
    assert sport2.season == sport.season
    assert sport2.round_index == sport.round_index
    assert sport2.league.clubs == sport.league.clubs
    assert sport2.league.table == sport.league.table
    assert sport2.league.results == sport.league.results
    assert sport2.rounds == sport.rounds

    # People
    people = People()
    people.dead.add("P. Krishna Pillai")
    people_dir = tmp_path / "people"
    people.save(people_dir)
    people2 = People()
    people2.load(people_dir)
    assert people2.dead == {"P. Krishna Pillai"}

    # Flows
    flows = Flows()
    flows.amounts = {1950: {"hajj_pilgrims": 750, "malaya_returns": 1520}}
    flows.drawn_years = {1950}
    flows.flow_specs = {1950: [{"key": "hajj_pilgrims"}]}
    flows_dir = tmp_path / "flows"
    flows.save(flows_dir)
    flows2 = Flows()
    flows2.load(flows_dir)
    assert flows2.amounts == {1950: {"hajj_pilgrims": 750, "malaya_returns": 1520}}
    assert flows2.drawn_years == {1950}
    assert flows2.flow_specs == {1950: [{"key": "hajj_pilgrims"}]}

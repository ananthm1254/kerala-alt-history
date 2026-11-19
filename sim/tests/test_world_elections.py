from __future__ import annotations

from pathlib import Path
import tempfile
import pytest
import yaml

from kerala_sim import paths, runlog
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import World, labels, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines.politics import Politics

# test_reports_written reads the run another test in this file writes: keep the file on one xdist worker
pytestmark = pytest.mark.xdist_group("world_elections")


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


def _make_tmp_adapters(folder: Path, elections_cfg: dict, autonomous: bool = False) -> Path:
    real_cfg = yaml.safe_load((paths.SIM / "params" / "world_adapters.yaml").read_text(encoding="utf-8"))
    real_cfg["politics"]["elections"] = elections_cfg
    real_cfg["politics"]["autonomous"] = autonomous
    p = folder / "world_adapters.yaml"
    p.write_text(yaml.safe_dump(real_cfg), encoding="utf-8")
    return p


_REAL_WORLD: World | None = None
_UNSET_WORLD: World | None = None
_ELECTION_HALT_WORLD: World | None = None


def _get_real_world() -> World:
    global _REAL_WORLD
    if _REAL_WORLD is None:
        orig = Politics.ADAPTERS_PATH
        try:
            Politics.ADAPTERS_PATH = None
            w = runner.make_world(seed=1951)
            runner.run(w, "1947-08", "1951-12", canon_source=CanonSource())
            _REAL_WORLD = w
        finally:
            Politics.ADAPTERS_PATH = orig
    return _REAL_WORLD


def _get_unset_world(folder: Path) -> World:
    global _UNSET_WORLD
    if _UNSET_WORLD is None:
        cfg_p = _make_tmp_adapters(folder, {"1951": {"month": None, "system": None}}, autonomous=False)
        orig = Politics.ADAPTERS_PATH
        try:
            Politics.ADAPTERS_PATH = cfg_p
            w = runner.make_world(seed=1951)
            runner.run(w, "1947-08", "1951-12", canon_source=CanonSource())
            _UNSET_WORLD = w
        finally:
            Politics.ADAPTERS_PATH = orig
    return _UNSET_WORLD


def _get_election_halt_world(folder: Path) -> World:
    global _ELECTION_HALT_WORLD
    if _ELECTION_HALT_WORLD is None:
        cfg_p = _make_tmp_adapters(folder, {"1951": {"month": "1951-03", "system": "fptp"}}, autonomous=False)
        orig = Politics.ADAPTERS_PATH
        try:
            Politics.ADAPTERS_PATH = cfg_p
            w = runner.make_world(seed=1951)
            runner.run(w, "1947-08", "1951-12", canon_source=CanonSource())
            _ELECTION_HALT_WORLD = w
        finally:
            Politics.ADAPTERS_PATH = orig
    return _ELECTION_HALT_WORLD


def test_due_not_set_halts(tmp_path):
    world = _get_unset_world(tmp_path)
    assert world.halt is not None
    assert world.halt["label"] == "1951-01"
    assert world.halt["engine"] == "politics"
    assert "general election due in 1951" in world.halt["reason"]
    assert "1951-01" in world.history
    for lbl in labels("1951-02", "1951-12"):
        assert lbl not in world.history
    rec_51 = world.history["1951-01"]
    prop_kinds = [p["kind"] for p in rec_51["proposals"]]
    assert "general_election_due" in prop_kinds
    assert "1950-12" in world.history


def test_halt_written(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "RUNS", tmp_path)
    monkeypatch.setattr(runlog, "RUNS", tmp_path)
    world = _get_unset_world(tmp_path)
    out_dir = runner.write_run(world, period="1947-08_1951-12", tag="halt-test", log=False)
    meta = yaml.safe_load((out_dir / "inputs.yaml").read_text(encoding="utf-8"))
    assert "inputs" in meta
    halt = meta["inputs"].get("halt")
    assert halt is not None
    assert halt["label"] == "1951-01"
    assert halt["engine"] == "politics"
    assert "general election due in 1951" in halt["reason"]


def test_election_runs_and_halts(tmp_path):
    world = _get_election_halt_world(tmp_path)
    assert world.halt is not None
    assert world.halt["label"] == "1951-03"
    assert world.halt["engine"] == "politics"
    assert "1951-03" in world.history
    for lbl in labels("1951-04", "1951-12"):
        assert lbl not in world.history

    rec = world.history["1951-03"]
    election_props = [p for p in rec["proposals"] if p["kind"] == "general_election"]
    assert len(election_props) == 1
    ep = election_props[0]
    res = ep["result"]
    assert sum(res["seats"].values()) == res["house"]
    assert isinstance(ep.get("report_md"), str) and len(ep["report_md"]) > 0
    assert rec["indicators"]["election_held"] == 1
    pol_engine = world.by_key["politics"]
    assert pol_engine.pw.last_election == 1951


def test_election_autonomous(tmp_path):
    cfg_p = _make_tmp_adapters(tmp_path, {"1951": {"month": "1951-03", "system": "fptp"}}, autonomous=True)
    orig = Politics.ADAPTERS_PATH
    try:
        Politics.ADAPTERS_PATH = cfg_p
        world = runner.make_world(seed=1951)
        runner.run(world, "1947-08", "1951-12", canon_source=CanonSource())
    finally:
        Politics.ADAPTERS_PATH = orig

    assert world.halt is None
    assert "1951-12" in world.history
    election_props = [
        p
        for lbl, rec in world.history.items()
        if lbl.startswith("1951-")
        for p in rec["proposals"]
        if p["kind"] == "general_election"
    ]
    assert len(election_props) == 1


def test_reports_written(tmp_path, monkeypatch):
    from conftest import link_runs
    link_runs(paths.RUNS, tmp_path)              # the 1951 run reads canon runs (kickoff-1948-preview-s1948)
    monkeypatch.setattr(paths, "RUNS", tmp_path)
    monkeypatch.setattr(runlog, "RUNS", tmp_path)
    world = _get_election_halt_world(tmp_path)
    out_dir = runner.write_run(world, period="1947-08_1951-12", tag="rep-test", log=False)
    rep_file = out_dir / "reports" / "election-1951.md"
    assert rep_file.is_file()
    text = rep_file.read_text(encoding="utf-8")
    assert len(text) > 0
    assert "Party" in text


def test_import_unchanged():
    world = _get_real_world()
    canon = CanonSource()
    for lbl in labels("1947-08", "1949-12"):
        c_month = canon.month(lbl)
        hist = world.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]


def test_no_state_writes():
    pol_csv = paths.STATE / "politicians.csv"
    assert pol_csv.is_file()
    stat_before = pol_csv.stat()

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        cfg_p = _make_tmp_adapters(tmp_dir, {"1951": {"month": "1951-03", "system": "fptp"}}, autonomous=False)
        orig = Politics.ADAPTERS_PATH
        try:
            Politics.ADAPTERS_PATH = cfg_p
            world = runner.make_world(seed=1951)
            runner.run(world, "1947-08", "1951-12", canon_source=CanonSource())
        finally:
            Politics.ADAPTERS_PATH = orig

    stat_after = pol_csv.stat()
    assert stat_after.st_mtime_ns == stat_before.st_mtime_ns
    assert stat_after.st_size == stat_before.st_size


def test_save_load_election_years(tmp_path):
    pol = Politics()
    pol._election_due_years = {1951, 1956}
    pol._election_done_years = {1951}
    pol_dir = tmp_path / "pol"
    pol.save(pol_dir)

    pol2 = Politics()
    pol2.load(pol_dir)
    assert pol2._election_due_years == {1951, 1956}
    assert pol2._election_done_years == {1951}

    world = runner.make_world(seed=1951)
    world.halt = {"label": "1951-01", "engine": "politics", "reason": "election due"}
    w_dir = tmp_path / "world"
    world.save(w_dir)

    loaded = World.load(w_dir, engines=world.engines, modes=world.modes)
    assert loaded.halt == world.halt

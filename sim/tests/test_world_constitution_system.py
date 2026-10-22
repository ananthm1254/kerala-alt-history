from __future__ import annotations

from pathlib import Path
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import World, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines.politics import Politics, resolve_system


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


def test_state_written():
    """A full World (seed 1950) to 1950-12: legislature.constitution exists in state with the four keys; print it."""
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1950-12", canon_source=CanonSource())
    assert "legislature" in w.state
    assert "constitution" in w.state["legislature"]
    con = w.state["legislature"]["constitution"]
    for k in ("stage", "electoral_system", "electoral_source", "electoral_label"):
        assert k in con
    print("legislature.constitution at 1950-12:", con)


def test_resolution_fptp_when_undecided(tmp_path):
    """Unit test of the resolution: con {} -> fptp; con with a run label '1951-01' and cutoff '1950-12' -> fptp;
    label '1950-11' with the MMP option -> mmp; source approved -> its option whatever the label."""
    # con {} -> fptp
    res = resolve_system({}, "1950-12")
    assert res == "fptp"
    assert "not decided by 1950-12, fptp" in res.system_source

    # con with a run label "1951-01" and cutoff "1950-12" -> fptp
    con_late = {
        "stage": "sitting",
        "electoral_system": "German-style MMP written into the constitution",
        "electoral_source": "run",
        "electoral_label": "1951-01",
    }
    res_late = resolve_system(con_late, "1950-12")
    assert res_late == "fptp"
    assert "not decided by 1950-12, fptp" in res_late.system_source

    # label "1950-11" with the MMP option -> mmp
    con_early = {
        "stage": "sitting",
        "electoral_system": "German-style MMP written into the constitution",
        "electoral_source": "run",
        "electoral_label": "1950-11",
    }
    res_early = resolve_system(con_early, "1950-12")
    assert res_early == "mmp"
    assert res_early.system_source == "constitution: German-style MMP written into the constitution (run, 1950-11)"

    # source approved -> its option whatever the label
    con_appr = {
        "stage": "adopted",
        "electoral_system": "German-style MMP written into the constitution",
        "electoral_source": "approved",
        "electoral_label": "1951-05",
    }
    res_appr = resolve_system(con_appr, "1950-12")
    assert res_appr == "mmp"
    assert res_appr.system_source == "constitution: German-style MMP written into the constitution (approved, 1951-05)"


def test_real_config_runs_feb_1951():
    """Real config, seed 1951: the run halts at 1951-02 (an election held, or the design needed);
    report which, the electoral_system state, and the proposal text."""
    w = runner.make_world(seed=1951)
    runner.run(w, "1947-08", "1951-12", canon_source=CanonSource())
    assert w.halt is not None
    assert w.halt["label"] == "1951-02"
    assert w.halt["engine"] == "politics"
    rec = w.history["1951-02"]
    props = [p for p in rec["proposals"] if p["kind"] in ("general_election", "electoral_design_needed")]
    assert len(props) == 1
    p = props[0]
    con = w.state.get("legislature", {}).get("constitution", {})
    print("test_real_config_runs_feb_1951 outcome:", p["kind"])
    print("electoral_system state:", con)
    print("proposal text:", p["text"])


def test_mmp_design_needed(tmp_path, monkeypatch):
    """Force con = MMP adopted (approved): monkeypatch the lagged read or the legislature state;
    with mmp_rule null the run halts at 1951-02 with an electoral_design_needed proposal and no general_election proposal."""
    orig_get = World.get

    def patched_get(self, path, reader):
        if path == "~legislature.constitution":
            return {
                "stage": "sitting",
                "electoral_system": "German-style MMP written into the constitution",
                "electoral_source": "approved",
                "electoral_label": None,
            }
        return orig_get(self, path, reader)

    monkeypatch.setattr(World, "get", patched_get)

    orig_path = Politics.ADAPTERS_PATH
    try:
        Politics.ADAPTERS_PATH = None
        w = runner.make_world(seed=1951)
        runner.run(w, "1947-08", "1951-12", canon_source=CanonSource())
    finally:
        Politics.ADAPTERS_PATH = orig_path

    assert w.halt is not None
    assert w.halt["label"] == "1951-02"
    assert w.halt["engine"] == "politics"
    assert w.halt["reason"] == "the electoral design is needed (C2)"

    rec = w.history["1951-02"]
    design_props = [p for p in rec["proposals"] if p["kind"] == "electoral_design_needed"]
    assert len(design_props) == 1
    assert design_props[0]["id"] == "electoral-design-1951"
    election_props = [p for p in rec["proposals"] if p["kind"] == "general_election"]
    assert len(election_props) == 0


def test_mmp_rule_set(tmp_path, monkeypatch):
    """Same, with mmp_rule 'germany_2023': a general_election proposal with result.system 'mmp'
    and system_source starting 'constitution:'."""
    orig_get = World.get

    def patched_get(self, path, reader):
        if path == "~legislature.constitution":
            return {
                "stage": "sitting",
                "electoral_system": "German-style MMP written into the constitution",
                "electoral_source": "approved",
                "electoral_label": None,
            }
        return orig_get(self, path, reader)

    monkeypatch.setattr(World, "get", patched_get)

    cfg_p = _make_tmp_adapters(
        tmp_path,
        {"1951": {"month": "1951-02", "system": "constitution", "cutoff": "1950-12", "mmp_rule": "germany_2023"}},
        autonomous=False,
    )
    orig_path = Politics.ADAPTERS_PATH
    try:
        Politics.ADAPTERS_PATH = cfg_p
        w = runner.make_world(seed=1951)
        runner.run(w, "1947-08", "1951-12", canon_source=CanonSource())
    finally:
        Politics.ADAPTERS_PATH = orig_path

    assert w.halt is not None
    assert w.halt["label"] == "1951-02"
    assert w.halt["engine"] == "politics"

    rec = w.history["1951-02"]
    election_props = [p for p in rec["proposals"] if p["kind"] == "general_election"]
    assert len(election_props) == 1
    res = election_props[0]["result"]
    assert res["system"] == "mmp"
    assert res["system_source"].startswith("constitution:")
    assert "A-PO-E2" in rec["by_engine"]["politics"]["assumptions"]

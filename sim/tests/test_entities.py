"""T-0106: the entity registry, the importers and the check rules. The registry is read by no engine."""
import json
import shutil

import pytest

from kerala_sim import paths
from kerala_sim.world import entities as E
from kerala_sim.world.entities_import import Importer
from kerala_sim.world.modes import Modes
from kerala_sim.world.state import World

W1955 = paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "world_approved"
needs_run = pytest.mark.skipif(not (W1955 / "politics" / "politicians.csv").is_file(), reason="needs the approved 1955 World (KSIM_RUNS)")


def _small():
    reg = E.Registry()
    a = reg.add(E.Entity(id="person:a", kind="person", name="A", aka=["P00001", "A"], start="1900"))
    o = reg.add(E.Entity(id="office:x", kind="office", name="X"))
    reg.link(a.id, "holds", o.id, "1950-01", "1951-01")
    reg.append_history(a.id, "1950-01", "note", "text", run_id="r")
    return reg


def test_registry_basics():
    reg = _small()
    assert reg.by_legacy("P00001").id == "person:a" and reg.by_legacy("nope") is None
    assert not reg.link("person:a", "holds", "office:x", "1950-01")        # idempotent
    with pytest.raises(E.RegistryError):
        reg.add(E.Entity(id="person:a", kind="person", name="dup"))
    assert reg.unique_id("person", "a") == "person:a-2"


def test_save_load_roundtrip_in_world(tmp_path):
    reg = _small()
    w = World(seed=1, engines=[], modes=Modes([], default="off"))
    w.entities = reg
    w.save(tmp_path)
    w2 = World.load(tmp_path, [], Modes([], default="off"))
    assert [e.to_dict() for e in w2.entities] == [e.to_dict() for e in reg]
    assert (tmp_path / "entities" / "person.jsonl").is_file()
    assert "entities" not in json.loads((tmp_path / "world.json").read_text(encoding="utf-8"))   # world.json is unchanged


def test_empty_registry_leaves_no_trace(tmp_path):
    w = World(seed=1, engines=[], modes=Modes([], default="off"))
    w.save(tmp_path)
    assert not (tmp_path / "entities").exists()


def test_check_rules():
    reg = _small()
    assert E.check_registry(reg, {"P00001": "t"}) == []
    reg.get("person:a").end = "1949"
    assert any(f["id"] == "entity-end-before-role" for f in E.check_registry(reg))
    reg.link("person:a", "holds", "office:gone", "1960")
    assert any(f["id"] == "entity-link-dangling" for f in E.check_registry(reg))
    reg.add(E.Entity(id="person:b", kind="person", name="B", aka=["P00001"]))
    assert any(f["id"] == "entity-legacy-shared" for f in E.check_registry(reg))
    assert any(f["id"] == "entity-key-unresolved" for f in E.check_registry(_small(), {"zzz": "t"}))


def test_import_from_state_is_idempotent():
    imp = Importer()
    imp.import_all()
    n, links = len(imp.reg), sum(len(e.links) for e in imp.reg)
    imp.import_all()
    assert len(imp.reg) == n and sum(len(e.links) for e in imp.reg) == links
    assert E.check_registry(imp.reg, imp.notes["expect_keys"]) == []


@needs_run
def test_import_1955_resolves_and_roundtrips(tmp_path):
    import csv
    imp = Importer()
    imp.import_all(W1955 / "politics" / "politicians.csv")
    pids = [r["pid"] for r in csv.DictReader((W1955 / "politics" / "politicians.csv").open(encoding="utf-8"))]
    assert all(imp.reg.by_legacy(p) is not None for p in pids)
    assert E.check_registry(imp.reg, imp.notes["expect_keys"]) == []
    imp.reg.save(tmp_path)
    again = E.Registry.load(tmp_path)
    assert [e.to_dict() for e in again] == [e.to_dict() for e in imp.reg]
    c = imp.reg.counts()
    assert c["person"]["A"] <= 150 and sum(v["B"] for v in c.values()) <= 2000


@needs_run
def test_saving_a_world_copy_changes_no_other_file(tmp_path):
    """The approved World with an empty registry saves byte-identical files besides the new entities/ folder."""
    dst = tmp_path / "w"
    shutil.copytree(W1955, dst)
    before = {p.relative_to(dst): p.read_bytes() for p in dst.rglob("*") if p.is_file()}
    reg = E.Registry()
    reg.save(dst)
    after = {p.relative_to(dst): p.read_bytes() for p in dst.rglob("*") if p.is_file()}
    assert before == after

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from kerala_sim.politics import geography
from kerala_sim.world.contract import BaseEngine, Result
from kerala_sim.world import crosswalk, runner, schema
from kerala_sim.world.errors import SchemaError
from kerala_sim.world.modes import Modes
from kerala_sim.world.state import World


def test_schema_loads_and_covers_engines():
    sch = schema.Schema.load()
    w = runner.make_world(seed=42)
    assert sch.check_engines(w.engines) == []


def test_bad_schema_rejected(tmp_path):
    # 1. kind not in KINDS
    p1 = tmp_path / "bad_kind.yaml"
    p1.write_text(
        """
version: 1
dims: {s: {size: 2, labels: [female, male]}}
fields:
  foo.bar: {kind: other, dims: [], unit: mixed, owner: foo}
""",
        encoding="utf-8",
    )
    with pytest.raises(SchemaError):
        schema.Schema.load(p1)

    # 2a. array with unknown dim
    p2a = tmp_path / "bad_array_dim.yaml"
    p2a.write_text(
        """
version: 1
dims: {s: {size: 2, labels: [female, male]}}
fields:
  foo.bar: {kind: array, dims: [unknown], unit: mixed, owner: foo}
""",
        encoding="utf-8",
    )
    with pytest.raises(SchemaError):
        schema.Schema.load(p2a)

    # 2b. blob with dims
    p2b = tmp_path / "blob_with_dims.yaml"
    p2b.write_text(
        """
version: 1
dims: {s: {size: 2, labels: [female, male]}}
fields:
  foo.bar: {kind: blob, dims: [s], unit: mixed, owner: foo}
""",
        encoding="utf-8",
    )
    with pytest.raises(SchemaError):
        schema.Schema.load(p2b)

    # 3. owner not first part of path
    p3 = tmp_path / "bad_owner.yaml"
    p3.write_text(
        """
version: 1
dims: {s: {size: 2, labels: [female, male]}}
fields:
  foo.bar: {kind: blob, dims: [], unit: mixed, owner: notfoo}
""",
        encoding="utf-8",
    )
    with pytest.raises(SchemaError):
        schema.Schema.load(p3)

    # 4. dim labels count != size
    p4 = tmp_path / "bad_dim_size.yaml"
    p4.write_text(
        """
version: 1
dims: {s: {size: 2, labels: [female, male, extra]}}
fields:
  foo.bar: {kind: blob, dims: [], unit: mixed, owner: foo}
""",
        encoding="utf-8",
    )
    with pytest.raises(SchemaError):
        schema.Schema.load(p4)


def test_shape_zeros_validate():
    sch = schema.load()
    assert sch.shape("schema_demo.pop") == (80, 101, 2, 5)
    z = sch.zeros("schema_demo.pop")
    assert z.dtype == np.float64
    assert z.shape == (80, 101, 2, 5)
    sch.validate_value("schema_demo.pop", z)

    # wrong shape
    with pytest.raises(SchemaError):
        sch.validate_value("schema_demo.pop", np.zeros((80, 100, 2, 5), dtype=np.float64))

    # wrong dtype (int)
    with pytest.raises(SchemaError):
        sch.validate_value("schema_demo.pop", np.zeros((80, 101, 2, 5), dtype=np.int64))

    # a list
    with pytest.raises(SchemaError):
        sch.validate_value("schema_demo.pop", [1.0, 2.0])


def test_convert():
    sch = schema.load()
    assert sch.convert(3.0, "Rs crore", "Rs lakh") == 300.0
    arr = np.array([1.0, 2.0, 3.0])
    res = sch.convert(arr, "Rs crore", "Rs lakh")
    assert np.array_equal(res, np.array([100.0, 200.0, 300.0]))

    with pytest.raises(SchemaError):
        sch.convert(1.0, "unknown_from", "unknown_to")


def test_array_save_load_roundtrip(tmp_path):
    class FakeDemoEngine(BaseEngine):
        key = "schema_demo"
        writes = ("schema_demo.pop", "schema_demo.capital")
        cadence = frozenset({"M"})

        def answers(self):
            return ()

        def step(self, world, tick, due, rng):
            return Result()

    eng = FakeDemoEngine()
    sch = schema.load()
    modes = Modes([])
    w = World(seed=1, engines=[eng], modes=modes, schema=sch)
    rng = np.random.default_rng(42)
    pop_arr = rng.random((80, 101, 2, 5), dtype=np.float64)
    cap_arr = rng.random((5, 13), dtype=np.float64)

    w.put("schema_demo.pop", pop_arr, "schema_demo")
    w.put("schema_demo.capital", cap_arr, "schema_demo")

    save_dir = tmp_path / "world_save"
    w.save(save_dir)

    assert (save_dir / "arrays.npz").exists()
    w_json = json.loads((save_dir / "world.json").read_text(encoding="utf-8"))
    assert w_json["state"]["schema_demo"]["pop"] == "__array__"
    assert w_json["state"]["schema_demo"]["capital"] == "__array__"

    loaded = World.load(save_dir, engines=[FakeDemoEngine()], modes=modes, schema=sch)
    loaded_pop = loaded.get("schema_demo.pop", "schema_demo")
    loaded_cap = loaded.get("schema_demo.capital", "schema_demo")

    assert loaded_pop.dtype == np.float64
    assert loaded_cap.dtype == np.float64
    assert np.array_equal(loaded_pop, pop_arr)
    assert np.array_equal(loaded_cap, cap_arr)


def test_old_world_loads(tmp_path):
    class FakeOldEngine(BaseEngine):
        key = "fake_old"
        writes = ("fake_old.val",)
        cadence = frozenset({"M"})

        def answers(self):
            return ()

        def step(self, world, tick, due, rng):
            return Result()

    eng = FakeOldEngine()
    modes = Modes([])
    w = World(seed=1, engines=[eng], modes=modes, schema=None)
    w.put("fake_old.val", {"a": 123, "b": "hello"}, "fake_old")

    save_dir = tmp_path / "old_world"
    w.save(save_dir)
    assert not (save_dir / "arrays.npz").exists()

    loaded = World.load(save_dir, engines=[FakeOldEngine()], modes=modes, schema=schema.load())
    assert loaded.state == w.state


def test_unregistered_numpy_unchanged(tmp_path):
    class FakeBlobEngine(BaseEngine):
        key = "fake_blob"
        writes = ("fake_blob.data",)
        cadence = frozenset({"M"})

        def answers(self):
            return ()

        def step(self, world, tick, due, rng):
            return Result()

    eng = FakeBlobEngine()
    modes = Modes([])
    sch = schema.load()
    w = World(seed=1, engines=[eng], modes=modes, schema=sch)
    arr = np.array([10.0, 20.0, 30.0], dtype=np.float64)
    w.put("fake_blob.data", arr, "fake_blob")

    save_dir = tmp_path / "blob_world"
    w.save(save_dir)

    w_json = json.loads((save_dir / "world.json").read_text(encoding="utf-8"))
    assert w_json["state"]["fake_blob"]["data"] == [10.0, 20.0, 30.0]
    assert not (save_dir / "arrays.npz").exists()


def test_crosswalk_communities():
    for c in crosswalk.COMMUNITIES:
        pol = crosswalk.to_politics(c)
        assert crosswalk.from_politics(pol) == c

    res = crosswalk.to_econ3(np.arange(5), axis=0)
    assert np.array_equal(res, np.array([3, 3, 4]))


def test_age_groups():
    x = np.ones(101)
    res = crosswalk.age_groups(x, axis=0)
    assert res.shape == (21,)
    assert np.array_equal(res[:20], np.full(20, 5.0))
    assert res[20] == 1.0
    assert res.sum() == 101.0


def test_taluk_slots_stable():
    s1947 = crosswalk.taluk_slots(1947)
    s2020 = crosswalk.taluk_slots(2020)
    base = geography.load_base()
    assert len(base) == 76
    for tid in base["taluk_id"]:
        assert tid in s1947
        assert tid in s2020
        assert s1947[tid] == s2020[tid]
        assert 0 <= s1947[tid] <= 75


def test_taluk_slots_with_change(monkeypatch):
    test_changes = [
        {
            "id": "c_test_999001",
            "op": "territory_add",
            "taluk_id": 999001,
            "name": "TestTaluk",
            "division": "malabar",
            "share_of_division": 0.05,
            "year": 1954,
            "approved": True,
        }
    ]
    monkeypatch.setattr(geography, "load_changes", lambda *args, **kwargs: test_changes)

    s1953 = crosswalk.taluk_slots(1953)
    assert 999001 not in s1953

    s1954 = crosswalk.taluk_slots(1954)
    assert s1954[999001] == 76
    assert crosswalk.active_slots(1954)[76] == True


def test_taluks_to_divisions():
    act = crosswalk.active_slots(1947)
    x = np.zeros(80, dtype=float)
    x[act] = 1.0

    div_sums = crosswalk.taluks_to_divisions(x, 1947, axis=0)
    assert len(div_sums) == 5

    m = geography.at(1947)
    expected_counts = np.array(
        [(m.taluks["division"] == d).sum() for d in crosswalk.DIVISIONS],
        dtype=float,
    )
    assert np.array_equal(div_sums, expected_counts)


def test_spread_classes():
    inp = np.array([1, 1, 1, 1, 1, 1, 0.6, 0, 0], dtype=float)
    out = crosswalk.spread_classes(inp)
    assert len(out) == 6
    assert np.allclose(out, 1.1)
    assert np.isclose(out.sum(), inp.sum())


def test_make_world_rejects_unregistered(tmp_path):
    base_text = Path(schema.SCHEMA_PATH).read_text(encoding="utf-8")
    lines = [line for line in base_text.splitlines() if "canon.month:" not in line]
    bad_schema_path = tmp_path / "bad_schema.yaml"
    bad_schema_path.write_text("\n".join(lines), encoding="utf-8")

    with pytest.raises(SchemaError) as exc_info:
        runner.make_world(seed=42, schema_path=bad_schema_path)
    assert "canon: write path canon.month not in schema" in str(exc_info.value)

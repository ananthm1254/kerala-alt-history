"""T-0054 items 1b and 1c: a World saved in the middle of a year resumes as the unbroken run does (the lag store is saved), and
arrays are saved as arrays, so world.json stays small."""
import json

import numpy as np
import pytest

from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World


def _fresh():
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    return w, w0


def _brief(rec: dict) -> dict:
    return {"indicators": rec["indicators"], "events": rec.get("events"), "draws": rec.get("draws"),
            "posts": rec.get("posts")}


@pytest.fixture(scope="module")
def unbroken():
    w, _ = _fresh()
    runner.run(w, "1952-01", "1952-12", canon_source=CanonSource())
    return w


def test_resume_from_a_mid_year_save_equals_the_unbroken_run(unbroken, tmp_path):
    w, w0 = _fresh()
    runner.run(w, "1952-01", "1952-06", canon_source=CanonSource())
    runner.snapshot(w, tmp_path / "s")
    assert w.lag, "the run holds a lag store"
    w2 = World.load(tmp_path / "s", w0.engines, w0.modes)
    w2.streams = Streams.from_plain(json.loads((tmp_path / "s" / "streams.json").read_text(encoding="utf-8")))
    w2.run_id = "world-run"
    assert set(w2.lag) >= {k for k, v in w.lag.items() if not type(v).__name__ == "PlanView"}
    runner.run(w2, "1952-07", "1952-12", canon_source=CanonSource())
    for lbl in (f"1952-{m:02d}" for m in range(7, 13)):
        a, b = _brief(unbroken.history[lbl]), _brief(w2.history[lbl])
        assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str), lbl


def test_arrays_are_saved_as_arrays(unbroken, tmp_path):
    unbroken.save(tmp_path / "w")
    assert (tmp_path / "w" / "world.json").stat().st_size < 1_000_000
    w0 = make_world(seed=1952)
    w2 = World.load(tmp_path / "w", w0.engines, w0.modes)
    for key in ("N", "edu", "act"):
        a, b = unbroken.state["demography"][key], w2.state["demography"][key]
        assert isinstance(b, np.ndarray)
        assert np.array_equal(a, b)


def test_an_old_save_without_a_lag_store_still_loads(tmp_path):
    w, w0 = _fresh()
    runner.run(w, "1952-01", "1952-02", canon_source=CanonSource())
    w.save(tmp_path / "w")
    p = tmp_path / "w" / "world.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    data.pop("lag")
    p.write_text(json.dumps(data), encoding="utf-8")
    w2 = World.load(tmp_path / "w", w0.engines, w0.modes)
    assert w2.lag == {}
    runner.run(w2, "1952-03", "1952-03", canon_source=CanonSource())


def test_a_lag_entry_that_is_not_plain_leaves_nothing_behind(tmp_path):
    """A lag dict holding an array and a non-plain object is dropped whole: its array must not reach the npz, and after a load the key is absent."""
    w, w0 = _fresh()
    runner.run(w, "1952-01", "1952-01", canon_source=CanonSource())
    w.lag["probe.mixed"] = {"a": np.arange(3.0), "obj": object()}
    w.lag["probe.kept"] = {"a": np.arange(3.0), "n": None}
    w.save(tmp_path / "w")
    with np.load(tmp_path / "w" / "arrays.npz") as npz:
        assert not [k for k in npz.files if k.startswith("lag:probe.mixed")]
        assert [k for k in npz.files if k.startswith("lag:probe.kept")]
    w2 = World.load(tmp_path / "w", w0.engines, w0.modes)
    assert "probe.mixed" not in w2.lag
    assert np.array_equal(w2.lag["probe.kept"]["a"], np.arange(3.0)) and w2.lag["probe.kept"]["n"] is None

"""T-0130: autonomy.stop_at halts a steering run at the named month; set_param directives act in their month; the 1958 steering file validates."""
import types

import pytest

from kerala_sim.world import steer as S
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.params import ParamsEngine
from kerala_sim.world.params_tree import ParamTree
from kerala_sim.world.runner import _steer_stop


def _world(stops, halt=None):
    return types.SimpleNamespace(halt=halt, steer={"autonomy": {"stop_at": stops}})


def test_the_run_halts_at_the_end_of_the_named_month_only():
    w = _world(["1958-06", {"month": "1958-08", "name": "planning-board", "why": "the Second Plan"}])
    _steer_stop(w, Tick(1958, 5)); assert w.halt is None
    _steer_stop(w, Tick(1958, 6)); assert w.halt["label"] == "1958-06" and w.halt["engine"] == "steer"
    w = _world(["1958-06", {"month": "1958-08", "name": "planning-board", "why": "the Second Plan"}])
    _steer_stop(w, Tick(1958, 8)); assert "planning-board" in w.halt["reason"] and "Second Plan" in w.halt["reason"]


def test_an_accepted_stop_is_passed_and_another_halt_is_kept():
    w = _world([{"month": "1958-06", "name": "budget", "accepted": "decisions in collab/scratch"}])
    _steer_stop(w, Tick(1958, 6)); assert w.halt is None
    other = {"label": "1958-06", "engine": "politics", "reason": "a government fall"}
    w = _world(["1958-06"], halt=other)
    _steer_stop(w, Tick(1958, 6)); assert w.halt is other


def test_stop_at_is_validated():
    base = {"year": 1958, "status": "approved", "seeds": {"canon": 1, "ensemble": 2}, "autonomy": {"autonomous": False, "stop_at": ["1958-6"]}}
    with pytest.raises(S.SteerError):
        S.validate(base)
    base["autonomy"]["stop_at"] = [{"month": "1958-06", "bogus": 1}]
    with pytest.raises(S.SteerError):
        S.validate(base)
    base["autonomy"]["stop_at"] = ["1958-06", {"month": "1958-08", "name": "x"}]
    S.validate(base)


def test_set_param_acts_in_its_month_once_and_an_unknown_path_fails_loudly():
    eng = ParamsEngine()
    path = next(iter(eng.tree.params))
    w = types.SimpleNamespace(steer={"directives": [{"id": "d1", "set_param": path, "value": 123, "from": "1958-07"}]}, put=lambda *a, **k: None)
    eng.step(w, Tick(1958, 6), [], None)
    assert eng.tree.value(path, "1958-07") != 123
    eng.step(w, Tick(1958, 7), [], None)
    assert eng.tree.value(path, "1958-07") == 123
    n = len(eng.tree.params[path].changes)
    eng.step(w, Tick(1958, 7), [], None)
    assert len(eng.tree.params[path].changes) == n
    w.steer["directives"][0].update({"set_param": "no.such.path", "id": "d2", "from": "1958-08"})
    with pytest.raises(Exception):
        eng.step(w, Tick(1958, 8), [], None)
    with pytest.raises(S.SteerError):
        S.validate({"year": 1958, "status": "approved", "seeds": {"canon": 1, "ensemble": 2}, "directives": [{"id": "x", "set_param": path, "value": 1}]})


def test_the_1958_steering_file_validates_and_carries_the_stops_and_pinned_bills():
    st = S.load(1958) if hasattr(S, "load") else S.validate(__import__("yaml").safe_load(S.path_for(1958).read_text(encoding="utf-8")))
    stops = [x["month"] for x in st["autonomy"]["stop_at"]]
    assert stops == ["1958-06", "1958-08"]
    ids = {sh["id"] for sh in st["shocks"]}
    assert {"teachers-service-code-1958", "foreign-investment-act-1958", "panchayats-amendment-1958"} <= ids


def test_a_pin_is_released_when_the_pinned_months_session_sat_before_it():
    """A-LG-P3 (T-0131): spring 1958 sat 4-25 February, so a pin to March was never reached (the Foreign Investment Act waited until July)."""
    from kerala_sim.legislature.engine import Legislature as L
    b = types.SimpleNamespace(canon_session="1958-03")
    me = types.SimpleNamespace(session={"id": "1958-spring", "dates": ["1958-02-04", "1958-02-25"]})
    me._canon_in_session = lambda bb, sid: sid == "1958-spring"
    assert L._pin_reached(me, b, "1958-02-10")                       # the session ends before March: released now
    me.session["dates"][-1] = "1958-03-04"
    assert not L._pin_reached(me, b, "1958-02-10")                   # a sitting in March remains: wait for the pinned month
    assert L._pin_reached(me, b, "1958-03-02")
    me.session = {"id": "1958-budget", "dates": ["1958-07-07"]}
    assert not L._pin_reached(me, b, "1958-02-10")                   # another session's sittings do not release it

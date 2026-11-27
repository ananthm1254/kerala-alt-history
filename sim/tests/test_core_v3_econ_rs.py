"""V3-285: the switch for the Rust engine kerala_econ (econ_rs.on). Off is the default and the legacy engine alone; on adds a shadow tick."""
import pickle
import sys

import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

pytestmark = pytest.mark.xdist_group("econ_rs")
KEYS = ("gdp", "cpi", "poverty", "cover", "C", "I", "X", "M", "reserves", "deposits", "loans", "revenue", "hh_money", "pop")
MONTHS = 14


def _run(lv, months=MONTHS):
    sim = build(seed=1962, levers=lv)
    return sim, [sim.step() for _ in range(months)]


def test_off_by_default_and_never_imports(monkeypatch):
    monkeypatch.setitem(sys.modules, "kerala_econ", None)       # any import now raises
    lv = Levers.load()
    assert lv.at("econ_rs.on", "1962-01") == 0
    _, rows = _run(lv)
    assert all("econ_rs" not in r for r in rows)


def test_lever_table_without_the_switch_runs_legacy(monkeypatch):
    """Approved pickles made before V3-285 carry a lever table with no econ_rs.on."""
    monkeypatch.setitem(sys.modules, "kerala_econ", None)
    lv = Levers.load()
    del lv.t["econ_rs.on"], lv.t["econ_rs.flows"]
    _, rows = _run(lv, 2)
    assert all("econ_rs" not in r for r in rows)


def test_on_without_the_module_says_how_to_switch_off(monkeypatch):
    monkeypatch.setitem(sys.modules, "kerala_econ", None)
    lv = Levers.load()
    lv.set("econ_rs.on", 1, "1962-01")
    with pytest.raises(RuntimeError, match="econ_rs.on to 0"):
        _run(lv, 1)


def test_on_is_a_shadow_and_can_be_switched_off_again():
    pytest.importorskip("kerala_econ")
    _, off = _run(Levers.load())
    lv = Levers.load()
    lv.set("econ_rs.on", 1, "1962-01")
    lv.set("econ_rs.on", 0, "1963-01")                          # back to the legacy engine alone
    _, on = _run(lv)
    for a, b in zip(off, on):
        for k in KEYS:
            assert a[k] == b[k], (a["label"], k)
    assert [("econ_rs" in r) for r in on] == [True] * 12 + [False] * (MONTHS - 12)
    assert (on[11]["econ_rs"]["year"], on[11]["econ_rs"]["month"]) == (1962, 12)


def test_shadow_survives_a_pickled_run():
    pytest.importorskip("kerala_econ")
    lv = Levers.load()
    lv.set("econ_rs.on", 1, "1962-01")
    sim, _ = _run(lv, 3)
    copy = pickle.loads(pickle.dumps(sim))
    assert sim.step()["econ_rs"] == copy.step()["econ_rs"]

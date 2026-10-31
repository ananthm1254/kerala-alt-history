"""T-0059: bus handlers of politics (params/impacts/politics.yaml), the relative unemployment input (L03), and the 1949-51 guard."""
import sys

import pytest

from kerala_sim import paths
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.politics import Politics
from kerala_sim.world import news

sys.path.insert(0, str(paths.SIM / "tests" / "channels"))


def test_impact_rows_are_valid_news_specs_and_keep_the_legacy_strike_size():
    p = Politics()
    imp = p._impacts()
    legacy = news.load()["hazards"]["strike"]
    for kind in ("strike", "flood", "bank_failed", "load_shedding", "wage_settlement"):
        spec = {k: v for k, v in imp[kind].items() if k != "assumption"}
        news._validate_spec(spec)
    assert imp["strike"]["grievance"] == legacy["grievance"] and imp["strike"]["approval"] == legacy["approval"] and imp["strike"]["months"] == legacy["months"]
    assert "epidemic_outbreak" not in imp                     # the health path already counts it


def test_handle_adds_news_from_1952_not_before_and_skips_hazard_made_strikes():
    p = Politics()
    ev = {"kind": "flood", "id": "ev-1", "source": "disasters"}
    p.handle(None, Tick(1951, 6), ev, None)
    assert p.news_active == []
    p.handle(None, Tick(1952, 6), ev, None)
    assert len(p.news_active) == 1 and p.news_active[0]["left"] == 4
    p.handle(None, Tick(1952, 6), {"kind": "strike", "id": "ev-2", "source": "hazards"}, None)
    assert len(p.news_active) == 1
    p.handle(None, Tick(1952, 6), {"kind": "strike", "id": "ev-3", "source": "labour"}, None)
    assert len(p.news_active) == 2


def test_unemployment_input_is_relative_to_the_handover_level():
    class W:
        def __init__(self, u):
            self.u = u

        def get(self, path, reader):
            return {"unemployment_rate": self.u}
    p = Politics()
    assert p._unemployment_in(W(0.07), Tick(1951, 12)) is None
    assert p._unemployment_in(W(0.07), Tick(1952, 1)) == pytest.approx(0.10)       # no jump at the handover
    assert p._unemployment_in(W(0.105), Tick(1952, 6)) == pytest.approx(0.15)      # +50% unemployment, +50% on the default
    assert p._unemployment_in(W(0.0), Tick(1952, 7)) is None


def test_the_engine_lists_its_handles_and_a_1952_world_holds_u0(tmp_path):
    from _plant import world_before_june
    w = world_before_june()
    pol = w.by_key["politics"]
    assert set(pol.handles) == {"strike", "flood", "bank_failed", "load_shedding", "wage_settlement", "act_passed", "policy_adopted"}
    assert pol._u0 > 0.0
    pol.save(tmp_path)
    other = Politics()
    other.load(tmp_path)
    assert other._u0 == pol._u0

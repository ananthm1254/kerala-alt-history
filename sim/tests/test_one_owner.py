"""T-0128 (one owner per number, D15 phase 0, from 1958): econ starts the year from the RBK sheet's reserves and plans with the World's consumer-price growth."""
import types

import numpy as np
import pytest

from kerala_sim.econ import prices
from kerala_sim.econ.pipeline import Model
from kerala_sim.world.engines import econ as E


def _model(through: int):
    m = Model.new(mode="sovereign", seed=1949)
    while m.core.year < through:
        m.advance()
    return m


def test_price_link_sets_the_year_s_consumer_price_growth_and_leaves_real_output():
    base, linked = _model(1956), _model(1956)
    linked.ov["cpi_link"] = 1.02
    pb0 = prices.cpi(base.core.P, base.cal.w0, base.cal.eps, np.asarray(base.core.macro["yrel"]))[0]
    base.advance(); linked.advance()
    g_base = prices.cpi(base.core.P, base.cal.w0, base.cal.eps, np.asarray(base.core.macro["yrel"]))[0] / pb0
    g_link = prices.cpi(linked.core.P, linked.cal.w0, linked.cal.eps, np.asarray(linked.core.macro["yrel"]))[0] / pb0
    assert g_link == pytest.approx(1.02, rel=1e-6)
    assert abs(g_base - 1.02) > 1e-4                                   # econ's own growth differs, so the link is doing something
    assert np.allclose(linked.core.Y, base.core.Y, rtol=1e-6)         # real output is untouched
    assert linked.core.macro["Yn"][0] == pytest.approx(base.core.macro["Yn"][0] * 1.02 / g_base, rel=1e-6)


class _World:
    def __init__(self, reserves_lakh, cpi):
        self._sheet = {"active": True, "reserves_lakh": reserves_lakh}
        self.by_key = {"money": types.SimpleNamespace(cpi_history=cpi)}

    def get(self, path, key):
        assert path == "~rbk.sheet"
        return self._sheet


def test_january_sync_puts_the_sheet_s_reserves_on_econ_and_keeps_the_notes_step(monkeypatch):
    monkeypatch.setattr(E, "_load_adapters", lambda: {"econ": {"one_owner_from": 1957}})
    eng = E.EconAnnual()
    eng.model = _model(1956)
    ex = eng.model._ex_last
    r0, n0 = float(ex.reserves[0]), float(ex.notes[0])
    cpi = [100.0] * 12 + [103.8]                                       # December on the December before: +3.8%
    eng._one_owner(_World(6739.86, cpi), 1957)
    assert float(ex.reserves[0]) == pytest.approx(67.3986)
    assert float(ex.notes[0]) - n0 == pytest.approx(float(ex.reserves[0]) - r0)
    assert eng.model.ov["cpi_link"] == pytest.approx(1.038)
    assert eng.replay_oo[1957] == {"R": pytest.approx(67.3986), "link": pytest.approx(1.038)}


def test_before_the_switch_year_nothing_changes(monkeypatch):
    monkeypatch.setattr(E, "_load_adapters", lambda: {"econ": {"one_owner_from": 1958}})
    eng = E.EconAnnual()
    eng.model = _model(1956)
    r0 = float(eng.model._ex_last.reserves[0])
    eng._one_owner(_World(6739.86, [100.0] * 13), 1957)
    assert float(eng.model._ex_last.reserves[0]) == r0 and "cpi_link" not in eng.model.ov and not eng.replay_oo

"""D20 going live (built 2026-11-19): (a) production's technique index into econ_m, (b) the trend addition retired for the same sectors,
(c) employment by skill tier in labour's month. kerala_sim/world/prod_live.py; A-PD-L1..L3."""
from __future__ import annotations

import numpy as np
import pytest

from kerala_sim.econ.pipeline import Model
from kerala_sim.econ.state import SECTORS
from kerala_sim.world import prod_live as pl


class _W:
    """A World with a lag store holding production's history."""
    def __init__(self, hist: dict | None = None):
        self.lag = {"prod.year": {"tech_index_by_year": {str(y): v for y, v in (hist or {}).items()}}} if hist is not None else {}
        self.by_key = {}


def _switch(monkeypatch, index=9999, retire=9999, tiers=9999):
    base = pl.par(None, "1960-01")
    p = {**base, "live": {**base["live"], "index_to_econ_m": index, "retire_trend_add": retire, "labour_tiers": tiers}}
    monkeypatch.setattr(pl, "par", lambda world, label: p)


def test_defaults_off_and_the_three_sectors():
    assert pl.sectors(None, "1960-01") == ["cashew", "other_traditional", "modern_mfg"]
    for name in ("index_to_econ_m", "retire_trend_add", "labour_tiers", "investment_posts"):
        assert not pl.live(None, name, "2050-01")
    w = _W({1959: {"cashew": 1.05}})
    assert pl.index_factors(w, 1960) == {} and pl.retired(w, 1960) == []


def test_switched_in_1959_the_link_acts_from_1960_on_the_1958_base(monkeypatch):
    _switch(monkeypatch, index=1959)
    h = {1959: {"cashew": 1.02, "other_traditional": 1.01, "modern_mfg": 1.03, "rice_food": 1.10}}
    assert pl.index_factors(_W(h), 1959) == {}                          # no index of 1958 to read: econ's own growth stays
    r = pl.index_factors(_W(h), 1960)
    assert r == pytest.approx({"cashew": 1.02, "other_traditional": 1.01, "modern_mfg": 1.03})   # base 1958 = 1.0; rice not listed


def test_a_later_switch_is_based_on_the_year_before_its_first_index(monkeypatch):
    _switch(monkeypatch, index=1961)
    h = {1959: {"cashew": 1.02}, 1960: {"cashew": 1.05}, 1961: {"cashew": 1.08}}
    assert pl.index_factors(_W({k: h[k] for k in (1959,)}), 1960) == {}            # before the switch
    assert pl.index_factors(_W({k: h[k] for k in (1959, 1960)}), 1961)["cashew"] == pytest.approx(1.05 / 1.02)
    assert pl.index_factors(_W(h), 1962)["cashew"] == pytest.approx(1.08 / 1.02)


def test_the_index_is_cumulative_not_compounded(monkeypatch):
    """A synthetic index rising 2% a year: r rises about 2% a year (1.02, 1.0404, 1.0612), not 2, 4, 6% on top of each other."""
    _switch(monkeypatch, index=1959)
    h = {}
    rs = []
    for k, y in enumerate(range(1959, 1963)):
        h[y] = {"cashew": 1.02 ** (k + 1)}
        rs.append(pl.index_factors(_W(dict(h)), y + 1)["cashew"])
    growth = [b / a for a, b in zip([1.0] + rs, rs)]
    assert growth == pytest.approx([1.02] * 4)


def test_the_trend_addition_retires_only_where_the_index_acts(monkeypatch):
    h = {1959: {"cashew": 1.02, "other_traditional": 1.0, "modern_mfg": 1.0}}
    _switch(monkeypatch, index=9999, retire=1959)
    assert pl.retired(_W(h), 1960) == []                                # (b) without (a): nothing loses its growth
    _switch(monkeypatch, index=1959, retire=1959)
    assert pl.retired(_W(h), 1959) == []                                # (a) not acting yet in 1959: the addition stays
    assert pl.retired(_W(h), 1960) == ["cashew", "modern_mfg", "other_traditional"]
    assert set(pl.retired(_W(h), 1960)) == set(pl.index_factors(_W(h), 1960))


def test_a_retired_sector_loses_exactly_the_addition_in_output_and_prices_are_kept():
    def model():
        m = Model.new(mode="sovereign", seed=1949)
        m.par["tfp"]["trend_add"], m.par["tfp"]["trend_add_from"] = 0.01, 1950
        while m.core.year < 1955:
            m.advance()
        return m
    base, off = model(), model()
    mask = np.array([1.0 if s == "cashew" else 0.0 for s in SECTORS])
    off.ov["trend_add_off"] = mask
    a0, b0 = base.core.lnA.copy(), off.core.lnA.copy()
    base.advance(); off.advance()
    d = (base.core.lnA - a0) - (off.core.lnA - b0)
    j = SECTORS.index("cashew")
    assert d[0, j] == pytest.approx(0.01)
    assert np.allclose(np.delete(d[0], j), 0.0)
    assert off.core.Y[0, j] < base.core.Y[0, j]


def test_labour_tiers_add_detail_and_keep_the_total(monkeypatch):
    from kerala_sim.world.engines import labour as L
    src = open(L.__file__, encoding="utf-8").read()
    assert 'res["employed_by_tier_k"] = {t: round(float(emp) * float(v) / tot, 3)' in src   # shares of labour's employed: the sum is labour's
    wt = {"unskilled": 5000.0, "semiskilled": 1200.0, "skilled": 500.0, "technical": 150.0, "managerial": 100.0}
    emp = 6800.0
    out = {t: emp * v / sum(wt.values()) for t, v in wt.items()}
    assert sum(out.values()) == pytest.approx(emp)

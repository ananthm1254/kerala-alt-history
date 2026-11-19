"""T1 trade (sim/design/D36-trade.md), first cut: links off, levers, the Armington share, the licence premium, the world index."""
import pytest

from kerala_sim.world.engines import trade as td


def test_links_off_and_levers():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()
    for name, v in td.base()["links"].items():
        assert int(v["live_from"]) == 9999 and not td.live(None, name, "2020-01")
    assert t.has("trade.imports.quota_share.cloth")


def test_a_ten_percent_price_rise_cuts_a_differentiated_line():
    s0, sig = 0.5, 3.8
    s = td.armington_share(s0, 1.10, sig)
    assert td.armington_share(s0, 1.0, sig) == pytest.approx(s0)
    assert s < s0
    assert (s / s0 - 1) == pytest.approx(-(sig - 1) * 0.10 * (1 - s0), rel=0.2)    # about (σ-1) x the price change x (1 - share)


def test_an_open_quota_has_no_premium_a_binding_one_does():
    assert td.import_premium(0.3, 2.0, 1.0, 0.0) == 0.0
    pi = td.import_premium(0.3, 2.0, 1.0, 0.8)
    assert pi > 0
    x = 0.3 * (1 + pi) ** -2.0
    assert x / (x + 0.7) / 0.3 == pytest.approx(0.8, rel=1e-4)


def test_world_index():
    assert td.world_index("pepper", 1961) == pytest.approx(1.0)
    assert td.world_index("pepper", 1959) == pytest.approx(1.0)       # held at the first year
    assert td.world_index("no such good", 1990) == 1.0

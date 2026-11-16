"""D22 G6 (T-0139): the stock market (shadow)."""
import copy

import numpy as np
import pytest

from kerala_sim.world import stock_market as sm

PAR = sm.load_params()
LEV = {"premium": 0.045, "growth": 0.05, "controller_discount": 0.30}


class Reg:
    def __init__(self):
        self.entities = {"firm:a": {"name": "A", "capital": 100.0, "listed": True},
                         "firm:b": {"name": "B", "capital": 300.0, "listed": True},
                         "firm:c": {"name": "C", "capital": 50.0}}


def book():
    acc = {"firm:a": {"profit": 10.0, "own_equity": 100.0}, "firm:b": {"profit": 24.0, "own_equity": 300.0}}
    return sm.open_book(Reg(), acc, 10, 150.0, 0.055, LEV, PAR)


def test_fundamental_gives_india_dividend_yields():
    f = sm.fundamental(10.0, 0.055, 0.045, 0.05, 0.02)
    assert 0.046 <= 10.0 * 1.05 / f <= 0.056                 # India 1956-62 variable-dividend yields 4.6-5.6%
    assert sm.fundamental(10.0, 0.01, 0.0, 0.05, 0.02) == pytest.approx(10.0 * 1.05 / 0.02)   # the floor


def test_opening_book_named_and_basket():
    b = book()
    assert set(b["shares"]) == {"firm:a", "firm:b", sm.BASKET}
    assert b["shares"][sm.BASKET]["listings"] == 8
    assert all(s["price"] == 1.0 for s in b["shares"].values())


def test_issue_does_not_move_the_index():
    b = book()
    sm.month_step(b, 0.055, LEV, PAR, 0.0, 1.0, 0.0)
    ix = b["index"]
    rec = sm.issue(b, "firm:a", 20.0, True, LEV, PAR)
    assert rec["issue_price"] == pytest.approx(0.7 * rec["market_price"]) and rec["oversubscription"] > 1.4
    sm.reprice(b, 0.055, LEV, PAR)
    assert b["shares"]["firm:a"]["price"] == pytest.approx(rec["market_price"])
    v0 = sm.value(b)
    sm.set_dividends(b, {}, 14, PAR)                          # four new basket listings
    sm.reprice(b, 0.055, LEV, PAR)
    assert sm.value(b) > v0 and b["index"] == ix


def test_higher_bond_yield_lowers_prices():
    b = book()
    r1 = sm.month_step(copy.deepcopy(b), 0.055, LEV, PAR, 0.0, 1.0, 0.0)
    r2 = sm.month_step(copy.deepcopy(b), 0.075, LEV, PAR, 0.0, 1.0, 0.0)
    assert r2["index"] < r1["index"]


def test_trend_share_is_a_share_and_crash_falls():
    m = sm.new_mood()
    m = sm.mood_step(m, PAR, 0.0, 0.0, 0.5)                    # crash_u 0 < any hazard: a crash
    assert m["crash"] and m["x"] == pytest.approx(np.log(1 - 0.2))
    for e in np.random.default_rng(1).standard_normal(200):
        m = sm.mood_step(m, PAR, float(e), 1.0, 0.0)
        assert 0.0 <= m["n_c"] <= 1.0 and abs(m["x"]) <= PAR["mood"]["x_cap"]


def test_crash_frequency_in_the_india_band():
    """India: falls of 26% (1956-57) and 17% (1962-63), two in eight years. 15%-in-12-months episodes a decade must be 1.5-4."""
    ev = []
    for s in range(150):
        rng = np.random.default_rng(s)
        m, h = sm.new_mood(), [100.0]
        for _ in range(120):
            m = sm.mood_step(m, PAR, float(rng.standard_normal()), float(rng.random()), float(rng.random()))
            h.append(100 * np.exp(m["x"]))
        n, t = 0, 12
        while t < len(h):
            if sm.drawdown_12m(h[:t + 1]) >= 0.15:
                n, t = n + 1, t + 12
            else:
                t += 1
        ev.append(n)
    assert 1.5 <= np.mean(ev) <= 4.0


def test_holders_sum_to_market_value():
    b = book()
    integ = {"firm:a": {"public:kerala": 0.4, "group:x": 0.6}, "firm:b": {"state:kerala": 1.0}}
    h = sm.holders(b, integ, PAR, 0.5)
    assert sum(h.values()) == pytest.approx(sm.value(b))
    fl = sm.float_shares(integ, PAR, 0.5)
    assert fl == {"firm:a": 0.4, "firm:b": 0.0, sm.BASKET: 0.5}


def test_world_publishes_market():
    from kerala_sim import paths
    from kerala_sim.world.modes import Modes
    from kerala_sim.world.registry import load_engines
    from kerala_sim.world.runner import run as wrun
    from kerala_sim.world.state import World
    src = paths.RUNS / "world-1958-01_1958-12-steer-s1958/world_approved"
    if not src.is_dir():
        pytest.skip("approved 1958 world not present")
    eng = [e for e in load_engines(paths.SIM / "params" / "engines.yaml") if e.key != "worldtrade"]
    w = World.load(src, engines=eng, modes=Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml"))
    wrun(w, "1959-01", "1959-12")
    m = w.state["finance"]["market"]
    assert m["listings"] == m["kit_listings"]
    assert 0.01 <= m["cap_gdp"] <= 0.12 and 0.04 <= m["dividend_yield"] <= 0.07
    assert sum(m["holders"].values()) == pytest.approx(m["cap"], rel=1e-3)


def test_expected_dividend_is_the_lintner_target_and_learns():
    assert sm.expected_dividend({"profit": 20.0}, 0.5, PAR) == 10.0
    assert sm.expected_dividend({"profit": 0.0, "own_equity": 100.0}, 0.5, PAR) == pytest.approx(5.0)   # the opening sheet
    assert sm.expected_dividend({"profit": -5.0}, 0.5, PAR) == 0.0
    b = book()
    d0 = b["shares"]["firm:a"]["dividend"]
    sm.set_dividends(b, {"firm:a": {"profit": 30.0}}, 10, PAR, {"firm:a": 0.5})
    assert b["shares"]["firm:a"]["dividend"] == pytest.approx(d0 + 0.5 * (15.0 - d0))

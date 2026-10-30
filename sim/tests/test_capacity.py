"""T-0058: the capacity kit (steady state, lag, depreciation), the engine's opening stocks, the power shortfall, the relief exclusion and the health reader."""
import numpy as np
import pytest

from kerala_sim.world.engines import capacity as C
from kerala_sim.world.kits import capacity as ck
from kerala_sim.world.kits import disease as dk

CFG = C.config()


def run(st, spends):
    return [ck.step(st, s)["stock"] for s in spends]


def test_stock_is_steady_at_the_opening_real_spending():
    st = ck.new_stock(1000.0, 0.04, 12)
    out = run(st, [200.0] * 48)
    assert max(out) == pytest.approx(1000.0, rel=1e-9) and min(out) == pytest.approx(1000.0, rel=1e-9)


def test_extra_spending_arrives_after_the_lag_and_depreciation_works():
    st = ck.new_stock(1000.0, 0.04, 12)
    out = run(st, [200.0] + [300.0] * 59)
    assert out[0] == pytest.approx(1000.0, rel=1e-3)
    assert out[11] < 1000.0 + 1e-6 or out[11] == pytest.approx(out[0], rel=1e-3)      # nothing built reaches the stock inside the lag (depreciation only)
    assert out[30] > out[11]                                                          # then the stock grows
    assert out[-1] < 1000.0 * 1.5 / 1.0 and out[-1] > 1000.0
    # the long-run stock at 1.5x spending is 1.5x (steady state of the same rule)
    st2 = ck.new_stock(1000.0, 0.04, 12)
    long = run(st2, [200.0] + [300.0] * 1199)
    assert long[-1] == pytest.approx(1500.0, rel=0.02)
    st3 = ck.new_stock(1000.0, 0.04, 12)
    assert run(st3, [200.0] + [0.0] * 599)[-1] < 150.0            # no spending: only exp(-0.04 x 50 years) of the stock is left


def test_longer_lag_delays_the_response():
    a, b = ck.new_stock(1000.0, 0.04, 6), ck.new_stock(1000.0, 0.04, 24)
    ra, rb = run(a, [200.0] + [400.0] * 40), run(b, [200.0] + [400.0] * 40)
    assert ra[12] > rb[12]


def test_power_shortfall():
    assert ck.power_shortfall(38.5, 32.4) == 0.0
    assert ck.power_shortfall(38.5, 42.0) == pytest.approx(1 - 38.5 / 42.0)
    assert ck.power_shortfall(38.5, 0.0) == 0.0


def test_opening_stocks_carry_their_sources_and_the_heads_exist_in_econs_budget():
    h = CFG["heads"]
    assert h["teachers"]["stock0"] / 3.0 == pytest.approx(9100.0)             # 9,100 schools x 3 teachers
    assert 5448 + 3577 + 122 - 100 <= 9100 <= 5448 + 3577 + 122 + 100        # T-C Feb 1953 [S] + Malabar 1950-51 [W]
    assert 6700 <= h["beds"]["stock0"] <= 7600                                 # interpolated 1952 and the 1956 Kerala figure [S]
    assert h["beds"]["share"] + h["dispensaries"]["share"] == pytest.approx(1.0)
    import sys
    from kerala_sim import paths
    sys.path.insert(0, str(paths.SIM / "tests" / "channels"))
    from _plant import world_before_june
    w = world_before_june()
    heads = w.state["econ"]["budget"]["heads"]
    for hd in h.values():
        assert hd["budget_head"] in heads
    st = w.state["capacity"]["stocks"]["stocks"]
    assert st["teachers"] == pytest.approx(27300.0, rel=1e-6)                   # inside the build lag 1952 does not move the stock
    assert w.state["development"]["power"]["shortfall"] == 0.0                  # supply 38.5 MW over a 32.4 MW base load in 1952


def test_flood_repair_is_taken_out_of_the_roads_head():
    class W:
        def get(self, path, reader):
            assert path == "~disasters.ledger"
            return [{"year": 1953, "head": "public works", "lakh": 7.5}, {"year": 1953, "head": "other", "lakh": 3.0}, {"year": 1954, "head": "public works", "lakh": 9.0}]
    assert C.Capacity()._relief_lakh(W(), 1953) == pytest.approx(7.5)


def test_beds_index_moves_health_mortality_the_right_way():
    cap = np.array([0.78, 0.78, 0.32, 0.32])
    base = dk.other_mult(0.0, 20.0, cap, cap, 0.2)
    more = dk.other_mult(0.0, 20.0, cap * 1.2, cap, 0.2)
    assert np.all(more < base)


def test_a_first_year_raise_is_not_the_baseline():
    """T-0064 (gate B loop 4): with the status-quo spending as a parameter (A-FC-5), a head raised 20% in the first year only adds units, and the
    stock returns towards S0 after the year; it never ends below the status-quo path. Before, the first month's spending was the baseline, so the
    next year's normal budget read as a cut and the stock fell below S0."""
    base = ck.new_stock(1000.0, 0.04, 12, spend0=200.0)
    raised = ck.new_stock(1000.0, 0.04, 12, spend0=200.0)
    b = run(base, [200.0] * 72)
    r = run(raised, [240.0] * 12 + [200.0] * 60)
    assert max(abs(x - 1000.0) for x in b) < 1e-9
    assert all(x >= y - 1e-9 for x, y in zip(r, b)) and max(r) > 1000.0 + 5.0


def test_the_engine_heads_carry_the_status_quo_spending():
    for name, h in CFG["heads"].items():
        assert float(h["spend0_lakh"]) > 0.0, name
    eng = C.Capacity()
    assert eng.heads["beds"]["spend0"] == pytest.approx(103.0 * 0.7)

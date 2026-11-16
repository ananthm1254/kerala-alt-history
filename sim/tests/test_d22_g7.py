"""D22 G7 (T-0140): commodity markets (shadow)."""
import pytest

from kerala_sim.world import commodity_market as cm

PAR = cm.load_params()
LEV = {"depth": 4.0, "kappa": 0.10, "waste": 0.03, "carry": 0.085, "floor": 0.85, "ceiling": 1.20, "stock_months": 1.0, "fund": 50.0}
Q = 20000 / 12
GOOD = dict(PAR["goods"]["pepper"])


@pytest.mark.parametrize("r,S_prev", [(0.8, 0.0), (0.9, 500.0), (1.0, 2000.0), (1.2, 0.0), (0.7, 3000.0)])
def test_storage_arbitrage_holds(r, S_prev):
    s = cm.storage(S_prev, r, Q, LEV, PAR)
    gap, _, _ = cm.arbitrage_gap(s["stock"], S_prev, r, Q, LEV, PAR["storage"]["release"])
    assert s["stock"] >= 0
    if s["stock"] > 0 and s["stock"] < PAR["storage"]["max_months"] * Q:
        assert abs(gap) < 1e-8                                # no profit left in carrying one more tonne
    else:
        assert gap <= 1e-8 or s["stock"] == PAR["storage"]["max_months"] * Q


def test_stockout_when_price_above_its_mean():
    assert cm.storage(0.0, 1.3, Q, LEV, PAR)["stockout"]
    assert cm.storage(0.0, 0.7, Q, LEV, PAR)["stock"] > 0


def test_selective_control_releases_stocks_and_lowers_the_price():
    lo = cm.storage(0.0, 0.7, Q, LEV, PAR)
    hi = cm.storage(0.0, 0.7, Q, dict(LEV, carry=0.085 + 3 * 0.02), PAR)
    assert hi["stock"] < lo["stock"] and hi["price"] < lo["price"]


def test_salant_attack_on_a_low_stock_scheme():
    sc = cm.new_scheme(dict(LEV, stock_months=0.1), Q)
    ev = cm.scheme_step(sc, 1.1, 1.4, Q, GOOD["value_per_t"], LEV, PAR)
    assert ev["kind"] == "salant_attack" and sc["status"] == "collapsed" and sc["stock"] == 0.0


def test_well_stocked_scheme_holds_the_ceiling():
    sc = cm.new_scheme(dict(LEV, stock_months=12.0), Q)
    ev = cm.scheme_step(sc, 1.3, 1.3, Q, GOOD["value_per_t"], LEV, PAR)
    assert ev == {} and sc["status"] == "on" and sc["sold"] > 0
    assert cm.defended_price(1.3, sc, LEV) == 1.2


def test_floor_collapses_when_the_fund_runs_out():
    sc = cm.new_scheme(dict(LEV, fund=0.5), Q)
    ev = cm.scheme_step(sc, 0.5, 0.5, Q, GOOD["value_per_t"], LEV, PAR)
    assert ev["kind"] == "fund_exhausted" and sc["fund"] == 0.0


def test_futures_ban_and_corner_hazard():
    shut = cm.futures(GOOD, "1960-01", 1.0, 0.0, 0.1, 0.085, 0.2, dict(LEV, ban=True), PAR, 0.0, 0.0, False)
    assert not shut["open"] and shut["oi_speculators"] == 0
    a = cm.futures(GOOD, "1960-01", 1.0, 0.0, 0.1, 0.085, 0.2, LEV, PAR, 0.0, 1.0, False)
    b = cm.futures(GOOD, "1960-01", 1.0, 0.0, 0.1, 0.085, 0.6, LEV, PAR, 0.0, 1.0, False)
    assert b["corner_hazard"] > a["corner_hazard"] and a["oi_hedgers"] > 0
    assert cm.futures(GOOD, "1955-01", 1.0, 0.0, 0.1, 0.085, 0.2, LEV, PAR, 0.0, 0.0, False)["open"] is False


def test_world_publishes_commodities():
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
    wrun(w, "1959-01", "1959-06")
    c = w.state["finance"]["commodities"]
    assert set(c["goods"]) == {"pepper", "rubber", "coconut_oil"}
    for g in c["goods"].values():
        assert g["stock_t"] >= 0 and g["futures"]["open"]

"""D22 G5 (T-0137): the RBK's domestic block, supervision, the paper market, repression revenue, external lenders (shadow)."""
import numpy as np
import pytest

from kerala_sim.world import banks as bk
from kerala_sim.world import rbk_block as rb

PAR = rb.load_params()
ZERO = {"inflation": 0.0, "cover": 0.0, "credit_gap": 0.0, "stress": 0.0, "financing": 0.0, "speculation": 0.0}


def lev():
    from kerala_sim.world.engines.finance import Finance
    return Finance().rbk_levers(None, "1959-01")


def test_menu_is_era_gated_and_bounded():
    ids = [m["id"] for m in rb.menu(PAR, dict(PAR["opening"]), "1959-06")]
    assert ids[0] == "hold" and "rate_up_one" in ids
    assert not any(i.startswith(("crr", "slr", "selective", "ceiling", "refinance")) for i in ids)   # no law yet
    top = dict(PAR["opening"], bank_rate=0.12)
    assert "rate_up_half" not in [m["id"] for m in rb.menu(PAR, top, "1959-06")]


def test_loss_rule_holds_at_target_and_tightens_on_inflation():
    opts = rb.menu(PAR, dict(PAR["opening"]), "1959-06")
    w = rb.weights(PAR, 0.0)
    assert rb.choose_loss(ZERO, opts, PAR, w)[0]["id"] == "hold"
    move, _ = rb.choose_loss(dict(ZERO, inflation=0.06), opts, PAR, w)
    assert move["instrument"] == "bank_rate" and move["step"] > 0
    move, _ = rb.choose_loss(dict(ZERO, inflation=-0.06), opts, PAR, w)
    assert move["step"] < 0


def test_choice_is_deterministic():
    opts = rb.menu(PAR, dict(PAR["opening"]), "1959-06")
    g = dict(ZERO, inflation=0.02, cover=-2.0, credit_gap=0.05)
    assert rb.choose_loss(g, opts, PAR, rb.weights(PAR, 0))[1] == rb.choose_loss(g, opts, PAR, rb.weights(PAR, 0))[1]


def test_fiscal_dominance_raises_the_financing_weight():
    assert rb.weights(PAR, 900.0)["financing"] == pytest.approx(3 * rb.weights(PAR, 100.0)["financing"])


def test_ladder():
    opts = rb.menu(PAR, dict(PAR["opening"]), "1959-06")
    x = {"cover": 3.0}
    assert rb.choose_ladder(x, dict(ZERO, cover=-6.0), opts, PAR)["id"] == "rate_up_one"
    x = {"cover": 10.0}
    assert rb.choose_ladder(x, dict(ZERO, cover=1.0, stress=0.9), opts, PAR)["id"] == "hold"   # refinance not yet a power: falls through
    assert rb.choose_ladder(x, dict(ZERO, cover=1.0, credit_gap=0.1), opts, PAR)["id"] == "suasion"


def test_fit_staff_recovers_a_synthetic_table():
    rng = np.random.default_rng(0)
    E = PAR["staff"]["bank_rate"]
    pairs = [(u, {k: E[k] * u + rng.normal(0, 0.01) for k in rb.TARGETS}) for u in (0.5, 1.0, -1.0, 2.0) for _ in range(5)]
    fit = rb.fit_staff({"bank_rate": pairs})["bank_rate"]
    for k in rb.TARGETS:
        assert fit[k] == pytest.approx(E[k], abs=0.02)


def test_paper_market_devolvement_is_the_shortfall_and_a_liquidity_ratio_finances_it():
    L = lev()
    f = {"ask": 1100.0, "coupon": 0.04, "yield": 0.055, "bank_deposits": 9700.0, "d_bank_deposits": 500.0, "bank_paper": 1000.0,
         "d_coop_deposits": 10.0, "output": 74000.0, "deficit": 2000.0}
    a = rb.paper_market(f, L, dict(PAR["opening"]), "1959-12")
    assert a["devolvement"] == pytest.approx(max(0.0, a["ask"] - a["capacity"]))
    assert a["raised"] + a["devolvement"] == pytest.approx(a["ask"])
    b = rb.paper_market(f, L, dict(PAR["opening"], liquidity_ratio=0.20), "1959-12")
    assert b["captive"]["banks"] == pytest.approx(0.20 * 9700 - 1000) and b["devolvement"] < a["devolvement"]
    c = rb.paper_market(dict(f, coupon=0.07), L, dict(PAR["opening"]), "1959-12")
    assert c["voluntary"]["banks"] > a["voluntary"]["banks"]


def test_repression_revenue():
    r = rb.repression({"yield": 0.06, "coupon": 0.04, "paper_outside_rbk": 1000.0, "bank_reserves": 100.0, "inflation": 0.05,
                       "currency": 2000.0, "revenue": 1000.0, "output": 10000.0})
    assert r["total"] == pytest.approx(20.0 + 6.0 + 100.0) and r["share_revenue"] == pytest.approx(0.126)


def test_external_lenders():
    s = rb.lender_shares(PAR, {"usa": 0.2, "britain": 0.4, "ussr": -0.1, "japan": 0.1}, "1959-12")
    assert sum(s.values()) == pytest.approx(1.0) and "row:ida" not in s
    assert "row:ida" in rb.lender_shares(PAR, {}, "1960-12")
    tr = []
    y0 = rb.external_year(tr, PAR, 100.0, {}, 1960)
    assert y0["service"] == 0.0                              # service starts the year after the draw
    y1 = rb.external_year(tr, PAR, 0.0, {}, 1961)
    canada = next(t for t in tr if t["lender"] == "row:canada")
    assert canada["grant"] and canada["outstanding"] == 0.0
    assert y1["by_lender"]["row:usa"]["principal"] == 0.0 and y1["by_lender"]["row:usa"]["interest"] > 0   # in grace


def test_supervision_orders_connected_lending_cut():
    L = dict(lev(), inspect_years=1.0, detect_p=1.0)
    book = bk.open_book(bk.load_params(), {"deposits": 9700.0, "loans": 3300.0, "paper": 4700.0, "small_open": 99})
    rng = np.random.default_rng(0)
    ev = rb.supervise(book, L, rng, 1960)
    assert any(e["kind"] == "order_connected_lending" and e["bank"] == "bank:meenachil" for e in ev)
    rb.supervise(book, L, rng, 1961)
    assert book["banks"]["bank:meenachil"]["theta"] == pytest.approx(0.25)


def test_world_publishes_rbk_quarterly():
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
    wrun(w, "1959-01", "1959-03")
    r = w.state["finance"]["rbk"]
    assert r["label"] == "1959-03" and r["menu"][0] == "hold" and r["instruments"]["bank_rate"] == pytest.approx(0.03)

"""D22 G3 (T-0136): banks, co-operatives and DFIs (shadow)."""
import numpy as np
import pytest

from kerala_sim.world import banks as bk

AGG = {"deposits": 6202.0, "loans": 3300.0, "paper": 4642.0, "small_open": 99, "panic": 0.1, "lending_rate": 0.055}


def lev():
    from kerala_sim.world.engines.finance import Finance
    return Finance().bank_levers(None, "1959-01")


def run(months, distress=None, agg=AGG, L=None, seed=1):
    L = L or lev()
    book = bk.open_book(bk.load_params(), agg)
    rng = np.random.default_rng(seed)
    ev = []
    for m in range(months):
        ev += bk.month_step(book, agg, L, distress or {}, rng, f"1959-{m % 12 + 1:02d}")
    return book, ev


def test_sum_rule_every_month():
    book = bk.open_book(bk.load_params(), AGG)
    rng = np.random.default_rng(0)
    for m in range(24):
        a = dict(AGG, deposits=AGG["deposits"] * (1 + 0.01 * m), loans=AGG["loans"] * (1 + 0.02 * m))
        bk.month_step(book, a, lev(), {}, rng, "1959-01")
        s = bk.sums(book)
        for k in ("deposits", "loans", "paper"):
            assert s[k] == pytest.approx(a[k], rel=1e-12)


def test_sum_rule_survives_a_failure():
    L = dict(lev(), b0=5.0)                         # everyone fails at once in month 1: the total still sums
    book, ev = run(1, L=L)
    assert ev and bk.sums(book)["deposits"] == pytest.approx(AGG["deposits"])


def test_group_distress_raises_its_bank_hazard():
    a, _ = run(3)
    b, _ = run(3, distress={"group:meenachil": 1.0})
    assert b["banks"]["bank:meenachil"]["hazard"] > 2 * a["banks"]["bank:meenachil"]["hazard"]
    assert b["banks"]["bank:federal"]["hazard"] == pytest.approx(a["banks"]["bank:federal"]["hazard"], rel=0.05)


def test_hazard_calibration_band():
    book, _ = run(12)
    expected = sum(x.get("hazard", 0.0) * 12 for k, x in book["banks"].items() if k != bk.BIN)
    assert 0.1 <= expected <= 1.0


def test_insolvent_bank_is_resolved_not_rescued():
    L = dict(lev(), b0=50.0)
    book = bk.open_book(bk.load_params(), AGG)
    book["banks"]["bank:meenachil"]["capital"] = -10.0
    ev = bk.fail(book, "bank:meenachil", L, "1960-06")
    assert ev[0]["kind"] == "merged" and not book["banks"]["bank:meenachil"]["alive"]
    ev = bk.fail(book, "bank:tnb", L, "1960-06")    # solvent: the lender of last resort
    assert ev[0]["kind"] == "run_lolr" and book["banks"]["bank:tnb"]["alive"]
    assert book["banks"]["bank:federal"]["trust"] < 1.0      # contagion within the community


def test_coop_and_dfi_draw_their_lines():
    st = {}
    par = bk.load_params()
    for m in range(1, 13):
        bk.coop_dfi_step(st, par, lev(), AGG, 1959, m)
    assert st["coop"]["loans"] > st["coop"]["deposits"]
    assert st["dfi"]["se:kidc"]["drawn"] == pytest.approx(70 + 60)
    assert all(x["drawn"] <= next(d for d in par["dfi"] if d["id"] == k)["line"] + 1e-9 for k, x in st["dfi"].items())


def test_world_publishes_banks():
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
    b = w.state["finance"]["banks"]
    assert b["sums"]["deposits"] == pytest.approx(b["aggregate"]["deposits"])

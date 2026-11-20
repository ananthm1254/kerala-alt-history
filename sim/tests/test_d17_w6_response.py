"""D17 W6 and W7: labour substitution (V5), the country response, tiers, promotion, and V2 (the shadow changes no indicator)."""
from __future__ import annotations

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world import response as RS, runner as R, steer as S, tradebase as TB
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines.worldresponse import WorldResponse, load_cfg

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
HAVE = (paths.RUNS / W1955).is_dir() and STEER.is_file()


@pytest.fixture(scope="module")
def base():
    return TB.split_base(1956)[1]


def wt(a_kl, base, inc=None):
    names = list(base.names)
    ic = {n: 0.0 for n in names}
    ic.update(inc or {})
    return {"year": 1957, "A_KL": a_kl, "income_change": ic}


def test_weights_rows_sum_to_one(base):
    w = RS.weights(list(base.names), base.X)
    assert np.allclose(np.diag(w), 0) and np.allclose(w.sum(axis=1)[w.sum(axis=1) > 0], 1.0)


def test_tiers_follow_the_rule(base):
    cfg = load_cfg()["tiers"]
    t = RS.tiers(list(base.names), base.Y, 1960, cfg)
    assert t["LKA"] == t["PAK"] == t["GBR"] == t["KWT"] == t["SAU"] == t["IRQ"] == 1 and t["KL"] == t["INrest"] == "source"
    assert RS.tiers(list(base.names), base.Y, 1975, cfg)["GBR"] == 2
    n2 = sum(1 for v in t.values() if v == 2)
    assert 20 <= n2 <= 40, n2


def test_no_delta_in_gives_no_delta_out(base):
    e = WorldResponse()
    for y in (1957, 1958, 1959):
        o = e.year(y, wt(1.07, base), {"tea": 0.0}, {})          # a constant ratio: the calibration year, then no change
        assert all(v["growth_dev"] == 0 and v["level_dev"] == 0 for v in o["response"].values())
        assert o["promotions"] == []


def test_a_kerala_shortfall_spreads_through_trade_weights_and_persists(base):
    e = WorldResponse()
    e.year(1957, wt(1.0, base), {}, {})
    o2 = e.year(1958, wt(0.90, base), {}, {})                    # Kerala 10% below its calibration level: a growth deviation of ln 0.9
    assert o2["sources_growth_dev"]["KL"] == pytest.approx(np.log(0.9))
    assert all(v["growth_dev"] == 0 for v in o2["response"].values())      # the response uses last year's sources (one period of lag)
    o3 = e.year(1959, wt(0.90, base), {}, {})
    r = o3["response"]
    assert r["LKA"]["growth_dev"] < 0 and r["LKA"]["from_kerala"] < 0
    L = r["LKA"]
    others = L["growth_dev"] - L["own_lag"] - L["from_kerala"] - L["from_india_rest"] - load_cfg()["response"]["gamma"] * L["tot"]
    assert abs(others) < 1e-12                               # the equation's terms add up: the other partners' lagged deviations are zero here
    o4 = e.year(1960, wt(0.90, base), {}, {})
    cfg = load_cfg()["response"]
    assert o4["response"]["LKA"]["own_lag"] == pytest.approx(cfg["rho"] * o3["response"]["LKA"]["growth_dev"])     # persistence
    assert o4["response"]["LKA"]["level_dev"] == pytest.approx(o3["response"]["LKA"]["growth_dev"] + o4["response"]["LKA"]["growth_dev"])


def test_tier_3_has_no_response(base):
    e = WorldResponse()
    e.year(1957, wt(1.0, base), {}, {})
    e.year(1958, wt(0.8, base), {}, {})
    o = e.year(1959, wt(0.8, base), {}, {})
    assert set(o["response"]) == set(o["tier1"]) | set(o["tier2"])


# ---- labour (V5) ----------------------------------------------------------------------------------------------------------------------------------

STOCKS = {("IND", "SAU"): 800.0, ("PAK", "SAU"): 600.0, ("EGY", "SAU"): 400.0, ("IND", "KWT"): 300.0, ("PAK", "KWT"): 100.0}


def test_v5_workers_are_somewhere():
    res = RS.fill_gap({"SAU": -100.0, "KWT": +40.0}, STOCKS, 0.5)
    assert RS.v5_residual(res) < 1e-9
    s = res["SAU"]
    assert s["kerala"] == -100 and sum(s["others"].values()) == pytest.approx(50.0) and s["vacancy"] == pytest.approx(50.0)
    assert s["others"]["PAK"] == pytest.approx(30.0) and s["others"]["EGY"] == pytest.approx(20.0) and "IND" not in s["others"]
    k = res["KWT"]                                        # Kerala sends more: others are displaced, a surplus remains
    assert sum(k["others"].values()) == pytest.approx(-20.0)


def test_zero_gap_gives_zero_substitution_and_a_missing_per_worker_figure_is_a_gap():
    res = RS.fill_gap({"SAU": 0.0}, STOCKS, 0.5)
    assert all(v == 0 for v in res["SAU"]["others"].values()) and res["SAU"]["vacancy"] == 0
    assert RS.remittance_change(res, None) is None
    assert RS.remittance_change(RS.fill_gap({"SAU": -100.0}, STOCKS, 0.5), 2.0)["PAK"] == pytest.approx(60.0)


def test_labour_gap_is_named_when_no_flow_is_published(base):
    o = WorldResponse().year(1957, wt(1.0, base), {}, {})
    assert o["labour"]["status"] == "gap" and any("emigrant flow" in g for g in o["gaps"])
    o = WorldResponse().year(1957, wt(1.0, base), {}, {"channels": {"people": {"emigrant_flow_by_destination": {"SAU": -100.0}}}})
    assert o["labour"]["status"] == "computed" and o["labour"]["v5_residual"] < 1e-9 and o["labour"]["kerala_workers_kept_home"] == 100.0


def test_stock_year_rule():
    st = RS.load_stocks()
    assert RS.stock_year(st, 1957) == 1990 and RS.stock_year(st, 2003) == 2000 and RS.stock_year(st, 2030) == 2024
    assert st[1990][("IND", "SAU")] > 0


# ---- promotion (A-WD7) ----------------------------------------------------------------------------------------------------------------------------

def test_promotion_needs_two_years_running():
    tier = {"A": 3, "B": 2, "C": 1}
    h = {"A": [(1960, 0.01), (1961, 0.02)], "B": [(1960, 0.01), (1962, 0.02)], "C": [(1960, 0.9), (1961, 0.9)]}
    p = RS.promotions(h, tier, 0.005)
    assert [(x["country"], x["from_tier"], x["to_tier"]) for x in p] == [("A", 3, 2)]
    assert RS.promotions({"A": [(1960, 0.01), (1961, 0.004)]}, tier, 0.005) == []


def test_promotion_is_reported_not_applied(base):
    e = WorldResponse()
    for y, inc in ((1957, 0.0), (1958, 0.02), (1959, 0.03)):
        o = e.year(y, wt(1.0, base, {"ARG": inc}), {}, {})
    assert any(p["country"] == "ARG" for p in o["promotions"]) and o["tiers"][3] > 0 and [p["country"] for p in e.state["promotion_log"]].count("ARG") == 1


# ---- V2 -------------------------------------------------------------------------------------------------------------------------------------------

def test_engine_is_off_before_1957():
    from kerala_sim.world.modes import Modes
    m = Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml")
    assert m.resolve("worldresponse", 1956) == "off" and m.resolve("worldresponse", 1957) == "shadow"


@pytest.mark.skipif(not HAVE, reason="needs the approved 1955 World and the scratch 1956 steering file")
@pytest.mark.xdist_group("worlddelta")
def test_v2_the_shadow_changes_no_indicator():
    from conftest import d17_on
    def arm(off):
        st = S.load_file(STEER)
        st["start_from"] = str(paths.RUNS / W1955)
        w = S.load_world(st, 1956, runs_root=paths.RUNS)
        if off:
            w.modes = w.modes.with_override(["worldresponse"], "1947-", "off")
        recs, orig = {}, R.step_month

        def step(world, tick, *a, **k):
            rec = orig(world, tick, *a, **k)
            recs[tick.label] = (dict(rec["indicators"]), len(rec["posts"]), rec["by_engine"]["worldresponse"]["mode"])
            return rec

        R.step_month = step
        try:
            R.run(w, S.first_label(w), "1957-03", canon_source=CanonSource(runs_root=paths.RUNS))
        finally:
            R.step_month = orig
        return recs

    on, off = d17_on("worldresponse", last="1957-03"), arm(True)
    assert on.keys() == off.keys() and all(on[l][:2] == off[l][:2] for l in on)
    assert all(on[l][2] == "off" for l in on if l < "1957-01") and all(on[l][2] == "shadow" for l in on if l >= "1957-01")


# ---- V6 -------------------------------------------------------------------------------------------------------------------------------------------

def test_locality_report_lists_largest_deltas_with_chains_and_flags_causeless_ones(base):
    import importlib.util
    spec = importlib.util.spec_from_file_location("locality_report", paths.ROOT / "tools" / "locality_report.py")
    LR = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(LR)
    e = WorldResponse()
    e.year(1957, wt(1.0, base), {}, {})
    e.year(1958, wt(0.9, base), {}, {})
    o = e.year(1959, wt(0.9, base), {}, {})
    blocks = {"1959-12": {"worldresponse": o, "worldtrade": {"A_KL": 0.9, "theta": 4.0, "income_change": {"LKA": -0.01}}, "worldmarkets": {"mean_price_delta": {"tea": 0.02}}}}
    rows, faults = LR.report(blocks, 5)
    assert faults == [] and rows and all(r["chain"] for r in rows)
    o["response"]["LKA"].update(growth_dev=0.5, from_kerala=0.0, from_india_rest=0.0, own_lag=0.0, tot=0.0)       # a delta with no cause
    assert [f["country"] for f in LR.report(blocks, 5)[1]] == ["LKA"]

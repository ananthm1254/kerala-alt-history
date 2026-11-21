"""D43 A1: the taxation engine. Kit tests are pure arithmetic; the World tests share one run (1960-01..1960-07 from the approved end-1959 World)
with the budget and households links forced live from 1960-02 and three lever changes, and one pair of runs with the links at 9999 for the parity."""
import copy
import math

import numpy as np
import pytest
import yaml

from conftest import shared_once

from kerala_sim import paths
from kerala_sim.world.engines import tax as tax_eng
from kerala_sim.world.kits import taxsched as ts

START = "world-1959-01_1959-12-steer-s1959/world_approved"
END = "1960-07"
OLD_DEFAULTS = {"tax.sales.rate": 0.03, "tax.agri_income.schedule": 0.1, "tax.plantation.rs_per_acre": 1.0}


def lever_defaults() -> dict:
    d = {p: v["default"] for p, v in yaml.safe_load(tax_eng.LEVER_FILE.read_text(encoding="utf-8")).items()}
    return {**d, **OLD_DEFAULTS, "tax.ait.uplift_slabs": 1}


CFG = tax_eng.cfg()


def synthetic_base() -> dict:
    return {"year": 1960, "persons": 2.0e7, "class_share": [0.3, 0.3, 0.2, 0.06, 0.09, 0.05], "income_head": [40.0, 18.0, 24.0, 23.0, 26.0, 33.0],
            "surplus_share": 0.4, "land_acres": 5.4e6,
            "groups": {"fish": 1000.0, "durables": 500.0, "rice": 3000.0, "housing": 2000.0}, "group_class": {},
            "plant": {"rubber": {"acres": 70000.0, "margin": 0.5, "share": {"small": 0.4, "medium": 0.2, "estate": 0.4},
                                 "gross": {"small": 100.0, "medium": 60.0, "estate": 400.0}, "estate_surplus": 200.0}}}


# ---------------------------------------------------------------- 1. the kit
def test_pit_slab_arithmetic_by_hand():
    lv = lever_defaults()
    ex, bands, top = ts._bands(lv, "pit", 6)
    sch = ts.schedule(ex, bands, top)
    assert ts.tax_at(2500, sch) == 0.0                                      # under the exemption
    assert ts.tax_at(8000, sch) == pytest.approx(0.03 * 2000 + 0.06 * 2500 + 0.09 * 500)          # 60 + 150 + 45
    assert ts.tax_at(30000, sch) == pytest.approx(0.03 * 2000 + 0.06 * 2500 + 0.09 * 2500 + 0.11 * 2500 + 0.14 * 2500 + 0.18 * 5000 + 0.25 * 10000)


def test_lognormal_integral_matches_a_sample():
    lv = lever_defaults()
    ex, bands, top = ts._bands(lv, "pit", 6)
    sch = ts.schedule(ex, bands, top)
    m, s = 6000.0, 0.7
    y = np.random.default_rng(1).lognormal(math.log(m) - 0.5 * s * s, s, 400000)
    sample = np.mean([ts.tax_at(float(v), sch) for v in y[:40000]])
    assert float(ts.tax_mean(m, s, sch)) == pytest.approx(sample, rel=0.03)
    assert float(ts.above(m, s, ex)) == pytest.approx(float((y > ex).mean()), abs=0.01)


def test_ait_uplift_moves_each_slab_one_up():
    lv = lever_defaults()
    ex, bands, top = ts._bands(lv, "ait", 5)
    plain = ts.schedule(ex, bands, top)
    ub, ut = ts.uplift(bands, top, 1)
    assert [r for _, r in ub] == [0.06, 0.09, 0.14, 0.18, 0.25] and ut == 0.25      # slab i pays slab i+1's rate, the top slab the top rate
    up = ts.schedule(ex, ub, ut)
    assert ts.tax_at(6000, plain) == pytest.approx(0.03 * 2000 + 0.06 * 1000)
    assert ts.tax_at(6000, up) == pytest.approx(0.06 * 2000 + 0.09 * 1000)
    assert ts.tax_at(60000, up) > ts.tax_at(60000, plain)


def test_ait_acreage_line_and_company_rate():
    lv = lever_defaults()
    b = synthetic_base()
    on, off = ts.ait(b, lv, CFG), ts.ait(b, {**lv, "tax.ait.uplift_slabs": 0}, CFG)
    assert on["yield_lakh"] > off["yield_lakh"]
    lower = ts.ait(b, {**lv, "tax.ait.uplift_acres": 10}, CFG)                  # the 12-acre medium plantations join the uplift
    assert lower["yield_lakh"] > on["yield_lakh"]
    none = ts.ait(b, {**lv, "tax.ait.uplift_acres": 1000}, CFG)                 # nobody over the line
    assert none["yield_lakh"] == pytest.approx(off["yield_lakh"])
    dbl = ts.ait(b, {**lv, "tax.ait.company_rate": 0.5}, CFG)
    assert dbl["company_lakh"] == pytest.approx(2 * on["company_lakh"])


def test_sales_tax_group_rates_and_dealer_threshold():
    lv = lever_defaults()
    b = synthetic_base()
    c = CFG["st"]
    dealer = c["small_dealer_share"]
    keep = (1 - dealer) * c["cascade"]
    r = ts.st(b, lv, CFG)
    assert r["yield_lakh"] == pytest.approx(0.03 * keep * (1000 + 500))             # fish general, durables follow the general rate, rice 0, housing exempt
    r2 = ts.st(b, {**lv, "tax.sales.luxury_rate": 0.07}, CFG)
    assert r2["yield_lakh"] == pytest.approx(keep * (0.03 * 1000 + 0.07 * 500))
    r3 = ts.st(b, {**lv, "tax.sales.food_grain_rate": 0.01}, CFG)
    assert r3["yield_lakh"] - r["yield_lakh"] == pytest.approx(0.01 * keep * 3000)
    r4 = ts.st(b, {**lv, "tax.sales.dealer_threshold_rs": 20000}, CFG)
    assert r4["dealer_share"] == pytest.approx(dealer * 2 ** c["dealer_exponent"])
    assert r4["yield_lakh"] < r["yield_lakh"]


def test_plantation_tax_minimum_and_free_acres():
    lv = lever_defaults()
    b = synthetic_base()
    pl = b["plant"]["rubber"]
    acres = pl["acres"]
    full = ts.pt(b, lv, CFG)
    assert full["yield_lakh"] == pytest.approx(acres / 1e5)                         # Re 1 an acre on all of it
    five = ts.pt(b, {**lv, "tax.plantation.min_acres": 5}, CFG)                     # smallholdings (1.5 acres) fall out
    assert five["taxed_acres"] == pytest.approx(acres * (0.2 + 0.4))
    free = ts.pt(b, {**lv, "tax.plantation.min_acres": 5, "tax.plantation.free_acres": 2}, CFG)
    avg = CFG["plantations"]["avg_acres"]
    assert free["taxed_acres"] == pytest.approx(acres * 0.2 * (1 - 2 / avg["medium"]) + acres * 0.4 * (1 - 2 / avg["estate"]))


def test_land_tax_and_holdings_table():
    lv = lever_defaults()
    b = synthetic_base()
    assert ts.hold_above(CFG["holdings"], 0.0) == pytest.approx((1.0, 1.0))
    hh, ar = ts.hold_above(CFG["holdings"], 5.0)
    assert hh == pytest.approx(0.057 + 0.026 + 0.004) and ar == pytest.approx(0.212 + 0.171 + 0.135)
    assert ts.lt(b, lv, CFG)["yield_lakh"] == pytest.approx(2.0 * 5.4e6 / 1e5)
    assert ts.lt(b, {**lv, "tax.land.exempt_acres": 5}, CFG)["yield_lakh"] == pytest.approx(2.0 * 5.4e6 * 0.518 / 1e5)


def test_price_schedule_gives_the_change_and_incidence():
    lv, b = lever_defaults(), synthetic_base()
    out = ts.price_schedule(b, lv, CFG, {"tax.pit.exempt_rs": 2000.0})
    assert out["pit"]["change_lakh"] > 0 and out["st"]["change_lakh"] == 0
    assert sum(out["pit"]["by_class_lakh"]) == pytest.approx(out["pit"]["yield_lakh"])


def test_levers_are_registered_and_read_by_the_engine():
    from kerala_sim.world.acts_contract import Readers
    rd = Readers.load()
    for p in tax_eng.lever_paths():
        assert rd.reads(p) in ("tax", "government_tax"), p
    assert rd.reads("tax.links.budget.live_from") == "tax"


# ---------------------------------------------------------------- the World runs
BASE_STEER = {"year": 1960, "seeds": {"canon": 1960}, "reseed": True, "clear_halt": True, "autonomy": {"autonomous": True}}
DIRECTIVES = [
    {"id": "T-TX-budget", "set_param": "tax.links.budget.live_from", "value": 196002, "from": "1960-01", "reason": "test A1"},
    {"id": "T-TX-hh", "set_param": "tax.links.households.live_from", "value": 196002, "from": "1960-01", "reason": "test A1"},
    {"id": "T-TX-uplift", "set_param": "tax.ait.uplift_acres", "value": 10, "from": "1960-03", "reason": "test A1"},
    {"id": "T-TX-st", "force": "family.tax_rate_step.tax.sales.rate.raise", "month": "1960-04", "reason": "test A1"},
    {"id": "T-TX-lux", "set_param": "tax.sales.luxury_rate", "value": 0.07, "from": "1960-05", "reason": "test A1"},
]


def _world(directives):
    from kerala_sim.world import steer as S
    st = S.validate({**BASE_STEER, "start_from": str(paths.RUNS / START), "directives": copy.deepcopy(directives)})
    w = S.load_world(st)
    w.steer = st
    gov = w.by_key.get("government")
    if gov is not None:
        gov.stop_on_fork = False
    return w


def _compute_live():
    from kerala_sim.world.runner import run, CanonSource
    from kerala_sim.world.contract import labels
    w = _world(DIRECTIVES)
    out = {}
    for lbl in labels("1960-01", END):
        run(w, lbl, lbl, canon_source=CanonSource())
        sh = w.shadow.get("tax", {})
        rec = {"month": copy.deepcopy(sh.get("month")), "year": copy.deepcopy(sh.get("year")), "tax_rows": copy.deepcopy(w.by_key["government"].tax_rows),
               "budget": copy.deepcopy(w.get("government.budget", "test")), "econ": copy.deepcopy(w.get("econ.budget", "test")),
               "hm": copy.deepcopy(w.get("households.month", "test")),
               "levers": {p: w.param(p, lbl) for p in ("tax.sales.rate", "tax.sales.luxury_rate", "tax.ait.uplift_acres", "tax.agri_income.schedule")}}
        out[lbl] = rec
    return out


def _compute_parity(noop: bool):
    from kerala_sim.world.runner import run, CanonSource
    from kerala_sim.world.contract import labels
    from kerala_sim.world.contract import Result
    w = _world([])
    if noop:
        w.by_key["tax"].step = lambda world, tick, due, rng: Result()
    out = {}
    for lbl in labels("1960-01", END):
        run(w, lbl, lbl, canon_source=CanonSource())
        h = w.history[lbl]
        out[lbl] = {"indicators": copy.deepcopy(h["indicators"]), "posts": copy.deepcopy(h["posts"]), "events": len(h["events"]),
                    "budget": copy.deepcopy(w.get("government.budget", "test")), "tax_rows": copy.deepcopy(w.by_key["government"].tax_rows),
                    "hm": {k: v for k, v in w.get("households.month", "test").items() if k != "direct_tax_by_class_lakh"}}
    return out


@pytest.fixture(scope="module")
def live():
    return shared_once("taxation_live", _compute_live)


@pytest.mark.xdist_group("taxation")
def test_continuity_at_go_live(live):
    """Test 2: the budget link is live from 1960-02: the fit equals the targets (within 1%) and no row is posted in that month."""
    cal = live["1960-02"]["year"]["calibration"]
    assert cal and cal["label"] == "1960-02"
    tg, y = cal["targets_lakh"], cal["yield_lakh"]
    assert y["st"] == pytest.approx(tg["st"], rel=0.01)
    assert y["ait"] == pytest.approx(tg["ait"], rel=0.01)
    assert y["pt"] == pytest.approx(tg["pt"], rel=0.01)
    assert y["pit"] + y["cit"] == pytest.approx(tg["pit_cit"], rel=0.01)
    assert y["lt"] == pytest.approx(min(tg["lt"], cal["modelled_lakh"]["lt"]), rel=0.01)       # capped at 1 (A-TXE-9)
    assert live["1960-01"]["year"]["calibration"] is None                                       # shadow: nothing frozen
    for lbl in ("1960-01", "1960-02"):
        assert not live[lbl]["month"]["rows"] and not live[lbl]["month"]["shadow_rows"]
        assert not [r for r in live[lbl]["tax_rows"] if r["id"].startswith("GT-tax")]
    assert live["1960-07"]["year"]["calibration"] == cal                                        # never refitted


def _tax_rows(rec):
    return [r for r in rec["tax_rows"] if r["id"].startswith("GT-tax")]


@pytest.mark.xdist_group("taxation")
def test_a_lever_change_reaches_the_budget(live):
    """Test 3: uplift_acres 10 from 1960-03 posts one AIT row (positive, on the income-and-sales head) in 1960-03; the luxury rate from 1960-05 an ST row;
    the forced general step posts none through the old reader; the July budget's revenue carries them all."""
    ait = [r for r in _tax_rows(live["1960-03"]) if r["id"] == "GT-tax-ait-1960-03"]
    assert len(ait) == 1 and ait[0]["lakh"] > 0 and ait[0]["head"] == "income and sales taxes" and ait[0]["year"] == 1961
    assert [m["tax"] for m in live["1960-03"]["month"]["changes"]] == ["ait"]
    lux = [r for r in _tax_rows(live["1960-05"]) if r["id"] == "GT-tax-st-1960-05"]
    assert len(lux) == 1 and lux[0]["lakh"] > 0
    old = [r for lbl in live for r in live[lbl]["tax_rows"] if str(r["id"]).endswith("tax.sales.rate") and r["year"] == 1961]
    assert old == []                                                                         # the old reader skips the owned lever
    mine = sum(r["lakh"] for r in _tax_rows(live["1960-07"]) if r["year"] == 1961)
    b = live["1960-07"]["budget"]
    assert mine > 0 and b["tax_measures_lakh"] >= mine - 0.01
    assert b["revenue_lakh"] == pytest.approx(b["revenue_before_measures_lakh"] + b["tax_measures_lakh"], abs=0.01)


@pytest.mark.xdist_group("taxation")
def test_general_sales_tax_step_agrees_with_the_old_pricing(live):
    """Test 4: the engine's row for the +1 point step is within 20% of the A-TX1 ratio pricing (half the income-and-sales head x new/old - 1)."""
    step = [lbl for lbl in live if live[lbl]["levers"]["tax.sales.rate"] != live["1960-01"]["levers"]["tax.sales.rate"]][0]
    prev = f"1960-{int(step[5:]) - 1:02d}"
    old_r, new_r = live[prev]["levers"]["tax.sales.rate"], live[step]["levers"]["tax.sales.rate"]
    row = sum(r["lakh"] for r in _tax_rows(live[step]) if r["id"] == f"GT-tax-st-{step}")
    from kerala_sim import yamlcache
    gcfg = yamlcache.load(paths.SIM / "params" / "government.yaml")
    rev = float(live[step]["econ"]["revenue"])
    ratio = rev * gcfg["tax_head_share"]["income and sales taxes"] * gcfg["tax_readers"]["tax.sales.rate"]["share"] * (new_r / old_r - 1.0)
    assert row > 0 and row == pytest.approx(ratio, rel=0.20)


@pytest.mark.xdist_group("taxation")
def test_households_link_follows_the_engines_class_shares(live):
    """Test 6: with tax.links.households live (1960-02) the direct tax of each class is the engine's share of the total; before it, the key is absent."""
    assert "direct_tax_by_class_lakh" not in live["1960-01"]["hm"]
    for lbl, prev in (("1960-04", "1960-03"), ("1960-06", "1960-05")):
        got = np.asarray(live[lbl]["hm"]["direct_tax_by_class_lakh"], float)
        want = np.asarray(live[prev]["year"]["direct_share_by_class"], float)
        want = want / want.sum()
        assert got.sum() == pytest.approx(live[lbl]["hm"]["income_by_source_lakh"]["tax"], rel=1e-6)
        assert got / got.sum() == pytest.approx(want, abs=1e-6)
    assert live["1960-06"]["year"]["direct_share_by_class"][0] > 0.3                      # owners bear the land taxes


@pytest.mark.xdist_group("taxation")
def test_shadow_leaves_the_world_unchanged():
    """Test 5: with the links at 9999 the engine only publishes: the month's indicators, ledger posts, budget, tax rows and households are those of a run
    in which the engine does nothing, over 1960-01..1960-07."""
    a = shared_once("taxation_parity_on", lambda: _compute_parity(False))
    b = shared_once("taxation_parity_off", lambda: _compute_parity(True))
    for lbl in a:
        assert a[lbl]["indicators"] == b[lbl]["indicators"], lbl
        assert a[lbl]["posts"] == b[lbl]["posts"], lbl
        assert a[lbl]["budget"] == b[lbl]["budget"], lbl
        assert a[lbl]["tax_rows"] == b[lbl]["tax_rows"], lbl
        assert a[lbl]["hm"] == b[lbl]["hm"], lbl
    assert not [r for r in a["1960-07"]["tax_rows"] if r["id"].startswith("GT-tax")]


def test_off_before_1960_and_save_load(tmp_path):
    e = tax_eng.Tax()
    e.base, e.c, e.priced = {"year": 1960}, {"st": 0.7}, {"tax.sales.rate": 0.03}
    e.save(tmp_path)
    f = tax_eng.Tax()
    f.load(tmp_path)
    assert f.c == {"st": 0.7} and f.priced == {"tax.sales.rate": 0.03}
    assert str(CFG["shadow_from"]) == "1960-01"

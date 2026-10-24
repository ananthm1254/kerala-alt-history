from __future__ import annotations

import copy
from pathlib import Path
import pytest

from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import labels, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world import drivers
from kerala_sim.world.engines.commodities import Commodities
from kerala_sim.world.kits import commodity


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


def test_base_price_rubber():
    # base_price("rubber") == mean of the 12 drivers.price("rubber", "1949-MM")[0] (1e-12); print it
    expected = sum(drivers.price("rubber", f"1949-{m:02d}")[0] for m in range(1, 13)) / 12.0
    actual = commodity.base_price("rubber")
    assert abs(actual - expected) < 1e-12
    print(f"base_price(rubber) = {actual}")


def test_formula_by_hand():
    # cfg = load(); prices = {n: 2 * base_price(n) for n in ("rubber","pepper","tea")};
    # month_step at "1950-11" from new_state: duty_lakh["rubber"] == 0.5 * 384 / 12 * 1.0
    # (= 16.0, 1e-9); export_value_lakh["rubber"] == 64.0; fund == duty; "coir" in skipped
    cfg = commodity.load()
    prices = {n: 2.0 * commodity.base_price(n) for n in ("rubber", "pepper", "tea")}
    st = commodity.new_state(cfg)
    new_st, out = commodity.month_step(cfg, st, "1950-11", prices)
    assert abs(out["duty_lakh"]["rubber"] - 16.0) < 1e-9
    assert abs(out["export_value_lakh"]["rubber"] - 64.0) < 1e-9
    assert abs(out["fund_lakh"]["rubber"] - out["duty_lakh"]["rubber"]) < 1e-9
    assert "coir" in out["skipped"]


def test_inactive_before_start():
    # month_step at "1950-07": out == {"label": "1950-07", "active": False}; state equal
    cfg = commodity.load()
    st = commodity.new_state(cfg)
    prices = {n: commodity.base_price(n) for n in ("rubber", "pepper", "tea")}
    new_st, out = commodity.month_step(cfg, st, "1950-07", prices)
    assert out == {"label": "1950-07", "active": False}
    assert new_st == st


def test_release_rule():
    # state with fund["rubber"] = 100.0; three months "1951-06".."1951-08" with rubber at
    # 0.8 x base (others at base): release 0, 0, then min(100, 0.5 * 32 * 0.2) = 3.2;
    # first_release == ["rubber"] in the third month only; a fourth month at 1.1 x base
    # gives below_run 0 and release 0; the input state dict is unchanged (deepcopy)
    cfg = commodity.load()
    orig_st = commodity.new_state(cfg)
    orig_st["fund"]["rubber"] = 100.0
    st = copy.deepcopy(orig_st)

    prices_low = {
        "rubber": 0.8 * commodity.base_price("rubber"),
        "pepper": commodity.base_price("pepper"),
        "tea": commodity.base_price("tea"),
    }
    prices_high = {
        "rubber": 1.1 * commodity.base_price("rubber"),
        "pepper": commodity.base_price("pepper"),
        "tea": commodity.base_price("tea"),
    }

    # Month 1: 1951-06
    st, out1 = commodity.month_step(cfg, st, "1951-06", prices_low)
    assert abs(out1["release_lakh"]["rubber"] - 0.0) < 1e-9
    assert out1["first_release"] == []

    # Month 2: 1951-07
    st, out2 = commodity.month_step(cfg, st, "1951-07", prices_low)
    assert abs(out2["release_lakh"]["rubber"] - 0.0) < 1e-9
    assert out2["first_release"] == []

    # Month 3: 1951-08
    st, out3 = commodity.month_step(cfg, st, "1951-08", prices_low)
    assert abs(out3["release_lakh"]["rubber"] - 3.2) < 1e-9
    assert out3["first_release"] == ["rubber"]

    # Month 4: 1951-09
    st, out4 = commodity.month_step(cfg, st, "1951-09", prices_high)
    assert st["below_run"]["rubber"] == 0
    assert abs(out4["release_lakh"]["rubber"] - 0.0) < 1e-9
    assert out4["first_release"] == []

    # Deepcopy check: orig_st unchanged
    assert orig_st["fund"]["rubber"] == 100.0
    assert orig_st["below_run"]["rubber"] == 0
    assert orig_st["released_any"]["rubber"] is False


def test_load_validates(tmp_path):
    # rate 1.5 -> ValueError; release_after 0 -> ValueError
    p1 = tmp_path / "bad_rate.yaml"
    p1.write_text("rate: 1.5\nrelease_after: 3\ncommodities:\n  rubber: {base_crore: 3.84}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        commodity.load(p1)

    p2 = tmp_path / "bad_release.yaml"
    p2.write_text("rate: 0.5\nrelease_after: 0\ncommodities:\n  rubber: {base_crore: 3.84}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        commodity.load(p2)

    p3 = tmp_path / "missing_base.yaml"
    p3.write_text("rate: 0.5\nrelease_after: 3\ncommodities:\n  rubber: {price: rubber}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        commodity.load(p3)


def test_world_run():
    # runner.make_world(seed=1950); run 1947-08..1951-02 (CanonSource, calendar_fn=None):
    # 1947-08..1949-12 history equals the canon (events, draws, indicators) as in
    # tests/test_world_demography.py::test_import_unchanged; "windfall_duty_lakh" not in
    # 1950-07's indicators and present in 1950-08's; exactly one commodities event in
    # 1950-08; engine fund total at the end == sum of duty_total - release_total over
    # engine.history (1e-6); print label, duty, fund for 1950-08..1951-02
    canon = CanonSource()
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1951-02", canon_source=canon, calendar_fn=None)

    for lbl in labels("1947-08", "1949-12"):
        c_month = canon.month(lbl)
        hist = w.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]

    assert "windfall_duty_lakh" not in w.history["1950-07"]["indicators"]
    assert "windfall_duty_lakh" in w.history["1950-08"]["indicators"]

    comm_events_5008 = [e for e in w.history["1950-08"]["events"] if e.get("engine") == "commodities"]
    assert len(comm_events_5008) == 1

    eng = w.by_key["commodities"]
    total_fund = sum(eng.state["fund"].values())
    total_net = sum(
        out["duty_total_lakh"] - out["release_total_lakh"]
        for out in eng.history.values()
        if out.get("active")
    )
    assert abs(total_fund - total_net) < 1e-6

    print("\nCommodities monthly 1950-08..1951-02:")
    for lbl in labels("1950-08", "1951-02"):
        out = eng.history[lbl]
        print(f"  {lbl}: duty={out['duty_total_lakh']:.2f}, release={out['release_total_lakh']:.2f}, fund={out['fund_total_lakh']:.2f}, rel={out['rel']}")


def test_save_load(tmp_path):
    # after a few month_steps through the engine (or the run), save, load into a new
    # Commodities, state and history equal
    canon = CanonSource()
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1951-02", canon_source=canon, calendar_fn=None)
    eng = w.by_key["commodities"]

    eng.save(tmp_path)
    new_eng = Commodities()
    new_eng.load(tmp_path)

    assert new_eng.state == eng.state
    assert new_eng.history == eng.history

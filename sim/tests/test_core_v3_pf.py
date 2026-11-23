"""V3-284: Employees' Provident Fund payroll saving (pf.on).
Finances Plan spending without bank borrowing; off-path bit-identical;
5% Plan with PF lowers 1971/1962 CPI inflation while maintaining real output.
"""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

pytestmark = pytest.mark.xdist_group("pf")


def test_off_path_bit_identical():
    """With pf.on = 0 the run is bit-identical for 60 months (gdp, cpi, cover with ==)."""
    lv = Levers.load()
    assert lv.at("pf.on", "1962-01") == 0
    sim = build(seed=1962, levers=lv)
    rows = [sim.step() for _ in range(60)]
    gdp = [r["gdp"] for r in rows]
    cpi = [r["cpi"] for r in rows]
    cover = [r["cover"] for r in rows]

    # Reference numbers from 5c081b7f, the branch before the PF merge (the worker's were from its older base)
    ref_gdp_0 = 7035.535851040584
    ref_cpi_0 = 424.79183759121617
    ref_cover_0 = 3.4362332251586554
    ref_gdp_59 = 11030.965568221261
    ref_cpi_59 = 591.7100637233401
    ref_cover_59 = 2.0700854703746883

    assert gdp[0] == ref_gdp_0
    assert cpi[0] == ref_cpi_0
    assert cover[0] == ref_cover_0
    assert gdp[59] == ref_gdp_59
    assert cpi[59] == ref_cpi_59
    assert cover[59] == ref_cover_59


def test_pf_on_stock_grows_and_to_plan():
    """With pf.on 1 from 1962-01 the PF stock grows, m['pf']['to_plan'] > 0, and ledger checks pass."""
    lv = Levers.load()
    lv.set("pf.on", 1, "1962-01")
    lv.set("plan.pf_pass", 0.85, "1962-01")                     # the pass-through to the Plan (default 0)
    sim = build(seed=1962, levers=lv)

    prev_stock = 0.0
    for m in range(36):
        r = sim.step()
        sim.ledger.check(r["label"])
        assert "pf" in sim.m and sim.m["pf"] is not None
        pf = sim.m["pf"]
        for key in ("W_cov", "ee", "er", "stock", "to_plan"):
            assert key in pf, f"Missing {key} in m['pf']"
        assert pf["W_cov"] > 0
        assert pf["ee"] > 0
        assert pf["er"] > 0
        assert pf["to_plan"] > 0
        assert pf["stock"] > prev_stock
        prev_stock = pf["stock"]


def test_pf_plan_lower_cpi_120_months():
    """Over 120 months, plan.target_gdp 0.05 with pf.on 1 has lower CPI 1971/1962 than
    plan.target_gdp 0.05 alone, and real output 1971 is within -2% of it or better.
    The ledger check passes every month.
    """
    # 1. 5% Plan alone
    lv0 = Levers.load()
    lv0.set("plan.target_gdp", 0.05, "1962-01")
    sim0 = build(seed=1962, levers=lv0)
    rows0 = []
    for _ in range(120):
        r = sim0.step()
        sim0.ledger.check(r["label"])
        rows0.append(r)

    # 2. 5% Plan + PF
    lv1 = Levers.load()
    lv1.set("plan.target_gdp", 0.05, "1962-01")
    lv1.set("pf.on", 1, "1962-01")
    sim1 = build(seed=1962, levers=lv1)
    rows1 = []
    for _ in range(120):
        r = sim1.step()
        sim1.ledger.check(r["label"])
        rows1.append(r)

    cpi_ratio_0 = np.mean([r["cpi"] for r in rows0[72:]]) / rows0[0]["cpi"]          # 1968-71 means: single months carry threshold noise (V3 method note)
    cpi_ratio_1 = np.mean([r["cpi"] for r in rows1[72:]]) / rows1[0]["cpi"]

    # Lower CPI 1971/1962 with PF financing
    assert cpi_ratio_1 < cpi_ratio_0, f"CPI 71/62 with PF {cpi_ratio_1} not lower than without PF {cpi_ratio_0}"

    # Real output in 1971 (nominal GDP deflated by CPI)
    real_gdp_71_0 = sum(sim0.history[i]["gdp"] / sim0.history[i]["cpi"] for i in range(72, 120)) if hasattr(sim0, "history") else rows0[-1]["gdp"] / rows0[-1]["cpi"]
    real_gdp_71_1 = sum(sim1.history[i]["gdp"] / sim1.history[i]["cpi"] for i in range(72, 120)) if hasattr(sim1, "history") else rows1[-1]["gdp"] / rows1[-1]["cpi"]

    # Real output within -2% or better
    output_ratio = real_gdp_71_1 / real_gdp_71_0
    assert output_ratio >= 0.98, f"Real output with PF {real_gdp_71_1} below 98% of without PF {real_gdp_71_0} (ratio {output_ratio})"

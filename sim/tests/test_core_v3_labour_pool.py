"""Test core v3 two-pool labour market (T-0148, V3-272, labour.pool.on).

Tests:
1. Off-path bit-identical for 60 months (gdp, cpi, unemp_rate).
2. December 1961 cutover and January 1962 total unemployment equal today within 0.1 point.
3. 1962-71 baseline: total unemployment in 1971 between 7% and 14% and not below 1962 level minus 1 point.
4. Educated unemployment strictly above general unemployment throughout all 120 months.
5. Demand boost (plan.scale 2.0) lowers u_gen more than u_ed, and total unemployment stays above 3%.
"""
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def test_off_path_bit_identical():
    """labour.pool.on = 0 is bit-identical to pre-change baseline for 60 months."""
    lv = Levers.load()
    for k in ("labour.pool.on", "plan.v2.on", "cap.v2.on", "credit.term.on", "infra.prod.on", "gate.skill_resp.on"):    # the other growth blocks off too (their defaults are on)
        t = lv.t[k]
        t["changes"] = []
        t["value"] = 0
    from growth_off import pre_build
    sim = build(seed=1962, levers=pre_build(lv))                          # and the V3-275 to V3-280 switches and values (tests/growth_off.py)
    for _ in range(60):
        sim.step()
    # Verified cutover baseline values at month 60
    assert sim.m["gdp"] == 10528.623961662423
    assert sim.m["cpi"] == 581.7301684000655
    assert sim.m["unemp_rate"] == 0.0721750942443259


def test_cutover_and_january_unemployment():
    """December 1961 cutover and January 1962 unemployment equal 8.8% within 0.1 point."""
    sim = build(seed=1962)
    cal = sim.state.cal
    assert abs(cal["u_ref"] - 0.088) < 1e-4
    assert abs(cal["u_ed_ref"] - 0.1500) < 1e-4
    assert abs(cal["u_gen_ref"] - 0.0621) < 1e-3

    # Step month 1 (January 1962)
    sim.step()
    u_jan = sim.m["unemp_rate"]
    assert abs(u_jan - 0.088) < 0.001  # within 0.1 percentage point


def test_1962_1971_baseline_trajectory():
    """1962-71 baseline: u_1971 in [7%, 14%], u_ed > u_gen throughout, not below u_1962 - 1 point."""
    sim = build(seed=1962)
    u_1962 = None
    for m in range(1, 121):
        sim.step()
        u_tot = sim.m["unemp_rate"]
        u_ed = sim.m["u_ed"]
        u_gen = sim.m["u_gen"]
        # Educated unemployment strictly above general unemployment throughout
        assert u_ed > u_gen, f"Month {m} ({sim.state.label}): u_ed {u_ed} <= u_gen {u_gen}"
        if m == 12:
            u_1962 = u_tot

    u_1971 = sim.m["unemp_rate"]
    assert 0.07 <= u_1971 <= 0.14
    assert u_1971 >= u_1962 - 0.01


def test_demand_boost_plan_scale():
    """Demand boost (plan.scale 2.0) lowers u_gen more than u_ed, and total stays above 3%."""
    # Baseline 12 months
    sim_base = build(seed=1962)
    for _ in range(12):
        sim_base.step()
    u_gen_base = sim_base.m["u_gen"]
    u_ed_base = sim_base.m["u_ed"]
    del sim_base

    # Boosted 12 months
    lv = Levers.load()
    t = lv.t["plan.scale"]
    t["changes"] = []
    t["value"] = 2.0
    sim_boost = build(seed=1962, levers=lv)
    for _ in range(12):
        sim_boost.step()
        assert sim_boost.m["unemp_rate"] > 0.03, "Total unemployment fell below 3%"

    u_gen_boost = sim_boost.m["u_gen"]
    u_ed_boost = sim_boost.m["u_ed"]
    drop_gen = u_gen_base - u_gen_boost
    drop_ed = u_ed_base - u_ed_boost

    assert drop_gen > drop_ed, f"drop_gen {drop_gen:.5f} <= drop_ed {drop_ed:.5f}"
    assert sim_boost.m["unemp_rate"] > 0.03

"""V3-270: Annual Plan size, financing pass-through, project quality, and overruns (plan.v2.on)."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def mk(n: int = 12, **kw):
    L = Levers.load()
    for k, v in kw.items():
        L.set(k.replace("__", "."), v, "1961-12")
    sim = build(seed=1962, levers=L)
    return sim, sim.run(n)


def test_off_path_bit_identical():
    """plan.v2.on at 0 is bit-identical to the pre-change baseline for 60 months."""
    from growth_off import pre_build
    sim_off = build(seed=1962, levers=pre_build(Levers.load()))          # every growth block off and the recalibrated values back (tests/growth_off.py)
    h_off = sim_off.run(60)
    # The pre-change baseline hash and first/60th month figures for (gdp, cpi, cover, Plan)
    expected_m1 = (7035.42715610054, 424.79183759121617, 3.4352131144412215, 113.26406599999986)
    expected_m60 = (10528.623961662423, 581.7301684000655, 2.2858384215530396, 149.65809436524495)

    r1 = h_off[0]
    assert r1["gdp"] == expected_m1[0]
    assert r1["cpi"] == expected_m1[1]
    assert r1["cover"] == expected_m1[2]

    r60 = h_off[59]
    assert r60["gdp"] == expected_m60[0]
    assert r60["cpi"] == expected_m60[1]
    assert r60["cover"] == expected_m60[2]


def test_defaults_on_months_1_to_6_within_point_one_percent():
    """At defaults with plan.v2.on=1, months 1-6 of 1962 Plan equal today within 0.1% (dRev starts at 0)."""
    L_on = Levers.load()
    L_on.set("plan.v2.on", 1, "1961-12")
    sim_on = build(seed=1962, levers=L_on)

    L_off = Levers.load()
    L_off.set("plan.v2.on", 0, "1961-12")
    sim_off = build(seed=1962, levers=L_off)

    for m_idx in range(6):
        r_on = sim_on.step()
        r_off = sim_off.step()
        p_on = sim_on.m["Plan"]
        p_off = sim_off.m["Plan"]
        diff_pct = abs(p_on / p_off - 1.0) * 100.0
        assert diff_pct < 0.1, f"Month {m_idx+1} Plan diff {diff_pct:.4f}% >= 0.1%"
        assert abs(r_on["gdp"] / r_off["gdp"] - 1.0) < 0.001
        assert abs(r_on["cpi"] / r_off["cpi"] - 1.0) < 0.001
        assert abs(r_on["cover"] / r_off["cover"] - 1.0) < 0.001


def test_target_gdp_raises_plan_and_cpi():
    """plan.target_gdp 0.05 raises the Plan to about 5% of output and 1971 CPI rises (financing)."""
    sim_tgt = build(seed=1962, levers=Levers.load())
    sim_tgt.levers.set("plan.v2.on", 1, "1961-12")
    sim_tgt.levers.set("plan.target_gdp", 0.05, "1961-12")

    sim_base = build(seed=1962, levers=Levers.load())
    sim_base.levers.set("plan.v2.on", 1, "1961-12")

    sim_tgt.step()
    sim_base.step()

    # In month 1, budget target is 5% of monthly output
    p_tgt_b = sim_tgt.m.get("Plan_budget", sim_tgt.m["Plan"])
    p_base_b = sim_base.m.get("Plan_budget", sim_base.m["Plan"])
    assert p_tgt_b > 2.0 * p_base_b
    assert abs(p_tgt_b / sim_tgt.state.cal["gdp0"] - 0.05) < 1e-4

    # Run remaining to 120 months (1971-12)
    for _ in range(119):
        r_tgt = sim_tgt.step()
        r_base = sim_base.step()

    # 1971 CPI rises due to higher deficit monetization and crowding out
    assert r_tgt["cpi"] > r_base["cpi"] + 30.0


def test_aid_scale_raises_plan():
    """aid.scale 2 raises the Plan."""
    L_aid = Levers.load()
    L_aid.set("plan.v2.on", 1, "1961-12")
    L_aid.set("aid.scale", 2.0, "1961-12")
    sim_aid = build(seed=1962, levers=L_aid)

    L_base = Levers.load()
    L_base.set("plan.v2.on", 1, "1961-12")
    sim_base = build(seed=1962, levers=L_base)

    sim_aid.step()
    sim_base.step()

    p_aid = sim_aid.m.get("Plan_budget", sim_aid.m["Plan"])
    p_base = sim_base.m.get("Plan_budget", sim_base.m["Plan"])
    assert p_aid > p_base + 35.0  # aid0 * 1.0 * 0.7 = ~39.66 lakh increase


def test_overrun_delays_completions():
    """plan.overrun 1.5 delays completions (m['gate_compl_real'] lower in 1963-65)."""
    L_ov = Levers.load()
    L_ov.set("plan.v2.on", 1, "1961-12")
    L_ov.set("plan.overrun", 1.5, "1961-12")
    sim_ov = build(seed=1962, levers=L_ov)

    L_base = Levers.load()
    L_base.set("plan.v2.on", 1, "1961-12")
    sim_base = build(seed=1962, levers=L_base)

    c_ov = []
    c_base = []
    for _ in range(48):
        sim_ov.step()
        sim_base.step()
        c_ov.append(sim_ov.m.get("gate_compl_real", 0.0))
        c_base.append(sim_base.m.get("gate_compl_real", 0.0))

    # In 1963-65 (months 12 to 48), completions are lower
    assert sum(c_ov[12:48]) < 0.85 * sum(c_base[12:48])


def test_plan_quality_published():
    """m['plan_quality'] equals the lever."""
    L = Levers.load()
    L.set("plan.quality", 1.25, "1961-12")
    sim = build(seed=1962, levers=L)
    sim.step()
    assert sim.m["plan_quality"] == 1.25


def test_budget_auto_tax_on_switch():
    """budget.auto_tax_on=0 disables the automatic July tax rate ratchet."""
    L_on = Levers.load()
    L_on.set("budget.auto_tax_on", 1, "1961-12")
    sim_on = build(seed=1962, levers=L_on)

    L_off = Levers.load()
    L_off.set("budget.auto_tax_on", 0, "1961-12")
    sim_off = build(seed=1962, levers=L_off)

    for _ in range(7):  # run to 1962-07
        sim_on.step()
        sim_off.step()

    assert sim_on.m.get("budget_step", 0.0) > 0.0
    assert sim_off.m.get("budget_step", 0.0) == 0.0
    assert sim_on.state.hist["tax_mult"] > sim_off.state.hist["tax_mult"]

from __future__ import annotations

import copy
import numpy as np
import pytest

from kerala_sim.paths import SIM
from kerala_sim.world import drivers, labels
from kerala_sim.world.kits import commodity, development

FIXTURE_DEV = SIM / "tests" / "fixtures" / "development_test.yaml"
FIXTURE_PROJ = SIM / "tests" / "fixtures" / "projects_test.yaml"

FIX = SIM / "tests" / "fixtures"


def test_commodity_unchanged_before_split():
    # 9. real prices: month_step from new_state, 1950-08..1951-07; every out key that existed
    # before this task equals the value computed with a cfg that has no
    # split/moving_base/interest keys (1e-9); transfer_total 0
    cfg = commodity.load()
    old_cfg = {
        k: copy.deepcopy(v)
        for k, v in cfg.items()
        if k not in ("split", "moving_base_from", "moving_base_months", "reserve_interest_pa")
    }

    st = commodity.new_state(cfg)
    old_st = commodity.new_state(old_cfg)

    old_keys = [
        "label",
        "active",
        "rel",
        "export_value_lakh",
        "duty_lakh",
        "release_lakh",
        "fund_lakh",
        "duty_total_lakh",
        "release_total_lakh",
        "fund_total_lakh",
        "skipped",
        "first_release",
    ]

    months_checked = 0
    keys_checked = set()

    for lbl in labels("1950-08", "1951-07"):
        prices = {name: drivers.price(name, lbl)[0] for name in ("rubber", "pepper", "tea")}
        st, out = commodity.month_step(cfg, st, lbl, prices)
        old_st, old_out = commodity.month_step(old_cfg, old_st, lbl, prices)

        assert abs(out["transfer_total_lakh"] - 0.0) < 1e-9

        for k in old_keys:
            keys_checked.add(k)
            v_new = out[k]
            v_old = old_out[k]
            if isinstance(v_new, dict):
                assert v_new.keys() == v_old.keys()
                for sub_k in v_new:
                    assert abs(v_new[sub_k] - v_old[sub_k]) < 1e-9
            elif isinstance(v_new, float):
                assert abs(v_new - v_old) < 1e-9
            else:
                assert v_new == v_old

        months_checked += 1

    assert months_checked == 12
    assert len(keys_checked) == len(old_keys)


def test_split_once():
    # real cfg; run 1950-08..1951-08; at 1951-08 transfer_total ==
    # 0.7 * fund_total(1951-07) + 0.7 * duty_total(1951-08) (1e-6), and
    # fund_total(1951-08) == 0.3 * fund_total(1951-07) + 0.3 * duty - release
    cfg = commodity.load()
    st = commodity.new_state(cfg)

    fund_total_1951_07 = 0.0
    for lbl in labels("1950-08", "1951-07"):
        prices = {name: drivers.price(name, lbl)[0] for name in ("rubber", "pepper", "tea")}
        st, out = commodity.month_step(cfg, st, lbl, prices)
        fund_total_1951_07 = out["fund_total_lakh"]

    prices_5108 = {name: drivers.price(name, "1951-08")[0] for name in ("rubber", "pepper", "tea")}
    st, out_5108 = commodity.month_step(cfg, st, "1951-08", prices_5108)

    duty_total = out_5108["duty_total_lakh"]
    release_total = out_5108["release_total_lakh"]
    transfer_total = out_5108["transfer_total_lakh"]
    fund_total = out_5108["fund_total_lakh"]

    expected_transfer = 0.7 * fund_total_1951_07 + 0.7 * duty_total
    expected_fund = 0.3 * fund_total_1951_07 + 0.3 * duty_total - release_total

    assert abs(transfer_total - expected_transfer) < 1e-6
    assert abs(fund_total - expected_fund) < 1e-6


def test_moving_base():
    # moving_base("rubber", "1952-08", 36) == mean of the 36 prices
    # 1949-08..1952-07 (1e-12); out["base_kind"] is "moving" at 1952-08 and
    # "1949" at 1952-07
    actual = commodity.moving_base("rubber", "1952-08", 36)
    expected = sum(drivers.price("rubber", lbl)[0] for lbl in labels("1949-08", "1952-07")) / 36.0
    assert abs(actual - expected) < 1e-12

    cfg = commodity.load()
    st = commodity.new_state(cfg)
    prices = {name: drivers.price(name, "1952-07")[0] for name in ("rubber", "pepper", "tea")}
    _, out_5207 = commodity.month_step(cfg, st, "1952-07", prices)
    assert out_5207["base_kind"] == "1949"

    prices = {name: drivers.price(name, "1952-08")[0] for name in ("rubber", "pepper", "tea")}
    _, out_5208 = commodity.month_step(cfg, st, "1952-08", prices)
    assert out_5208["base_kind"] == "moving"


def test_minus_months():
    # the three examples in the docstring
    assert commodity._minus_months("1952-08", 1) == "1952-07"
    assert commodity._minus_months("1952-01", 1) == "1951-12"
    assert commodity._minus_months("1952-08", 36) == "1949-08"


def test_inactive_before_act():
    # development month_step at "1951-07" -> {"label", "active": False}
    cfg = development.load(FIXTURE_DEV, FIXTURE_PROJ)
    st = development.new_state(cfg)
    rng = np.random.default_rng(0)
    new_st, out = development.month_step(cfg, st, "1951-07", 0.0, {}, None, None, rng)
    assert out == {"label": "1951-07", "active": False}
    assert new_st == st


def test_credit_shares():
    # transfer 70.0 at 1951-08 -> credited 30.0, 30.0, 10.0 (1e-9)
    cfg = development.load(FIXTURE_DEV, FIXTURE_PROJ)
    st = development.new_state(cfg)
    rng = np.random.default_rng(0)
    new_st, out = development.month_step(cfg, st, "1951-08", 70.0, {}, None, None, rng)
    assert abs(out["credited"]["edu_health"] - 30.0) < 1e-9
    assert abs(out["credited"]["industry_jv"] - 30.0) < 1e-9
    assert abs(out["credited"]["private_credit"] - 10.0) < 1e-9


def test_loan_wait_then_fund():
    # facts {} for 24 months: hydro_a waits (status planned, one "waiting for
    # the loan" event only); month 25 it starts with fund_covers_loan True and
    # fund_need 120.0; with facts {"wb": "yes"} it starts at once, need 60.0
    cfg = development.load(FIXTURE_DEV, FIXTURE_PROJ)

    # Scenario 1: facts {} for 24 months, month 25 starts with fund_covers_loan True and need 120.0
    st = development.new_state(cfg)
    rng = np.random.default_rng(0)

    wait_events = []
    # 24 months: "1951-08" to "1953-07"
    for lbl in labels("1951-08", "1953-07"):
        st, out = development.month_step(cfg, st, lbl, 0.0, {}, None, None, rng)
        assert st["projects"]["hydro_a"]["status"] == "planned"
        for ev in out["events"]:
            if ev["id"] == "hydro_a" and ev["kind"] == "waiting for the loan":
                wait_events.append(ev)

    assert len(wait_events) == 1
    assert wait_events[0]["label"] == "1951-08"

    # Month 25: "1953-08"
    st, out_m25 = development.month_step(cfg, st, "1953-08", 0.0, {}, None, None, rng)
    assert st["projects"]["hydro_a"]["fund_covers_loan"] is True
    assert abs(st["projects"]["hydro_a"]["fund_need"] - 120.0) < 1e-9
    assert st["projects"]["hydro_a"]["status"] == "building"

    # Scenario 2: with facts {"wb": "yes"} it starts at once, need 60.0
    st_wb = development.new_state(cfg)
    rng_wb = np.random.default_rng(0)
    st_wb, out_wb = development.month_step(cfg, st_wb, "1951-08", 0.0, {"wb": "yes"}, None, None, rng_wb)
    assert st_wb["projects"]["hydro_a"]["fund_covers_loan"] is False
    assert abs(st_wb["projects"]["hydro_a"]["fund_need"] - 60.0) < 1e-9
    assert st_wb["projects"]["hydro_a"]["status"] == "building"


def test_build_and_stall():
    # transfer_lakh = 70.0 / 3 each month, so industry_jv gets 10.0 a month
    # (facts {}, so hydro_a waits and pays nothing): plant_b starts 1951-08,
    # pays 10.0 a month, complete after 6 paid months; with one month of
    # transfer 0.0 in the middle it stalls one month (one "stalled" event)
    # and completes a month later
    cfg = development.load(FIXTURE_DEV, FIXTURE_PROJ)

    # 1. Normal run: 6 paid months, completes after 6 paid months
    st = development.new_state(cfg)
    rng = np.random.default_rng(0)
    t_rate = 70.0 / 3.0

    all_labels = ["1951-08", "1951-09", "1951-10", "1951-11", "1951-12", "1952-01"]
    for lbl in all_labels[:-1]:
        st, out = development.month_step(cfg, st, lbl, t_rate, {}, None, None, rng)
        assert st["projects"]["plant_b"]["status"] == "building"
    st, out = development.month_step(cfg, st, all_labels[-1], t_rate, {}, None, None, rng)
    assert st["projects"]["plant_b"]["months_done"] == 6
    assert st["projects"]["plant_b"]["status"] in ("complete", "open")

    # 2. Run with one month of transfer 0.0 in the middle: stalls one month (one "stalled" event)
    # and completes a month later
    st_stall = development.new_state(cfg)
    rng_stall = np.random.default_rng(0)
    stalled_events = []

    # Months: 1951-08, 1951-09 (paid), 1951-10 (transfer 0 -> stalls), 1951-11, 1951-12, 1952-01, 1952-02 (paid)
    stall_seq = [
        ("1951-08", t_rate),
        ("1951-09", t_rate),
        ("1951-10", 0.0),
        ("1951-11", t_rate),
        ("1951-12", t_rate),
        ("1952-01", t_rate),
        ("1952-02", t_rate),
    ]

    for lbl, t_amt in stall_seq:
        st_stall, out = development.month_step(cfg, st_stall, lbl, t_amt, {}, None, None, rng_stall)
        for ev in out["events"]:
            if ev["id"] == "plant_b" and ev["kind"] == "stalled":
                stalled_events.append(ev)

    assert len(stalled_events) == 1
    assert stalled_events[0]["label"] == "1951-10"
    assert st_stall["projects"]["plant_b"]["stalled_months"] == 1
    assert st_stall["projects"]["plant_b"]["months_done"] == 6
    assert st_stall["projects"]["plant_b"]["status"] in ("complete", "open")


def test_running_cost_cap():
    # college_c complete; revenue_base 2600, revenue_now 2606 -> room 1.9998 < 3.0:
    # waits ("waiting for budget room" once); revenue_now 2610 -> opens,
    # running_total 3.0, education_running_lakh 3.0
    cfg = development.load(FIXTURE_DEV, FIXTURE_PROJ)
    st = development.new_state(cfg)
    rng = np.random.default_rng(0)

    # Set college_c to complete
    st["projects"]["college_c"]["status"] = "complete"

    # Step 1: revenue_now = 2606 -> room 1.9998 < 3.0
    st, out1 = development.month_step(cfg, st, "1951-08", 0.0, {}, 2606.0, 2600.0, rng)
    assert st["projects"]["college_c"]["status"] == "complete"
    assert st["projects"]["college_c"]["wait_budget_months"] == 1
    budget_wait_events = [ev for ev in out1["events"] if ev["id"] == "college_c" and ev["kind"] == "waiting for budget room"]
    assert len(budget_wait_events) == 1

    # Step 2: revenue_now = 2610 -> room > 3.0 -> opens
    st, out2 = development.month_step(cfg, st, "1951-09", 0.0, {}, 2610.0, 2600.0, rng)
    assert st["projects"]["college_c"]["status"] == "open"
    assert abs(out2["running_total_lakh"] - 3.0) < 1e-9
    assert abs(out2["education_running_lakh"] - 3.0) < 1e-9


def test_power_factor():
    # hydro_a and plant_b open in 1952-01: supply 58.5, base_load 33.0,
    # available 25.5, need 40, factor 0.6375, industry_output plant_b 637.5
    cfg = development.load(FIXTURE_DEV, FIXTURE_PROJ)
    st = development.new_state(cfg)
    rng = np.random.default_rng(0)

    st["projects"]["hydro_a"]["status"] = "open"
    st["projects"]["plant_b"]["status"] = "open"

    st, out = development.month_step(cfg, st, "1952-01", 0.0, {}, None, None, rng)
    pw = out["power"]
    assert abs(pw["supply_mw"] - 58.5) < 1e-9
    assert abs(pw["base_load_mw"] - 33.0) < 1e-9
    assert abs(pw["available_mw"] - 25.5) < 1e-9
    assert abs(pw["need_mw"] - 40.0) < 1e-9
    assert abs(pw["factor"] - 0.6375) < 1e-9
    assert abs(out["industry_output"]["plant_b"] - 637.5) < 1e-9


def test_private_credit_month():
    # account 100.0, outstanding 0: lend 1.0, capital 1.0; the next month with
    # outstanding 1.0: defaults 1/600, repay and interest by the formula (1e-12)
    cfg = development.load(FIXTURE_DEV, FIXTURE_PROJ)
    st = development.new_state(cfg)
    rng = np.random.default_rng(0)

    st["accounts"]["private_credit"] = 100.0
    st["private"]["outstanding"] = 0.0

    st, out1 = development.month_step(cfg, st, "1951-08", 0.0, {}, None, None, rng)
    assert abs(out1["private"]["lent"] - 1.0) < 1e-12
    assert abs(st["private"]["capital"] - 1.0) < 1e-12
    assert abs(st["private"]["outstanding"] - 1.0) < 1e-12

    # Next month with outstanding 1.0
    st, out2 = development.month_step(cfg, st, "1951-09", 0.0, {}, None, None, rng)
    expected_defaults = 1.0 * 0.02 / 12.0  # 1/600
    rem_outstanding = 1.0 - expected_defaults
    expected_repay = rem_outstanding / (5.0 * 12.0)
    expected_interest = rem_outstanding * 0.06 / 12.0

    assert abs(out2["private"]["defaults"] - (1.0 / 600.0)) < 1e-12
    assert abs(out2["private"]["repaid"] - expected_repay) < 1e-12
    assert abs(out2["private"]["interest"] - expected_interest) < 1e-12


def test_null_skips():
    # the real development.yaml and projects.yaml: month_step at 1951-08 with
    # transfer 100: no project starts, every project id is in skipped as
    # "project.<id>", "private_credit" and "power.base_load" in skipped, the
    # accounts hold the 100 split 30:30:10, no error
    cfg = development.load(FIX / "development_null.yaml", FIX / "projects_null.yaml")
    st = development.new_state(cfg)
    rng = np.random.default_rng(0)

    st, out = development.month_step(cfg, st, "1951-08", 100.0, {}, None, None, rng)

    assert all(pst["status"] == "planned" for pst in st["projects"].values())
    for p in cfg["projects"]:
        assert f"project.{p['id']}" in out["skipped"]

    assert "private_credit" in out["skipped"]
    assert "power.base_load" in out["skipped"]

    assert abs(out["accounts"]["edu_health"] - 100.0 * 30.0 / 70.0) < 1e-9
    assert abs(out["accounts"]["industry_jv"] - 100.0 * 30.0 / 70.0) < 1e-9
    assert abs(out["accounts"]["private_credit"] - 100.0 * 10.0 / 70.0) < 1e-9
    assert abs(sum(out["accounts"].values()) - 100.0) < 1e-9


def test_deterministic():
    # same fixture, same seed (numpy default_rng(7)), with risk sigma 0.2:
    # two runs over 24 months give identical outs
    cfg = development.load(FIXTURE_DEV, FIXTURE_PROJ)
    cfg["risk"]["default"]["delay_sigma"] = 0.2
    cfg["risk"]["default"]["overrun_sigma"] = 0.2

    # Run 1
    st1 = development.new_state(cfg)
    rng1 = np.random.default_rng(7)
    outs1 = []
    for lbl in labels("1951-08", "1953-07"):
        st1, out1 = development.month_step(cfg, st1, lbl, 50.0, {"wb": "yes"}, 2600.0, 2600.0, rng1)
        outs1.append(out1)

    # Run 2
    st2 = development.new_state(cfg)
    rng2 = np.random.default_rng(7)
    outs2 = []
    for lbl in labels("1951-08", "1953-07"):
        st2, out2 = development.month_step(cfg, st2, lbl, 50.0, {"wb": "yes"}, 2600.0, 2600.0, rng2)
        outs2.append(out2)

    assert outs1 == outs2


def test_default_power_path_brings_sengulam_in_1954_and_counts_it_once():
    """T-0065 item 8 (A-DV-P1): 38.5 MW until 1954-06, 86.5 MW from 1954-07 on the default path; when the Fund opens hydro_sengulam the project's own
    power_mw is the only 48 MW (not 96); the entry can be switched off (the steering's way to change it)."""
    cfg = development.load()
    entry = cfg["power"]["default_path"][0]
    assert entry["project"] == "hydro_sengulam" and entry["mw"] == 48.0 and entry["weak"] is True
    proj = next(p for p in cfg["projects"] if p["id"] == "hydro_sengulam")
    assert proj["power_mw"] == entry["mw"]                                          # the same 48 MW, so the two paths agree
    st = development.new_state(cfg)
    assert development.power_balance(cfg, st, "1954-06")["supply_mw"] == pytest.approx(38.5)
    assert development.power_balance(cfg, st, "1954-07")["supply_mw"] == pytest.approx(38.5 + 48.0)
    assert development.power_balance(cfg, st, "1958-12")["supply_mw"] == pytest.approx(86.5)
    st["projects"]["hydro_sengulam"]["status"] = "open"                              # opened through the Fund
    assert development.power_balance(cfg, st, "1956-01")["supply_mw"] == pytest.approx(86.5)
    st["projects"]["hydro_sengulam"]["status"] = "building"                          # still building: the default path stands in
    assert development.power_balance(cfg, st, "1956-01")["supply_mw"] == pytest.approx(86.5)
    cfg2 = copy.deepcopy(cfg)
    cfg2["power"]["default_path"][0]["enabled"] = False
    assert development.power_balance(cfg2, st, "1956-01")["supply_mw"] == pytest.approx(38.5)

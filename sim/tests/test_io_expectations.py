"""T-0062: the input-output demand link (neutral at flat utilisation, a shock passes upstream, within the supplier's output) and the adaptive expectations kit."""
import sys

import pytest

from kerala_sim import paths
from kerala_sim.econ import io
from kerala_sim.econ.state import SECTORS
from kerala_sim.world.kits import expectations as ex

CFG = io.config()


def test_table_is_inside_the_supplier_output_and_names_real_sectors():
    for supplier, row in CFG["sales"].items():
        assert supplier in SECTORS and sum(row.values()) < 1.0
        assert all(u in SECTORS and u != "rice_food" for u in row)          # rice_food is a season, not a user


def test_flat_utilisation_changes_nothing_and_value_is_conserved():
    flat = {s: 1.0 for s in SECTORS}
    for supplier in CFG["sales"]:
        assert io.demand_factor(supplier, flat) == 1.0
    out = {s: 100.0 for s in SECTORS}
    for supplier in CFG["sales"]:
        # the intermediate sales never exceed the supplier's own output, so final demand stays non-negative
        assert sum(io.intermediate_sales(supplier, out).values()) < out[supplier]


def test_a_coir_slump_hits_the_sectors_that_supply_coir_and_only_those():
    util = {s: 1.0 for s in SECTORS}
    util["other_traditional"] = 0.7                                          # a slump in a user of coir
    assert io.demand_factor("coconut_coir", util) == pytest.approx(1.0 - 0.08 * 0.3)
    assert io.demand_factor("trade_transport_tourism", util) == pytest.approx(1.0 - 0.04 * 0.3)    # transport sells to other_traditional
    assert io.demand_factor("finance_realestate", util) == 1.0                                          # finance does not
    util2 = dict(util, other_traditional=0.5)
    assert io.demand_factor("coconut_coir", util2) < io.demand_factor("coconut_coir", util)           # a deeper slump, a bigger cut


def test_a_strike_in_a_1952_world_reaches_a_supplier_the_next_month():
    sys.path.insert(0, str(paths.SIM / "tests" / "channels"))
    from _dis import queue_item, step, world_to
    w = world_to("1952-02")
    queue_item(w, "strike", 1952, 3, size={"persons": 200000, "days": 25}, sector="state transport")      # users: trade_transport is also a user of modern_mfg
    step(w, 1952, 3)
    step(w, 1952, 4)
    sm = w.state["econ_m"]["sector_month"]["sectors"]
    assert sm["modern_mfg"]["demand"] < 1.0                                                              # the March strike cut transport utilisation; modern_mfg sells to transport
    assert sm["modern_mfg"]["demand"] <= 1.0


def test_expectations_close_the_gap_at_the_rate_lam():
    e = ex.update(1.0, 2.0, 0.25)
    assert e == pytest.approx(1.25)
    p = ex.path(1.0, [2.0] * 12, 1.0 / 12.0)
    assert p[-1] == pytest.approx(2.0 - (1.0 - 1.0 / 12.0) ** 12, rel=1e-9)            # about 63% of the gap after a year
    assert 0.62 < (p[-1] - 1.0) < 0.66
    assert ex.update(2.0, 2.0, 0.3) == 2.0
    with pytest.raises(ValueError):
        ex.update(1.0, 2.0, 0.0)
    with pytest.raises(ValueError):
        ex.update(1.0, 2.0, 1.5)


def test_consumption_smoothing_is_the_a_em1_rule():
    assert ex.smoothed_consumption(110.0, 100.0, 80.0) == pytest.approx(83.0)          # 80 + 0.3 x 10
    assert ex.smoothed_consumption(100.0, 100.0, 80.0) == 80.0

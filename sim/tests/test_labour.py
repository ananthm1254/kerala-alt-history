"""T-0057: the bargaining kit, the conditioning of the 1949-51 militancy, the engine's native 1952 behaviour, and the hazards hand-off."""
import json
import sys

import pytest

from kerala_sim import paths
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines import labour as L
from kerala_sim.world.kits import bargain as bg

CFG = L.config()
P = CFG["bargain"]


def test_demand_offer_and_settlement_order():
    d, o = bg.demand(P, 0.10, 1.0, 1.0), bg.offer(P, 0.10, 1.0)
    assert d > o > 0.0
    b = bg.power(P, 0.4, 1.0)
    w = bg.settle(P, d, o, b, False)
    assert o <= w <= d
    assert bg.settle(P, d, o, b, True) > w                                  # a strike buys a little more
    assert bg.demand(P, 0.0, 1.0, 1.0) == 0.0 and bg.offer(P, 0.0, 1.0) == 0.0


def test_failure_probability_rises_with_gap_militancy_and_density():
    p0 = bg.p_fail(P, 0.02, 0.01, 0.4, 1.0)
    assert p0 >= P["p0"]
    assert bg.p_fail(P, 0.10, 0.01, 0.4, 1.0) > p0
    assert bg.p_fail(P, 0.02, 0.01, 0.4, 2.0) > p0
    assert bg.p_fail(P, 0.02, 0.01, 0.8, 1.0) > p0
    assert bg.p_fail(P, 0.0, 0.0, 0.4, 1.0) == pytest.approx(P["p0"])
    assert bg.p_fail(P, 5.0, 0.0, 1.0, 5.0) <= 1.0


def test_strike_length_grows_with_gap_and_falls_with_the_fund():
    assert bg.strike_days(P, 0.10, 0.02, 0.3) > bg.strike_days(P, 0.04, 0.02, 0.3)
    assert bg.strike_days(P, 0.10, 0.02, 0.6) < bg.strike_days(P, 0.10, 0.02, 0.1)
    assert P["days_min"] <= bg.strike_days(P, 0.5, 0.0, 0.0) <= P["days_max"]


def test_agricultural_wage_follows_tightness():
    w = 1.0
    for _ in range(20):
        w = bg.agri_wage_step(P, w, 1.0, bg.agri_tightness(1.5, 1.0, 1.0))
    assert w > 1.02
    w2 = 1.0
    for _ in range(20):
        w2 = bg.agri_wage_step(P, w2, 1.0, bg.agri_tightness(0.7, 1.0, 1.0))
    assert w2 < 0.98


def test_unemployment_rate_bounds():
    assert bg.unemployment_rate(100.0, 100.0) == 0.0
    assert bg.unemployment_rate(100.0, 90.0) == pytest.approx(0.1)
    assert bg.unemployment_rate(100.0, 120.0) == 0.0


def test_canon_strike_counts_match_canons_monthly_outcomes_in_1949():
    c = CanonSource()
    n = sum(1 for m in range(1, 13) if c.covers(f"1949-{m:02d}") and "strike" in (c.month(f"1949-{m:02d}").record.get("outcomes") or {}))
    assert n == CFG["conditioning"]["canon_strikes"][1949] == 2


def test_conditioning_offsets_and_clashes_are_reported_not_clipped():
    offs, clashes = L.solve_offsets(CFG, CanonSource())
    assert offs["1949"]["offset"] == pytest.approx(1.0, abs=0.25)           # canon's two strikes come out of the units at about their own militancy
    assert offs["1949"]["expected_at_offset"] == pytest.approx(2.0, abs=1e-3)
    # canon has none in 1950-51: the failure floor p0 is above zero, so the offset is 0 (outside the bounds): a clash record, used
    assert offs["1950"]["offset"] == 0.0 and offs["1951"]["offset"] == 0.0
    ids = {c["id"] for c in clashes}
    assert {"A-CC-labour-1950", "A-CC-labour-1951"} <= ids and "A-CC-labour-1949" not in ids


def test_native_1952_rounds_carry_their_causes_and_hazards_strike_draw_stops():
    sys.path.insert(0, str(paths.SIM / "tests" / "channels"))
    from _plant import world_before_june
    w = world_before_june()
    lab = w.by_key["labour"]
    assert lab.units["plantations"]["next"] == "1952-06" and lab.units["transport"]["last"] == "1952-02"     # rounds ran in Feb and the high-range round is due
    m = w.state["labour"]["month"]
    for k in ("unemployment_rate", "labour_force_k", "wage_index", "real_wage_gap", "agri_wage_index"):
        assert k in m
    assert m["real_wage_gap"]["public_admin_edu_health"] > 0.0
    hz = w.by_key["hazards"]
    assert hz.cat.hazards["strike"].native_until == "1951-12"
    assert w.mode_of("labour", 1952) == "native" and w.mode_of("labour", 1950) == "shadow"


def test_save_load_roundtrip(tmp_path):
    sys.path.insert(0, str(paths.SIM / "tests" / "channels"))
    from _plant import world_before_june
    w = world_before_june()
    lab = w.by_key["labour"]
    lab.save(tmp_path)
    other = L.Labour()
    other.load(tmp_path)
    assert other.units == lab.units and other.cpi_base == lab.cpi_base and other.agri_w == lab.agri_w
    assert json.loads((tmp_path / "labour.json").read_text())["lf_ref"] == lab.lf_ref

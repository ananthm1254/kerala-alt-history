"""V3-204 the urban reporter and V3-207 to V3-215 the urban engine (U1: taluk stocks, agglomeration productivity, firm location, migration, poles; collab/core-v3/URBAN.md)."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def lv_with(**kw):
    lv = Levers.load()
    for k, v in kw.items():
        lv.set(k.replace("__", "."), v, "1961-12")
    return lv


def test_cutover_share_is_the_1961_census_and_off_is_the_old_path():
    on, off, rep = build(), build(), build()
    off.levers.set("urban.on", 0, "1961-12")
    rep.levers.set("urban.core", 0, "1961-12")
    on.step(); off.step(); rep.step()
    assert abs(on.m["urban"]["share"] - 0.1535) < 2e-4          # one month of births and deaths after the calibration
    assert "urban" not in off.m and on.m["gdp"] == off.m["gdp"] and on.m["cpi"] == off.m["cpi"]
    assert rep.m["urban"]["share"] > 0.15 and "agglo" not in rep.m["urban"] and rep.m["gdp"] == off.m["gdp"]     # urban.core 0 is the V3-204 reporter, applies nothing
    tp = on.m["urban"]["taluk_pop"]
    assert tp.shape == (80,) and abs(tp.sum() - on.m["urban"]["pop"]) < 1e-6
    assert abs(sum(on.m["urban"]["division_pop"].values()) - tp.sum()) < 1e-6
    assert (tp[76:] == 0).all()                                   # the empty slots stay empty


def test_cutover_month_is_neutral_and_the_multiplier_starts_at_one():
    on, off = build(), build()
    off.levers.set("urban.on", 0, "1961-12")
    on.step(); off.step()
    assert np.array_equal(on.m["urban"]["tfp"], np.ones(13))       # month 1 moves nothing: every effect is measured against the cutover state
    assert abs(on.m["gdp"] / off.m["gdp"] - 1.0) < 1e-12


def test_urban_share_follows_the_census_path_and_agglomerations_form():
    s = build()
    s.run(120)
    assert 0.160 < s.m["urban"]["share"] < 0.168                 # census 1971: 16.24 percent (Kerala), calibrated on 1961-71
    s.run(120)
    assert 0.180 < s.m["urban"]["share"] < 0.195                 # census 1981: 18.74 percent (dated stay-cost change fitted to it, V3-214)
    u = s.m["urban"]
    assert abs(u["net_migration"].sum()) < 1e-3 * u["pop"]       # moves are a zero-sum overlay on the cohort array
    top = u["agglo"][0]
    assert top["rank"] == 1 and len(u["agglo"]) >= 8 and 1.0 < u["zeta"] < 2.5
    names = {t for a in u["agglo"] for t in a["taluks"]}
    assert {"Kochi", "Kanayannur", "Thiruvananthapuram", "Kozhikode", "Mangalore"} <= names
    assert any({"Kochi", "Kanayannur"} <= set(a["taluks"]) for a in u["agglo"])      # Greater Cochin is one component


def test_tfp_hook_acts_only_through_the_pass_and_is_bounded():
    s0, s1 = build(levers=lv_with(urban__tfp_pass=0.0, urban__writeback__on=0)), build()      # V3-248: the writeback moves the cohort, which reaches production through people: held off here, the test is about the TFP pass
    base = build(levers=lv_with(urban__on=0))
    s0.run(30); s1.run(30); base.run(30)
    assert np.array_equal(s0.m["urban"]["tfp"], np.ones(13)) and s0.m["gdp"] == base.m["gdp"]     # pass 0: nothing reaches production
    tf = s1.m["urban"]["tfp"]
    assert tf.min() >= 0.9 and tf.max() <= 1.1 and tf[7] != 1.0 and tf[0] == 1.0                    # farm sectors carry no agglomeration term
    assert s1.m["gdp"] != base.m["gdp"]


def test_poles_locate_plan_money_and_do_not_add_it():
    a = build(); b = build(levers=lv_with(urban__pole__lakh_pa=[0.0, 0.0, 0.0, 0.0]))
    a.run(12); b.run(12)
    ko = a.urban.geo.by_name["Kochi"]
    assert a.urban.w[7, ko] > b.urban.w[7, ko] and a.urban.pole_infra[ko] > 0 == b.urban.pole_infra[ko]
    assert abs(a.m["Plan"] - b.m["Plan"]) < 1e-9 * max(a.m["Plan"], 1.0)      # the gate's spending is untouched: the pole money is located, not added
    a.run(24)
    assert a.urban.pole_infra[ko] > 0                              # the infrastructure outlives the package (it expired 1963-06)


def test_stabilisers_raise_flags_and_apply_nothing():
    lo, hi = build(levers=lv_with(urban__primacy_cap=0.01)), build()
    lo.run(6); hi.run(6)
    assert "primacy" in lo.m["urban"]["flags"] and lo.m["urban"]["flags"]["primacy"]["applied"] is False
    assert "primacy" not in hi.m["urban"]["flags"]
    assert lo.m["gdp"] == hi.m["gdp"] and lo.m["cpi"] == hi.m["cpi"]


def test_no_black_hole_bound_is_asserted():
    with pytest.raises(AssertionError):
        build(levers=lv_with(urban__eps=[0, 0, 0, 0, 0, 0, 0, 0.6, 0, 0, 0, 0, 0]))
    assert build().urban.bound[0] < build().urban.bound[1]


def test_keyed_slots_and_geography():
    s = build()
    g = s.urban.geo
    assert g.act.sum() == 76 and g.dist.shape == (80, 80) and np.allclose(g.dist, g.dist.T)
    assert g.dist[g.by_name["Kochi"], g.by_name["Kanayannur"]] < 25.0
    assert (s.urban.tau[g.act][:, g.act] > 0).all()


# ---- U2 to U4 (V3-216 to V3-226)
def test_land_housing_default_is_neutral_for_paddy_and_lambda_blocks_conversion():
    d = build(); p = build(levers=lv_with(urban__lambda_pad=1.0))
    d.run(96); p.run(96)
    lh = d.m["urban"]["land_housing"]
    assert lh["paddy_rel"] == 1.0 and lh["converted_km2"] > 0           # default protection equals the real path's: the crop series is not moved
    assert p.urban._land.Zpad.sum() == pytest.approx(p.urban._land.Zpad0.sum(), rel=1e-12)       # lambda_pad 1 blocks conversion of paddy entirely
    assert p.m["urban"]["land_housing"]["paddy_rel"] > 1.0 and p.state.hist["urban_paddy_rel"] > 1.0
    assert (d.urban._land.Hf >= 0).all() and (d.urban._land.Hs >= 0).all() and "held" in lh


def test_housing_and_land_off_use_the_u1_proxies():
    s = build(levers=lv_with(urban__land__on=0, urban__muni__on=0, urban__census__on=0))
    s.run(14)
    u = s.m["urban"]
    assert "land_housing" not in u and "muni" not in u and "census" not in u and "urban_paddy_rel" not in s.state.hist
    assert u["tfp"].shape == (13,)


def test_municipal_finance_cover_and_rationing_are_bounded():
    s = build(); s.run(12)
    mu = s.m["urban"]["muni"]
    assert abs(mu["cover"] - 1.1) < 0.1 and (mu["rho"] >= 0).all() and (mu["rho"] <= 1).all() and mu["debt"].min() >= 0


def test_rail_shortens_travel_and_the_corridor_lever_acts():
    a, b = build(), build(levers=lv_with(urban__graph__on=0))
    c = build(levers=lv_with(urban__corridor_speed=2.0))
    g = a.urban.geo
    i, j = g.by_name["Thiruvananthapuram"], g.by_name["Kanayannur"]
    assert a.urban.tau[i, j] < b.urban.tau[i, j] and c.urban.tau[i, j] < a.urban.tau[i, j]
    assert np.allclose(a.urban.tau, a.urban.tau.T)


def test_census_events_and_overlay():
    s = build(); s.run(36)
    ev = s.urban._census.events
    assert sum(1 for e in ev if e["type"] == "GROWTH_POLE_LAUNCHED") == 4 and any(e["type"] == "AGGLOMERATION_FORMED" for e in ev)
    assert all(e.get("status") for e in ev) and s.m["urban"]["census"]["census_urban_share"] == pytest.approx(s.m["urban"]["share"], abs=1e-12)    # to 1981 the census share is the functional one
    assert all(e.get("proposed_place") in (None,) or e["status"] == "PROPOSED canon" for e in ev)         # named places are proposals, never facts

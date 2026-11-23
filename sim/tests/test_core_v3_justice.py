"""V3-261 justice: off is the old path (hartals' hooks neutral); neutral at the cutover; policing, courts and posture act with the right sign; the feeds from abkari and fisheries; Neon's red flags
(Hawkes branching at or above 1, a backlog without bound, negative undertrials, firings in zero-protest months)."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def go(n, sets=(), shocks=False, seed=1962):
    v = Levers.load()
    for k, val, frm in sets:
        v.set(k, val, frm)
    sim = build(levers=v, seed=seed, shocks=shocks)
    rows = []
    for _ in range(n):
        r = sim.step()
        rows.append((r, sim.m.get("justice"), sim.m.get("hartals")))
    return sim, rows


@pytest.fixture(scope="module")
def base():
    return go(96)


def test_off_publishes_nothing_and_hartals_hooks_are_neutral():
    sim, rows = go(6, [("justice.on", 0, "1961-12")])
    assert all(j is None for _, j, _ in rows) and "justice_rev" not in sim.m
    assert all(h["police_posture"] == 1.0 and h["emits"] == [] for _, _, h in rows)


def test_cutover_neutral_and_on_hooks_live(base):
    _, rows = base
    r0, j0, h0 = rows[0]
    assert j0["reported_yr"] == pytest.approx(16450.0, rel=0.01) and j0["clearance"] == pytest.approx(0.52, abs=0.03)
    assert j0["delay_months"] == pytest.approx(28.2, abs=1.0) and j0["rev_mult"] == pytest.approx(1.0, abs=1e-12)
    _, off = go(1, [("justice.on", 0, "1961-12")])
    assert abs(r0["gdp"] / off[0][0]["gdp"] - 1.0) < 1e-6 and abs(r0["cpi"] / off[0][0]["cpi"] - 1.0) < 1e-6
    assert h0["emits"] and h0["police_posture"] == 1.0


def test_invariants_and_bands(base):
    _, rows = base
    for _, j, _ in rows:
        assert j["undertrials"] >= 0.0 and j["convicts"] >= 0.0 and j["backlog"] >= 0.0
        assert j["delay_months"] < 120.0                                         # Neon red flag
        assert 0.1 <= j["reporting"] <= 0.95 and 0.2 < j["clearance"] < 0.9
        assert 0.7 < j["occupancy"] < 1.4                                        # Neon band 85-135 percent
        assert j["branching"] < 1.0
    assert 14.0 <= rows[0][1]["delay_months"] <= 36.0


def test_hawkes_branching_at_or_above_one_fails_the_build():
    with pytest.raises(ValueError):
        build(levers=_lv([("justice.hawkes_alpha", 0.2, "1961-12")]))


def _lv(sets):
    v = Levers.load()
    for k, val, frm in sets:
        v.set(k, val, frm)
    return v


def test_no_firings_in_zero_protest_months():
    _, rows = go(24, [("hartals.days0", 0.0, "1962-01")])
    assert all(j["firings"] == 0.0 for _, j, _ in rows[1:])
    _, b = go(24)
    assert sum(j["firings"] for _, j, _ in b) > 0.0


def test_police_courts_and_posture_signs():
    _, a = go(48)
    _, pol = go(48, [("justice.police_mult", 1.6, "1963-01")])
    _, crt = go(48, [("justice.court_share", 0.005, "1962-01")])
    _, hard = go(48, [("justice.use_of_force_posture", 1.4, "1962-01")])
    ja, jp, jc, jh = (x[-1][1] for x in (a, pol, crt, hard))
    assert jp["clearance"] > ja["clearance"] and jp["reported_yr"] < ja["reported_yr"] and jp["capex_lakh"] > 0.0
    assert jc["delay_months"] < ja["delay_months"] and jc["backlog"] < ja["backlog"] and jc["capex_lakh"] > 0.0 and jc["rev_mult"] > ja["rev_mult"]
    assert sum(j["firings"] for _, j, _ in hard) > 1.3 * sum(j["firings"] for _, j, _ in a)
    assert jh["posture"] == 1.4 and sum(h["days"] for _, _, h in hard) > sum(h["days"] for _, _, h in a)       # the hartals' police response is live


def test_negative_undertrials_cannot_occur_with_a_huge_bail_rate():
    _, rows = go(24, [("justice.bail", 0.9, "1962-01")])
    assert all(j["undertrials"] >= 0.0 for _, j, _ in rows)


def test_abkari_and_fisheries_feed_justice():
    _, a = go(36)
    _, b = go(36, [("abkari.dry", {"travancore": 1.0, "cochin": 1.0, "malabar": 1.0, "canara": 1.0, "islands": 1.0}, "1962-03")])
    assert b[-1][1]["excise_cases_yr"] > a[-1][1]["excise_cases_yr"]
    sc, c = go(60, [("justice.clash_cases", 0.0, "1961-12")])
    sd, d = go(60, [("justice.clash_cases", 5000.0, "1961-12")])
    assert sd.m["fisheries"]["clashes"] > 0.0                                  # the trawler fleet has grown into clashes by 1966
    assert d[-1][1]["reported_by_type_yr"][1] > c[-1][1]["reported_by_type_yr"][1]


def test_political_killings_rise_with_election_and_stay_bounded():
    _, a = go(36)
    _, e = go(36, [("labour.election", 1, "1962-01")])
    assert sum(j["killings"] for _, j, _ in e) > sum(j["killings"] for _, j, _ in a)
    assert max(j["killings"] for _, j, _ in e) < 10.0


def test_ensemble_keyed_and_balanced():
    sets = [("justice.court_share", 0.004, "1962-01"), ("justice.police_mult", 1.2, "1962-01")]
    _, r1 = go(24, sets, shocks=True, seed=3)
    _, r2 = go(24, sets, shocks=True, seed=3)
    assert [j["killings"] for _, j, _ in r1] == [j["killings"] for _, j, _ in r2]
    for r, _, _ in r1:
        assert abs(r["checks"]["BoP"]) < 1e-6 and abs(r["checks"]["I-3"]) < 1e-6

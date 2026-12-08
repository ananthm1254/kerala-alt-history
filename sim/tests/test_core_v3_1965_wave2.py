"""1965 builds wave 2: B2 reshuffle calming, F1-F2 approval links, F3 split halt, F4-F6 founding, seat-sharing and fronts. Needs the approved 1964-12 state."""
from __future__ import annotations

import pickle

import numpy as np
import pytest

from kerala_sim.core_v3 import parties_v3, strain_core, year as Y
from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.politics_core import event_tilt

pytestmark = pytest.mark.skipif(not Y.approved_path(1964).is_file(), reason="no approved 1964-12 state")
SWITCHES = ["strain.reshuffle_calm", "strain.split_halt_on", "politics.food_distress_w", "localpolls.signal_weight",
            "politics.unrest_plain_on", "politics.found_party.on", "politics.alliance.on"]
KSC, CPK, KSP, TMK, KJV = "kerala_state_congress", "communist_party", "kerala_socialist_party", "ttnc", "kannada_janata_vedike"


@pytest.fixture(scope="module")
def blob():
    sim, _ = Y.start_sim(1965, 1965)
    return pickle.dumps(sim)


def switch_off(sim):
    for k in SWITCHES:
        sim.levers.t[k].update(value=0, changes=[])


def test_off_path_before_1965_and_writes_nothing(blob):
    L = Levers.load()
    assert all(float(L.at(k, "1964-12")) == 0.0 and float(L.at(k, "1965-01")) > 0.0 for k in SWITCHES)
    sim = pickle.loads(blob)
    switch_off(sim)
    for _ in range(3):
        sim.step()
    h = sim.state.hist
    assert not {"pol_tilt", "local_poll_signal", "founded_parties"} & set(h)
    assert "approval_hit" not in h["justice"] and "split_n" not in h["strain"]
    assert "calm" not in strain_core.compute(sim, sim.legislature.leg)


def test_b2_christian_minister_lowers_church_grievance(blob):
    sim = pickle.loads(blob)
    sim.step()
    leg = sim.legislature.leg
    on = strain_core.compute(sim, leg)
    assert 0.0 < on["calm"]["church"] <= 0.25 and "landholders" not in on["calm"]
    switch_off(sim)
    off = strain_core.compute(sim, leg)
    assert on["g"]["church"] == pytest.approx(off["g"]["church"] * (1 - on["calm"]["church"]))
    assert on["risk"] < off["risk"]


def test_f1_food_distress_costs_three_to_five_points(blob):
    runs = []
    for w in (0.0, 0.16):
        sim = pickle.loads(blob)
        switch_off(sim)
        sim.levers.set("politics.food_distress_w", w, "1965-01")
        for _ in range(3):
            sim.state.hist["food_agit"]["level"] = 0.45
            sim.step()
        runs.append(sim.m["approval"])
    assert 0.03 <= runs[0] - runs[1] <= 0.05


def test_f2_local_poll_swing_and_unrest(blob):
    sim = pickle.loads(blob)
    sim.step()
    pw, h = sim.politics.pw, sim.state.hist
    h["food_agit"]["level"] = 0.0
    h.pop("pol_tilt", None)
    h["local_poll_signal"] = {"label": "1965-01", "swing": -0.05}
    sim.state.label = "1965-02"
    assert event_tilt(sim, pw, 0.1) == pytest.approx(-0.02, abs=0.002)
    h.pop("local_poll_signal")
    h["justice"]["approval_hit"], h["hartals"]["days"] = 0.04, 0.2
    h.pop("pol_tilt")
    assert event_tilt(sim, pw, 0.1) == 0.0
    h["justice"]["approval_hit"], h["hartals"]["days"] = 0.06, 1.4         # a firing and a bandh
    assert event_tilt(sim, pw, 0.1) == pytest.approx(-(0.02 + 0.02 * 1.0), abs=0.002)
    assert not sim.shocks


def test_f2_november_poll_records_the_swing(blob):
    sim = pickle.loads(blob)
    while sim.state.label < "1965-11":
        sim.step()
    s = sim.state.hist["local_poll_signal"]
    assert s["label"] == "1965-11" and -0.25 < s["swing"] < 0.25


def test_f3_split_halt_after_two_months(blob):
    sim = pickle.loads(blob)
    sim.step()
    st = {}
    fired = []
    for risk in (0.7, 0.5, 0.66, 0.7, 0.8):
        sim.m["halts"] = []
        strain_core.split_risk(sim, st, risk)
        fired.append([k for k, _ in sim.m["halts"]])
    assert fired == [[], [], [], ["split_risk"], []]


def test_f4_founding_moves_identifiers_only(blob):
    sim = pickle.loads(blob)
    pw = sim.politics.pw
    w0, pid0, n = pw.E.W.copy(), sum(pw.PID.values()), len(pw.parties)
    parties_v3.found(pw, {"id": "ksc_dissidents", "name": "Dissidents", "divisions": ["travancore", "cochin"], "base_share": 0.08, "parent": KSC}, 1965)
    assert len(pw.parties) == n + 1 and np.array_equal(pw.E.W, w0) and np.allclose(sum(pw.PID.values()), pid0)
    assert parties_v3.division_share(pw, n, np.isin(pw.E.div, [0, 1])) == pytest.approx(0.08, abs=0.01)
    assert parties_v3.division_share(pw, n, pw.E.div == 2) < 1e-6


FRONT = [CPK, KSP, TMK, "canara_party"]


def election_run(blob, pact: bool):
    sim = pickle.loads(blob)
    pw = sim.politics.pw
    entry = {"month": "1965-03", "system": "fptp"}
    if pact:
        entry["fronts"] = [FRONT]
        entry["alliances"] = [FRONT]
        entry["stand_down"] = ([{"party": CPK, "division": "canara", "to": "canara_party"}, {"party": KSP, "division": "canara", "to": "canara_party"}]
                               + [{"party": KSP, "division": d, "to": CPK} for d in ("travancore", "cochin", "malabar")])
    steer = {"year": 1965, "elections": {"1965": entry},
             "found_party": [{"id": "canara_party", "name": "Canara Party", "from": "1965-01", "divisions": ["canara"], "base_share": 0.35, "absorb": KJV}]}
    Y.apply_steer(sim, steer, year=1965)
    sim.step()
    assert "canara_party" in pw.keys() and not pw.party(KJV).active
    mask = pw.E.div == 3
    assert parties_v3.division_share(pw, pw.keys().index("canara_party"), mask) == pytest.approx(0.35, abs=0.05)
    pw.party(CPK).alpha += 0.38                                       # the synthetic swing: close enough that only the pact decides it
    sim.step()
    sim.step()
    return sim


def test_f4_f5_f6_pact_flips_the_house_and_forms_the_front(blob):
    alone, pact = election_run(blob, False), election_run(blob, True)
    a, p = alone.state.hist["elections"][-1], pact.state.hist["elections"][-1]
    front = lambda r: sum(r["seats"].get(k, 0) for k in FRONT)
    assert front(a) < 81 <= front(p)
    assert p["government"]["type"] == "front" and set(p["government"]["parties"]) <= set(FRONT) and CPK in p["government"]["parties"]
    ministers = [m for m in pact.legislature.leg.house.members if m.minister]
    assert {m.party for m in ministers} <= set(FRONT) and len({m.party for m in ministers}) >= 2
    assert next(m for m in ministers if m.minister.startswith("Prime Minister")).party == CPK
    assert not getattr(pact.politics.pw, "pacts", None)

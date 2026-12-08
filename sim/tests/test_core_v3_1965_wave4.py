"""1965 builds wave 4b: A11 the five-slab income tax (V3-475), A10 education and the unaided sector (V3-476), A9 local bodies v2 (V3-477).
The bridge and lever tests run anywhere; the run tests need the approved 1964-12 state and the Rust module."""
from __future__ import annotations

import copy
import pickle
from types import SimpleNamespace

import numpy as np
import pytest

from kerala_sim.core_v3 import econ_rs_bridge as B
from kerala_sim.core_v3 import econ_rs_core
from kerala_sim.core_v3 import year as Y
from kerala_sim.core_v3.levers import Levers

SWITCHES = ("tax.pit.slab_on", "tax.pit.merge_ait", "education.unaided.rs_on", "education.compulsory.on", "education.u_from_rs", "lb.v2_on",
            "lb.bank_borrow_on")


def _stub(hist: dict, L: Levers, label: str = "1966-07"):
    return SimpleNamespace(state=SimpleNamespace(hist=hist, sc={}, label=label), levers=L, m={}, L=lambda k, lab=None: L.at(k, lab or label))


def test_switches_off_before_1965_and_mapped():
    L = Levers.load()
    for k in SWITCHES:
        assert L.at(k, "1964-12") == 0, k
    rust = {r for _, r, _ in B.LEVER_MAP}
    assert {"tax.pit.slab_on", "tax.pit.r5", "tax.pit.sigma_mult", "lb.v2_on", "lb.corp.cochin_from"} <= rust
    assert L.at("tax.pit.r1", "1965-01") == 0.06 and L.at("tax.pit.t5", "1965-01") == 75000.0


def test_a10_conversion_buys_real_school_output_and_relieves_fees():
    L = Levers.load()
    h = {"acts_spend": 100.0, "acts_edu_conv": 40.0, "edu_unaided": {"share": 0.12}}
    sim = _stub(h, L)
    buys, _ = B.spending(sim)
    d = dict(buys)
    assert abs(d["svc_edu_private"] - 40.0 * 0.7) < 1e-9 and d["svc_public_admin"] >= 40.0 * 0.3 - 1e-9
    assert abs(sum(x for _, x in buys) - 100.0) < 1e-9
    assert abs(B.edu_feeds(sim, {"edu.fee_relief": 0.0})["edu.fee_relief"] - 0.12) < 1e-12
    L.set("education.unaided.rs_on", 0, "1965-01")
    buys0, _ = B.spending(_stub(h, L))
    assert "svc_edu_private" not in dict(buys0) and B.edu_feeds(_stub(h, L), {"edu.fee_relief": 0.0}) == {}


needs_state = pytest.mark.skipif(not Y.approved_path(1964).is_file(), reason="no approved 1964-12 state")


@pytest.fixture(scope="module")
def blob():
    sim, _ = Y.start_sim(1965, 1965)
    return pickle.dumps(sim)


@needs_state
def test_a10_compulsory_lift_and_r7_link(blob):
    sim = pickle.loads(blob)
    e = sim.education
    el = e._eligible(e.n_prev)
    a = copy.deepcopy(e)
    a._june(sim, el)
    sim.levers.set("education.compulsory.on", 1, sim.state.label[:7])
    b = copy.deepcopy(e)
    b._june(sim, el)
    assert np.all(b.p_des[1] >= a.p_des[1] - 1e-12) and float(np.mean(b.p_des[1])) > float(np.mean(a.p_des[1]))
    # R7: the queues follow the engine's educated unemployment against its first value.
    sim.levers.set("education.u_from_rs", 1, sim.state.label[:7])
    sim.state.hist["rs_unemp_ed"] = 0.137
    c = copy.deepcopy(e)
    c._skills(sim)
    sim.state.hist["rs_unemp_ed"] = 0.137 * 1.5
    c._skills(sim)
    assert abs(c.u["q1"] - min(0.95, 1.5 * c.u_ref["q1"])) < 1e-9


@needs_state
def test_a11_and_a9_in_the_year_cycle(blob):
    pytest.importorskip("kerala_econ")
    sim = pickle.loads(blob)
    L = sim.levers
    L.set("tax.pit.slab_on", 1, "1965-01")
    L.set("lb.on", 1, "1965-01")
    seen = []
    orig = econ_rs_core._write

    def wrapped(s, eng, out):
        orig(s, eng, out)
        seen.append({k: out[k] for k in ("rev_hh_tax", "pit_hh_tax", "pit_legacy_yield", "pit_yield", "pit_taxpayers", "pit_eta", "local_bodies",
                                         "local_bodies_v2")})
    econ_rs_core._write = wrapped
    try:
        for _ in range(3):
            sim.step()
    finally:
        econ_rs_core._write = orig
    first = seen[0]
    # Switched on at calibration: the households' tax is the legacy yield, less the local heads credited (A9 carve-out).
    credit = first["local_bodies_v2"][12] if first["local_bodies_v2"] else 0.0
    assert abs(first["rev_hh_tax"] + credit - first["pit_legacy_yield"]) < 1e-6 * (1.0 + first["pit_legacy_yield"])
    assert first["pit_taxpayers"] > 0.0 and 0.0 < first["pit_eta"] <= 1.0
    assert all(len(x["local_bodies_v2"]) == 14 for x in seen)
    assert all(x["local_bodies_v2"][0] > 0.0 for x in seen)
    print("A11/A9 1965-01..03:", [(round(x["pit_taxpayers"]), round(x["pit_yield"], 2), round(x["rev_hh_tax"], 1), round(x["local_bodies"][0], 1)) for x in seen])

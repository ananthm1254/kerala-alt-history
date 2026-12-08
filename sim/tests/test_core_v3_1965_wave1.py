"""1965 builds wave 1: B3 auto-hold, E1 mortality, B1/E5/E6 packs, A7 repatriates. Needs the approved 1964-12 state."""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

import numpy as np
import pytest

from kerala_sim.core_v3 import year as Y
from kerala_sim.core_v3.levers import Levers

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import gemini_pack as G  # noqa: E402

pytestmark = pytest.mark.skipif(not Y.approved_path(1964).is_file(), reason="no approved 1964-12 state")


@pytest.fixture(scope="module")
def blob():
    sim, _ = Y.start_sim(1965, 1965)
    return pickle.dumps(sim)


def test_b3_holds_unconfirmed_and_steer_confirms(blob):
    sim = pickle.loads(blob)
    L = sim.levers
    assert L.at("env.bund", "1965-06") == 0.0 and L.at("env.bund", "1964-12") == 0.0
    assert L.at("env.reservoir_ha_yr", "1965-01")[6] == 600
    assert L.at("ration.price", "1966-01") == L.at("ration.price", "1965-12")
    warns = Y.held_warnings(sim, {}, 1965)
    assert any("env.bund 1965-06" in w for w in warns) and any("env.reservoir_ha_yr" in w for w in warns)
    steer = {"directives": [{"set_param": "env.bund", "value": 0.5, "from": "1965-06"}]}
    L.set("env.bund", 0.5, "1965-06")
    assert L.at("env.bund", "1965-06") == 0.5
    assert not any("env.bund 1965-06" in w for w in Y.held_warnings(sim, steer, 1965))


def test_b3_gate_off_before_1965_and_untagged_fire():
    L = Levers.load()
    held = L.hold_unconfirmed(set())
    assert held and min(r[0] for r in held) >= "1965-01"
    assert not {"ration.coverage", "aid.scale"} & {r[1] for r in held}
    assert L.at("rbk.bank_rate", "1964-09") == 0.05                      # pre-1965 dates are as they were


def test_e1_death_rate_and_life_expectancy(blob):
    sim = pickle.loads(blob)
    assert sim.levers.at("health.recal_m", "1965-01") == 0.94 and sim.levers.at("health.recal_f", "1965-01") == 0.82
    while sim.state.label < "1965-12":
        sim.step()
    h = Y.vitals_json(sim)["health"]
    assert 9.5 < h["cdr"] < 11.0
    assert 57.5 < h["e0_m"] < h["e0_f"] < 61.5


def _three_months(blob, **levers):
    sim = pickle.loads(blob)
    for k, v in levers.items():
        sim.levers.set(k.replace("__", "."), v, "1965-01")
    for _ in range(3):
        sim.step()
    return sim


def test_a7_off_identical_and_inflow(blob):
    base = _three_months(blob)
    off = _three_months(blob, fiscal__repat_grant_rs=1000, demo__repatriates__annual=0)
    assert np.array_equal(base.demography.core.N if hasattr(base, "demography") else base.state.pop.n,
                          off.demography.core.N if hasattr(off, "demography") else off.state.pop.n)
    assert np.array_equal(base.state.cells.deposits, off.state.cells.deposits)
    assert base.state.hist.get("acts_spend") == off.state.hist.get("acts_spend")
    on = _three_months(blob, demo__repatriates__annual=12000, fiscal__repat_grant_rs=4500)
    assert on.state.pop.n.sum() - base.state.pop.n.sum() == pytest.approx(3000, rel=0.02)
    assert on.state.hist["repat_lakh"] == pytest.approx(1000 / 4.5 * 4500 / 1e5)
    assert on.state.hist["acts_spend"] - base.state.hist["acts_spend"] == pytest.approx(on.state.hist["repat_lakh"], rel=0.05)
    taluk = _three_months(blob, demo__repatriates__annual=12000, demo__repatriates__taluk_w={"aluva": 1.0})
    d = taluk.state.pop.n.sum(axis=(1, 2, 3, 4)) - base.state.pop.n.sum(axis=(1, 2, 3, 4))
    assert d.max() == pytest.approx(3000, rel=0.02)


def test_packs_b1_e5_e6(tmp_path):
    run = G.prev_run(1964)
    if run is None:
        pytest.skip("no 1964 run")
    txt = G.pack_close(1964, run)
    assert "Third Plan & Cluster Completions" in txt and "School seats" in txt and "Company plant commissioned" in txt
    assert "24,022" in txt and "13,343" in txt and "Imports incl. Plan turnkey machinery" in txt
    due = G.decisions_due(G.last_approved(1965)[1], "1965-01")
    assert "`env.bund`" in due and "held until the steer sets it" in due
    sim = G.load_sim(run / "snapshots" / "1964-12" / "sim.pkl")
    assert G.local_polls(run / "snapshots" / "1964-12" / "sim.pkl", 1964) == ""
    sim.state.hist["local_polls"] = {"1965": {"label": "1965-11", "held": True, "bodies": 10, "wards": 100, "turnout": 0.6,
                                              "councils": {"kerala_state_congress": 6, "communist_party": 4}, "no_majority": 0, "text": "x"}}
    p = tmp_path / "sim.pkl"
    p.write_bytes(pickle.dumps(sim))
    assert "councils by party: kerala state congress 6" in G.local_polls(p, 1965)

"""1964 builds A11 (V3-437, D-280): the poverty measure v2 on Core v3's path. Gemini's tests 1 (calibration and cutover), 6 (Gini and left tail)
and the restore of the approved 1963-12 snapshot; the cargo tests (`econ-engine/tests/a11_poverty.rs`) hold tests 2-5."""
import os
import pickle
from pathlib import Path

import numpy as np
import pytest

import kerala_sim.core_v3.year as Y
import kerala_sim.core_v3.econ_rs_core as E

pytestmark = pytest.mark.xdist_group("econ_rs")
RUNS = Path(os.environ.get("KSIM_RUNS", r"C:\Users\anant\kerala-oc\core-v3\sim\runs"))
S1962 = RUNS / "v3-1962-01_1962-12-steer-s1962" / "snapshots" / "1962-01" / "sim.pkl"
S1963 = RUNS / "v3-1963-01_1963-12-steer-s1963" / "snapshots" / "1963-06" / "sim.pkl"
S1963_12 = RUNS / "v3-approved" / "1963-12" / "sim.pkl"
need = pytest.mark.skipif(not (S1962.exists() and S1963.exists()), reason="approved snapshots not on this machine")


@pytest.fixture(scope="module")
def replay():
    """The approved 1963 path replayed from the 1962-01 snapshot to 1963-06 on the 1963 levers: every month's Rust output."""
    a = pickle.loads(S1962.read_bytes())
    b = pickle.loads(S1963.read_bytes())
    a.levers = b.levers
    Y.sync_levers(a)
    rows, orig = {}, E._write

    def w(s, eng, o):
        rows[s.state.label] = {k: o[k] for k in o if k.startswith(("poverty", "consumption_gini", "cell_pov"))}
        rows[s.state.label]["m_poverty"] = None
        return orig(s, eng, o)
    E._write = w
    try:
        while a.state.label != b.state.label:
            a.step()
            rows[a.state.label]["m_poverty"] = a.m["poverty"]
            rows[a.state.label]["m_legacy"] = a.m["poverty_legacy"]
    finally:
        E._write = orig
    return rows, a


@need
def test_pov_calibration_and_cutover(replay):
    rows, sim = replay
    r = rows["1963-06"]
    assert abs(r["poverty_annual_hcr"] - 0.498) <= 0.005, r["poverty_annual_hcr"]
    assert 0.10 <= r["poverty_annual_gap"] <= 0.25 and 0.22 <= r["poverty_annual_gap"] / r["poverty_annual_hcr"] <= 0.35
    assert r["poverty_window_months"] == 12
    by_set = r["poverty_by_settlement"]
    rural, urban_town, urban_city = by_set[0], by_set[2], by_set[4]
    assert abs(0.5 * (urban_town + urban_city) - rural) <= 0.08, by_set
    # Legacy before the cutover: the published figure is the legacy month figure, bit for bit, in every 1962-63 month.
    for lab, x in rows.items():
        assert x["poverty_v2_live"] == 0.0 and x["m_poverty"] == x["m_legacy"], lab


@need
def test_pov_gini_and_left_tail_1962_63(replay):
    r = replay[0]["1963-06"]
    assert 0.30 <= r["consumption_gini_rural"] <= 0.34                       # Datt: rural 0.30-0.34, urban 0.37-0.39
    assert 0.37 <= r["consumption_gini_urban"] <= 0.39
    assert 0.04 <= r["consumption_gini_urban"] - r["consumption_gini_rural"] <= 0.07
    assert 0.18 <= r["poverty_rural_below_070"] <= 0.32
    assert np.all(np.asarray(r["cell_pov_sigma"]) >= 0.25) and np.all(np.asarray(r["cell_pov_sigma"]) <= 0.75)


def _approved_1963_12():
    sim = pickle.loads(S1963_12.read_bytes())
    Y.sync_levers(sim)
    return sim


@pytest.mark.skipif(not S1963_12.exists(), reason="approved 1963-12 snapshot not on this machine")
def test_approved_1963_12_snapshot_restores_cold_when_the_warm_start_is_off():
    """A snapshot taken before A11 has no poverty block: it restores; with `pov.warm_start` off the rings start at the first month."""
    sim = _approved_1963_12()
    sim.levers.set("pov.warm_start", 0, "1964-01")
    sim.step()
    assert sim.state.label == "1964-01"
    v = sim.m["poverty_v2"]
    assert v["poverty_v2_live"] == 1.0 and v["poverty_window_months"] == 1.0
    assert sim.m["poverty"] == pytest.approx(v["poverty_annual_hcr"]) and sim.m["poverty_legacy"] != sim.m["poverty"]
    assert 0.2 < sim.m["poverty"] < 0.8
    # The off path: never live = the legacy headline.
    sim = _approved_1963_12()
    sim.levers.set("pov.v2_live_from", 999912, "1964-01")
    sim.step()
    assert sim.m["poverty"] == sim.m["poverty_legacy"]


@pytest.mark.skipif(not (S1963_12.exists() and S1963.exists()), reason="approved snapshots not on this machine")
def test_warm_start_fills_the_window_from_the_replayed_1963():
    """With `pov.warm_start` on (the default from 1964-01) January 1964 carries a window of 12 real months, replayed from the approved 1963
    snapshots and checked month by month against them; the annual figure is near the 1963-06 anchor, not the cold start's single month."""
    sim = _approved_1963_12()
    sim.step()
    v = sim.m["poverty_v2"]
    assert sim.pov_warm == "seeded" and v["poverty_window_months"] == 12.0
    cold = _approved_1963_12()
    cold.levers.set("pov.warm_start", 0, "1964-01")
    cold.step()
    assert sim.m["gdp"] == cold.m["gdp"]                                             # read-only: the economy is the same either way
    assert sim.m["poverty"] == pytest.approx(v["poverty_annual_hcr"])
    assert abs(v["poverty_annual_hcr"] - 0.498) < 0.06, v["poverty_annual_hcr"]
    assert v["poverty_annual_hcr"] != cold.m["poverty_v2"]["poverty_annual_hcr"]


@pytest.mark.skipif(not S1963_12.exists(), reason="approved 1963-12 snapshot not on this machine")
def test_warm_start_unavailable_publishes_legacy_until_the_window_is_full(monkeypatch):
    import kerala_sim.core_v3.pov_warm as W

    def missing(label):
        raise FileNotFoundError(label)
    monkeypatch.setattr(W, "snapshot_path", missing)
    sim = _approved_1963_12()
    sim.step()
    assert sim.pov_warm.startswith("unavailable") and sim.m["poverty_v2"]["poverty_window_months"] == 1.0
    assert sim.m["poverty"] == sim.m["poverty_legacy"]

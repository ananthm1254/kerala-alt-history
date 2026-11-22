"""V3-73: the cutover date as a parameter. The 1960-12 cut runs 1961 from the approved 1960 World; the default cut is unchanged."""
import numpy as np
import pytest

from kerala_sim.core_v3.cuts import DEFAULT, cut_of, months_since
from kerala_sim.core_v3.tick import build, load_state


@pytest.fixture(scope="module")
def st60():
    return load_state("1960-12")


def test_default_cut_is_1961_12():
    st = load_state()
    assert cut_of(st) == DEFAULT == "1961-12" and st.label == "1961-12"
    sim = build(state=st)
    assert sim.cut == "1961-12" and sim.cut_year == 1961
    assert sim.levers.at("ration.price", "1962-06") == 21.55          # no overlay at the default cut


def test_cut_1960_runs_1961_with_closed_accounts(st60):
    assert st60.label == "1960-12" and cut_of(st60) == "1960-12"
    assert sorted(st60.marks["flows_1961"])[0] == "1960-01"           # the flows are the cut year's (names kept)
    sim = build(state=st60, seed=1961)
    assert sim.cut == "1960-12" and months_since(sim.cut, "1961-01") == 1
    assert sim.levers.at("ration.price", "1961-06") == pytest.approx(float(st60.sc["ration_price"]))     # the World's issue price at the cut
    for _ in range(12):
        r = sim.step()
        for k in ("HH-3", "I-4", "BoP"):
            assert abs(r["checks"][k]) < 1e-6, (r["label"], k, r["checks"][k])
    assert r["label"] == "1961-12" and abs(r["checks"]["I-6"]) < 1e-6


def test_rice_crop_rebased_to_the_cut_year(st60):
    sim = build(state=st60, seed=1961)
    f61 = sim.crop.year_factor(sim, 1961) * float(np.array([0.40, 0.45, 0.15]) @ sim.crop.rain_idx(sim, 1961))
    assert f61 == pytest.approx(988.2 / 1050.7, rel=1e-3)               # the 1961-62 crop over the 1960-61 crop (Hydrogen round 6)
    assert sim.crop.year_factor(sim, 1960) == 1.0

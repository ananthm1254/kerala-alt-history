"""The crop and commodity layer (collab/core-v3/CROP-LAYER.md, V3-62..65). One 60-month run with the layer on, one month with it off."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state

N = 60


@pytest.fixture(scope="module")
def run():
    sim = build(state=load_state())
    q, crop = {}, {}
    for _ in range(N):
        r = sim.step()
        y = r["label"][:4]
        q[y] = q.get(y, np.zeros(13)) + sim.m["q"]
        crop[r["label"]] = sim.m["crop"]
    return sim, q, crop


def test_off_is_the_old_path():
    lv = Levers.load()
    lv.set("crop.on", 0, "1961-12")
    sim = build(levers=lv, state=load_state())
    sim.step()
    assert "season_crop" not in sim.m and not sim.state.cal["crop_on"]


def test_rice_dated_by_agricultural_year(run):
    _, q, _ = run
    g65 = q["1965"][0] / q["1964"][0] - 1.0
    assert -0.07 < g65 < -0.04, g65                       # the -7.1% calendar fall of the real crop on the paddy share of the sector


def test_plantations_index_and_rubber(run):
    _, _, crop = run
    assert abs(crop["1962-01"]["pl_index"] - 1.0) < 0.05                 # V3-63: the legacy potential steps each January (+3.4% in 1962-01)
    assert crop["1966-12"]["pl_tonnes"]["rubber"] > 1.3 * 2253.3


def test_coconut_nearly_flat(run):
    _, _, crop = run
    assert 0.97 < crop["1966-12"]["co_idx"] < 1.07


def test_crop_capacity_held_and_invariants(run):
    sim, _, _ = run
    cap0 = load_state().sec.cap
    assert np.allclose(sim.state.sec.cap[:3], cap0[:3], rtol=0.01)           # the crop layer holds capacity; the light disasters (V3-202) move it by under 0.5 percent
    for r in sim.history:
        c = r["checks"]
        for k in ("I-1", "I-2", "I-3", "I-4"):
            assert abs(c[k]) < 1e-9, (r["label"], k, c[k])
        assert abs(c["BoP"]) < 1e-6 and c["negative"] == [], r["label"]


def test_ensemble_uses_the_rain():
    sim = build(state=load_state(), shocks=True)
    sim.step()
    assert sim.crop.year_factor(sim, 1965) == 1.0

"""Politics engine tests (B5 unit properties and the control surface). Run from sim/:
../.venv/Scripts/python -m pytest tests/test_politics.py -q
The world-level tests use the saved 1946 back-fill state (runs/pol-1946-backfill-s1946/)."""
import copy

import numpy as np
import pandas as pd
import pytest

from kerala_sim.politics import geography, movements, systems
from kerala_sim.politics.backfill import STATE_DIR
from kerala_sim.politics.world import PoliticalWorld

HAVE_STATE = (STATE_DIR / "state.json").exists()
needs_state = pytest.mark.skipif(not HAVE_STATE, reason="run the 1946 back-fill first")


# ------------------------------------------------------------------------------------------------ systems
def test_sainte_lague_and_dhondt():
    assert systems.divisor({"A": 53, "B": 24, "C": 23}, 7) == {"A": 3, "B": 2, "C": 2}
    assert systems.divisor({"A": 100, "B": 80, "C": 30, "D": 20}, 8, "dhondt") == {"A": 4, "B": 3, "C": 1, "D": 0}


def test_largest_remainder_sums():
    assert sum(systems.largest_remainder({"A": 3.3, "B": 2.2, "C": 1.5}, 10).values()) == 10


def test_mmp_threshold_and_basic_mandate():
    lv = {"R": {"A": 450, "B": 420, "C": 40, "D": 90}}
    winners = [(i, "R", "A" if i < 6 else ("C" if i < 9 else "B"), 0.4) for i in range(20)]
    res = systems.mmp_allocate(lv, winners, systems.MMPRule("germany_2023", seats=40))
    assert "C" in res.qualified           # 3 constituency seats: basic-mandate clause
    assert "D" in res.qualified           # 9% list vote
    assert sum(res.seats.values()) == 40


def test_mmp_bundestag_2025_exact():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
    import bt_politics
    t = bt_politics.b6()["table"]
    assert t.exact.all()


# ------------------------------------------------------------------------------------------------ geography
def test_unapproved_changes_ignored():
    ch = [{"id": "t1", "year": 1950, "op": "seats_total", "seats": 170, "approved": False}]
    assert geography.at(1960, approved_only=True, changes=ch).seats_total == 160
    assert geography.at(1960, approved_only=False, changes=ch).seats_total == 170


def test_split_taluk_add_seats_and_redelimit():
    ch = [{"id": "g1", "year": 1950, "op": "taluk_split", "taluk_id": 5685,
           "into": [{"taluk_id": "5685a", "name": "Kunnathur North", "fraction": 0.6},
                    {"taluk_id": "5685b", "name": "Kunnathur South", "fraction": 0.4}], "approved": True},
          {"id": "g2", "year": 1950, "op": "seats_total", "seats": 170, "approved": True}]
    m0, m = geography.at(1951, changes=[]), geography.at(1951, changes=ch)
    div_pop = {"travancore": 8e6, "cochin": 2e6, "malabar": 6e6, "canara": 1.5e6}
    w0 = m0.taluks.set_index("taluk_id").weight
    w = m.taluks.set_index("taluk_id").weight
    assert np.isclose(w["5685a"] + w["5685b"], w0[5685])          # population conserved
    seats = geography.delimit(m, div_pop, seed=1)
    assert len(seats) == 170
    assert np.isclose(seats.population.sum(), sum(div_pop.values()))
    assert geography.validate(m, seats, div_pop, tolerance=0.4) == []


# ------------------------------------------------------------------------------------------------ world
@needs_state
def test_state_roundtrip_and_intention_matches_canon():
    pw = PoliticalWorld.load(STATE_DIR)
    it = pw.intention()
    assert abs(sum(it.values()) - 1) < 1e-9
    assert abs(it["kerala_state_congress"] - 0.370) < 0.002
    assert pw.gov["parties"] == ["kerala_state_congress"]


@needs_state
def test_election_deterministic_and_consistent():
    pw = PoliticalWorld.load(STATE_DIR)
    r1 = pw.run_election(1950, np.random.default_rng(3), mc=20, apply=False)
    pw2 = PoliticalWorld.load(STATE_DIR)
    r2 = pw2.run_election(1950, np.random.default_rng(3), mc=20, apply=False)
    assert {k: v["seats"] for k, v in r1["parties"].items()} == {k: v["seats"] for k, v in r2["parties"].items()}
    assert sum(v["seats"] for v in r1["parties"].values()) == 160
    assert abs(sum(v["share"] for v in r1["parties"].values()) - 1) < 1e-9
    assert 0.5 < r1["turnout"] < 0.95


@needs_state
def test_concede_vs_repress():
    base = PoliticalWorld.load(STATE_DIR)
    spawn = {"id": "s", "years": [1947], "engine": "politics", "type": "movement_spawn", "issue": "land",
             "key": "land-t", "seed_support": 0.08, "approved": True}
    out = {}
    for act in ("concede", "repress", None):
        pw = copy.deepcopy(base)
        rng = np.random.default_rng(0)
        pw.step_year(1947, {}, rng, [spawn], auto=False)
        sh = [{"id": "a", "years": [1948], "engine": "politics", "type": act, "movement": "land-t",
               "strength": 0.8, "approved": True}] if act else []
        for y in (1948, 1949, 1950):
            pw.step_year(y, {}, rng, sh, auto=False)
        m = pw.movements[0]
        out[act] = (m.national(pw.E.W), m.radicalism)
    assert out["concede"][0] < out[None][0]
    assert out["repress"][1] > out[None][1] > out["concede"][1]


@needs_state
def test_monthly_steps_bounded():
    pw = PoliticalWorld.load(STATE_DIR)
    rng = np.random.default_rng(1)
    for _ in range(24):
        pw.step(1 / 12, {}, rng, auto=False)
    assert np.abs(pw.X).max() <= 1 and 0 <= pw.G.min() and pw.G.max() <= 1
    for g in pw.griev.values():
        assert np.isfinite(g).all() and g.min() >= 0


@needs_state
def test_redelimit_maps_state():
    pw = PoliticalWorld.load(STATE_DIR)
    m = geography.at(1951, changes=[{"id": "x", "year": 1950, "op": "seats_total", "seats": 170, "approved": True}])
    div_pop = pw.E.seats.groupby("division").population.sum().to_dict()
    new = geography.delimit(m, div_pop, seed=2, prev=pw.E.seats)
    before = pw.intention()
    pw.redelimit(new)
    assert pw.X.shape[0] == 170
    after = pw.intention()
    assert max(abs(before[k] - after[k]) for k in before) < 0.05      # new seat mixes and FPTP viability differ


@needs_state
def test_growth_neutral_point_a_ec_g1():
    """A-EC-G1: per-head growth against a neutral 0 equals total growth against the old neutral 0.02 when they differ by 0.02;
    without growth_neutral the old behaviour (neutral 0.02) is unchanged."""
    from kerala_sim.politics import sentiment
    from kerala_sim.politics.params import load
    pw = PoliticalWorld.load(STATE_DIR)
    P = load()
    old = sentiment.hurts(pw, {"growth": 0.015}, P)["wages"]
    new = sentiment.hurts(pw, {"growth": -0.005, "growth_neutral": 0.0}, P)["wages"]
    assert np.allclose(old, new)
    assert np.allclose(sentiment.hurts(pw, {}, P)["wages"], sentiment.hurts(pw, {"growth": 0.02}, P)["wages"])


def test_growth_per_head_from_vitals():
    """A-EC-G1: the World politics engine turns econ's total real growth into growth per head with the population engine's
    natural growth (birth less death rate); 2.5% when the rates are missing."""
    from kerala_sim.world.engines.politics import Politics

    class W:
        def __init__(self, vit):
            self.vit = vit

        def get(self, path, reader):
            assert path == "~population.vitals"
            if self.vit is None:
                raise KeyError(path)
            return self.vit

    eng = Politics()
    assert abs(eng._growth_per_head(W({"cbr": 43.4, "cdr": 16.2}), 0.0142) - (1.0142 / 1.0272 - 1)) < 1e-12
    assert abs(eng._growth_per_head(W(None), 0.02) - (1.02 / 1.025 - 1)) < 1e-12

"""A-PO-S1b (T-0090): from news_direct_from, news approval effects move approval directly (a jump that decays)."""
import copy

import numpy as np

from kerala_sim.politics import sentiment
from kerala_sim.politics.backfill import STATE_DIR
from kerala_sim.politics.world import PoliticalWorld

INP = {"growth": 0.02, "inflation": 0.04, "unemployment": 0.05}


def _path(year: int, size: float = -0.015, months: int = 6, total: int = 18):
    pw = PoliticalWorld.load(STATE_DIR)
    pw.year = year
    rng = np.random.default_rng(1)
    base = copy.deepcopy(pw)
    out = []
    for m in range(total):
        inp = dict(INP, events=[{"approval": size, "target": None}] if m < months else [])
        sentiment.step(pw, 1 / 12, inp, pw.P, rng)
        sentiment.step(base, 1 / 12, dict(INP), base.P, np.random.default_rng(1))
        out.append(pw.approval() - base.approval())
    return np.array(out)


def test_direct_news_jumps_and_decays():
    d = _path(1956)
    assert d[0] < -0.008                     # about 60% of the -1.5 point news in the first month
    assert d[5] < -0.013                     # near the full effect while the news runs
    assert abs(d[-1]) < 0.3 * abs(d[5])      # fades after the news ends (half-life 4 months)


def test_before_cutoff_unchanged_small():
    d = _path(1955)
    assert abs(d[5]) < 0.005                 # the old behaviour: the news shifts the slow target only


def test_news_state_roundtrip(tmp_path):
    pw = PoliticalWorld.load(STATE_DIR)
    pw.year = 1956
    sentiment.step(pw, 1 / 12, dict(INP, events=[{"approval": -0.02, "target": None}]), pw.P, np.random.default_rng(1))
    pw.save(tmp_path)
    w = PoliticalWorld.load(tmp_path)
    assert w.N is not None and np.allclose(w.N, pw.N)


def test_hazard_scale_on_direct_path():
    pw = PoliticalWorld.load(STATE_DIR)
    pw.year = 1956
    a = copy.deepcopy(pw)
    sentiment.step(pw, 1 / 12, dict(INP, events=[{"approval": -0.045}]), pw.P, np.random.default_rng(1))
    sentiment.step(a, 1 / 12, dict(INP, events=[{"approval": -0.045, "direct_scale": 1 / 3}]), a.P, np.random.default_rng(1))
    assert np.allclose(a.N, pw.N / 3)

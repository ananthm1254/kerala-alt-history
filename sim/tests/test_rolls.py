"""A-PO-R1..R4: electoral rolls from demography (politics/rolls.py)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from kerala_sim import paths
from kerala_sim.politics import geography, rolls
from kerala_sim.world import crosswalk

R = paths.RUNS / "world-1956-01_1956-12-steer-s1956" / "world_approved"


def _seats() -> pd.DataFrame:
    s = pd.read_csv(R / "politics" / "seats.csv", dtype={"taluks": str}, keep_default_na=False)
    for c in s.columns:
        if c not in ("name", "division", "taluks", "taluk_main", "other_language", "reserved"):
            s[c] = pd.to_numeric(s[c])
    return s


pytestmark = pytest.mark.skipif(not (R / "politics" / "seats.csv").is_file(), reason="approved 1956 World not present")


def test_pieces_rebuild_the_delimitation():
    s = _seats()
    F, tids, resid = rolls.pieces(s, geography.at(1956))
    assert resid < 1e-9
    assert np.allclose(F.sum(axis=0), 1.0)
    # every seat's taluk list is where its people are
    for i, ts in enumerate(s.taluks):
        on = {tids[j] for j in np.nonzero(F[i] > 1e-12)[0]}
        assert on == set(str(ts).split(","))


def test_reweight_keeps_shares_at_the_switch_and_hits_the_totals():
    s = _seats()
    F, tids, _ = rolls.pieces(s, geography.at(1956))
    N = np.load(R / "demography" / "demography_N.npz")["N"]
    slots = {int(k): v for k, v in crosswalk.taluk_slots(1949).items()}
    A = rolls.seat_adults(F, rolls.taluk_adults(N, slots, tids, 21))
    W = np.load(R / "politics" / "state_arrays.npz")["W"]
    W2, dev, sh = rolls.reweight(W, A, None)
    assert np.allclose(W2.sum(axis=(1, 2, 3)), A.sum(axis=1))
    old = W.sum(axis=(2, 3)) / W.sum(axis=(1, 2, 3))[:, None]
    assert np.allclose(sh, old, atol=1e-9)                       # A-PO-R3: no jump in community shares at the switch
    # class x language structure inside a community is kept (A-PO-R4)
    a = W[5, 1] / W[5, 1].sum()
    b = W2[5, 1] / W2[5, 1].sum()
    assert np.allclose(a, b)
    # a later year moves the shares with the taluk mix, keeping dev
    A2 = A.copy()
    A2[:, 4] *= 1.2
    _, dev2, sh2 = rolls.reweight(W2, A2, dev)
    assert np.array_equal(dev, dev2)
    assert (sh2[:, 4] >= sh[:, 4] - 1e-12).all()

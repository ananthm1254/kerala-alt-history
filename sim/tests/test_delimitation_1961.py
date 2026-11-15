"""A-PO-R5: the 1951-census map takes effect at the 1961 general election (politics engine _delimit_for_election)."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.politics import Politics as PoliticsEngine

R = paths.RUNS / "world-1956-01_1956-12-steer-s1956" / "world_approved"
pytestmark = pytest.mark.skipif(not (R / "politics" / "state.json").is_file(), reason="approved 1956 World not present")


class StubWorld:
    def __init__(self, N):
        self.N = N

    def mode_of(self, key, year):
        return "native"

    def get(self, path, reader):
        if path.lstrip("~") == "demography.N":
            return self.N
        raise KeyError(path)


def test_the_1951_census_map_comes_in_with_rolls_on_it():
    eng = PoliticsEngine()
    eng.load(R / "politics")
    old = eng.pw.E.seats.copy()
    members_before = dict(eng.pw.members)
    N = np.load(R / "demography" / "demography_N.npz")["N"]
    from kerala_sim.world.engines import demography as dm
    geo = dm.Geo()
    N, _ = dm.rebase_taluks(N, geo, dm.real_taluk_shares(geo, dm.load_cfg(), 1951, 3))     # the people the map was cut on
    draws = eng._delimit_for_election(StubWorld(N), Tick(1961, 2), 1961)
    E = eng.pw.E
    assert len(draws) == 1 and draws[0]["outcome"] == "delimitation_in_force"
    assert len(E.seats) == 160
    assert E.seats.division.value_counts().to_dict() == old.division.value_counts().to_dict()
    assert (E.seats.reserved == "SC").sum() == 14
    gone = set(old.name) - set(E.seats.name)
    assert len(gone) == 13 and "Udumbanchola" in gone
    assert not (gone & set(eng.pw.members))                                   # members of vanished seats lose them
    assert set(members_before) - gone <= set(eng.pw.members)
    # the rolls are on the new map: seat electorates within +-25% of the mean, adults 21+ of N
    tot = E.W.sum(axis=(1, 2, 3))
    assert abs(tot.sum() - N[:, :, 21:].sum()) / tot.sum() < 1e-9
    dev = tot / tot.mean() - 1
    assert np.abs(dev).mean() < 0.05 and np.abs(dev).max() < 0.25
    # applied once only
    assert eng._delimit_for_election(StubWorld(N), Tick(1961, 2), 1961) == []
    # by 1961 the high range has outgrown its 1951 seats (the 1961 commission's work)
    N61, _ = dm.rebase_taluks(N, geo, dm.real_taluk_shares(geo, dm.load_cfg(), 1961, 3))
    eng._rolls_apply(StubWorld(N61), Tick(1961, 3), {"roll_min_age": 21})
    t61 = eng.pw.E.W.sum(axis=(1, 2, 3))
    i = list(eng.pw.E.seats.name).index("Devikulam")
    assert t61[i] / t61.mean() - 1 > 0.5

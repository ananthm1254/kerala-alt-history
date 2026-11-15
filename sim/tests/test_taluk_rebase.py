"""A-DM2-11: taluks re-based to the real Census path (demography.real_taluk_shares, rebase_taluks)."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world.engines import demography as dm

Z = paths.RUNS / "world-1956-01_1956-12-steer-s1956" / "world_approved" / "demography" / "demography_N.npz"


def test_shares_sum_to_one_per_division_and_follow_the_path():
    geo, cfg = dm.Geo(), dm.load_cfg()
    s51 = dm.real_taluk_shares(geo, cfg, 1951, 3)
    s57 = dm.real_taluk_shares(geo, cfg, 1957, 1)
    s61 = dm.real_taluk_shares(geo, cfg, 1961, 3)
    for s in (s51, s57, s61):
        for d in range(4):
            assert abs(s[geo.div == d].sum() - 1) < 1e-12
    i = geo.by_name["Udumbanchola"]                                  # the high range filling up, 1951-61
    assert s51[i] < s57[i] < s61[i]
    assert np.allclose(dm.real_taluk_shares(geo, cfg, 1940, 1), s51)   # held before and after the census span
    assert np.allclose(dm.real_taluk_shares(geo, cfg, 1990, 1), dm.real_taluk_shares(geo, cfg, 1971, 3))


@pytest.mark.skipif(not Z.is_file(), reason="approved 1956 World not present")
def test_rebase_keeps_division_community_totals_and_hits_shares():
    geo, cfg = dm.Geo(), dm.load_cfg()
    N = np.load(Z)["N"]
    sh = dm.real_taluk_shares(geo, cfg, 1957, 1)
    N2, moved = dm.rebase_taluks(N, geo, sh)
    assert moved > 0
    assert abs(N2.sum() - N.sum()) < 1e-3
    for d in range(4):
        s = geo.slot[geo.div == d]
        assert np.allclose(N2[s].sum(axis=(0, 1, 2, 3)), N[s].sum(axis=(0, 1, 2, 3)))
        assert np.allclose(N2[s].sum(axis=(1, 2, 3, 4)) / N2[s].sum(), sh[geo.div == d], atol=1e-9)
    # one factor per taluk x community: the age-sex-settlement mix is kept
    s0 = geo.slot[0]
    a, b = N[s0, :, :, :, 1], N2[s0, :, :, :, 1]
    assert np.allclose(a / a.sum(), b / b.sum())

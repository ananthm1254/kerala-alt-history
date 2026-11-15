"""D19 local bodies (T-0127): units, figures, body -> seat matrix, local elections, feedback, review."""
import numpy as np
import pandas as pd
import pytest

from kerala_sim import paths
from kerala_sim.politics import localbodies as lb
from kerala_sim.world.engines import demography as dm

N56 = paths.RUNS / "world-1956-01_1956-12-steer-s1956" / "world_approved" / "demography" / "demography_N.npz"
needs_world = pytest.mark.skipif(not N56.is_file(), reason="approved 1956 World not present")


def test_units_counts_and_classes():
    b = lb.load_bodies()
    geo = dm.Geo()
    assert set(b.taluk_id) == set(str(x) for x in geo.base.taluk_id)
    assert b.body_id.is_unique and b.name.notna().all()
    assert (b.kind == "corporation").sum() == 1 and b[b.kind == "corporation"].name.iloc[0] == "Trivandrum"
    kerala_munis = b[(b.kind == "municipality") & (~b.district.isin(["South Kanara", "Kanyakumari-Shenkottai"]))]
    assert len(kerala_munis) == 28                                    # the 28 municipal towns of the Kerala districts (Trivandrum's corporation apart)
    assert {"Mangalore", "Udipi"} <= set(b.name)
    counts = b[b.kind == "panchayat"].groupby("district").size()
    for d, n in {"Trivandrum": 70, "Quilon": 87, "Alleppey": 93, "Kottayam": 76, "Ernakulam": 94, "Trichur": 78, "Palghat": 112,
                 "Kozhikode": 85, "Cannanore": 197, "South Kanara": 392}.items():
        assert counts[d] == n, d


def test_shares_add_to_the_taluk_in_each_class():
    b = lb.load_bodies()
    s = b.groupby("taluk_id")[["sh_rural", "sh_town", "sh_city"]].sum()
    assert np.allclose(s.to_numpy(), 1.0, atol=1e-6)
    assert np.allclose(b.groupby("taluk_id").pop_share_in_taluk.sum(), 1.0, atol=1e-6)


@needs_world
def test_class_split_matches_demography_at_1956():
    b = lb.load_bodies()
    geo = dm.Geo()
    N = np.load(N56)["N"]
    X = N[geo.slot].sum(axis=(2, 3, 4))
    cs = X / X.sum(1, keepdims=True)
    tids = [str(x) for x in geo.base.taluk_id]
    Q = lb.class_share_matrix(b, tids)                                   # (3, nb, T)
    got = (Q * cs.T[:, None, :]).sum(axis=1)                             # (3, T) body people / taluk people, summed over bodies
    assert np.allclose(got.T, cs, atol=1e-9)
    mg = b[b.name == "Mangalore"]
    est = float(mg.pop_1961_est.iloc[0])
    assert abs(est / 142231 - 1) < 0.25                                  # the estimate against the real 1961 count (reported, not tuned)

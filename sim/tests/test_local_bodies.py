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


@needs_world
def test_figures_add_back_to_demography_and_households():
    from kerala_sim.econ import regions
    from kerala_sim.econ.state import SECTORS
    from kerala_sim.world import crosswalk
    b = lb.load_bodies()
    geo = dm.Geo()
    tids = [str(x) for x in geo.base.taluk_id]
    N = np.load(N56)["N"]
    slots = {int(k): v for k, v in crosswalk.taluk_slots(1949).items()}
    rng = np.random.default_rng(3)
    P = rng.uniform(1e3, 2e4, (5, 3, 5, 6))
    Y = P * rng.uniform(5, 40, P.shape) / 1e5
    tags = lb.econ_tags(b, regions.build(1961), SECTORS)
    f = lb.figures(b, N, slots, tids, (P, Y), 5.5, 21, tags)
    # the bodies add back to the taluk and to the division, exactly
    X = N[geo.slot].sum(axis=(1, 2, 3, 4))
    byt = pd.Series(f["pop"]).groupby(b.taluk_id.to_numpy()).sum()
    assert np.allclose([byt[t] for t in tids], X, rtol=1e-9)
    assert np.isclose(f["pop"].sum(), X.sum())
    A = N[geo.slot][:, :, 21:].sum(axis=(1, 2, 3, 4))
    assert np.isclose(f["adults_c"].sum(), A.sum())
    assert np.allclose(f["bands"].sum(axis=1), f["pop"]) and (f["female"] < f["pop"]).all()
    assert np.allclose(f["class_mix"].sum(axis=1), 1.0)
    assert f["income_head"].min() > 0 and not np.isnan(f["income_head"]).any()
    assert np.allclose(f["households"] * 5.5, f["pop"])
    assert set(tags) <= set(SECTORS) and len(tags) == len(b)
    t = dict(zip(b.name, tags))
    assert t["Trivandrum"] in lb.URBAN_SECTORS
    assert lb.figures(b, N, slots, tids, None, 5.5)["income_head"].shape == (len(b),)


def test_engine_hook_is_dormant_before_the_start():
    from kerala_sim.world.engines.politics import Politics
    e = Politics()
    assert e._lb_active("1958-12") is False                              # no pw, and before `from`
    e._lb_reset_out()
    assert e._lb_out["indicators"] == {}


def test_seat_matrix_columns_add_to_one_and_follow_the_taluk():
    from kerala_sim.politics import geography, rolls
    seats = pd.read_csv(paths.SIM / "data" / "politics" / "geography" / "seats_1951_census.csv", dtype={"taluks": str}, keep_default_na=False)
    for c in seats.columns:
        if c not in ("name", "division", "taluks", "taluk_main", "other_language", "reserved"):
            seats[c] = pd.to_numeric(seats[c])
    F, tids, resid = rolls.pieces(seats, geography.at(1961), dm.real_taluk_shares(dm.Geo(), dm.load_cfg(), 1951, 3))
    b = lb.load_bodies()
    B = lb.seat_matrix(F, tids, b)
    assert B.shape == (len(seats), len(b)) and np.allclose(B.sum(axis=0), 1.0)
    i = int(np.argmax(b.taluk_id.to_numpy() == tids[5]))
    assert np.allclose(B[:, i], F[:, 5])


def test_delimit_from_bodies_uses_whole_bodies():
    b = lb.load_bodies()
    rng = np.random.default_rng(5)
    pop = b.pop_1961_est.to_numpy(float) * rng.uniform(0.9, 1.1, len(b))
    units = b.groupby(["division", "district"]).pop_1961_est.sum()
    tot = float(units.sum())
    k = {u: max(1, int(round(160 * v / tot))) for u, v in units.items()}
    B, tab = lb.delimit_from_bodies(b, pop, k)
    assert B.shape[0] == sum(k.values()) and np.allclose(B.sum(axis=0), 1.0) and set(np.unique(B)) == {0.0, 1.0}
    assert (B.sum(axis=1) >= 1).all()
    q = pop.sum() / B.shape[0]
    assert np.abs(tab.dev).mean() < 0.12                               # whole bodies: near-equal seats, not exact
    # a body is in one seat; a seat holds whole bodies of one (division, district)
    for s in range(B.shape[0]):
        m = B[s] > 0
        assert b[m].groupby(["division", "district"]).ngroups == 1


# ---------------------------------------------------------------------------------------------------------- step 4: local elections
R56 = paths.RUNS / "world-1956-01_1956-12-steer-s1956" / "world_approved"


def _stub_state():
    from kerala_sim.politics import geography, rolls
    from kerala_sim.politics.world import PoliticalWorld
    from kerala_sim.world import crosswalk
    st = PoliticalWorld.load(R56 / "politics")
    b = lb.load_bodies()
    geo = dm.Geo()
    tids = [str(x) for x in geo.base.taluk_id]
    N = np.load(N56)["N"]
    slots = {int(k): v for k, v in crosswalk.taluk_slots(1949).items()}
    fig = lb.figures(b, N, slots, tids, None, 5.5)
    F, ft, _ = rolls.pieces(st.E.seats, geography.at(1956))
    return st, b, fig, lb.seat_matrix(F, ft, b), N, slots


@needs_world
def test_local_election_is_reproducible_and_consistent():
    st, b, fig, B, *_ = _stub_state()
    r1 = lb.run_local(st, b, fig, B, np.random.default_rng(7))
    r2 = lb.run_local(st, b, fig, B, np.random.default_rng(7))
    assert r1.equals(r2)
    keys = {p.key for p in st.parties}
    assert set(r1.party_control) <= keys and len(r1) == len(b)
    wcols = [c for c in r1.columns if c.startswith("w_")]
    assert (r1[wcols].sum(axis=1) == r1.wards).all()                    # every ward is won by someone
    vcols = [c for c in r1.columns if c.startswith("v_")]
    assert np.allclose(r1[vcols].sum(axis=1), 1.0, atol=1e-3)
    assert ((r1.control_type == "majority") == (r1[wcols].max(axis=1) * 2 > r1.wards)).all()
    asm = 0.0
    assert 0.3 < r1.turnout.mean() < 0.9
    s = lb.summarise(r1)
    assert sum(sum(d.values()) for d in s["panchayats"].values()) == (b.kind == "panchayat").sum()


@needs_world
def test_incumbency_penalty_moves_the_holder_down():
    st, b, fig, B, *_ = _stub_state()
    r1 = lb.run_local(st, b, fig, B, np.random.default_rng(7))
    r2 = lb.run_local(st, b, fig, B, np.random.default_rng(7), prev=r1)       # same draws; the holders now carry the grievance
    k = r1.party_control
    v1 = np.array([r1.loc[i, f"v_{k[i]}"] for i in range(len(r1))])
    v2 = np.array([r2.loc[i, f"v_{k[i]}"] for i in range(len(r1))])
    assert (v2 < v1).mean() > 0.95 and v2.mean() < v1.mean() - 0.01


@needs_world
def test_engine_month_uses_its_own_stream_and_is_dormant_off_cycle():
    from kerala_sim.world.engines.politics import Politics
    st, b, fig, B, N, slots = _stub_state()
    e = Politics()
    e.pw = st
    e._lb_fig = {**fig, "label": "1960-01"}
    e._lb_reset_out()

    class W:
        seed = 1960
        run_id = "t"
        def mode_of(self, *a): return "native"
    class T:
        def __init__(s, y, m): s.year, s.month, s.label = y, m, f"{y}-{m:02d}"
    w = W()
    e._lb_month(w, T(1960, 10))
    assert e._lb_out["events"] == [] and not getattr(e, "_lb_results", None)       # not an election month
    e._lb_month(w, T(1959, 11))
    assert not getattr(e, "_lb_results", None)                                      # not an election year
    state_before = np.random.default_rng(5).random()
    e._lb_month(w, T(1960, 11))
    assert 1960 in e._lb_results and len(e._lb_out["events"]) == 1 and e._lb_out["proposals"][0]["kind"] == "local_election"
    e._lb_month(w, T(1960, 11))
    assert len(e._lb_out["events"]) == 1                                            # once per election year
    assert e._lb_election_year(T(1965, 11)) and not e._lb_election_year(T(1961, 11))

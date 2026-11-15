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
    e._lb_month(w, T(1960, 11))
    assert 1960 in e._lb_results and len(e._lb_out["events"]) == 1 and e._lb_out["proposals"][0]["kind"] == "local_election"
    e._lb_month(w, T(1960, 11))
    assert len(e._lb_out["events"]) == 1                                            # once per election year
    assert e._lb_election_year(T(1965, 11)) and not e._lb_election_year(T(1961, 11))


# ---------------------------------------------------------------------------------------------------------- step 5: feedback
@needs_world
def test_seat_signals_and_caps():
    st, b, fig, B, *_ = _stub_state()
    res = lb.run_local(st, b, fig, B, np.random.default_rng(7))
    keys = [p.key for p in st.parties]
    sig = lb.seat_signals(B, res, keys, fig["pop"], lb.__dict__.get("COMMS", ("savarna", "avarna", "bonded", "christian", "muslim")))
    assert np.allclose(sig["council_share"].sum(axis=1), 1.0)
    assert np.allclose(sig["vote_share"].sum(axis=1), 1.0, atol=1e-3)
    assert abs(sum(sig["state_vote"].values()) - 1.0) < 1e-3
    cfg = lb.feedback_cfg()
    f = lb.org_factor(sig, cfg)
    assert f.min() >= 1 - cfg["org_cap"] - 1e-12 and f.max() <= 1 + cfg["org_cap"] + 1e-12
    g0, g1 = lb.grievance(sig, cfg, 0), lb.grievance(sig, cfg, 12)
    assert (g0 == 0).all() and (g1 <= 0).all() and g1.min() >= -cfg["grievance"] - 1e-12
    assert (lb.grievance(sig, cfg, 99) == g1).all()                                  # capped at the tenure
    assert all(0 <= c < 5 for c in sig["pool"].values()) and len(sig["pool"]) > 0


def test_blend_intention_is_a_small_move():
    a = {"x": 0.5, "y": 0.3, "z": 0.2}
    out = lb.blend_intention(a, {"x": 0.2, "y": 0.6, "z": 0.2}, 0.15)
    assert abs(sum(out.values()) - 1) < 1e-12 and abs(out["x"] - (0.85 * 0.5 + 0.15 * 0.2)) < 1e-12
    assert lb.blend_intention(a, {"x": 1.0}, 0.0) == a


@needs_world
def test_election_prepare_uses_the_signals_and_is_unchanged_without_them():
    from kerala_sim.politics import election
    st, b, fig, B, *_ = _stub_state()
    rng = lambda: np.random.default_rng(3)                                           # noqa: E731
    base = election.prepare(st, 1961, rng())
    assert not hasattr(st, "lb_local") and not hasattr(st, "lb_pool")
    res = lb.run_local(st, b, fig, B, np.random.default_rng(7))
    sig = lb.seat_signals(B, res, [p.key for p in st.parties], fig["pop"], ("savarna", "avarna", "bonded", "christian", "muslim"))
    st.lb_local = lb.grievance(sig, lb.feedback_cfg(), 12)
    st.lb_pool, st.lb_pool_bonus = sig["pool"], 0.04
    new = election.prepare(st, 1961, rng())
    d = new["local"] - base["local"]
    assert (d <= 1e-12).sum() > 0 and d.min() < 0                                    # grievance lowers holders
    assert (new["stand"] == base["stand"]).all()


@needs_world
def test_engine_feedback_org_grievance_poll_and_no_compounding():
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
    org0 = {p.key: np.asarray(st.seat_org.get(p.key, 1.0), float) for p in st.parties}
    e._lb_month(w, T(1960, 11))
    cap = 0.15
    for p in st.parties:
        if p.pos is None or not p.active:
            continue
        o = np.broadcast_to(org0[p.key], (len(st.E.seats),))
        r = (np.asarray(st.seat_org[p.key]) / np.where(o == 0, 1, o))[o != 0]
        assert r.min() >= 1 - cap - 1e-9 and r.max() <= 1 + cap + 1e-9
    assert st.lb_local.shape == (len(st.E.seats), len(st.parties)) and (st.lb_local == 0).all()      # no months in office yet
    e._lb_month(w, T(1961, 11))
    assert st.lb_local.min() < 0 and st.lb_local.min() >= -0.1 - 1e-12
    inten = {p.key: 1.0 / sum(q.active for q in st.parties) for p in st.parties if p.active}
    assert e._lb_poll(T(1960, 12), inten) != inten and abs(sum(e._lb_poll(T(1960, 12), inten).values()) - 1) < 1e-9
    assert e._lb_poll(T(1962, 1), inten) == inten                                        # beyond poll_months
    st.last_election = 1961
    assert e._lb_poll(T(1961, 3), inten) == inten                                        # dropped after the Assembly election
    # a second election takes the first factor off before the new one goes on: still within the cap of the original, not compounded
    st.last_election = 1956
    e._lb_done = set()
    e._lb_month(w, T(1960, 11))
    for p in st.parties:
        if p.pos is None or not p.active:
            continue
        o = np.broadcast_to(org0[p.key], (len(st.E.seats),))
        r = (np.asarray(st.seat_org[p.key]) / np.where(o == 0, 1, o))[o != 0]
        assert r.min() >= 1 - cap - 1e-9 and r.max() <= 1 + cap + 1e-9


# ---------------------------------------------------------------------------------------------------------- step 6: census review
def test_review_years():
    c = lb.review_cfg()
    assert [y for y in range(1955, 1990) if lb.review_year(y, c)] == [1962, 1972, 1982]


@needs_world
def test_review_lists_merges_and_applies_only_when_asked():
    st, b, fig, B, *_ = _stub_state()
    cochin = b.name.isin(["Ernakulam", "Mattancheri", "Fort Cochin"]).to_numpy()
    f = dict(fig)
    f["pop"] = np.where(cochin, 80000.0, np.minimum(fig["pop"], 20000.0))                   # Cochin's three bodies 240,000 together
    acts = lb.review(b, f, 1962)
    ch = [a for a in acts if a["new_name"] == "Cochin"]
    assert len(ch) == 1 and ch[0]["action"] == "merge_into_corporation" and ch[0]["pop"] == 240000 and len(ch[0]["bodies"]) == 3
    assert all(a["new_kind"] in ("corporation", "municipality") for a in acts)
    assert (b.kind == "corporation").sum() == 1                                         # the review only lists
    g = dict(f)
    g["pop"] = np.where(cochin, 50000.0, np.minimum(fig["pop"], 20000.0))                   # 150,000: below the line
    assert not [a for a in lb.review(b, g, 1962) if a["new_name"] == "Cochin"]
    nb = lb.apply_review(b, acts)
    full = {**f, "pop_c": fig["pop_c"], "adults_c": fig["adults_c"], "pop_u": fig["pop_u"], "bands": fig["bands"], "female": fig["female"],
            "households": f["pop"] / 5.5, "income_head": np.full(len(b), 25.0), "class_mix": np.full((len(b), 6), 1 / 6), "tag": fig["tag"]}
    ub, fu, Bu = lb.collapse(nb, full, B)
    assert len(ub) == len(b) - 2 - sum(len(a["absorb"]) + len(a["bodies"]) - 1 for a in acts if a["new_name"] != "Cochin") - sum(len(a["absorb"]) for a in ch)
    assert np.isclose(fu["pop"].sum(), full["pop"].sum()) and np.allclose(Bu.sum(axis=0), 1.0)
    assert "Cochin" in set(ub.name) and (ub.kind == "corporation").sum() >= 2
    res = lb.run_local(st, ub, fu, Bu, np.random.default_rng(2))
    assert len(res) == len(ub)
    same, _, _ = lb.collapse(b, full, B)                                                  # nothing merged: unchanged
    assert same is b


@needs_world
def test_engine_review_proposes_and_applies_only_with_the_param():
    from kerala_sim.world.engines.politics import Politics
    st, b, fig, B, *_ = _stub_state()
    cochin = b.name.isin(["Ernakulam", "Mattancheri", "Fort Cochin"]).to_numpy()
    f = {**fig, "pop": np.where(cochin, 80000.0, np.minimum(fig["pop"], 20000.0))}
    class Tk:
        year, month, label = 1962, 1, "1962-01"
    for reviews, applied in (({}, False), ({"1962": {"apply": "all"}}, True)):
        e = Politics()
        e.pw = st
        e._lb_cfg = lambda r=reviews: {"reviews": r}
        e._lb_reset_out()
        e._lb_review(Tk, f)
        pr = [p for p in e._lb_out["proposals"] if p["kind"] == "local_review"]
        assert len(pr) == 1 and pr[0]["applied"] is applied and "Cochin" in pr[0]["text"]
        assert (e._lb_df().kind == "corporation").sum() == (1 if not applied else 1 + 3 + sum(len(a["absorb"]) for a in pr[0]["actions"] if a["new_name"] == "Cochin") + sum(len(a["bodies"]) + len(a["absorb"]) for a in pr[0]["actions"] if a["new_name"] != "Cochin" and a["new_kind"] == "corporation"))
        e._lb_review(Tk, f)                                                              # once a year
        assert len([p for p in e._lb_out["proposals"] if p["kind"] == "local_review"]) == 1

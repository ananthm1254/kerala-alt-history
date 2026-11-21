"""D44 (builds A4, A3): the Acts' law for the local bodies, the campaign stop and the count. One shared 1960 run (autonomous, from the approved
end-1959 World to the polls in 1960-11) is snapshotted at the end of July; the campaign runs start from that snapshot."""
import json
import pickle

import numpy as np
import pytest

from conftest import shared_once
from kerala_sim import paths
from kerala_sim.politics import localbodies as lb

START = "world-1959-01_1959-12-steer-s1959/world_approved"
needs_world = pytest.mark.skipif(not (paths.RUNS / START).is_dir(), reason="approved 1959 World not present")
COMM = ("savarna", "avarna", "bonded", "christian", "muslim")


def _steer(autonomous=True, campaign=None, directives=None):
    from kerala_sim.world import steer as S
    d = {"year": 1960, "seeds": {"canon": 1960}, "start_from": str(paths.RUNS / START), "reseed": True, "clear_halt": True,
         "autonomy": {"autonomous": autonomous}}
    if campaign:
        d["campaign"] = campaign
    if directives:
        d["directives"] = directives
    return S.validate(d)


def _grab(w, tmp):
    """What the tests read from a World that has held the poll."""
    eng = w.by_key["politics"]
    eng._lb_save(tmp)
    d = tmp / "local_bodies"
    res = eng._lb_results[1960]
    return {"res": res.copy(), "count": json.loads((d / "count_1960.json").read_text(encoding="utf-8")),
            "seats": json.loads((d / "seats_1960.json").read_text(encoding="utf-8")),
            "pop_c": np.asarray(eng._lb_units_fig["pop_c"]).copy(), "pop": np.asarray(eng._lb_units_fig["pop"]).copy(),
            "events": [e for e in w.history["1960-11"]["events"] if e.get("engine") == "politics"],
            "ind": dict(w.history["1960-11"]["indicators"]), "prop08": [p for p in w.history["1960-08"]["proposals"] if p.get("kind") == "campaign_halt"],
            "prop11": [p for p in w.history["1960-11"]["proposals"] if p.get("kind") == "local_election"],
            "halt": w.halt, "csv": (d / "local_elections_1960.csv").read_text(encoding="utf-8").splitlines()[0]}


def _compute():
    import tempfile
    from pathlib import Path
    from kerala_sim.world import steer as S
    from kerala_sim.world.canon import CanonSource
    from kerala_sim.world.contract import labels
    from kerala_sim.world.runner import run
    tmp = Path(tempfile.mkdtemp())
    st = _steer()
    w = S.load_world(st)
    w.steer = st
    gov = w.by_key.get("government")
    if gov is not None:
        gov.stop_on_fork = False
    for lbl in labels("1960-01", "1960-07"):
        run(w, lbl, lbl, canon_source=CanonSource())
    snap = pickle.dumps(w)

    def go(steer, a, b, tag):
        x = pickle.loads(snap)
        x.steer = steer
        x.halt = None
        for lbl in labels(a, b):
            run(x, lbl, lbl, canon_source=CanonSource())
            if x.halt:
                break
        return x

    out = {}
    base = go(_steer(), "1960-08", "1960-11", "base")
    out["base"] = _grab(base, tmp / "base")
    keys = [c[2:] for c in out["base"]["res"].columns if c.startswith("w_")]
    wards = {k: int(out["base"]["res"][f"w_{k}"].sum()) for k in keys}
    rank = sorted(keys, key=lambda k: -wards[k])
    mal = out["base"]["res"][out["base"]["res"].division == "malabar"]
    stand = max(keys, key=lambda k: int(mal[f"w_{k}"].sum()))
    eff = next(k for k in rank if k != stand)
    out["picked"] = {"effort": eff, "stand": stand}
    ans = {"1960-local": {"accepted": True, "effort": {eff: 0.5}, "stand_down": [{"party": stand, "division": "malabar"}], "note": "test"}}
    camp = go(_steer(campaign=ans, directives=[{"id": "T-towns", "set_param": "localgov.election.towns_year", "value": 1960, "from": "1960-09"}]),
              "1960-08", "1960-11", "camp")
    out["camp"] = _grab(camp, tmp / "camp")
    out["halt_without"] = go(_steer(autonomous=False), "1960-08", "1960-08", "h1").halt
    h2 = go(_steer(autonomous=False, campaign=ans), "1960-08", "1960-09", "h2")
    out["halt_with"] = h2.halt
    out["h2_last"] = max(h2.history)
    out["brief_with"] = [p for p in h2.history["1960-08"]["proposals"] if p.get("kind") == "campaign_halt"]
    return out


@pytest.fixture(scope="module")
def runs():
    return shared_once("local_government_1960", _compute)


# ------------------------------------------------------------------------------------------------------------- 1. the ward law
def test_levers_date_the_acts_from_1960():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()
    assert t.value("localgov.wards.panchayat_people", "1959-12") == 1500 and t.value("localgov.wards.panchayat_people", "1960-01") == 2200
    assert t.value("localgov.wards.panchayat_min", "1959-12") == 9 and t.value("localgov.wards.panchayat_min", "1960-01") == 8
    assert t.value("localgov.reserve.sc_st", "1959-12") == 0 and t.value("localgov.reserve.sc_st", "1960-01") == 1
    assert t.value("localgov.election.towns_year", "1960-01") == 9999
    assert t.value("localgov.grant.land_revenue_share", "1961-03") == 0.0 and t.value("localgov.grant.land_revenue_share", "1961-04") == 0.10


def test_old_lever_values_return_the_a_lbd_12_counts():
    from kerala_sim.world.engines.politics import Politics
    e = Politics()

    class W:                                                         # no params engine: the old regime
        pass
    lg = e._lg(W(), "1960-11")
    over = e._lg_cfg(lg)
    kind = np.array(["panchayat"] * 6 + ["municipality"] * 3 + ["corporation"] * 3)
    pop = np.array([3000, 9000, 14000, 20000, 25000, 40000, 20000, 60000, 120000, 100000, 300000, 600000], float)
    assert (lb.ward_counts(kind, pop, lb.local_cfg(over)) == lb.ward_counts(kind, pop, lb.local_cfg())).all()
    assert lb.ward_counts(kind[:1], pop[:1], lb.local_cfg(over))[0] == 9                       # the old minimum
    assert not lb.reserved_counts(np.array([9]), np.array([[0, 0, 5, 0, 0]]), lb.local_cfg(over))[0].any()


@needs_world
@pytest.mark.xdist_group("localgov")
def test_panchayat_wards_follow_act_12(runs):
    res = runs["base"]["res"]
    pw = res[res.kind == "panchayat"].wards
    assert pw.min() >= 8 and pw.max() <= 15
    assert 8.0 <= pw.mean() <= 9.5
    assert (pw == 8).any()                                          # the Act's minimum binds (old minimum 9)


# ------------------------------------------------------------------------------------------------------------- 2. reserved seats
@needs_world
@pytest.mark.xdist_group("localgov")
def test_reserved_wards_follow_the_scst_share(runs):
    r = runs["base"]
    res, pc = r["res"], r["pop_c"]
    share = pc[:, 2] / pc.sum(axis=1)
    exp = np.minimum(np.floor(res.wards.to_numpy() * share + 0.5).astype(int), res.wards.to_numpy() - 1 - 1)
    assert (res.res_scst.to_numpy() == exp).all()
    assert (res.res_women == 1).all()
    members = res[[f"m_{c}" for c in COMM]].sum(axis=1)
    assert (members == res.wards).all()
    assert (res.m_bonded >= res.res_scst).all()                      # reserved wards are held by SC/ST members
    assert r["seats"]["members"]["scst_share"] >= res.res_scst.sum() / res.wards.sum()
    assert (res.women >= res.res_women).all() and res.women.sum() > res.res_women.sum()   # some women also win general wards
    assert r["ind"]["lb_reserved_scst"] == int(res.res_scst.sum()) and r["ind"]["lb_reserved_women"] == int(res.res_women.sum())
    assert r["ind"]["lb_members_scst_share"] == r["seats"]["members"]["scst_share"]


def test_switches_off_reserve_nothing():
    cfg = lb.local_cfg({"reserve_sc_st": False, "women_seats": 0})
    sc, wm = lb.reserved_counts(np.array([8, 12, 15]), np.array([[10, 10, 50, 10, 20]] * 3), cfg)
    assert not sc.any() and not wm.any()
    cfg = lb.local_cfg({"reserve_sc_st": True, "women_seats": 1})
    sc, wm = lb.reserved_counts(np.array([8, 12, 15, 2]), np.array([[10, 10, 50, 10, 20]] * 4), cfg)
    assert list(sc) == [4, 6, 8, 0]                                  # round(wards x 0.5), capped at wards - women's wards - 1
    assert (wm == [1, 1, 1, 1]).all()


# ------------------------------------------------------------------------------------------------------------- 3. towns
@needs_world
@pytest.mark.xdist_group("localgov")
def test_only_panchayats_poll_in_1960_unless_dated(runs):
    base, camp = runs["base"], runs["camp"]
    assert set(base["res"].kind) == {"panchayat"} and base["seats"]["not_polled"] > 0
    assert "municipalities and corporations do not poll" in base["prop11"][0]["text"]
    assert {"municipality", "corporation"} <= set(camp["res"].kind) and camp["seats"]["not_polled"] == 0   # towns_year 1960 from September


def test_polled_bodies_follow_towns_year():
    import pandas as pd
    from kerala_sim.world.engines.politics import Politics
    b = pd.DataFrame({"kind": ["panchayat", "municipality", "corporation"]})
    e = Politics()
    assert e._lb_polled(b, 1960, {"election.towns_year": 9999}).tolist() == [True, False, False]
    assert e._lb_polled(b, 1960, {"election.towns_year": 1960}).all()
    assert e._lb_polled(b, 1965, {"election.towns_year": 1960}).all()


# ------------------------------------------------------------------------------------------------------------- 4. the campaign
@needs_world
@pytest.mark.xdist_group("localgov")
def test_campaign_stop_halts_without_the_answer_and_runs_on_with_it(runs):
    h = runs["halt_without"]
    assert h and h["label"] == "1960-08" and h["engine"] == "politics" and "campaign stop" in h["reason"] and "1960-local" in h["reason"]
    hw = runs["halt_with"]                                           # the answer is in the file: August passes, whatever else stops the run later
    assert hw is None or (hw["engine"] != "politics" and hw["label"] > "1960-08" and "campaign stop" not in hw["reason"])
    assert runs["h2_last"] >= "1960-08" and (hw is not None or runs["h2_last"] == "1960-09")
    brief = runs["base"]["prop08"][0]                                # an autonomous run records the brief and goes on
    assert brief["id"] == "campaign-1960-local" and brief["report_md"].startswith("| Division")
    assert brief["result"]["reserved_scst"] > 0 and brief["result"]["reserved_women"] > 0 and not brief["result"]["answered"]
    assert set(brief["result"]["by_division"]) == {"travancore", "cochin", "malabar", "canara"}
    assert abs(sum(brief["result"]["expected_share"].values()) - 1.0) < 0.02
    assert runs["brief_with"][0]["result"]["answered"]


@needs_world
@pytest.mark.xdist_group("localgov")
def test_the_answer_is_applied_and_stand_down_empties_the_division(runs):
    p, camp = runs["picked"], runs["camp"]
    assert camp["seats"]["campaign_answer"]["effort"] == {p["effort"]: 0.5}
    mal = camp["res"][camp["res"].division == "malabar"]
    assert int(mal[f"w_{p['stand']}"].sum()) == 0 and (mal.party_control != p["stand"]).all()
    assert camp["seats"]["campaign_unmatched_parties"] == []


def test_effort_raises_councils_and_stand_down_removes_wards():
    from test_local_bodies import _stub_state, N56
    if not N56.is_file():
        pytest.skip("approved 1956 World not present")
    st, b, fig, B, *_ = _stub_state()
    base = lb.run_local(st, b, fig, B, np.random.default_rng(11))
    keys = [c[2:] for c in base.columns if c.startswith("w_")]
    rank = sorted(keys, key=lambda k: -base[f"w_{k}"].sum())
    k = rank[1]
    up = lb.run_local(st, b, fig, B, np.random.default_rng(11), over={"effort": {k: 0.4}})
    assert (up.party_control == k).sum() > (base.party_control == k).sum() and up[f"w_{k}"].sum() > base[f"w_{k}"].sum()
    capped = lb.run_local(st, b, fig, B, np.random.default_rng(11), over={"effort": {k: 5.0}})                 # held to effort_cap
    cap_same = lb.run_local(st, b, fig, B, np.random.default_rng(11), over={"effort": {k: 0.5}})
    assert capped.equals(cap_same)
    t = rank[0]
    down = lb.run_local(st, b, fig, B, np.random.default_rng(11), over={"stand_down": [(t, "malabar")]})
    assert down[down.division == "malabar"][f"w_{t}"].sum() == 0 and down[down.division != "malabar"][f"w_{t}"].sum() > 0


# ------------------------------------------------------------------------------------------------------------- 5. the count and the tables
@needs_world
@pytest.mark.xdist_group("localgov")
def test_count_has_three_rounds_and_ends_at_the_final_table(runs):
    for name in ("base", "camp"):
        r = runs[name]
        rounds = r["count"]["rounds"]
        res = r["res"]
        assert [x["round"] for x in rounds] == [1, 2, 3] and r["count"]["poll_date"] == "1960-11-15"
        assert [x["date"] for x in rounds] == ["1960-11-16", "1960-11-17", "1960-11-18"]
        assert rounds[0]["counted"] == "Travancore" and rounds[1]["counted"] == "Cochin" and rounds[2]["counted"] == "Malabar and Canara"
        assert rounds[-1]["bodies"] == len(res) and rounds[0]["bodies"] < rounds[1]["bodies"] < rounds[2]["bodies"]
        assert rounds[-1]["councils"] == {k: int(v) for k, v in res.party_control.value_counts().items()}
        assert rounds[-1]["wards"] == {c[2:]: int(res[c].sum()) for c in res.columns if c.startswith("w_")}
        ev = [e for e in r["events"] if "Counting, round" in e["text"]]
        assert len(ev) == 3 and [e["day"] for e in ev] == [16, 17, 18]


@needs_world
@pytest.mark.xdist_group("localgov")
def test_seat_tables_sum_to_the_csv(runs):
    for name in ("base", "camp"):
        r = runs[name]
        res, seats = r["res"], r["seats"]
        assert sum(n for dd in seats["wards"].values() for kd in dd.values() for n in kd.values()) == int(res.wards.sum()) == seats["wards_total"]
        assert sum(c["majority"] + c["plurality"] for dd in seats["councils"].values() for kd in dd.values() for c in kd.values()) == len(res)
        assert seats["members"]["total"] == int(res.wards.sum()) and seats["members"]["women"] + seats["members"]["men"] == seats["members"]["total"]
        assert sum(seats["members"]["by_community"].values()) == seats["members"]["total"]
        assert seats["reserved"]["scst"] == int(res.res_scst.sum())
        assert seats["authority"] == "Local Bodies Election Commissioner" and any("Act 12" in a for a in seats["acts"])
        assert seats["land_revenue_grant_share"] == 0.0               # the grant is dated 1961-04
        for col in ("res_scst", "res_women", "women", "m_bonded", "mw_bonded"):
            assert col in r["csv"]


@needs_world
@pytest.mark.xdist_group("localgov")
def test_the_1960_outcome_is_reasonable(runs):
    r = runs["base"]
    res = r["res"]
    mem = r["seats"]["members"]
    print("\n1960 wards mean", res[res.kind == "panchayat"].wards.mean(), "bodies", len(res),
          "reserved scst/women", r["seats"]["reserved"]["scst"], r["seats"]["reserved"]["women"],
          "scst share", mem["scst_share"], "women", mem["women"], "councils", res.party_control.value_counts().to_dict())
    assert 0.05 < mem["scst_share"] < 0.20 and mem["women"] > 0

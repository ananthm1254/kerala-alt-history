from __future__ import annotations

import copy
import numpy as np
import pytest

from kerala_sim.monthly import economy_m as eco
from kerala_sim.politics import election
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import label, labels, parse_label
from kerala_sim.world.engines import politics


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


def _run_through(w, start, end, canon):
    halts = []
    curr_start = start
    while True:
        runner.run(w, curr_start, end, canon_source=canon, calendar_fn=None)
        if w.halt and list(w.history.keys())[-1] < end:
            halts.append((w.halt["label"], w.halt.get("reason", "")))
            last_lbl = list(w.history.keys())[-1]
            y, m = parse_label(last_lbl)
            curr_start = label(y + 1, 1) if m == 12 else label(y, m + 1)
            w.halt = None
        else:
            break
    return halts


@pytest.fixture(scope="module")
def real_world():
    w = runner.make_world(seed=1950)
    canon = CanonSource()
    _run_through(w, "1947-08", "1951-03", canon)
    w.pw_1951_03 = copy.deepcopy(w.by_key["politics"].pw)
    _run_through(w, "1951-04", "1951-12", canon)
    w.w_1951_12 = copy.deepcopy(w)
    _run_through(w, "1952-01", "1953-01", canon)
    return w


@pytest.fixture(scope="module")
def disabled_world():
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(politics, "_load_trigger", lambda: {})
        w = runner.make_world(seed=1950)
        canon = CanonSource()
        _run_through(w, "1947-08", "1951-12", canon)
        return w


def test_unchanged_before_1952(real_world, disabled_world):
    for lbl in labels("1947-08", "1951-12"):
        r_real = real_world.history[lbl]
        r_dis = disabled_world.history[lbl]
        assert r_real["indicators"] == r_dis["indicators"], f"indicator mismatch at {lbl}"
        assert r_real["events"] == r_dis["events"], f"event mismatch at {lbl}"
        assert r_real["draws"] == r_dis["draws"], f"draw mismatch at {lbl}"
        assert r_real["proposals"] == r_dis["proposals"], f"proposal mismatch at {lbl}"


def test_1951_result_unchanged(real_world, disabled_world):
    p_real = next(p for p in real_world.history["1951-02"]["proposals"] if p["kind"] == "general_election")
    p_dis = next(p for p in disabled_world.history["1951-02"]["proposals"] if p["kind"] == "general_election")
    seats = p_real["result"]["seats"]
    assert seats["kerala_state_congress"] == 97
    assert seats["communist_party"] == 37
    assert seats["community_lists"] == 22
    assert seats["muslim_league"] == 4
    assert p_real["text"] == p_dis["text"]
    assert p_real["result"] == p_dis["result"]


def test_p_majority_key(real_world):
    pw = real_world.pw_1951_03
    rng = np.random.default_rng(123)
    res = election.run(pw, 1951, rng, system="fptp", mc=50, registry=False)
    p_majs = []
    for k, d in res["parties"].items():
        assert "seats_mc" in d, f"seats_mc missing for {k}"
        assert "p_majority" in d["seats_mc"], f"p_majority missing for {k}"
        p = d["seats_mc"]["p_majority"]
        assert 0.0 <= p <= 1.0, f"p_majority {p} out of range for {k}"
        p_majs.append(p)
    assert sum(p_majs) <= 1.0000001


def test_majority_risk_deterministic(real_world):
    pw = copy.deepcopy(real_world.pw_1951_03)
    app0 = pw.approval()
    seats0 = {k: m.get("party") for k, m in pw.members.items()}
    gov0 = copy.deepcopy(pw.gov)
    r1 = pw.majority_risk(1951, "kerala_state_congress", seed=42, mc=50)
    r2 = pw.majority_risk(1951, "kerala_state_congress", seed=42, mc=50)
    assert r1 == r2
    assert pw.approval() == app0
    assert {k: m.get("party") for k, m in pw.members.items()} == seats0
    assert pw.gov == gov0


def test_indicator_1952(real_world):
    for lbl in labels("1947-08", "1951-12"):
        ind = real_world.history[lbl]["indicators"]
        assert "ksc_majority_risk" not in ind, f"ksc_majority_risk found before 1952 in {lbl}"
        assert "mmp_fear_threshold" not in ind, f"mmp_fear_threshold found before 1952 in {lbl}"
    ind_52 = real_world.history["1952-01"]["indicators"]
    assert "ksc_majority_risk" in ind_52
    assert ind_52["mmp_fear_threshold"] == 0.35


def test_fires_with_low_threshold(real_world, monkeypatch):
    real_cfg = politics._load_trigger()
    monkeypatch.setattr(politics, "_load_trigger", lambda: {**real_cfg, "threshold": 0.0})
    w = copy.deepcopy(real_world.w_1951_12)
    _run_through(w, "1952-01", "1953-01", CanonSource())
    props_52 = [p for p in w.history["1952-01"]["proposals"] if p["kind"] == "electoral_reform_mmp"]
    assert len(props_52) == 1
    assert props_52[0]["id"] == "mmp-reform-1952"
    all_props = [
        p
        for lbl in labels("1952-01", "1953-01")
        for p in w.history[lbl]["proposals"]
        if p["kind"] == "electoral_reform_mmp"
    ]
    assert len(all_props) == 1


def test_never_with_high_threshold(real_world, monkeypatch):
    real_cfg = politics._load_trigger()
    monkeypatch.setattr(politics, "_load_trigger", lambda: {**real_cfg, "threshold": 1.01})
    w = copy.deepcopy(real_world.w_1951_12)
    _run_through(w, "1952-01", "1953-01", CanonSource())
    all_props = [
        p
        for lbl in labels("1952-01", "1953-01")
        for p in w.history[lbl]["proposals"]
        if p["kind"] == "electoral_reform_mmp"
    ]
    assert len(all_props) == 0


def test_pressure_lowers_threshold(real_world):
    w = copy.deepcopy(real_world.w_1951_12)
    w.state["effects"]["facts"]["western_pressure"] = "voiced in private"
    w.by_key["effects"].facts["western_pressure"] = "voiced in private"
    _run_through(w, "1952-01", "1952-01", CanonSource())
    thr = w.history["1952-01"]["indicators"]["mmp_fear_threshold"]
    assert thr == 0.25

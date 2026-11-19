"""T-0043: demography v2 in the World (shadow, conditioned to canon 1949-51). The engine alone is driven through a stub
World (get / put); nothing is written under sim/runs/."""
from __future__ import annotations

import sys

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import demography as D

PERIODS_DIR = str(paths.SIM / "periods")
if PERIODS_DIR not in sys.path:
    sys.path.insert(0, PERIODS_DIR)
import y1951 as K


class StubWorld:
    """get() reads a dict (KeyError when absent), put() records."""

    def __init__(self, data: dict | None = None) -> None:
        self.data = dict(data or {})
        self.puts: dict = {}

    def get(self, path, reader):
        if path in self.data:
            return self.data[path]
        raise KeyError(path)

    def put(self, path, value, writer):
        self.puts[path] = value


def run_months(eng, world, start: tuple[int, int], n: int) -> None:
    y, m = start
    for _ in range(n):
        eng.step(world, Tick(y, m), [], None)
        m += 1
        if m == 13:
            y, m = y + 1, 1


@pytest.fixture(scope="module")
def anchors():
    return D.canon_anchors()


@pytest.fixture(scope="module")
def conditioned(anchors):
    """The engine alone from 1949-01 through 1952-12 (conditioned 1949-51, native 1952), no population engine in the World."""
    eng, world = D.Demography(), StubWorld()
    run_months(eng, world, (1949, 1), 36)
    after_1951 = {"births": {y: eng.year_log[y]["births"].copy() for y in (1949, 1950, 1951)},
                  "deaths": {y: eng.year_log[y]["deaths"].copy() for y in (1949, 1950, 1951)},
                  "groups": {y: np.array(eng.year_log[y]["groups_next"]) for y in (1949, 1950, 1951)}}
    run_months(eng, world, (1952, 1), 12)
    return eng, world, after_1951


def groups_array(an: dict, year: int) -> np.ndarray:
    return np.array([[an["jan"][year][d][g] for g in D.GROUPS] for d in D.DIVS])


def test_initial_state_matches_anchor(anchors):
    # 1949-01: division x group totals equal flows_1949 to 1e-9
    jan = anchors["jan"]
    tot = lambda y, d: sum(jan[y][d].values())
    growth = {d: tot(1951, d) / tot(1949, d) for d in D.DIVS}
    core = D.DemographyCore()
    core.init_state(jan[1949], growth)
    assert core.N.shape == (80, 3, 101, 2, 5)
    np.testing.assert_allclose(core.group_totals(), groups_array(anchors, 1949), rtol=1e-9)
    assert (core.N[core.geo.slot_div < 0] == 0).all()                 # the four reserved slots stay empty
    assert (core.N >= 0).all()


def test_conditioned_totals(conditioned, anchors):
    # each division x group total equals canon at 1 January 1950, 1951 and 1952 to 1e-9 relative
    eng, world, after = conditioned
    for year in (1949, 1950, 1951):
        np.testing.assert_allclose(after["groups"][year], groups_array(anchors, year + 1), rtol=1e-9, err_msg=str(year))


def test_deaths_match(conditioned, anchors):
    # 1949: each division's deaths equal flows_1949; 1950-51: state deaths equal vitals
    eng, world, after = conditioned
    canon_1949 = np.array([anchors["flows_1949"][d]["deaths"] for d in D.DIVS])
    np.testing.assert_allclose(after["deaths"][1949], canon_1949, rtol=1e-9)
    for y in (1950, 1951):
        assert after["deaths"][y].sum() == pytest.approx(anchors["vitals"][y]["deaths"], rel=1e-9)
        assert eng.offsets[y]["scope"] == "state"
    assert eng.offsets[1949]["scope"] == "division"


def test_offsets_logged(conditioned):
    # every conditioned year has its offsets with bounds; every out-of-bounds offset is a clash record, none clipped
    eng, world, _ = conditioned
    for y in (1949, 1950, 1951):
        o = eng.offsets[y]
        assert set(o["fertility"]) == set(D.DIVS)
        assert o["bounds"] == {"mortality": [0.75, 1.25], "fertility": [0.75, 1.25]}
        assert o["solve"]["residual_groups"] < 1e-10 and o["solve"]["residual_deaths"] < 1e-10
    out_of_bounds = 0
    for y in (1949, 1950, 1951):
        for d in D.DIVS:
            for g in D.GROUPS:
                if not 0.75 <= eng.offsets[y]["fertility"][d][g] <= 1.25:
                    out_of_bounds += 1
    assert len([c for c in eng.clashes if c["kind"] == "fertility"]) == out_of_bounds
    assert all(not 0.75 <= c["value"] <= 1.25 for c in eng.clashes)
    assert eng.offsets[1952]["scope"] == "native" and eng.offsets[1952]["mortality"]["travancore"] == 1.0


def test_identity(conditioned):
    # the population identity closes every month: N_end = N_start + births - deaths - out + in
    eng, world, _ = conditioned
    assert len(eng.month_log) == 48
    for lbl, rec in eng.month_log.items():
        assert abs(rec["identity_gap"]) <= 1e-9 * rec["pop"], lbl


def test_settlement_split(anchors):
    # the eleven cities sit in class city; town + city at 1951-03 is within 5% of the towns_1951 sum on the same taluks
    import pandas as pd
    cfg = D.load_cfg()
    jan = anchors["jan"]
    growth = {d: sum(jan[1951][d].values()) / sum(jan[1949][d].values()) for d in D.DIVS}
    N, info = D.build_initial(jan[1949], growth, cfg)
    geo = D.Geo()
    assert info["unplaced"] == [] and info["placed"] == 124
    towns = pd.read_csv(paths.SIM / "data" / "manual" / "towns_1951.csv")
    city_towns = {t for ts in cfg["settlement"]["cities"].values() for t in ts}
    assert len(cfg["settlement"]["cities"]) == 11
    for name, ts in cfg["settlement"]["cities"].items():
        taluk = cfg["towns_to_taluk"][ts[0]]
        slot = geo.slot[geo.by_name[taluk]]
        assert N[slot, 2].sum() > 0, name                              # class city
    # 1951-03: grow the 1949 array to the 1951 January totals by division (the shares are held), then compare
    placed = sorted({cfg["towns_to_taluk"][t] for t in towns.town})
    slots = [geo.slot[geo.by_name[t]] for t in placed]
    grown = sum(N[s, 1:].sum() * growth[D.DIVS[geo.slot_div[s]]] for s in slots)
    census = float(towns.population.sum())
    assert grown == pytest.approx(census, rel=0.05)
    assert city_towns <= set(towns.town)


def test_native_1952_smoke(conditioned, anchors):
    # 1952 native in shadow from the conditioned end-1951 state completes; CBR and CDR are reported
    eng, world, after = conditioned
    y52 = eng.year_log[1952]
    pop = np.mean([eng.month_log[f"1952-{m:02d}"]["pop"] for m in range(1, 13)])
    cbr, cdr = y52["births"].sum() / pop * 1000.0, y52["deaths"].sum() / pop * 1000.0
    assert 20.0 < cbr < 60.0 and 5.0 < cdr < 40.0
    assert "1952-12" in eng.month_log
    y51 = eng.year_log[1951]
    pop51 = np.mean([eng.month_log[f"1951-{m:02d}"]["pop"] for m in range(1, 13)])
    print(f"CBR 1951 {y51['births'].sum() / pop51 * 1000:.2f} -> 1952 {cbr:.2f}; CDR "
          f"{y51['deaths'].sum() / pop51 * 1000:.2f} -> {cdr:.2f}")


def test_started_late(anchors):
    # starting at 1951-03 with no state reaches the 1952-01 anchor to 1e-9
    eng = D.Demography()
    world = StubWorld({"population.groups": {"jan": anchors["jan"][1951], "next": anchors["jan"][1952]},
                       "population.vitals": {"deaths": anchors["vitals"][1951]["deaths"],
                                             "births": anchors["vitals"][1951]["births"]}})
    run_months(eng, world, (1951, 3), 10)
    assert eng.start_month == 3 and eng.offsets[1951]["from_month"] == 3
    np.testing.assert_allclose(np.array(eng.year_log[1951]["groups_next"]), groups_array(anchors, 1952), rtol=1e-9)


def test_no_canon_reads_shadow():
    # parity holds with the engine enabled: it runs in shadow, its record sits in the shadow slot, no ShadowLeak is raised
    w = K.load_world(1951)
    assert w.mode_of("demography", 1951) == "shadow" and w.mode_of("demography", 1948) == "off"
    rec = runner.step_month(w, Tick(1951, 3), canon_source=CanonSource())
    assert "demography" in rec["shadow"] and rec["shadow"]["demography"]["indicators"]["demog_pop_m"] > 17.0
    assert "demog_pop_m" not in rec["indicators"]
    # agriculture reads demography.N (lagged) only in its v2 path, from 1952-01, when demography is native (T-0053 item 5);
    # in 1951 it never reads it, so the shadow guard is kept for every other reader
    reads = {r.lstrip("~") for e in w.engines if e.key not in ("demography", "agriculture", "labour", "disasters", "firms_agent", "phase4", "worlddelta", "worldmarkets", "worldtrade", "investment", "worldresponse", "politics", "population", "payroll", "education", "society", "justice", "society_v2") for r in e.reads}   # A-DM2-12: population reads ~demography.vitals only from 1957 (demography native)
    #   # A-PO-R1: politics reads demography.N only from rolls_from (1957-01), demography native   # D17 W1: worlddelta reads ~demography.N from 1957 (shadow, demography native since 1952); T-0057: labour reads ~demography.N only from 1952 (it returns before any read in the shadow years)
    #   D21 F1: payroll reads ~demography.N only from 1956-01 (off before; demography native since 1952)
    #   D24 E0: education reads demography.N from 1959-01 (off before; demography native since 1952)
    #   D42 O01 (A-D42-O01): society reads ~demography.N and ~demography.vitals only from 1959-01 (demography native); D37/D38: society_v2 and justice are off before 1959-01
    assert not any(r.startswith("demography.") for r in reads)


def test_agriculture_never_reads_demography_before_1952(monkeypatch):
    # DECISION (T-0053 round 3, option b): the static guard above leaves agriculture out, because agriculture declares its lagged
    # demography.N read for the v2 path only. This runtime check is the proof: a spy on World.get records every read of demography.*
    # by agriculture while the 1951 World runs (its own months, 1951-03..12: the first month of the stored World is 1951-03).
    from kerala_sim.world.state import World
    calls = []
    original = World.get

    def spy(self, path, reader):
        if reader == "agriculture" and path.lstrip("~").startswith("demography."):
            calls.append((self.tick.label if self.tick is not None else None, path))
        return original(self, path, reader)

    monkeypatch.setattr(World, "get", spy)
    w = K.load_world(1951)
    runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())
    assert calls == [], f"agriculture read demography before 1952-01: {calls[:3]}"

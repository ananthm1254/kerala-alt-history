from __future__ import annotations

import sys
from pathlib import Path
import pytest

from kerala_sim.world import amendments
from kerala_sim import paths
from kerala_sim.engines import demography
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import World, labels, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines.population import PopulationDemography, population
from kerala_sim.world.engines.society import Society


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


@pytest.fixture(scope="module")
def run():
    canon = CanonSource()
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1951-02", canon_source=canon, calendar_fn=None)
    return w


def test_import_unchanged(run):
    canon = CanonSource()
    for lbl in labels("1947-08", "1949-12"):
        c_month = canon.month(lbl)
        hist = run.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]


def test_1950_matches_kickoff(run):
    sys.path.insert(0, str(paths.SIM / "periods"))
    import y1950
    out = {}
    y1950.demography_1950(out)
    pop_eng = run.by_key["population"]
    assert abs(pop_eng.jan[1951] - out["demography"]["with_malaria"]["total_jan1951"]) < 1e-6
    assert abs(pop_eng.vitals[1950]["cbr"] - out["demography"]["with_malaria"]["cbr"]) < 1e-9
    assert abs(pop_eng.vitals[1950]["cdr"] - out["demography"]["with_malaria"]["cdr"]) < 1e-9


def test_monthly_linear(run):
    pop_eng = run.by_key["population"]
    jan1950 = pop_eng.jan[1950]
    jan1951 = pop_eng.jan[1951]
    expected = round((jan1950 + (jan1951 - jan1950) * 6 / 12) / 1e6, 3)
    actual = run.history["1950-07"]["indicators"]["population_m"]
    assert actual == expected


def test_1951_projected(run):
    pop_eng = run.by_key["population"]
    rec_1951_01 = run.history["1951-01"]["indicators"]
    assert "cbr" in rec_1951_01
    assert "cdr" in rec_1951_01
    assert 1952 in pop_eng.jan
    assert pop_eng.jan[1952] > pop_eng.jan[1951]


def test_malaria_shock_1951(run):
    pop_eng = run.by_key["population"]
    cdr_1950 = pop_eng.vitals[1950]["cdr"]
    expected_mult = 1.0 - 0.00125 / (cdr_1950 / 1000.0)
    shocks_1951 = pop_eng.vitals[1951]["shocks"]
    malaria_shock = next(s for s in shocks_1951 if "malaria" in s.get("id", ""))
    assert abs(malaria_shock["value"] - expected_mult) < 1e-9


def test_society_1950(run):
    sys.path.insert(0, str(paths.SIM / "periods"))
    import y1950
    out = {}
    y1950.demography_1950(out)
    soc_out = y1950.society_1950(out)
    expected_lit = soc_out["adult_literacy"]
    soc_eng = run.by_key["society"]
    assert abs(soc_eng.literacy[1950] - expected_lit) < 1e-9
    assert run.history["1950-01"]["indicators"]["adult_literacy"] == round(expected_lit, 4)


def test_agriculture_reads_new_pop(run):
    canon = CanonSource()
    need_49 = canon.month("1949-07").record["food"]["need_t"]
    pop_49 = population(1949, 7)
    ratio_49 = need_49 / pop_49

    agri = run.by_key["agriculture"]
    need_50 = next(r for r in agri.fs.log if r["period"] == "1950-07")["need_t"]
    pop_eng = run.by_key["population"]
    pop_50 = pop_eng.jan[1950] + (pop_eng.jan[1951] - pop_eng.jan[1950]) * 6 / 12
    ratio_50 = need_50 / pop_50
    assert abs(ratio_50 - ratio_49) < 1e-9


def test_save_load(tmp_path):
    pop1 = PopulationDemography()
    pop1.jan = {1950: 17000000.0, 1951: 17500000.0}
    pop1.vitals = {1950: {"cbr": 43.0, "cdr": 18.0, "births": 700000.0, "deaths": 300000.0, "shocks": []}}
    pop1.cdr_prev = 18.0
    pop1.divs = {
        "travancore": demography.Division("travancore", {"hindu": 4000000.0, "christian": 2000000.0, "muslim": 500000.0}, phi=1.0)
    }
    pop1.groups_by_year = {1950: {"jan": {"travancore": {"hindu": 4000000.0}}, "next": {"travancore": {"hindu": 4100000.0}}}}

    pop1.save(tmp_path / "pop")

    pop2 = PopulationDemography()
    pop2.load(tmp_path / "pop")

    assert pop2.jan == pop1.jan
    assert pop2.vitals == pop1.vitals
    assert pop2.cdr_prev == pop1.cdr_prev
    assert set(pop2.divs.keys()) == set(pop1.divs.keys())
    # a saved World carries the amended community split (A-CA-2, gate B bundle): Christians at their 1949 ratio to Hindus
    assert pop2.divs["travancore"].pop == amendments.regroup({"travancore": pop1.divs["travancore"].pop})["travancore"]
    assert sum(pop2.divs["travancore"].pop.values()) == pytest.approx(sum(pop1.divs["travancore"].pop.values()), rel=1e-12)
    assert pop2.divs["travancore"].phi == pop1.divs["travancore"].phi
    assert pop2.groups_by_year == pop1.groups_by_year

    soc1 = Society()
    soc1.st = {"lit": {"travancore": {"savarna|m": 0.9}}, "identity": {"travancore": 0.5}}
    soc1.years_done = {1950}
    soc1.literacy = {1950: 0.6185}
    soc1.last_lit = 0.6185
    soc1.last_rows = [{"year": 1950, "lit_total": 0.6185}]
    soc1.last_agitations = []

    soc1.save(tmp_path / "soc")

    soc2 = Society()
    soc2.load(tmp_path / "soc")

    assert soc2.st == soc1.st
    assert soc2.years_done == soc1.years_done
    assert soc2.literacy == soc1.literacy
    assert soc2.last_lit == soc1.last_lit
    assert soc2.last_rows == soc1.last_rows
    assert soc2.last_agitations == soc1.last_agitations

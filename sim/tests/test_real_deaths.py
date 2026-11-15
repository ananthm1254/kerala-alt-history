"""T-0129: a real person dies on the registry's real month and never by a life-table draw (from 1958)."""
import types
import zlib

import numpy as np
import pandas as pd
import pytest

from kerala_sim.politics import candidates as cand
from kerala_sim.world import entities as E
from kerala_sim.world.engines import actors as A


def test_real_month_is_used_when_the_year_agrees_and_the_hash_otherwise():
    assert A.death_month("person:vallathol-narayana-menon", "1958") == 3
    assert A.death_month("person:vallathol-narayana-menon") == 3
    other = zlib.crc32(b"person:vallathol-narayana-menon") % 12 + 1
    assert A.death_month("person:vallathol-narayana-menon", "1959") == other          # the year disagrees: the hash, as before
    assert A.death_month("person:nobody") == zlib.crc32(b"person:nobody") % 12 + 1


def test_every_dated_death_has_a_valid_month_and_the_registry_year_agrees():
    import json
    from kerala_sim import paths
    reg = paths.RUNS / "world-1957-01_1957-12-steer-s1957" / "world_approved" / "entities" / "person.jsonl"
    ends = {}
    if reg.is_file():
        for ln in reg.read_text(encoding="utf-8").splitlines():
            r = json.loads(ln)
            ends[r["id"]] = str(r.get("end") or "")
    for eid, d in A.real_deaths().items():
        assert len(d) == 7 and 1 <= int(d[5:7]) <= 12
        if ends:
            assert ends.get(eid) == d[:4], eid


def _roster(real):
    return pd.DataFrame([{"pid": "P1", "born": 1904, "status": "active", "real": real}])


class _Rng:
    def random(self):
        return 0.0            # the draw that kills everyone the table can reach


def test_the_life_table_kills_a_real_member_before_1958_but_not_from_1958():
    reg = _roster(True)
    assert cand.age_out(reg, 1957, _Rng()) == ["P1"]
    reg = _roster(True)
    assert cand.age_out(reg, 1958, _Rng()) == [] and reg.at[0, "status"] == "active"
    reg = _roster(False)
    assert cand.age_out(reg, 1958, _Rng()) == ["P1"]                                   # engine-made people still age


def test_a_dated_real_death_marks_the_roster_and_opens_the_seat():
    eng = A.Actors()
    e = types.SimpleNamespace(aka=["A. K. Gopalan", "P00018"])
    pw = types.SimpleNamespace(reg=pd.DataFrame([{"pid": "P00018", "status": "active"}]), members={"Payyanur": {"pid": "P00018"}})
    world = types.SimpleNamespace(by_key={"politics": types.SimpleNamespace(pw=pw)})
    tick = types.SimpleNamespace(year=1977, label="1977-04")
    eng._roster_death(world, tick, e, "run")
    assert pw.reg.at[0, "status"] == "died 1977"
    assert eng.s["byel"] == [{"seat": "Payyanur", "pid": "P00018", "vacated": "1977-04"}]
    eng._roster_death(world, tick, e, "run")                                           # a second call changes nothing
    assert len(eng.s["byel"]) == 1

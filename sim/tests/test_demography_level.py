"""T-0075a item 6 (D-1, A-DM-C): the native fertility keeps the level of the conditioned years, and nothing before 1952 moves."""
from __future__ import annotations

import numpy as np

from kerala_sim.world.engines.demography import Demography, load_conditioning


def _engine():
    e = Demography()
    e.core = type("C", (), {"cond": load_conditioning()["demography"]})()
    return e


def test_native_years_take_the_conditioned_level_and_the_span_and_earlier_years_are_unit():
    e = _engine()
    lvl = e._native_level(1952)
    assert lvl.scope == "native" and np.allclose(lvl.mort, 1.0)
    assert abs(lvl.fert[0, 0] - 1.1448) < 1e-9 and abs(lvl.fert[2, 1] - 0.9871) < 1e-9
    assert (lvl.fert > 0.95).all() and (lvl.fert < 1.25).all()               # inside the conditioning bounds
    for y in (1947, 1948, 1949, 1950, 1951):
        assert np.allclose(e._native_level(y).fert, 1.0)                    # the canon years are solved, never this table


def test_the_level_is_the_geometric_mean_of_the_retrofill_offsets():
    import json
    from kerala_sim import paths
    d = json.loads((paths.SIM / "backtests" / "gate_b" / "retrofill.json").read_text(encoding="utf-8"))["engines"]["demography"]["offsets"]
    e = _engine()
    lvl = e._native_level(1953)
    for i, dv in enumerate(("travancore", "cochin", "malabar", "canara")):
        for j, g in enumerate(("hindu", "christian", "muslim")):
            gm = float(np.exp(np.mean([np.log(d[y]["fertility"][dv][g]) for y in ("1949", "1950", "1951")])))
            assert abs(lvl.fert[i, j] - gm) < 6e-5


def test_switching_it_off_restores_the_unit_offsets():
    e = _engine()
    e.core.cond = {**e.core.cond, "native_fertility_level": {"enabled": False}}
    assert np.allclose(e._native_level(1952).fert, 1.0)

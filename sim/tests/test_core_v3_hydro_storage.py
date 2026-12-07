"""V3-388 (1963 run review R3): the hydro reservoir replaces the month's rain term for hydro_dam_gen."""
from types import SimpleNamespace

import pytest

from kerala_sim.core_v3 import econ_rs_bridge as B


def _sim(on=1.0, months=6.0, e=0.45, s=None):
    vals = {"econ_rs.hydro_storage_on": on, "econ_rs.hydro_storage_months": months, "econ_rs.hydro_rain_elasticity": e}
    sc = {} if s is None else {"hydro_S": s}
    return SimpleNamespace(levers=SimpleNamespace(t=dict(vals)), L=lambda k: vals[k], state=SimpleNamespace(sc=sc), m={})


def test_dry_month_is_buffered_by_the_reservoir():
    sim = _sim()
    (name, mult), = B.hydro_storage(sim, 0.17)                  # November 1962: the month's ratio clips at 0.2
    s = 1.0 + (0.2 - 1.0) / 6.0
    assert name == "hydro_dam_gen"
    assert sim.state.sc["hydro_S"] == pytest.approx(s)
    assert mult * 0.2 ** 0.45 == pytest.approx(s ** 0.45)        # output follows the reservoir, not the month


def test_normal_rain_and_full_reservoir_change_nothing():
    assert B.hydro_storage(_sim(s=1.0), 1.0)[0][1] == pytest.approx(1.0)


def test_off_path_and_missing_lever_send_nothing():
    assert B.hydro_storage(_sim(on=0.0), 0.17) == []
    sim = _sim(); del sim.levers.t["econ_rs.hydro_storage_on"]
    assert B.hydro_storage(sim, 0.17) == []
    assert B.hydro_storage(_sim(), None) == []

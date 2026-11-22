"""Domain 3c: the wrapped land and society kernels. Determinism, and one key figure each against v3trial-legacy (December of 1962-66)."""
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

LEG_LIT = {1962: 0.6522, 1963: 0.6582, 1964: 0.6643, 1965: 0.6704, 1966: 0.6765}            # society.literacy, legacy
LEG_TENANT_M = {1962: 1.0730, 1963: 1.0713, 1964: 1.0697, 1965: 1.0680, 1966: 1.0664}       # tenant households, millions, legacy land engine


def yearly(sim, key, sub):
    out = {}
    for y in range(1962, 1967):
        sim.run(12)
        out[y] = sim.m[key] if sub is None else sim.m[key][sub]
    return out


@pytest.fixture(scope="module")
def both():
    sim = build(land=True, society=True)
    lit, ten = {}, {}
    for y in range(1962, 1967):
        sim.run(12)
        lit[y], ten[y] = sim.m["literacy"], sim.m["land"]["tenant_hh"] / 1e6
    return sim, lit, ten


def test_literacy_within_two_and_a_half_points_of_legacy(both):
    _, lit, _ = both
    for y, ref in LEG_LIT.items():
        assert abs(lit[y] - ref) < 0.025, (y, lit[y], ref)


def test_tenant_households_within_four_percent_of_legacy(both):
    _, _, ten = both
    for y, ref in LEG_TENANT_M.items():
        assert abs(ten[y] / ref - 1.0) < 0.04, (y, ten[y], ref)


def test_determinism():
    a, b = build(land=True, society=True), build(land=True, society=True)
    a.run(14), b.run(14)
    assert a.m["land"] == b.m["land"] and a.m["literacy"] == b.m["literacy"]


def test_land_act_parameter_reaches_the_land_core():
    sim = build(land=True, legislature=True)
    sim.legislature.introduce({"id": "land_ceiling_1962", "title": "Land Ceiling", "introduce": "1962-01",
                               "effects": [{"type": "set_param", "param": "land.ceiling.cap_acres", "value": 15}]})
    sim.run(16)
    assert "land.ceiling.cap_acres" in sim.ext_params
    assert sim.land.params(sim)["ceiling"]["cap_acres"] == 15

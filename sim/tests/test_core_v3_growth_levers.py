"""V3-273 (growth build B6, Neon F 6.2-6.3): decisions show in growth. Ten-year runs (1962-71) of the baseline, a bigger Plan, the
East-Asia package and a bad Plan, checked against red-flag bands (Neon F 6.3; unemployment bands loosened by the user: Kerala may grow
faster than the real record, like Malaysia). Bands are guides, not targets: a failure means look at the engine, never tune an output."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

PACKAGE = {"plan.target_gdp": 0.05, "aid.scale": 2.0, "fdi.ftz": 1, "fdi.hol.months": 60, "credit.dfi.lakh_pa": 500.0,
           "crop.pl.rubber.replant_ha": 8000.0, "hyv.supply": 2.0, "diffusion.extension": 1.0}
_CACHE = {}


def _years(name, sets):
    if name in _CACHE:
        return _CACHE[name]
    lv = Levers.load()
    for k, v in sets.items():
        t = lv.t[k]; t["changes"] = []; t["value"] = v
    sim = build(seed=1962, levers=lv)
    Y = {}
    for _ in range(120):
        r = sim.step(); y = r["label"][:4]
        d = Y.setdefault(y, {"q": 0.0, "I": 0.0, "gdp": 0.0})
        d["q"] += float(np.sum(sim.m["q"])); d["I"] += float(r["I"]); d["gdp"] += float(r["gdp"]); d["u"] = float(r["unemployment"])
    _CACHE[name] = Y
    return Y


def _g(Y):
    return (Y["1971"]["q"] / Y["1963"]["q"]) ** (1 / 8) - 1


@pytest.mark.xdist_group("growth_base")
def test_baseline_inside_the_red_flag_bands():
    Y = _years("base", {})
    assert 0.018 <= _g(Y) <= 0.036
    assert 0.05 <= Y["1971"]["I"] / Y["1971"]["gdp"] <= 0.12
    assert 0.08 <= Y["1971"]["u"] <= 0.15


@pytest.mark.xdist_group("growth_package")
def test_the_east_asia_package_grows_faster_and_employs_more():
    # A4 (1963 builds): the +1.5 point band was set before V3-279 (b), the development bank's crowd-in (`credit.dfi.crowd.on`), which draws the promoters'
    # equity from own funds and so lowers the package's effect (the gap is 1.4 points with it, 1.6 without; found by switching each V3-275 to V3-282
    # lever off in turn: only this one moves it). The band is kept as it was, on the old path set explicitly; the default engine's gap is the next test.
    Y, B = _years("pkg_nocrowd", {**PACKAGE, "credit.dfi.crowd.on": 0}), _years("base", {})
    assert _g(Y) >= _g(B) + 0.015
    assert Y["1971"]["q"] > 1.10 * B["1971"]["q"]
    assert 0.03 <= Y["1971"]["u"] < B["1971"]["u"]


@pytest.mark.xdist_group("growth_package")
def test_the_east_asia_package_with_the_development_banks_crowd_in_still_grows_faster():
    """The default engine (crowd-in on): the package still adds more than a point of growth and 10% to 1971 output. A guide, not the old band (see above)."""
    Y, B = _years("pkg", PACKAGE), _years("base", {})
    assert _g(Y) >= _g(B) + 0.012
    assert Y["1971"]["q"] > 1.10 * B["1971"]["q"]
    assert 0.03 <= Y["1971"]["u"] < B["1971"]["u"]


@pytest.mark.xdist_group("growth_plan")
def test_a_bigger_plan_raises_1971_output_and_a_bad_one_does_not():
    B = _years("base", {})
    big = _years("big", {"plan.target_gdp": 0.05})
    bad = _years("bad", {"plan.scale": 2.0, "plan.quality": 0.6, "plan.overrun": 1.5})
    assert big["1971"]["q"] > 1.03 * B["1971"]["q"]
    assert _g(bad) < 0.025 and bad["1971"]["q"] < big["1971"]["q"]

"""D24 E5 (T-0143 P8): the research engine (params/research.yaml, kerala_sim/world/engines/research.py)."""
import numpy as np
import pytest

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import research as R

P = R.base()
F = P["fields"]


def _econ(gdp=700.0, cpi=1.0):
    e = {"year": 1958, "gdp_crore": gdp, "cpi": cpi}
    sh = 100.0 / len(F)
    return e | {f"va_{f}": sh for f in F}


BUDGET = {"heads": {"institutions (health, research, KIRI)": 200, "general administration and police": 2000,
                    "schools and the university": 900, "Commodity boards and export cess (new)": 12}}


class _W:
    def __init__(self, lag):
        self.lag = lag
        self.by_key = {}
        self.put_log = {}

    def put(self, k, v, owner):
        self.put_log[k] = v


def test_fields_are_econ_sectors():
    from kerala_sim.econ.state import SECTORS
    assert tuple(F) == SECTORS
    assert set(P["agri_fields"]) <= set(F)


def test_spending_and_fallback_sub_head():
    sp = R.spending(P, BUDGET, _econ(), None)
    ag = sp["by"]["agricultural_stations"].sum()
    assert ag == pytest.approx(2000 * 0.38 * P["performers"]["agricultural_stations"]["share"])
    split = {**BUDGET, "sub_heads": {"general administration and police": {"agriculture, co-operation, industries and fisheries departments": 500}}}
    assert R.spending(P, split, _econ(), None)["by"]["agricultural_stations"].sum() == pytest.approx(500 * 0.04)
    assert (sp["by"]["companies"] >= 0).all() and sp["ext"].sum() > 0


def test_staff_shortage_buys_less():
    stock = {"persons_k_15_59_div_level": {"travancore": {"degree": 0.001, "postgraduate": 0.0, "technical": 10.0,
                                                          "higher_secondary": 10.0, "secondary": 100.0}}}
    s = R.staff(P, 100.0, 1.0, stock)
    assert s["fill"] < 1.0 and s["real_mult"] < 1.0 and s["pay_index"] > 1.0
    assert R.staff(P, 100.0, 1.0, None)["fill"] == 1.0


def _run(years, scale=1.0, hold=0):
    eng = R.Research()
    p = {**P, "knowledge": {**P["knowledge"], "hold_at_base": hold}}
    w = _W({"econ.budget": BUDGET, "econ.year": _econ()})
    R_par = R.par
    R.par = lambda world, label: p
    try:
        out = []
        for i, y in enumerate(years):
            b = {"heads": {k: v * (scale if i > 0 else 1.0) * 1.03 ** i for k, v in BUDGET["heads"].items()}}   # heads grow with GDP
            w.lag = {"econ.budget": b, "econ.year": _econ(700.0 * 1.03 ** i)}
            eng.step(w, Tick(y, 1), [], None)
            out.append(w.put_log["research.year"])
    finally:
        R.par = R_par
    return out


def test_base_research_moves_nothing():
    recs = _run(range(1959, 1970), scale=1.0, hold=1)
    assert all(abs(v) < 1e-12 for r in recs for v in r["lnZ"].values())


def test_more_research_raises_productivity_incrementally():
    recs = _run(range(1959, 1975), scale=2.0)
    z = np.array([r["lnZ"]["rice_food"] for r in recs])
    assert z[0] == 0.0 and (np.diff(z[1:]) > 0).all()            # cumulative, rising with the stock towards eps x ln 2
    assert 0 < z[-1] < 0.05 and np.diff(z).max() < 0.01           # tenths of a point a year, not jumps
    assert recs[0]["variants"] == [] and recs[0]["adaptations"] == []    # the opening year draws nothing


def test_links_off_by_default_and_factor():
    w = _W({"research.year": {"year": 1960, "lnZ": {"rice_food": 0.01}}})
    for name in ("econ_tfp", "prod_z", "prod_adapt", "agri_yield", "variants"):
        assert not R.live(w, name, "1970-01")
        assert R.read(w, "1970-01", name) is None
    f = R.factor({"lnZ": {"rice_food": 0.01}, "lnZ_variants": {"rice_food": 0.02}}, ["rice_food", "cashew"], True)
    assert f[0] == pytest.approx(np.exp(0.03)) and f[1] == 1.0


def test_econ_drivers_research_term():
    from kerala_sim.econ.drivers import Drivers
    assert Drivers(year=1960, e=4.76, deflator_india=1.0, cpi_india=1.0).research_dlnA is None

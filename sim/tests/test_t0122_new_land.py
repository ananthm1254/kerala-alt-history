"""T-0122 (D16 phase 6C): the new land's output (A-NL-*) and the plantations' physical lead (A-PH-*)."""
from types import SimpleNamespace

import numpy as np
import pytest

from kerala_sim.econ.state import SECTORS
from kerala_sim.world.engines.econ_m import EconMonthly
from kerala_sim.world.kits import new_land as N


def test_plot_food_waits_for_first_harvest_and_trees_ramp():
    c = N.cfg()
    o, a = N.plot_output(5, c)
    assert a["tapioca"] > 0 and o["tapioca"] == 0.0                     # planted, not yet harvested
    o, _ = N.plot_output(12, c)
    assert o["tapioca"] > 0 and o["pepper"] == 0.0                      # pepper planted at 12 months
    o3, _ = N.plot_output(12 + 36, c)
    o9, _ = N.plot_output(12 + 120, c)
    assert 0 < o3["pepper"] < o9["pepper"]
    assert o9["pepper"] == pytest.approx(0.30 * c["yields"]["pepper"])


def test_new_land_grows_and_land_sales_bear_late():
    a, b = N.month("1957-06"), N.month("1962-12")
    assert a["tonnes_year"]["cardamom"] == 0.0 and a["tonnes_year"]["tapioca"] > 0
    assert b["by_source"]["land_sales"]["cardamom"] > 0 and b["tonnes_year"]["pepper"] > a["tonnes_year"]["pepper"]
    assert b["families"] > a["families"]


class _W:
    def __init__(self, d):
        self.d = d

    def get(self, ch, reader):
        k = ch.lstrip("~")
        if k not in self.d:
            raise KeyError(k)
        return self.d[k]


def _view(y):
    Y = np.ones((1, len(SECTORS)))
    Y[0, SECTORS.index("plantations")] = y
    return SimpleNamespace(plan=SimpleNamespace(core=SimpleNamespace(Y=Y)))


def test_physical_lead_is_one_in_the_switch_year_and_follows_tonnes_after():
    e = EconMonthly()
    base = {"rubber": 100.0, "tea": 200.0, "coffee": 10.0}
    w = _W({"plantations.output": {"base_tonnes": dict(base)}, "builds.new_land": {"tonnes_year": {"pepper": 0.0, "cardamom": 0.0}}})
    pl = e._physical_lead(w, SimpleNamespace(year=1957, month=3, label="1957-03"), _view(50.0))
    assert pl["I_vol"] == pytest.approx(1.0)
    # 1958: the plan grew 10% (capital) but rubber tonnes 20% and cardamom gained 100 t on its 1,000 t base
    w = _W({"plantations.output": {"base_tonnes": {"rubber": 120.0, "tea": 200.0, "coffee": 10.0}}, "builds.new_land": {"tonnes_year": {"pepper": 0.0, "cardamom": 100.0}}})
    pl = e._physical_lead(w, SimpleNamespace(year=1958, month=3, label="1958-03"), _view(55.0))
    yr = 50.0 / 55.0
    assert pl["ratio"]["rubber"] == pytest.approx(yr * 1.2)
    assert pl["ratio"]["cardamom"] == pytest.approx(yr * 1.1)
    ws = 0.30 + 0.25 + 0.02 + 0.12 + 0.04
    exp = (1 - ws) + 0.30 * yr * 1.2 + 0.25 * yr + 0.02 * yr + 0.12 * yr + 0.04 * yr * 1.1
    assert pl["I_vol"] == pytest.approx(exp)


def test_physical_lead_off_before_from():
    e = EconMonthly()
    assert e._physical_lead(_W({}), SimpleNamespace(year=1956, month=1, label="1956-01"), _view(1.0)) is None

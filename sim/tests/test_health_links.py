"""K7 health links (sim/design/D41 section 3A): every term is 1 in its first live month, a staffing cut or a poverty rise raises mortality,
sanitation and research lower it, and nothing moves while the switches are off."""
import copy

import numpy as np

from kerala_sim.world.engines import health_links as hl


class FakeWorld:
    def __init__(self, filled=7000.0, dep=(40.0, 40.0, 40.0, 40.0), lnz=0.0):
        self.by_key = {}
        self.lag = {"households.month": {"deprived_by_division_pct": list(dep)}, "research.year": {"lnZ": {"public_admin_edu_health": lnz}}}
        self.py = {"cadres": {"hospital_staff": {"posts": 7000.0, "filled": filled}, "dispensary_staff": {"posts": 1920.0, "filled": 1920.0}}}

    def get(self, key, who):
        if key == "payroll.year":
            return self.py
        raise KeyError(key)


def _on(p):
    p = copy.deepcopy(p)
    for k in p["links"]:
        p["links"][k]["live_from"] = 1960
    return p


def _f(w, opens, label="1960-01", p=None, san=None):
    orig = hl.par
    hl.par = lambda world, lab: p
    try:
        return hl.factor(w, label, opens, np.full(4, 0.5) if san is None else san, 0.15, 5)
    finally:
        hl.par = orig


def test_off_is_one():
    f, info = _f(FakeWorld(), {}, p=copy.deepcopy(hl.base()))
    assert (f == 1.0).all() and info == {}


def test_first_live_month_is_one_then_moves():
    p = _on(hl.base())
    opens = {}
    f, _ = _f(FakeWorld(), opens, p=p)
    assert np.allclose(f, 1.0, atol=1e-12)
    f2, _ = _f(FakeWorld(filled=5000.0), opens, label="1960-02", p=p)
    assert (f2 > 1.0).all()                                  # a staffing cut raises mortality
    f3, _ = _f(FakeWorld(dep=(50, 50, 50, 50)), opens, label="1960-03", p=p)
    assert f3[0, 0] > f3[0, 2] > 1.0                         # children weigh more
    f4, _ = _f(FakeWorld(lnz=0.2), opens, label="1960-04", p=p, san=np.full(4, 0.6))
    assert (f4 < 1.0).all()

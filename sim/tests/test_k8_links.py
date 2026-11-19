"""K8 small links (sim/design/D41 section 3B): SL01 payroll into capacity_state, SL03 world price into drivers. Off by default; SL01 keeps
the stock at its first live month and moves it with payroll's filled posts; SL03 never moves rubber."""
import copy

from kerala_sim.world import links as L
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import capacity_state as cs, drivers_m as dm


class FakeWorld:
    def __init__(self, filled=1.0, da=0.0):
        self.by_key, self.lag = {}, {"worldmarkets.month": {"price_delta": {"pepper": 0.1, "rubber": 0.5}}}
        self.py = {"pay_index": 1.0, "da_pct": da, "cadres": {n: {"posts": 1000.0, "filled": 1000.0 * filled} for n in
                   ("administration", "police", "teachers_govt", "teachers_aided", "hospital_staff", "dispensary_staff", "engineering", "development_staff")}}

    def get(self, key, who):
        if key == "payroll.year":
            return self.py
        raise KeyError(key)


def _with(p, fn):
    orig = L.base
    L.base = lambda: p
    try:
        return fn()
    finally:
        L.base = orig


def test_off_by_default():
    e = cs.CapacityState() if hasattr(cs, "CapacityState") else [c for c in vars(cs).values() if isinstance(c, type) and getattr(c, "key", "") == "capacity_state"][0]()
    assert e._k8(FakeWorld(), Tick(year=1960, month=1), 1.0) is None
    assert dm.world_price(FakeWorld(), Tick(year=1960, month=1)) is None


def test_sl01_stock_follows_filled_posts():
    p = copy.deepcopy(L.base())
    p["k8"]["capacity_payroll"]["live_from"] = 1960
    e = [c for c in vars(cs).values() if isinstance(c, type) and getattr(c, "key", "") == "capacity_state"][0]()
    e.cpi0 = 1.0
    a = _with(p, lambda: e._k8(FakeWorld(), Tick(year=1960, month=1), 1.0))
    assert a["stock"]["health"] == e.stock["health"]
    b = _with(p, lambda: e._k8(FakeWorld(filled=0.5, da=10.0), Tick(year=1960, month=2), 1.1))
    assert abs(b["stock"]["health"] - 0.5 * e.stock["health"]) < 1e-9
    assert abs(b["pay"] - 1.0) < 1e-9                       # DA of 10% matches a 10% price rise: real pay unchanged (SL-B1 fixed)


def test_sl03_rubber_never_moves():
    p = copy.deepcopy(L.base())
    p["k8"]["world_price"]["live_from"] = 1960
    out = _with(p, lambda: dm.world_price(FakeWorld(), Tick(year=1960, month=1))) or {}
    assert "rubber" not in out

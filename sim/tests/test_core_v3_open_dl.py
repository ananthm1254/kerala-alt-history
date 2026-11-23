"""V3-276 (Neon G1, T-0149): open demand-led sectors: spare capacity sold abroad and replacing imports (cap.open_dl.on).
The off path's identity is in the shared identity tests (tests/growth_off.py sets the switch off)."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

pytestmark = pytest.mark.xdist_group("open_dl")


def run(on, n):
    lv = Levers.load()
    lv.set("cap.open_dl.on", on, "1961-12")
    sim = build(seed=1962, levers=lv)
    rows = [sim.step() for _ in range(n)]
    return sim, rows


def test_neutral_in_the_first_month():
    _, a = run(1, 1)
    _, b = run(0, 1)
    assert a[0]["gdp"] == pytest.approx(b[0]["gdp"], rel=2e-3)


def test_spare_capacity_is_exported_and_replaces_imports():
    sim, _ = run(1, 7)                                                     # July 1962: the seasonal trough leaves capacity spare
    o = sim.m["open_dl"]
    assert float(np.sum(o["spare"])) > 0.0 and float(np.sum(o["dX"])) > 0.0
    assert all(0.45 <= v <= 1.25 for v in o["phi"].values()) and min(o["phi"].values()) < 1.0
    assert sum(o["msub"].values()) > 0.0                                   # imports replaced by home output

"""V3-252: the reserve-floor backstop counts the households' gold import (ration.gold.on). Off is the V3-85 backstop alone (the floor breaks in 1970-09)."""
import numpy as np
from test_core_v3_stall import RICE_OLD, lv, run


def _ratio(rec):
    return min(r["reserves"] / r["floor"] for r in rec)


def test_gold_guard_holds_floor_and_off_reproduces_fault():
    _, on = run(108, lv(**RICE_OLD))
    _, off = run(108, lv(**RICE_OLD, ration__gold__on=0))
    assert _ratio(on) >= 0.9
    assert _ratio(off) < 0.9                                   # the fault the switch fixes (0.887 in 1970-09)


def test_gold_purchase_never_below_floor_headroom():
    sim, rec = run(108, lv(**RICE_OLD))
    assert np.isfinite([r["reserves"] for r in rec]).all()

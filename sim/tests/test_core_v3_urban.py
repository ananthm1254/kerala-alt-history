"""V3-204: the urban reporter."""
import numpy as np

from kerala_sim.core_v3.tick import build


def test_cutover_share_is_the_1961_census_and_nothing_is_applied():
    on, off = build(), build()
    off.levers.set("urban.on", 0, "1961-12")
    on.step(); off.step()
    assert abs(on.m["urban"]["share"] - 0.1535) < 2e-4          # one month of births and deaths after the calibration
    assert "urban" not in off.m and on.m["gdp"] == off.m["gdp"] and on.m["cpi"] == off.m["cpi"]
    tp = on.m["urban"]["taluk_pop"]
    assert tp.shape == (80,) and abs(tp.sum() - on.m["urban"]["pop"]) < 1e-6
    assert sum(on.m["urban"]["division_pop"].values()) == np.float64(tp.sum()) or abs(sum(on.m["urban"]["division_pop"].values()) - tp.sum()) < 1e-6


def test_share_rises_with_structural_change_to_the_1971_census():
    s = build()
    s.run(120)
    assert 0.160 < s.m["urban"]["share"] < 0.168            # census 1971: 16.24 percent (Kerala), a little above for the kingdom

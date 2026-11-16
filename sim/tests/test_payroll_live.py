"""D21 F4 (A-PF-7): live wages in the fiscal kernel."""
import numpy as np

from kerala_sim.econ import fiscal


def test_head_is_wage_bill_plus_grown_nonwage():
    cal, fs = fiscal.calibrate_sovereign()
    h = "schools and the university"
    v = float(fs.spend[h][0])
    gdp = float(fs.gdp[0])
    va = np.full((1, 13), gdp * 1.1 / 13)
    base = fiscal.step(cal, fs, cal.year + 1, va, 1.0)
    W0, W1 = {h: 0.5 * v}, {h: 0.6 * v}
    live = fiscal.step(cal, fs, cal.year + 1, va, 1.0, policy={"wages": W1, "wages_prev": W0}, gov_consumption=np.array([1e9]))
    g = float(base.spend[h][0]) / v                                       # the head's growth without wages (no G scaling in the base call)
    assert abs(float(live.spend[h][0]) - (0.6 * v + 0.5 * v * g)) < 1e-6
    floor = fiscal.step(cal, fs, cal.year + 1, va, 1.0, policy={"wages": {h: 2 * v}, "wages_prev": {h: 2 * v}, "nonwage_floor": 0.1})
    assert abs(float(floor.spend[h][0]) - (2 * v + 0.1 * v * g)) < 1e-6

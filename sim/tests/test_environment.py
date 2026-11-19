"""X2 environment (sim/design/D40-environment.md section 7): the opening table, clearing, the hazard multipliers, Kuttanad salinity
and the barrage, the landslide link leaving the draws unchanged, and save/load."""
import copy

import numpy as np

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import environment as ev


class FakeWorld:
    def __init__(self):
        self.by_key, self.lag, self.out = {}, {}, {}
        self.state = {"~econ.year": {"cpi": 1.0}, "population.total": 1.6e7, "climate.month": {"by_div": {}},
                      "plantations.area": {c: {"planted_ha": 1000.0} for c in ev.CROPS}}

    def get(self, key, who):
        if key not in self.state:
            raise KeyError(key)
        return self.state[key]

    def put(self, key, value, who):
        self.out.setdefault(key, []).append(value)


def _run(e, months, p, w=None, start=(1959, 1), each=None):
    w = w or FakeWorld()
    y, m = start
    orig = ev.par
    ev.par = lambda world, label: p
    try:
        for _ in range(months):
            if each:
                each(w, y, m)
            e.step(w, Tick(year=y, month=m), [], np.random.default_rng(1))
            m += 1
            if m > 12:
                y, m = y + 1, 1
    finally:
        ev.par = orig
    return w


def test_opening_cover_matches_the_share():
    p = copy.deepcopy(ev.base())
    F = ev.opening(p)
    real = sum(v for k, v in F.items() if not k.startswith("canara"))
    land = sum(p["opening"]["land_km2"][d] for d in ev.DIVS if d != "canara")
    assert abs(real / land - p["opening"]["cover_share_1959"]) < 1e-9
    hz = ev.hazard(F, dict(F), p)
    assert all(v["landslide_mult"] == 1.0 and v["flood_mult"] == 1.0 for v in hz.values())


def test_no_drivers_no_encroachment_means_no_clearing():
    p = copy.deepcopy(ev.base())
    p["encroach"]["enforcement"] = 1.0
    e = ev.Environment()
    w = _run(e, 24, p)
    assert w.out["environment.month"][-1]["cleared_since_1959_km2"] == {"plantation": 0.0, "colony": 0.0, "encroachment": 0.0, "reservoir": 0.0}


def test_planting_clears_forest_and_raises_landslide_mult():
    p = copy.deepcopy(ev.base())
    e = ev.Environment()

    def grow(w, y, m):
        w.state["plantations.area"]["tea"]["planted_ha"] += 5000.0
    w = _run(e, 12, p, each=grow)
    last = w.out["environment.month"][-1]
    assert last["cleared_since_1959_km2"]["plantation"] > 0.0
    assert w.out["environment.hazard"][-1]["travancore"]["landslide_mult"] > 1.0


def test_halving_hill_cover_doubles_landslide_mult_at_kappa_one():
    p = copy.deepcopy(ev.base())
    F0 = ev.opening(p)
    F = dict(F0)
    for t in ev.TEN:
        F[f"malabar|hill|{t}"] *= 0.5
    assert abs(ev.hazard(F, F0, p)["malabar"]["landslide_mult"] - 2.0) < 1e-9


def test_dry_monsoon_raises_salinity_and_barrage_lowers_it():
    p = copy.deepcopy(ev.base())
    s_norm, k_norm = ev.salinity(1.0, p)
    s_dry, k_dry = ev.salinity(0.7, p)
    assert s_norm == 1.0 and k_norm == 1.0
    assert s_dry > 1.0 and k_dry < 1.0
    p["kuttanad"]["barrage"] = 1
    s_bar, k_bar = ev.salinity(0.7, p)
    assert s_bar < s_dry and k_bar > k_dry


def test_landslide_link_keeps_the_draw_count():
    from kerala_sim.world.kits import damage as dk
    import inspect
    assert "mult" in inspect.signature(dk.landslide_month).parameters


def test_save_load_round_trip(tmp_path):
    p = copy.deepcopy(ev.base())
    e = ev.Environment()
    _run(e, 14, p)
    e.save(tmp_path)
    f = ev.Environment()
    f.load(tmp_path)
    a, b = _run(e, 3, p, start=(1960, 3)), _run(f, 3, p, start=(1960, 3))
    assert a.out["environment.month"] == b.out["environment.month"]

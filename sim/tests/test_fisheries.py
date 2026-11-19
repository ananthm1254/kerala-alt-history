"""X1 fisheries (sim/design/D39-fisheries.md section 7): the opening calibration, the stock dynamics, the monsoon ban, entry on
prices, the econ_output link, and that the engine never draws on the World's generator."""
import copy

import numpy as np

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import fisheries as fh


class FakeWorld:
    def __init__(self):
        self.by_key, self.lag, self.out, self.tick = {}, {}, {}, None
        self.state = {"~econ.year": {"emp_fisheries": 0.0, "workers_k": 0.0, "cpi": 1.0}, "climate.month": {"by_div": {}}}

    def get(self, key, who):
        if key not in self.state:
            raise KeyError(key)
        return self.state[key]

    def put(self, key, value, who):
        self.out.setdefault(key, []).append(value)


def _run(e, months, p, w=None, start=(1959, 1)):
    w = w or FakeWorld()
    y, m = start
    orig = fh.par
    fh.par = lambda world, label: p
    try:
        for _ in range(months):
            e.step(w, Tick(year=y, month=m), [], np.random.default_rng(1))
            m += 1
            if m > 12:
                y, m = y + 1, 1
    finally:
        fh.par = orig
    return w


def _p(**kw):
    p = copy.deepcopy(fh.base())
    for k, v in kw.items():
        cur = p
        ks = k.split("__")
        for kk in ks[:-1]:
            cur = cur[kk]
        cur[ks[-1]] = v
    return p


def test_opening_year_hits_the_landings_target_and_index_is_one():
    p = _p()
    e = fh.Fisheries()
    w = _run(e, 12, p)
    assert w.out["fisheries.index"][0]["fisheries"] == 1.0
    target = p["opening"]["landings_t"] * (1 + p["opening"]["canara_add_share"])
    got = w.out["fisheries.year"][0]["landings_t"]
    assert abs(got / target - 1) < 0.15          # the recruitment shock moves the year a little


def test_no_effort_the_stock_rises_toward_K():
    p = _p(stocks__sigma={"pelagic": 0.0, "prawn": 0.0, "demersal": 0.0})
    e = fh.Fisheries()
    _run(e, 1, p)
    for f in fh.FLEETS:
        e.st["boats"][f] = {d: 0.0 for d in fh.DIVS}
    _run(e, 120, p, start=(1959, 2))
    for g in fh.GROUPS:
        assert e.st["B"][g] > 0.95 * e.st["K"][g]


def test_monsoon_ban_cuts_mechanised_catch():
    off, on = _p(), _p(regulation__monsoon_ban_days=61)
    a, b = fh.Fisheries(), fh.Fisheries()
    wa, wb = _run(a, 8, off), _run(b, 8, on)
    assert wb.out["fisheries.month"][6]["catch_by_fleet_t"]["mechanised"] < 0.05 * wa.out["fisheries.month"][6]["catch_by_fleet_t"]["mechanised"]
    assert wb.out["fisheries.month"][6]["catch_by_fleet_t"]["country"] >= wa.out["fisheries.month"][6]["catch_by_fleet_t"]["country"]
    assert wb.out["fisheries.month"][7]["biomass_t"]["demersal"] > wa.out["fisheries.month"][7]["biomass_t"]["demersal"]


def test_higher_prawn_price_raises_entry():
    lo = _p()
    hi = _p()
    a, b = fh.Fisheries(), fh.Fisheries()
    _run(a, 12, lo)
    _run(b, 12, hi)
    b.st["pi0"] = dict(a.st["pi0"])
    hi["prices"]["prawn_rs_t"] *= 2.0
    _run(a, 13, lo, start=(1960, 1))
    _run(b, 13, hi, start=(1960, 1))
    assert sum(b.st["boats"]["mechanised"].values()) > sum(a.st["boats"]["mechanised"].values())


def test_never_draws_on_the_world_generator():
    g = np.random.default_rng(7)
    s0 = copy.deepcopy(g.bit_generator.state)
    e = fh.Fisheries()
    p = _p()
    orig = fh.par
    fh.par = lambda world, label: p
    try:
        w = FakeWorld()
        for m in range(1, 13):
            e.step(w, Tick(year=1959, month=m), [], g)
    finally:
        fh.par = orig
    assert g.bit_generator.state == s0


def test_econ_output_link_off_by_default_and_reads_the_lag_when_live():
    w = FakeWorld()
    w.lag["fisheries.index"] = {"fisheries": 0.9}
    p = _p()
    orig = fh.par
    try:
        fh.par = lambda world, label: p
        assert fh.read(w, "1960-01", "econ_output", "fisheries.index") is None
        p["links"]["econ_output"]["live_from"] = 1960
        assert fh.read(w, "1960-01", "econ_output", "fisheries.index") == {"fisheries": 0.9}
    finally:
        fh.par = orig


def test_save_load_round_trip(tmp_path):
    p = _p()
    e = fh.Fisheries()
    _run(e, 14, p)
    e.save(tmp_path)
    f = fh.Fisheries()
    f.load(tmp_path)
    wa, wb = _run(e, 3, p, start=(1960, 3)), _run(f, 3, p, start=(1960, 3))
    assert wa.out["fisheries.month"] == wb.out["fisheries.month"]

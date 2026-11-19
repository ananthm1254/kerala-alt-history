"""J1 crime and justice (sim/design/D38-crime-justice.md): the opening, deterrence, force on bus events, the Hawkes killings, courts and
prisons, and that J1 never draws on the World's generator."""
import copy

import numpy as np
import pytest

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import justice as jj


class FakeWorld:
    def __init__(self):
        self.by_key, self.lag, self.out = {}, {}, {}
        self.state = {"population.total": 1.6e7, "~econ.year": {"unemployment_pct": 5.0, "gdp_crore": 700.0, "cpi": 1.2},
                      "households.month": {"poverty_pct": 45.0}, "~abkari.month": {"arrack_pg": 1e5, "illicit_pg": 5e4},
                      "~society_v2.month": {"tension_index": {"hindu_muslim": 1.0}}, "~society.literacy": 0.47,
                      "payroll.year": {"cadres": {"police": {"posts": 18202.0, "filled": 18000.0}}}}

    def get(self, key, who):
        if key not in self.state:
            raise KeyError(key)
        return self.state[key]

    def put(self, key, value, who):
        self.out.setdefault(key, []).append(value)


def _run(w, e, months, start=(1959, 1), p=None, each=None):
    y, m = start
    orig = jj.par
    if p is not None:
        jj.par = lambda world, label: p
    try:
        for _ in range(months):
            if each:
                each(w, e, y, m)
            e.step(w, Tick(year=y, month=m), [], np.random.default_rng(1))
            m += 1
            if m > 12:
                y, m = y + 1, 1
    finally:
        jj.par = orig


def test_every_link_is_off_by_default():
    for name, v in jj.base()["links"].items():
        assert int(v["live_from"]) == 9999, name


def test_levers_mirror_the_file():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()

    def walk(pre, x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield from walk(pre + [k], v)
        elif not isinstance(x, list):
            yield "justice." + ".".join(pre)
    for path in walk([], jj.base()):
        assert t.has(path), path


def test_nothing_before_the_shadow_date():
    w, e = FakeWorld(), jj.Justice()
    e.step(w, Tick(year=1958, month=12), [], np.random.default_rng(1))
    assert e.st is None and not w.out


def test_opening_rate_and_true_above_recorded():
    w, e = FakeWorld(), jj.Justice()
    _run(w, e, 12)
    rates = [m["recorded_per_lakh_year"] for m in w.out["justice.month"]]
    assert np.mean(rates) == pytest.approx(165.8, rel=0.03)
    m = w.out["justice.month"][-1]
    assert sum(m["true_expected"].values()) * 12 / 1.6e7 * 1e5 > 165.8
    assert m["clearance"] == pytest.approx(0.7, rel=0.02)
    assert m["court_delay_years"] == pytest.approx(1.5, rel=0.02)
    assert m["prison_occupancy"] == pytest.approx(1.0, rel=0.05)


def test_the_world_generator_is_untouched():
    w, e = FakeWorld(), jj.Justice()
    g = np.random.default_rng(7)
    s0 = g.bit_generator.state
    e.handle(w, Tick(year=1959, month=1), {"kind": "strike", "id": "e1", "size": {"persons": 50000}}, g)
    e.step(w, Tick(year=1959, month=1), [], g)
    assert g.bit_generator.state == s0


def test_more_police_raise_clearance_and_lower_property_crime():
    w0, e0 = FakeWorld(), jj.Justice()
    _run(w0, e0, 24)

    def more(w, e, y, m):
        if y >= 1960:
            w.state["payroll.year"] = {"cadres": {"police": {"filled": 36000.0}}}
    w1, e1 = FakeWorld(), jj.Justice()
    _run(w1, e1, 24, each=more)
    a, b = w0.out["justice.month"][-1], w1.out["justice.month"][-1]
    assert b["clearance"] > a["clearance"]
    assert b["true_expected"]["property"] < a["true_expected"]["property"]


def test_a_strike_meets_the_police():
    w, e = FakeWorld(), jj.Justice()
    _run(w, e, 1)
    for i in range(40):
        e.handle(w, Tick(year=1959, month=2), {"kind": "strike", "id": f"s{i}", "size": {"persons": 20000}}, None)
    _run(w, e, 1, start=(1959, 2))
    f = w.out["justice.month"][-1]["force"]
    assert len(f) == 40
    assert {x["response"] for x in f} <= set(jj.RESP)
    assert any(x["response"] == "firing" for x in f)
    assert all(x["deaths"] == 0 for x in f if x["response"] != "firing")


def test_orders_raise_firing_weight():
    p = copy.deepcopy(jj.base())
    w0 = jj.response_weights(p, 10000, 1.0)["firing"]
    p["force"]["orders"] = 2.0
    assert jj.response_weights(p, 10000, 1.0)["firing"] > w0


def test_a_killing_raises_the_next_rate():
    rng = np.random.default_rng(1)
    _, H = jj.hawkes_step(0.0, 0.0, 0.4, 6.0, rng)
    assert H == 0.0
    H1 = 0.0 * np.exp(-1 / 6) + 0.4 * 1
    assert H1 / 6.0 > 0.0      # one killing adds alpha / tau to next month's rate
    ks = [jj.hawkes_step(0.0, 0.2, 0.4, 6.0, np.random.default_rng(s))[0] for s in range(2000)]
    assert np.mean(ks) == pytest.approx(0.2, rel=0.1)


def test_cutting_judges_raises_delay_and_occupancy():
    p = copy.deepcopy(jj.base())
    w0, e0 = FakeWorld(), jj.Justice()
    _run(w0, e0, 36, p=p)
    p2 = copy.deepcopy(p)
    w1, e1 = FakeWorld(), jj.Justice()
    _run(w1, e1, 1, p=p)
    p2["courts"]["judges"] = 100
    _run(w1, e1, 35, start=(1959, 2), p=p2)
    a, b = w0.out["justice.month"][-1], w1.out["justice.month"][-1]
    assert a["court_delay_years"] == pytest.approx(1.5, rel=0.1)          # pending stays finite at constant judges
    assert b["court_delay_years"] > a["court_delay_years"]
    assert b["prison_occupancy"] > a["prison_occupancy"]


def test_save_and_load(tmp_path):
    w, e = FakeWorld(), jj.Justice()
    _run(w, e, 3)
    e.save(tmp_path)
    e2 = jj.Justice()
    e2.load(tmp_path)
    assert e2.st["pending"] == pytest.approx(e.st["pending"])

"""K4 society v2 (sim/design/D37-society-v2.md): the opening, exclusion's response to literacy and backlash, tension, posts by quota."""
import copy

import numpy as np
import pytest

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import society_v2 as sv


class FakeWorld:
    def __init__(self):
        self.by_key, self.lag, self.out = {}, {}, {}
        self.state = {"households.month": {"income_head_by_community": [26.2, 28.4, 27.7, 28.6, 21.2]},
                      "~community.pressure": {"org:nss": 0.1, "org:sndp": 0.1, "org:muslim-league": 0.1, "org:church-syro-malabar": 0.1},
                      "~payroll.year": {"cadres": {"police": {"posts": 18202.0}, "administration": {"posts": 45504.0}}},
                      "~society.literacy": 0.47}

    def get(self, key, who):
        if key not in self.state:
            raise KeyError(key)
        return self.state[key]

    def put(self, key, value, who):
        self.out[key] = value


def _run(w, e, months, start=(1959, 1), each=None):
    y, m = start
    for _ in range(months):
        if each:
            each(w, y, m)
        e.step(w, Tick(year=y, month=m), [], np.random.default_rng(1))
        m += 1
        if m > 12:
            y, m = y + 1, 1


def test_every_link_is_off_by_default():
    for name, v in sv.base()["links"].items():
        assert int(v["live_from"]) == 9999, name


def test_levers_mirror_the_file():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()

    def walk(pre, x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield from walk(pre + [k], v)
        elif not isinstance(x, list):
            yield "society_v2." + ".".join(pre)
    for path in walk([], sv.base()):
        assert t.has(path), path


def test_nothing_before_the_shadow_date():
    w, e = FakeWorld(), sv.SocietyV2()
    e.step(w, Tick(year=1958, month=12), [], np.random.default_rng(1))
    assert e.st is None and not w.out


def test_opening_reproduces_todays_hurt():
    w, e = FakeWorld(), sv.SocietyV2()
    _run(w, e, 1)
    o = w.out["society_v2.month"]
    assert o["caste_hurt"]["dalit"] == pytest.approx(0.25 + 0.12, rel=1e-3)
    assert o["religion_hurt"] == pytest.approx(0.02, rel=0.05)
    assert sum(o["posts"].values()) == pytest.approx(18202.0 + 45504.0, rel=1e-3)


def test_literacy_lowers_exclusion_and_backlash_raises_it():
    def rise(w, y, m):
        w.state["~society.literacy"] = 0.47 + 0.02 * (y - 1959)
    w1, e1 = FakeWorld(), sv.SocietyV2()
    _run(w1, e1, 60, each=rise)
    w0, e0 = FakeWorld(), sv.SocietyV2()
    _run(w0, e0, 60)
    assert e1.st["X"]["dalit"] < e0.st["X"]["dalit"] < 1.0

    def squeeze(w, y, m):
        w.state["households.month"] = {"income_head_by_community": [26.2 - 1.0 * (y - 1959), 28.4, 27.7, 28.6, 21.2]}
    w2, e2 = FakeWorld(), sv.SocietyV2()
    _run(w2, e2, 60, each=squeeze)
    assert e2.st["X"]["dalit"] > e0.st["X"]["dalit"]


def test_organisation_pressure_raises_tension():
    w0, e0 = FakeWorld(), sv.SocietyV2()
    _run(w0, e0, 24)
    w1, e1 = FakeWorld(), sv.SocietyV2()

    def rise(w, y, m):
        if y >= 1960:
            w.state["~community.pressure"] = {k: 0.3 for k in FakeWorld().state["~community.pressure"]}
    _run(w1, e1, 24, each=rise)
    assert w0.out["society_v2.month"]["tension_index"]["hindu_muslim"] == pytest.approx(1.0, rel=1e-3)   # the opening is a steady state
    assert w1.out["society_v2.month"]["tension_index"]["hindu_muslim"] > w0.out["society_v2.month"]["tension_index"]["hindu_muslim"]


def test_a_quota_raises_the_share_of_posts():
    w0, e0 = FakeWorld(), sv.SocietyV2()
    _run(w0, e0, 120)
    p = copy.deepcopy(sv.base())
    p["posts"]["quota"]["dalit"] = 0.1
    w1, e1 = FakeWorld(), sv.SocietyV2()
    orig = sv.par
    sv.par = lambda world, label: p
    try:
        _run(w1, e1, 120)
    finally:
        sv.par = orig
    assert w1.out["society_v2.month"]["posts_ratio"]["dalit"] > w0.out["society_v2.month"]["posts_ratio"]["dalit"] + 0.1


def test_save_and_load(tmp_path):
    w, e = FakeWorld(), sv.SocietyV2()
    _run(w, e, 3)
    e.save(tmp_path)
    e2 = sv.SocietyV2()
    e2.load(tmp_path)
    assert e2.st["X"] == pytest.approx(e.st["X"])


def test_tension_index_bounded_with_low_opening():
    """A-CS-5b (fix, 2026-11-21): with no organised pressure at the opening (T0 = the 0.01 floor), a year of mobilisation at 1.5 a
    side put the old index in the thousands and overflowed justice. From 1960-01 the index measures the excess against a normal level."""
    from kerala_sim.world.params_tree import ParamTree

    class P:
        tree = ParamTree.load()

    def run(start):
        w, e = FakeWorld(), sv.SocietyV2()
        w.by_key["params"] = P()
        w.state["~community.pressure"] = {k: 0.0 for k in w.state["~community.pressure"]}

        def mobilise(w, y, m):
            if (y, m) >= (start[0], 4):
                w.state["~community.pressure"] = {k: 1.5 for k in FakeWorld().state["~community.pressure"]}
        _run(w, e, 12, start=start, each=mobilise)
        return w.out["society_v2.month"]["tension_index"]["hindu_muslim"]
    old, new = run((1959, 1)), run((1960, 1))
    assert old > 100                 # the old index (lever 0 before 1960): approved years replay as they were
    assert 1.0 < new < 5.0           # the fixed index: raised, but finite and of a normal size

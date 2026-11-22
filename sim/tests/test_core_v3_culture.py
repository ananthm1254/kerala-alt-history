"""Culture industries core (collab/core-v3/ROUND3-ENGINES.md section 4, V3-71): indicators only, events without names."""
from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state


def lv():
    v = Levers.load()
    v.set("culture.on", 1, "1961-12")
    return v


def lv_off(*keys):
    """V3-77: the round-3 cores are on by default; the off path is set explicitly."""
    v = Levers.load()
    for k in keys:
        v.set(k, 0, "1961-12")
    return v


def test_indicators_only():
    a, b = build(levers=lv_off("culture.on"), state=load_state()), build(levers=lv(), state=load_state())
    a.run(24)
    b.run(24)
    assert all(x["gdp"] == y["gdp"] and x["cpi"] == y["cpi"] for x, y in zip(a.history, b.history))
    assert "culture" not in a.m and "culture" in b.m


def test_starts_at_the_base():
    sim = build(levers=lv(), state=load_state())
    sim.step()
    c, base = sim.m["culture"], sim.L("culture.base")
    assert abs(c["halls"] / base["halls"] - 1.0) < 0.01 and abs(c["press_idx"] - 1.0) < 0.01
    assert abs(c["films_month"] * 12.0 / base["films_year"] - 1.0) < 0.05


def test_events_keyed_and_unnamed():
    ev = []
    for _ in range(2):
        sim = build(levers=lv(), state=load_state(), shocks=True)
        sim.run(36)
        ev.append([(e["label"], e["type"]) for e in sim.culture.events])
        assert all(e["name"] is None for e in sim.culture.events)
    assert ev[0] == ev[1]

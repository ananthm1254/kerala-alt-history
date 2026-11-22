"""V3-205: the sport reporter."""
from kerala_sim.core_v3.tick import build


def games_run(shocks=False, n=9):
    s = build(shocks=shocks)
    out = []
    for _ in range(n):
        s.step()
        out += [(s.state.label, r["games"], r["sport"], r["placing"], r["medals"]) for r in s.m["sport"]["results"]]
    return s, out


def test_off_publishes_nothing_and_applies_nothing():
    a, b = build(), build()
    b.levers.set("sport.on", 0, "1961-12")
    a.run(2); b.run(2)
    assert "sport" in a.m and "sport" not in b.m and a.m["gdp"] == b.m["gdp"]


def test_asian_games_1962_expected_placings_and_keyed_draws():
    s, out = games_run()
    asian = [r for r in out if r[1] == "asian_games" and r[0] == "1962-08"]
    assert {r[2] for r in asian} == {"athletics", "hockey", "swimming"}                 # football has no entrants in the kernel's lever
    assert all(1.0 <= r[3] <= 16.0 for r in asian)
    assert abs(s.m["sport"]["talent_rel"]["athletics"] - 1.0) < 0.05                    # talent starts at its cutover value (the kernel's January step)
    _, o2 = games_run(shocks=True)
    _, o3 = games_run(shocks=True)
    assert o2 == o3 and all(r[4] == int(r[4]) for r in o2)                              # draws are keyed, whole medals

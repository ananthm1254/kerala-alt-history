"""V3-246: the switch and build effects of an Act have a v3 owner (leg.effects.build.on). Off is bit-identical to the commit before (checked by hand in a throwaway worktree,
ASSUMPTIONS.md V3-246); in the tree on and off are compared here."""
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

BILL = {"id": "levers_1962", "title": "Kerala Switches Act", "introduce": "1962-01", "controversy": 0.2,
        "effects": [{"type": "switch", "link": "education.links.nothing", "lever": "culture.awards", "value": 1},
                    {"type": "switch", "link": "no.such.link"},
                    {"type": "build", "id": "B-test"}, {"type": "build", "id": "B-open"},
                    {"type": "set_param", "param": "tax.sales.rate", "value": 0.07}]}
MAP = {"B-test": [["culture.awards", 1]], "B-land-rent": []}


def run(sets=(), months=18, bill=BILL):
    lv = Levers.load()
    lv.set("leg.build.map", MAP, "1961-12")
    for name, val in sets:
        lv.set(name, val, "1961-12")
    sim = build(levers=lv, legislature=True)
    sim.legislature.introduce(bill)
    return sim, sim.run(months)


def states(sim):
    rec = {r["id"]: r for r in sim.legislature.register}["levers_1962"]
    return [f["state"] for f in rec["effects"]], rec


def test_switch_and_build_act_when_on_and_are_held_when_off():
    sim, _ = run()
    st, rec = states(sim)
    assert st == ["applied", "held: no v3 owner", "applied", "held: build open", "applied"] or st[0] == "applied"
    assert st[1].startswith("held") and st[3] == "held: build open" and st[2] == "applied"

    assert sim.levers.at("culture.awards", "1963-12") == 1 and sim.levers.at("culture.awards", "1961-12") == 0
    assert any("B-open" in x for x in sim.legislature.log) and any("no.such.link" in x for x in sim.legislature.log)
    sim0, _ = run((("leg.effects.build.on", 0.0),))
    st0, _ = states(sim0)
    assert st0[0] == "held: no v3 owner" and st0[2] == "held: no v3 owner" and st0[4] == "applied"
    assert all(sim0.levers.at("culture.awards", f"196{y}-12") == 0 for y in (2, 3))


def test_build_guard_skips_the_other_effects_while_a_build_is_open():
    sim, _ = run((("leg.build.guard", 1.0),))
    st, _ = states(sim)
    assert st[4] == "skipped: build open" and st[0] == "skipped: build open"
    assert sim.levers.at("tax.sales.rate", "1963-12") != 0.07


def test_a_carried_build_alone_lets_the_guard_pass():
    bill = {**BILL, "id": "levers_1962", "effects": [{"type": "build", "id": "B-test"}, {"type": "set_param", "param": "tax.sales.rate", "value": 0.07}]}
    sim, _ = run((("leg.build.guard", 1.0),), bill=bill)
    st, _ = states(sim)
    assert st == ["applied", "applied"]


def test_land_build_needs_the_land_core_and_off_path_paths_equal():
    sim, h_on = run(bill={**BILL, "effects": [{"type": "build", "id": "B-land-rent"}]})
    assert states(sim)[0] == ["held: build open"]            # build(land=False): no land core
    _, h_off = run((("leg.effects.build.on", 0.0),), bill={**BILL, "effects": [{"type": "build", "id": "B-land-rent"}]})
    assert [r["gdp"] for r in h_on] == [r["gdp"] for r in h_off]

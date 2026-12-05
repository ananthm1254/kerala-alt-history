"""1962 politics-and-tools builds (V3-320 on): P6 the tools and skills' v3 branches; P1-P5 added below as each is built."""
import subprocess
import numpy as np
import sys
from pathlib import Path

from kerala_sim.core_v3 import year

ROOT = Path(__file__).resolve().parents[2]


def test_p6_year_puts_the_rust_module_on_the_path():
    pm = ROOT / "rust" / "kerala_econ" / "target" / "pymodule"
    assert year._PYMODULE == pm
    if pm.is_dir():
        assert str(pm) in sys.path


def test_p6_year_status_reads_v3_run_names():
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "year_status.py"), "1962"], capture_output=True, text=True, encoding="utf-8").stdout
    assert "v3-1962-01_1962-12-steer-s1962" in out
    assert "world-1962-01" not in out
    out61 = subprocess.run([sys.executable, str(ROOT / "tools" / "year_status.py"), "1961"], capture_output=True, text=True, encoding="utf-8").stdout
    assert "world-1961-01_1961-12-steer-s1961" in out61


def test_p6_year_annual_steer_run_names_switch_at_1962():
    sys.path.insert(0, str(ROOT / "tools"))
    import year_annual
    assert year_annual.steer_run(1962).startswith("v3-1962")
    assert year_annual.steer_run(1961).startswith("world-1961")


# ---------------------------------------------------------------- P1 (V3-321): vacancies, by-elections, vacant portfolios, the January roll
import pytest  # noqa: E402


@pytest.fixture(scope="module")
def p1():
    on, _ = year.start_sim(1962)
    pre = (on.legislature.leg.house.size(), float(on.politics.pw.E.W.sum()))
    on.step()
    jan = (float(on.politics.pw.E.W.sum()), [t for t in on.legislature.log if t.startswith("1962-01")])
    for _ in range(6):
        on.step()                                                          # to 1962-07
    off, _ = year.start_sim(1962)
    for lv in ("politics.byelection.on", "politics.rolls.on", "leg.vacancy.on"):
        off.levers.set(lv, 0, "1962-01")
    off.step()
    return {"on": on, "off": off, "pre": pre, "jan": jan}


def test_p1_dead_member_vacates_and_the_by_election_is_held_six_months_on(p1):
    on = p1["on"]
    assert any("Vamanapuram falls vacant" in t for t in p1["jan"][1])
    done = on.state.hist["vacancies"]["done"]
    assert len(done) == 1 and done[0]["seat"] == "Vamanapuram" and done[0]["held"] == "1962-07"
    assert on.state.label == "1962-07"
    pw = on.politics.pw
    assert pw.members["Vamanapuram"]["pid"] != done[0]["pid"]
    house = on.legislature.leg.house
    assert house.size() == 160 and not any(m.dead for m in house.members)           # the seat is filled again
    assert p1["pre"][0] == 159


def test_p1_lever_off_leaves_the_dead_member_seated(p1):
    off = p1["off"]
    assert "vacancies" not in off.state.hist
    assert off.politics.pw.members["Vamanapuram"]["pid"] == "P01375"


def test_p1_january_roll_moves_the_electorate(p1):
    assert p1["jan"][0] != p1["pre"][1]
    assert abs(float(p1["off"].politics.pw.E.W.sum()) - p1["pre"][1]) < 1e-6        # off: frozen


def test_p1_a_dead_minister_is_replaced_by_the_appointment_rule():
    sim, _ = year.start_sim(1962)
    house = sim.legislature.leg.house
    fin = next(m for m in house.members if m.minister == "Finance")
    sim.politics.pw.reg.loc[sim.politics.pw.reg.pid == fin.pid, "status"] = "died 1962"
    sim.step()
    holders = [m for m in house.members if m.minister == "Finance"]
    assert len(holders) == 1 and holders[0].pid != fin.pid and not holders[0].dead
    assert holders[0].party in house.gov
    assert any("has died" in t and "Finance" in t for t in sim.legislature.log)


# ---------------------------------------------------------------- P2 (V3-322): the 1962 Senate renewal, no person in two seats
def test_p2_senate_renewal_1962_seats_no_one_twice():
    sim, _ = year.start_sim(1962)
    before = [m.get("pid") for m in sim.legislature.leg.senate["members"]]
    assert len(before) - len(set(before)) == 4                                   # the 1959 duplicates, at the cut
    for _ in range(3):
        sim.step()                                                           # to 1962-03
    sen = sim.legislature.leg.senate["members"]
    pids = [m["pid"] for m in sen]
    assert len(sen) == 50 and len(pids) == len(set(pids))
    assert sum(1 for m in sen if m["term_end"] == "1968-03") == 25 and not any(m["term_end"] == "1962-03" for m in sen)
    assert sim.state.hist["senate_renewals"][0]["duplicates"] == 0
    assert len(sim.legislature.leg.house.council) == 50


def test_p2_lever_off_keeps_the_senate():
    sim, _ = year.start_sim(1962)
    sim.levers.set("leg.senate.renew.on", 0, "1962-01")
    for _ in range(3):
        sim.step()
    assert sum(1 for m in sim.legislature.leg.senate["members"] if m["term_end"] == "1962-03") == 25


# ---------------------------------------------------------------- P3 (V3-323): constitutional amendments by two thirds
def _amend_sim(on=True):
    sim, _ = year.start_sim(1962)
    if not on:
        sim.levers.set("leg.const.two_thirds", 0, "1962-01")
    for c in (0.1, 0.6):
        sim.legislature.introduce({"id": f"amend{int(c * 10)}", "title": "Constitution (Amendment)", "introduce": "1962-01", "kind": "constitutional", "controversy": c, "tags": ["constitution"]})
    sim.step()
    return sim


def test_p3_two_thirds_consensus_bill_carries_and_a_contested_one_fails():
    import numpy as np
    sim = _amend_sim()
    leg = sim.legislature.leg
    assert leg.v3_rules["two_thirds"]
    lo, hi = leg.bills["v3-amend1"], leg.bills["v3-amend6"]
    d1 = leg._constitutional_division(lo, "1962-03-01", np.random.default_rng(1))
    assert d1["need"] == 107 and d1["ayes"] >= 107 and d1["carried"] and d1["abstentions"] == 0     # the opposition's ayes, not abstentions
    d2 = leg._constitutional_division(hi, "1962-03-01", np.random.default_rng(1))
    assert d2["ayes"] < 107 and d2["ayes"] > d2["noes"] and not d2["carried"]                     # a bare majority is not enough


def test_p3_lever_off_is_the_ordinary_path():
    sim = _amend_sim(on=False)
    leg = sim.legislature.leg
    assert not hasattr(leg, "v3_rules") and not leg._const(leg.bills["v3-amend6"])


# ---------------------------------------------------------------- P4 (V3-324): the reserved seats' lapse
def test_p4_reserved_seats_follow_the_lever():
    from kerala_sim.core_v3 import elections_v3 as ev
    sim, _ = year.start_sim(1962)
    pw = sim.politics.pw
    n0 = int((pw.E.seats.reserved == "SC").sum())
    assert n0 == 14                                                              # the 1955 Act's fourteen
    assert float(sim.L("politics.reserved.until")) == 197109                    # Act 7 of 1961: to 25 September 1971
    assert ev.reserved_lapse(sim, pw) and int((pw.E.seats.reserved == "SC").sum()) == n0
    sim.levers.set("politics.reserved.until", 196109, "1961-12")                # the lapse with no renewal
    assert not ev.reserved_lapse(sim, pw) and int((pw.E.seats.reserved == "SC").sum()) == 0
    sim.levers.set("politics.reserved.until", 197109, "1961-12")                # a later renewal puts them back
    assert ev.reserved_lapse(sim, pw) and int((pw.E.seats.reserved == "SC").sum()) == n0
    sim.state.label = "1971-10"                                                  # past the renewed term
    assert not ev.reserved_lapse(sim, pw) and int((pw.E.seats.reserved == "SC").sum()) == 0
    assert float(sim.levers.at("politics.reserved.until", "1960-06")) == 196109   # before the Act: the Constitution's own date


# ---------------------------------------------------------------- P5 (V3-325): the land feed
def _land_sim(feed: bool, months=3):
    sim, _ = year.start_sim(1962)
    if not feed:
        sim.levers.set("land.feed.on", 0, "1962-01")
    for _ in range(months):
        sim.step()
    return sim


def test_p5_land_moves_households_between_classes_and_conserves_persons():
    on, off = _land_sim(True), _land_sim(False)
    mv = on.state.hist.get("land_moved")
    assert mv and sum(mv.values()) > 0                                          # the land flows moved households
    assert "land_moved" not in off.state.hist and "land_grievance" not in off.state.hist
    po, pf = on.state.cells.persons, off.state.cells.persons
    assert abs(float(po.sum()) - float(pf.sum())) < 1e-6 * float(pf.sum())      # nobody created: only the class mix differs
    assert not np.allclose(on.state.cells.cs, off.state.cells.cs)
    cs = np.asarray(on.state.cells.cs)
    assert cs.min() >= -1e-12 and np.allclose(cs.sum(axis=-1), 1.0)


def test_p5_land_grievance_reaches_politics():
    on = _land_sim(True)
    g = on.state.hist["land_grievance"]
    assert g.shape == (5, 5, 6) and g.max() > 0
    off = _land_sim(False)
    assert abs(on.politics.pw.griev["land"] - off.politics.pw.griev["land"]).max() > 0

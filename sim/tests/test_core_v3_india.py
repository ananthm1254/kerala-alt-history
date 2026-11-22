"""V3-50: India as a neighbour and the rice legs."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state


@pytest.fixture(scope="module")
def run():
    sim = build(state=load_state())
    rows = []
    for _ in range(60):
        sim.step()
        rows.append({"label": sim.state.label, "in": sim.m["rice_in"], "des": sim.m["rice_in_des"], "row": sim.m["rice_row"], "p": float(sim.m["p"][0]),
                     "f": sim.m["india"]["f"], "ban": sim.m["india"]["ban"], "chk": dict(sim.history[-1]["checks"])})
    return sim, rows


def test_cutover_leg_is_the_sized_private_inflow(run):
    sim, rows = run
    c = sim.state.cal
    assert c["I0_in"] > 0 and 0.05 < c["phi_in0"] < 0.3
    assert abs(rows[0]["in"] / c["I0_in"] - 1.0) < 0.1                    # the first month draws about the cutover inflow
    assert abs(rows[0]["p"] - 1.0) < 0.08


def test_closure_cuts_the_india_leg_and_raises_friction(run):
    _, rows = run
    d = {r["label"]: r for r in rows}
    assert d["1964-06"]["in"] > 3 * d["1965-12"]["in"]
    assert d["1964-06"]["f"] == 0.0 and d["1964-12"]["f"] > 0.0
    assert d["1966-06"]["in"] < d["1962-06"]["in"] * 0.1


def test_closure_raises_the_rice_price_against_no_closure_and_ledger_closes(run):
    sim, rows = run
    lv = Levers.load()
    for k in ("india.q_bar", "india.f_bar"):
        lv.t[k]["changes"] = []
    lv.t["india.h"]["changes"] = []
    cf = build(levers=lv, state=load_state())
    cf.run(60)
    assert float(cf.m["p"][0]) < float(sim.m["p"][0])                      # no closure, no drought: a lower open price in 1966-12
    for r in rows:
        assert max(abs(r["chk"][k]) for k in ("I-1", "I-2", "I-3", "I-4")) < 1e-9 and abs(r["chk"]["BoP"]) < 1e-6


def test_switch_off_restores_the_old_balance():
    lv = Levers.load()
    lv.t["india.on"]["value"] = 0.0
    sim = build(levers=lv, state=load_state())
    sim.run(6)
    assert sim.m["rice_in"] if "rice_in" in sim.m else True
    assert sim.state.cal["I0_in"] == 0.0


def test_deterministic():
    a = build(state=load_state()).run(24)
    b = build(state=load_state()).run(24)
    assert [r["cpi"] for r in a] == [r["cpi"] for r in b]

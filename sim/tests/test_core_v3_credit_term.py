"""V3-269 (growth build B2, Neon F rank 2): term credit for investment above own funds (households._kaleckian -> capital_core.term ->
finance._credit), the DFI window and the directed-credit weights."""
import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def _sim(sets):
    lv = Levers.load()
    for k, v in sets.items():
        t = lv.t[k]; t["changes"] = []; t["value"] = v
    return build(seed=1962, levers=lv)


def test_off_path_has_no_term_credit():
    sim = _sim({"credit.term.on": 0})
    for _ in range(6):
        sim.step()
    assert "term_avail" not in sim.state.hist and sim.m.get("I_term", 0.0) == 0.0


def test_finance_does_not_bind_in_1962_and_the_room_is_posted():
    sim = _sim({})
    binds = []
    for _ in range(12):
        sim.step(); binds.append(bool(sim.m.get("credit_term", {}).get("bind", False)))
    assert not any(binds)                                      # at 1961 levers the banks' room is never short in 1962
    assert sim.state.hist["term_avail"] > 0.0


def test_the_dfi_window_and_slr_move_the_room():
    rooms = {}
    for name, sets in (("base", {}), ("dfi", {"credit.dfi.lakh_pa": 600.0}), ("phi", {"credit.term.phi": 0.05})):
        sim = _sim(sets)
        for _ in range(3):
            sim.step()
        rooms[name] = sim.state.hist["term_avail"]
    assert abs(rooms["dfi"] - rooms["base"] - 50.0) < 1e-6
    assert rooms["phi"] < rooms["base"]          # bank.slr 0.35 does not bind: Lcar is below Lliq at the cutover (report T-0146)


def test_term_allocation_rations_by_directed_weight():
    sim = _sim({})
    sim.step()
    h = sim.state.hist
    h["term_avail"] = 10.0
    sim.m.pop("cap_w", None)
    got = sim.capital.term(sim, 1000.0)
    assert abs(got - 10.0) < 1e-9
    dL = h["term_dL"]
    w = np.asarray(sim.L("bank.directed"), float).copy()
    sim.levers.t["bank.directed"]["changes"] = []
    w[7] = 3.0; sim.levers.t["bank.directed"]["value"] = list(w)
    got2 = sim.capital.term(sim, 1000.0)
    assert h["term_dL"][7] > dL[7] and abs(got2 - 10.0) < 1e-9

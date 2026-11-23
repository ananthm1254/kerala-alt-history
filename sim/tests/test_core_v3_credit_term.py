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
    assert not any(binds[1:])                                  # at 1961 levers the banks' room is never short in 1962 (month 1 has no posted room yet; V3-281 asks a small debt share from it)
    assert sim.state.hist["term_avail"] > 0.0


def test_the_dfi_window_and_slr_move_the_room():
    rooms = {}
    for name, sets in (("base", {}), ("dfi", {"credit.dfi.lakh_pa": 600.0, "credit.dfi.crowd.on": 0}), ("phi", {"credit.term.phi": 0.05})):
        sim = _sim(sets)
        for _ in range(3):
            sim.step()
        rooms[name] = sim.state.hist["term_avail"]
    assert abs(rooms["dfi"] - rooms["base"] - 50.0) < 1e-6
    assert rooms["phi"] < rooms["base"]          # the room alone: with credit.dfi.crowd.on (V3-279) the window is also drawn on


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

def test_dfi_lending_raises_investment_and_capital():
    """V3-279 (Neon G4): DFI loans are drawn on and bring promoters' equity: more term credit, investment and capital after 24 months."""
    out = {}
    for name, sets in (("base", {}), ("dfi", {"credit.dfi.lakh_pa": 500.0})):
        sim = _sim(sets)
        it = 0.0
        for _ in range(24):
            sim.step(); it += sim.m.get("I_term", 0.0)
        out[name] = (it, float(np.sum(sim.state.hist["K"])), float(np.sum(sim.state.hist.get("L_term", 0.0))))
    assert out["dfi"][0] > out["base"][0] + 0.8 * 500.0 * 2          # most of two years' window is lent
    assert out["dfi"][1] > out["base"][1] and out["dfi"][2] > out["base"][2]


def test_rbi1960_limit_is_liquidity_or_the_cd_norm():
    """V3-279 (Neon G3): with credit.rbi1960.on the limit is min(liquidity net of the cash buffer, cdr_max x deposits); a tight CD norm binds."""
    sim = _sim({})
    sim.step()
    c = sim.m["credit"]
    assert c["Lmax"] == min(c["Lliq"], sim.m["Lcdr"]) and c["Lmax"] != c["Lcar"]
    tight = _sim({"bank.cdr_max": 0.30})
    for _ in range(6):
        tight.step()
    assert tight.m["credit"]["Lmax"] < tight.m["credit"]["Ld"] or tight.m["credit"]["fill"] < 1.0


def test_credit_deepens_and_slr_is_held():
    """V3-281/282: with credit deepening on, term loans grow toward a debt share of investment; banks hold at least the SLR in paper,
    and a higher SLR (from 1965) raises the lending rate by 1967."""
    def go(slr=None, n=72):
        lv = Levers.load()
        if slr is not None:
            lv.set("bank.slr", slr, "1965-01")
        sim = build(seed=1962, levers=lv)
        for _ in range(n):
            sim.step()
        return sim
    a, b = go(), go(0.35)
    L = a.ledger
    D = -L.p("bank", "deposits")
    assert float(np.sum(a.state.hist["L_term"])) > 1000.0                       # the term-loan stock by 1967
    assert L.p("bank", "gov_debt_dom") >= 0.24 * D                               # SLR 0.25 from 1964-09 held (approached at bank.slr_speed a month while deposits grow)
    Db = -b.ledger.p("bank", "deposits")
    assert b.ledger.p("bank", "gov_debt_dom") >= 0.33 * Db
    assert b.m["r_L"] > a.m["r_L"]

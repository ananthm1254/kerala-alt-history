"""D22 G8 (T-0141): lifecycles. Each hazard fires on a synthetic case; ownership history is never rewritten."""
import copy

import numpy as np
import pytest

from kerala_sim.world import lifecycle as lc
from kerala_sim.world import register as rg
from kerala_sim.world.register import Register

PAR = lc.load_params()
LEV = {"base": 1.0, "premium": 1.2, "cash_years": 3.0, "rescue": True, "rescue_workers": 500, "wage": 1000.0, "recovery": 0.5,
       "split_base": 1.0, "foreign_cap": 0.4, "compensation": 1.0}
L0, L = "1959-01", "1960-12"


def reg():
    r = Register()
    r.add_owner({"id": "state:kerala", "name": "State", "class": "state"})
    r.add_owner({"id": "public:kerala", "name": "Public", "class": "public"})
    r.add_owner({"id": "group:a", "name": "A", "class": "kerala_private", "community": "syrian_christian"})
    r.add_owner({"id": "group:b", "name": "B", "class": "kerala_private", "community": "muslim"})
    r.add_owner({"id": "foreign:x", "name": "X", "class": "foreign_sterling"})
    for e, sec in (("firm:t", "textiles"), ("firm:u", "textiles"), ("firm:f", "plantations"), ("firm:s", "engineering")):
        r.add_entity({"id": e, "name": e, "kind": "company", "sector": sec, "capital": 100.0, "start": "1950-01"})
    for src, dst, sh in (("group:a", "firm:t", 0.6), ("public:kerala", "firm:t", 0.4), ("group:b", "firm:u", 1.0),
                         ("foreign:x", "firm:f", 0.8), ("public:kerala", "firm:f", 0.2), ("group:a", "firm:s", 1.0)):
        r.add_link({"type": "holds", "src": src, "dst": dst, "share": sh, "from": L0, "assumption": "test"})
    return r


def frozen(r):
    """Every link as first written, with `to` removed (the only field a change may set, once)."""
    return [{k: v for k, v in ln.items() if k != "to"} for ln in r.links]


def history_kept(before, r):
    after = r.links
    assert [{k: v for k, v in ln.items() if k != "to"} for ln in after[:len(before)]] == before
    for ln in after:
        assert ln.get("to") is None or ln["to"] >= ln["from"]


def acc(**kw):
    a = {"fixed": 80.0, "working": 40.0, "cash": 0.0, "loans": 30.0, "debentures": 0.0, "own_equity": 90.0, "profit": 10.0,
         "retained": 50.0, "wages": 3.0}
    a.update(kw)
    return a


def test_acquisition_of_a_loss_maker():
    r = reg()
    before = frozen(r)
    accounts = {"firm:t": acc(profit=-5.0), "firm:u": acc(), "firm:f": acc(), "firm:s": acc()}
    hist = {"firm:t": {"loss": 2, "neg": 0}}
    an = rg.analyse(r, L, 0.2, 0.5)
    ev = lc.mergers(r, an, accounts, hist, {}, {"group:b": 1000.0, "group:a": 1000.0}, PAR, LEV, np.random.default_rng(0), L)
    assert [e["kind"] for e in ev] == ["acquisition"] and ev[0]["acquirer"] == "group:b"
    h = lc.holders(r, "firm:t", L)
    assert h == {"public:kerala": 0.4, "group:b": 0.6}            # the public keeps its shares
    history_kept(before, r)


def test_failure_and_rescue():
    r = reg()
    before = frozen(r)
    accounts = {"firm:t": acc(own_equity=-10.0, wages=10.0), "firm:s": acc(own_equity=-5.0, wages=1.0)}
    hist = {"firm:t": {"loss": 2, "neg": 2}, "firm:s": {"loss": 2, "neg": 2}}
    workers = {e: a["wages"] * 1e5 / 1000 for e, a in accounts.items()}
    ev = {e["entity"]: e for e in lc.failures(r, accounts, hist, workers, PAR, LEV, L)}
    assert ev["firm:t"]["kind"] == "rescue" and lc.holders(r, "firm:t", L) == {"state:kerala": 1.0}
    assert ev["firm:s"]["kind"] == "failure" and r.entities["firm:s"]["end"] == L
    assert ev["firm:s"]["bank_loss"] == pytest.approx(0.0)       # 30 of loans against 60 recovered
    assert "firm:s" not in r.entity_ids("1961-01")
    history_kept(before, r)


def test_succession_split():
    r = reg()
    before = frozen(r)
    rng = np.random.default_rng(0)

    class Always:
        def random(self):
            return 0.0
    par = copy.deepcopy(PAR)
    ev = lc.succession(r, L, par, LEV, Always())
    splits = [e for e in ev if e.get("split")]
    assert {e["owner"] for e in splits} == {"group:a", "group:b"}
    h = lc.holders(r, "firm:t", L)
    assert h["group:a-elder"] == pytest.approx(0.36) and h["group:a-younger"] == pytest.approx(0.24) and "group:a" not in h
    assert r.owners["group:a"]["end"] == L and r.owners["group:a-elder"]["parent"] == "group:a"
    history_kept(before, r)
    del rng


def test_foreign_dilution():
    r = reg()
    before = frozen(r)
    an = rg.analyse(r, L, 0.2, 0.5)
    ev = lc.dilution(r, L, PAR, LEV, np.random.default_rng(1), an)
    assert ev and ev[0]["seller"] == "foreign:x" and ev[0]["share"] == pytest.approx(0.4)
    h = lc.holders(r, "firm:f", L)
    assert h["foreign:x"] == pytest.approx(0.4) and sum(h.values()) == pytest.approx(1.0)
    history_kept(before, r)


def test_nationalisation_by_decision():
    r = reg()
    before = frozen(r)
    ev = lc.nationalise(r, {"from": L, "kind": "nationalise", "target": "sector:textiles", "basis": "book"}, L,
                        {"firm:t": acc(), "firm:u": acc()}, {}, 1.0)
    assert {e["entity"] for e in ev} == {"firm:t", "firm:u"}
    assert lc.holders(r, "firm:t", L) == {"state:kerala": 1.0}
    assert sum(ev[0]["compensation"].values()) == pytest.approx(90.0)
    history_kept(before, r)


def test_closing_a_closed_link_is_refused():
    r = reg()
    r.close_link(0, L)
    with pytest.raises(ValueError):
        r.close_link(0, "1961-01")


def test_world_publishes_lifecycle():
    from kerala_sim import paths
    from kerala_sim.world.modes import Modes
    from kerala_sim.world.registry import load_engines
    from kerala_sim.world.runner import run as wrun
    from kerala_sim.world.state import World
    src = paths.RUNS / "world-1958-01_1958-12-steer-s1958/world_approved"
    if not src.is_dir():
        pytest.skip("approved 1958 world not present")
    eng = [e for e in load_engines(paths.SIM / "params" / "engines.yaml") if e.key != "worldtrade"]
    w = World.load(src, engines=eng, modes=Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml"))
    wrun(w, "1959-01", "1959-12")
    lf = w.state["finance"]["lifecycle"]
    assert lf["label"] == "1959-12" and lf["n_entities"] > 100 and lf["dilution_law"] is False

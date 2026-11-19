"""D28 (P1 of D27): the act effects contract and the acts engine."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from kerala_sim import paths, yamlcache
from kerala_sim.world import acts_contract as ac
from kerala_sim.world.catalogue import Catalogue
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.acts import Acts
from kerala_sim.world.params_tree import ParamTree


# ---------------------------------------------------------------- a stub World
class _World:
    def __init__(self, steer=None, autonomous=False):
        self.tree = ParamTree.load()
        self.by_key = {"params": SimpleNamespace(tree=self.tree)}
        self.steer = steer if steer is not None else {"autonomy": {"autonomous": autonomous}}
        self.halt = None
        self.run_id = "test"
        self.tick = None
        self.store = {}

    def put(self, k, v, by):
        self.store[k] = v


def _run(eng, world, months, events=None):
    """Step the engine over `months` (labels); events: {label: [event]} handled before that month's step."""
    out = {}
    for lab in months:
        t = Tick(int(lab[:4]), int(lab[5:]))
        world.tick = t
        for ev in (events or {}).get(lab, []):
            eng.handle(world, t, ev, None)
        out[lab] = eng.step(world, t, [], None)
    return out


def _labels(a, b):
    out, y, m = [], int(a[:4]), int(a[5:])
    while f"{y}-{m:02d}" <= b:
        out.append(f"{y}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def _ev(policy, kind="act_passed", **kw):
    return {"kind": kind, "policy": policy, **kw}


# ---------------------------------------------------------------- the schema
def test_effects_of_normalises_instruments():
    e = {"id": "x", "instrument": [{"param": "a.b", "value": 1}, {"head": "H", "growth": 0.1}],
         "effects": [{"type": "switch", "link": "l"}]}
    f = ac.effects_of(e)
    assert f[0] == {"type": "switch", "link": "l"}
    assert f[1] == {"type": "set_param", "param": "a.b", "via": "instrument", "value": 1}
    assert f[2]["type"] == "budget_step" and f[2]["head"] == "H"


def test_effect_label():
    assert ac.effect_label("1959-03") == "1959-03"
    assert ac.effect_label("1959-03", {"months_after": 4}) == "1959-07"
    assert ac.effect_label("1959-03", {"date": "1960-01"}, {"months_after": 2}) == "1960-03"
    assert ac.effect_label("1959-03", None, "1958-01") == "1959-03"          # never before the enactment
    assert ac.add_months("1959-11", 3) == "1960-02"


def test_check_entry_each_type():
    tree = ParamTree.load()
    rd = ac.Readers.load()
    reg = ac.builds()
    base = {"id": "t", "origin": "transplant"}
    assert ac.check_entry({**base, "effects": [{"type": "nonsense"}]}, tree, rd, reg)
    assert ac.check_entry({**base, "effects": [{"type": "set_param", "param": "no.such.lever", "value": 1}]}, tree, rd, reg)
    assert not ac.check_entry({**base, "effects": [{"type": "set_param", "param": "food.ration.share", "value": 0.5}]}, tree, rd, reg)
    assert ac.check_entry({**base, "effects": [{"type": "build", "id": "B-none"}]}, tree, rd, reg)
    assert not ac.check_entry({**base, "effects": [{"type": "build", "id": "B-land-rent"}]}, tree, rd, reg)
    assert ac.check_entry({**base, "effects": [{"type": "institution", "name": "X"}]}, tree, rd, reg)        # no head
    assert ac.check_entry({**base, "effects": [{"type": "institution", "name": "X", "head": "H"}]}, tree, rd, reg)  # costs nothing: paper
    assert not ac.check_entry({**base, "effects": [{"type": "institution", "name": "X", "head": "H", "annual_lakh": 5}]}, tree, rd, reg)
    assert ac.check_entry({**base, "effects": [{"type": "set_param", "param": "food.ration.share", "value": 1, "at": "soon"}]}, tree, rd, reg)
    assert ac.check_entry({**base, "commence": "later", "effects": [{"type": "build", "id": "B-land-rent"}]}, tree, rd, reg)
    # an entry exempt from the contract (canon adopted before it) keeps its paper instrument
    hist = {**base, "canon": {"adopted": "1955-01"}, "instrument": [{"param": "hazard.fact.rbk", "value": True}]}
    assert not ac.check_entry(hist, tree, rd, reg)


def test_must_carry():
    assert not ac.must_carry({"id": "a", "origin": "analogue"}, "1959-01")
    assert not ac.must_carry({"id": "a", "canon": {"adopted": "1957-04"}}, "1959-01")
    assert ac.must_carry({"id": "a", "canon": {"adopted": "1960-04"}}, "1959-01")
    assert not ac.must_carry({"id": "a"}, "1959-01", in_force={"a"})
    assert ac.must_carry({"id": "a", "since_in_force": True}, "1959-01", in_force={"a"})
    assert not ac.must_carry({"id": "a", "available": {"until": "1957-12"}}, "1959-01")


# ---------------------------------------------------------------- the catalogue
def test_catalogue_clean():
    cat = Catalogue.load()
    tree = ParamTree.load()
    errs = cat.contract_errors(tree)
    assert errs == [], errs[:10]
    assert ac.unknown_effect_ids(cat.entries) == []


def test_every_open_entry_substantive():
    cat = Catalogue.load()
    rd = ac.Readers.load()
    paper = [e["id"] for e in cat.entries if e.get("origin") != "family" and ac.must_carry(e, "1959-01") and not ac.substantive(e, None, rd)]
    assert paper == []


def test_since_in_force_have_catch_up_levers():
    cat = Catalogue.load()
    tree = ParamTree.load()
    sif = [e["id"] for e in cat.entries if e.get("since_in_force")]
    assert len(sif) >= 20
    for i in sif:
        assert tree.has(f"acts.catch_up.{i}"), i
        assert tree.value(f"acts.catch_up.{i}", "1965-01") in (0, 0.0)


# ---------------------------------------------------------------- the registers
def test_readers_appear_in_their_files():
    data = yamlcache.load(ac.READERS_PATH)
    for eng, spec in data["engines"].items():
        txt = "".join((paths.SIM / f).read_text(encoding="utf-8") for f in [spec["file"], *(spec.get("also") or [])])
        for p in list(spec.get("paths") or []) + list(spec.get("prefixes") or []):
            tail = p.rstrip(".").split(".")[-1]
            assert p.rstrip(".") in txt or tail in txt, f"{eng}: '{p}' not in {spec['file']}"
    for prefix, spec in data["overlay"].items():
        assert (paths.SIM / spec["file"]).is_file() and (paths.SIM / spec["params"]).is_file()


def test_readers_reads():
    rd = ac.Readers.load()
    assert rd.reads("food.ration.share") == "agriculture"
    assert rd.reads("labour.min_wage.coir") == "labour"
    assert rd.reads("prod.banned.coir_fibre.defibering") == "prod"
    assert rd.reads("hazard.fact.rbk") is None
    assert rd.reads("education.no_such_key_xyz") is None


def test_builds_register():
    reg = ac.builds()
    assert len(reg) >= 30
    for b, row in reg.items():
        assert b.startswith("B-") and row["title"] and row["packet"] and row["status"] in ("open", "done")


# ---------------------------------------------------------------- the engine
def test_off_before_contract():
    w, eng = _World(), Acts()
    _run(eng, w, ["1958-06"], {"1958-06": [_ev("power.state_electricity_board")]})
    assert eng.register == []


def test_set_param_and_at():
    w, eng = _World(), Acts()
    old = w.tree.value("food.ration.share", "1959-01")
    ev = _ev("pinned:t1", effects=[{"type": "set_param", "param": "food.ration.share", "value": 0.42, "at": {"months_after": 2}}],
             title="Test Act")
    _run(eng, w, _labels("1959-03", "1959-05"), {"1959-03": [ev]})
    assert w.tree.value("food.ration.share", "1959-04") == old
    assert w.tree.value("food.ration.share", "1959-05") == 0.42
    rec = eng.register[0]
    assert rec["effects"][0]["state"] == "applied" and rec["effects"][0]["applied"] == "1959-05"
    assert w.halt is None


def test_delta_and_switch():
    w, eng = _World(), Acts()
    old = w.tree.value("food.ration.issue_price", "1959-01")
    links = [p[:-len(".live_from")] for p in w.tree.params if p.endswith(".live_from") and not w.tree.params[p].changes]   # a lever with a later dated change (D42 section 8) refuses an earlier one
    ev = _ev("pinned:t2", effects=[{"type": "set_param", "param": "food.ration.issue_price", "delta": 0.5, "relative": True}]
             + ([{"type": "switch", "link": links[0]}] if links else []))
    _run(eng, w, ["1960-04"], {"1960-04": [ev]})
    assert w.tree.value("food.ration.issue_price", "1960-04") == pytest.approx(old * 1.5)
    if links:
        assert w.tree.value(f"{links[0]}.live_from", "1960-04") == 1960


def test_institution_and_programme_ledger():
    w, eng = _World(), Acts()
    ev = _ev("pinned:t3", title="Boards Act", effects=[
        {"type": "institution", "name": "Board", "head": "Board (act)", "setup_lakh": 10, "annual_lakh": 4},
        {"type": "programme", "name": "Scheme", "head": "Scheme (act)", "annual_lakh": 30, "build_up_years": 3}])
    res = _run(eng, w, ["1959-06"], {"1959-06": [ev]})
    assert any(e["section"] == "law" for e in res["1959-06"].events)
    led = {(r["head"], r["year"]): r["lakh"] for r in w.store["acts.ledger"]}
    assert led == {("Board (act)", 1960): 14.0, ("Scheme (act)", 1960): 10.0}          # A-AC-3 next year, setup in year 1; A-AC-4 1/3
    _run(eng, w, ["1961-01"])
    led = {(r["head"], r["year"]): r["lakh"] for r in w.store["acts.ledger"]}
    assert led[("Board (act)", 1961)] == 4.0 and led[("Scheme (act)", 1961)] == 20.0 and led[("Scheme (act)", 1962)] == 30.0
    assert all(r["kind"] == "set_head" and r["id"].startswith("ACT-") for r in w.store["acts.ledger"])


def test_january_enactment_funds_this_year():
    w, eng = _World(), Acts()
    ev = _ev("pinned:t4", effects=[{"type": "institution", "name": "B", "head": "B (act)", "annual_lakh": 2}])
    _run(eng, w, ["1960-01"], {"1960-01": [ev]})
    assert {r["year"] for r in w.store["acts.ledger"]} == {1960, 1961}


def test_programme_drives_lever():
    w, eng = _World(), Acts()
    p = "food.ration.share"
    start = float(w.tree.value(p, "1959-01"))
    ev = _ev("pinned:t5", effects=[{"type": "programme", "name": "S", "head": "S (act)", "annual_lakh": 1, "build_up_years": 2,
                                    "drives": {"param": p, "to": start + 0.2}}])
    _run(eng, w, _labels("1959-05", "1961-01"), {"1959-05": [ev]})
    assert w.tree.value(p, "1960-01") == pytest.approx(start + 0.1)
    assert w.tree.value(p, "1961-01") == pytest.approx(start + 0.2)


def test_build_halts_at_commencement():
    w, eng = _World(), Acts()
    ev = _ev("power.state_electricity_board", title="Electricity Act")
    _run(eng, w, ["1959-02"], {"1959-02": [ev]})
    assert w.halt and w.halt["engine"] == "acts" and "B-power-board" in w.halt["reason"]
    assert all(f["state"] == "waiting for build" for f in eng.register[0]["effects"])
    assert eng.bodies == []


def test_build_halt_waits_for_commencement():
    w, eng = _World(), Acts()
    ev = _ev("pinned:t6", commence={"months_after": 3}, effects=[{"type": "build", "id": "B-power-board"},
                                                                  {"type": "institution", "name": "B", "head": "B (act)", "annual_lakh": 1}])
    _run(eng, w, _labels("1959-02", "1959-04"), {"1959-02": [ev]})
    assert w.halt is None
    _run(eng, w, ["1959-05"])
    assert w.halt and w.halt["label"] == "1959-05"


def test_autonomous_skips_dependent_effects():
    w, eng = _World(autonomous=True), Acts()
    ev = _ev("pinned:t7", effects=[{"type": "build", "id": "B-power-board"},
                                   {"type": "institution", "name": "Dep", "head": "Dep (act)", "annual_lakh": 1},
                                   {"type": "institution", "name": "Ind", "head": "Ind (act)", "annual_lakh": 1, "independent": True}])
    res = _run(eng, w, ["1959-02"], {"1959-02": [ev]})
    assert w.halt is None
    st = {f.get("name"): f["state"] for f in eng.register[0]["effects"]}
    assert st["Dep"] == "skipped: build open" and st["Ind"] == "applied"
    assert any(d["kind"] == "build_missing" for d in res["1959-02"].draws)


def test_done_build_does_not_halt(monkeypatch):
    reg = {k: dict(v) for k, v in ac.builds().items()}
    reg["B-power-board"]["status"] = "done"
    monkeypatch.setattr(ac, "builds", lambda path=None: reg)
    w, eng = _World(), Acts()
    _run(eng, w, ["1959-02"], {"1959-02": [_ev("power.state_electricity_board")]})
    assert w.halt is None and [b["name"] for b in eng.bodies] == ["State Electricity Board"]


def test_bill_introduced_files_build_request():
    w, eng = _World(), Acts()
    t = Tick(1959, 3)
    r = eng.handle(w, t, _ev("land.private_forests_vesting_1971", kind="bill_introduced"), None)   # B-land-* are built (K1)
    assert [p["kind"] for p in r.proposals] == ["build_request"]
    assert "land.private_forests_vesting_1971" in eng.requests["B-forest-vesting"]
    assert eng.handle(w, t, _ev("land.agrarian_relations_act_1960", kind="bill_introduced"), None).proposals == []
    assert eng.register == []


def test_catch_up_lever():
    w, eng = _World(), Acts()
    i = "planning.kerala_planning_board"
    w.tree.set(f"acts.catch_up.{i}", "1960-03", 1, "steer:test")
    _run(eng, w, _labels("1960-01", "1960-03"))
    assert eng.catch_done == [i]
    assert eng.register[0]["by"] == f"catchup:{i}" and eng.register[0]["handled"] == "1960-03"
    _run(eng, w, ["1960-04"])
    assert len(eng.register) == 1


def test_same_enactment_once_per_month():
    w, eng = _World(), Acts()
    ev = _ev("pinned:t8", effects=[{"type": "institution", "name": "B", "head": "B (act)", "annual_lakh": 1}])
    _run(eng, w, ["1959-02"], {"1959-02": [ev, ev]})
    assert len(eng.register) == 1


def test_save_load_round_trip(tmp_path):
    w, eng = _World(), Acts()
    _run(eng, w, ["1959-02"], {"1959-02": [_ev("pinned:t9", effects=[{"type": "institution", "name": "B", "head": "B (act)", "annual_lakh": 1}])]})
    eng.save(tmp_path)
    e2 = Acts()
    e2.load(tmp_path)
    assert e2.register == eng.register and e2.bodies == eng.bodies


# ---------------------------------------------------------------- the government gate
def test_government_gate():
    from kerala_sim.world.engines.government import Government
    g = Government.__new__(Government)
    g.cat = None
    assert g._paper(Tick(1958, 6)) == set()
    assert g._paper(Tick(1960, 6)) == set()          # a clean catalogue has no paper entries open to the agent

from __future__ import annotations

import numpy as np

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.government import Government
from kerala_sim.world.engines.params import ParamsEngine
from kerala_sim.world.events import make_event, reset_counters
from kerala_sim.world.kits import agent as ag
from kerala_sim.world.params_tree import ParamTree

CFG = ag.load_config()
POL = ag.load_politics_policies()
W = ag.weights_for("congress", CFG)


def _e(**kw):
    e = {"id": "x", "domain": "land", "kind": "act", "importance": "normal"}
    e.update(kw)
    return e


def test_family_and_weights():
    assert ag.family_of("Communist Party of Kerala", CFG) == "communist"
    assert ag.family_of("Kerala State Congress", CFG) == "congress"
    assert ag.family_of("Loyalists", CFG) == CFG["default_family"]
    assert set(ag.weights_for("congress", CFG)) == {"w_ideo", "w_vote", "w_press", "w_crisis", "w_for", "w_cost", "w_veto", "w_ally", "w_lead"}


def test_ideology_term_rewards_moving_toward_the_coalition():
    ctx = {"s0": {"econ": 0.0}, "coalition": [{"pos": [0.5, 0, 0, 0, 0, 0], "seat_share": 1.0}]}
    up, t1 = ag.utility(_e(shift={"econ": 0.3}), ctx, W, CFG, POL)
    dn, t2 = ag.utility(_e(shift={"econ": -0.3}), ctx, W, CFG, POL)
    assert t1["ideo"] > 0 > t2["ideo"] and up > dn


def test_vote_term_from_politics_effects():
    _, t = ag.utility(_e(politics="land_tenure_fixity"), {}, W, CFG, POL)
    assert t["vote"] != 0.0                                  # tenants gain, owners lose: net by target shares
    assert ag.utility(_e(), {}, W, CFG, POL)[1]["vote"] == 0.0


def test_cost_veto_ally_bias_and_crisis_terms():
    ctx = {"fiscal_room_lakh": 100, "partners": {"p": 0.3}, "allied_orgs": ["o"], "bias": {"x": 0.5}, "food_stock_months": 0.75}
    e = _e(domain="food", cost={"setup_lakh": 50}, stances={"parties": {"p": -1.0}, "orgs": {"o": -0.4}})
    _, t = ag.utility(e, ctx, W, CFG, POL)
    assert abs(t["cost"] - 0.5) < 1e-9
    assert abs(t["veto"] - 0.3 * 0.5) < 1e-9
    assert abs(t["ally"] - 0.4) < 1e-9
    assert t["bias"] == 0.5
    assert abs(t["crisis"] - 0.5) < 1e-9                      # (1.5 - 0.75) / 1.5
    assert ag.utility(_e(domain="labour"), {"food_stock_months": 0.1}, W, CFG, POL)[1]["crisis"] == 0.0


def test_urgency_reserve_unrest_and_relief():
    assert ag.urgency(_e(domain="money"), {"reserve_cover_months": 1.5}, CFG) == 0.5
    assert ag.urgency(_e(domain="labour"), {"unrest": 0.65}, CFG) > 0
    assert ag.urgency(_e(domain="spending", relief=True), {"disaster_damage": 0.4}, CFG) == 0.4


def test_choose_logs_top_five_without_replacement_and_is_deterministic():
    scored = [(f"p{i}", float(i)) for i in range(10)]
    a = ag.choose(scored, 3, 0.5, 20, np.random.default_rng(1))
    b = ag.choose(scored, 3, 0.5, 20, np.random.default_rng(1))
    assert a == b and len({p["id"] for p in a}) == 3
    assert all(len(p["alternatives"]) <= 5 and 0 < p["prob"] <= 1 for p in a)
    assert ag.choose(scored, 3, 0.5, 2, np.random.default_rng(1))[0]["id"] in ("p9", "p8")      # top_n limits the pool
    assert abs(sum(ag.softmax([1, 2, 3], 1.0)) - 1) < 1e-12


def test_fork_flags():
    pick = {"id": "x", "prob": 0.4}
    assert ag.fork_flag(pick, _e(importance="minor"), CFG) is None
    f = ag.fork_flag(pick, _e(importance="major"), CFG)
    assert f and not f["stop"] and "probability" in f["reasons"][0]
    assert ag.fork_flag({"id": "x", "prob": 0.9}, _e(importance="major"), CFG) is None
    c = ag.fork_flag({"id": "x", "prob": 0.9}, _e(importance="critical"), CFG)
    assert c and c["stop"]


def test_ensemble_instability():
    seeds = [["a", "b"]] * 5 + [["a"]] * 5 + [[]] * 0
    out = ag.ensemble_unstable(seeds, 0.6)
    assert out == {"b": 0.5} and "a" not in out


def test_allocate_greedy_steps_and_cut_cap():
    heads = {"edu": 1000.0, "health": 1000.0}
    d = ag.allocate(100, heads, {"edu": 2000.0, "health": 1000.0}, {}, 10, 0.5, 0.05)
    assert abs(sum(d.values()) - 100) < 1e-9 and d["edu"] > d["health"]          # the head further below its need gains more
    cut = ag.allocate(-400, heads, {"edu": 1000.0, "health": 1000.0}, {}, 10, 0.5, 0.05)
    assert all(v >= -50 - 1e-9 for v in cut.values()) and sum(cut.values()) == -100   # capped at 5% of each head
    assert ag.envelope(100, 90, 1000, 0.015) == 15 + 10


# ---- the engine on a stub world
class StubWorld:
    def __init__(self, vals):
        self.vals, self.put_log, self.by_key, self.halt = vals, {}, {}, None

    def get(self, path, reader):
        if path not in self.vals:
            raise KeyError(path)
        return self.vals[path]

    def put(self, path, value, writer):
        self.put_log[path] = value


def _run(label, vals=None, seed=7):
    reset_counters(label)
    g = Government()
    w = StubWorld(vals or {})
    g.init(w, Tick(1952, 1))
    y, m = int(label[:4]), int(label[5:])
    return g, w, g.step(w, Tick(y, m), [], np.random.default_rng(seed))


def test_engine_is_inert_before_1952():
    g, w, r = _run("1951-06")
    assert not r.bus and not r.draws and g.in_force == []


def test_engine_executive_pass_queues_picks_and_releases_policy_adopted_after_the_lead():
    g, w, r = _run("1952-10")
    assert len(g.pending_exec) <= CFG["capacity"]["executive_per_month"] and len(r.draws) >= len(g.pending_exec)      # draws also hold the month's legislative picks
    assert all(d["alternatives"] is not None for d in r.draws)
    assert set(w.put_log) >= {"government.choices", "government.forks", "government.state"}
    assert not [e for e in r.bus if e["kind"] == "policy_adopted"]          # an executive measure waits its lead (bills may be introduced the same month)
    out = []
    for q in list(g.pending_exec):
        res = type("R", (), {"bus": [], "posts": [], "draws": []})()
        g._release_exec(Tick(int(q["due"][:4]), int(q["due"][5:])), res)
        out += res.bus
    assert {e["kind"] for e in out} <= {"policy_adopted"} and all(e["policy"] in g.in_force or g._cat().get(e["policy"]).get("repeatable") for e in out)


def test_engine_budget_pass_in_july_writes_document_and_ledger_rows():
    vals = {"~econ.budget": {"year": 1952, "revenue": 2725, "expenditure": 2567, "heads": {"schools and the university": 500.0, "institutions (health, research, KIRI)": 100.0, "public works": 300.0}}}
    g, w, r = _run("1952-07", vals)
    b = w.put_log["government.budget"]
    assert b["by"] == "budget:1952" and b["envelope_lakh"] > 0
    assert 0 < sum(b["delta"].values()) <= b["envelope_lakh"] + CFG["budget"]["step_lakh"]          # T-0068b item 5: the envelope is a choice, part of it is saved
    assert w.put_log["government.ledger_rows"] and all(r_["source"] == "budget:1952" for r_ in w.put_log["government.ledger_rows"])


def test_legislative_pass_introduces_and_later_passes_an_act():
    reset_counters("1960-01")
    g = Government()
    w = StubWorld({})
    g.init(w, Tick(1952, 1))
    g.in_force = sorted(g._cat().in_force("1960-01"))
    r = g.step(w, Tick(1960, 1), [], np.random.default_rng(3))
    intro = [e for e in r.bus if e["kind"] == "bill_introduced"]
    assert len(intro) <= CFG["capacity"]["bills_per_session"]
    for b in g.bills:
        assert b["earliest"] > "1960-01"
    # fast-forward: every queued bill comes due and is voted
    n = len(g.bills)
    for b in g.bills:
        b["earliest"] = "1960-02"
    reset_counters("1960-02")
    r2 = g.step(w, Tick(1960, 2), [], np.random.default_rng(4))
    # T-0069b G01: the Legislature owns the bill; with no Legislature in this stub world the bills wait (the real passage is tested in test_government_b)
    assert len(g.bills) == n and not any(c["pass"] == "vote" for c in w.put_log["government.choices"])
    assert all(e["kind"] in ("act_passed", "policy_adopted") for e in r2.bus)


def test_critical_fork_halts_unless_disabled():
    reset_counters("1960-01")
    g = Government()
    w = StubWorld({})
    g.init(w, Tick(1952, 1))
    res = g.step(w, Tick(1960, 1), [], np.random.default_rng(3))
    if any(f["stop"] for f in w.put_log["government.forks"]):
        assert w.halt and w.halt["engine"] == "government"
    g2 = Government()
    g2.stop_on_fork = False
    w2 = StubWorld({})
    g2.init(w2, Tick(1952, 1))
    g2.step(w2, Tick(1960, 1), [], np.random.default_rng(3))
    assert w2.halt is None


def test_save_load_round_trip(tmp_path):
    g, w, r = _run("1952-10")
    g.save(tmp_path)
    h = Government()
    h.load(tmp_path)
    assert (h.in_force, h.bills, h.s0) == (g.in_force, g.bills, g.s0)


# ---- the params handler (G02)
class W2:
    def __init__(self):
        self.put_log = {}

    def put(self, path, value, writer):
        self.put_log[path] = value


def test_params_handler_applies_instrument_by_act_and_declares_new_params():
    pe = ParamsEngine()
    pe.tree = ParamTree.load()
    reset_counters("1953-03")
    ev = make_event("act_passed", "government", Tick(1953, 3), size={"votes_for": 90, "votes_against": 40}, policy="land.x",
                    instrument=[{"param": "hazard.fact.rss_ban", "value": True}, {"param": "land.new.p", "value": 3}, {"param": "unknown.p", "value": 1}],
                    new_params=[{"param": "land.new.p", "value": 3, "source": "s"}])
    pe.handle(W2(), Tick(1953, 4), ev, None)
    assert pe.tree.value("land.new.p", "1953-04") == 3
    assert pe.tree.params["land.new.p"].changes[-1].by == "act:land.x"
    assert pe.tree.value("hazard.fact.rss_ban", "1953-04") is True
    assert not pe.tree.has("unknown.p")
    pe.handle(W2(), Tick(1953, 4), {"kind": "policy_adopted", "policy": "p"}, None)   # no instrument: no change


def test_declare_is_idempotent():
    t = ParamTree.load()
    assert t.declare("new.q", "x", 1) and not t.declare("new.q", "x", 2)
    assert t.params["new.q"].default == 1

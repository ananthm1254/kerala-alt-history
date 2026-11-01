from __future__ import annotations

from types import SimpleNamespace as NS

import numpy as np

from kerala_sim.world.catalogue import Catalogue, apply_priors
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.firms_agent import FirmsAgent
from kerala_sim.world.engines.foreign import Foreign
from kerala_sim.world.engines.government import Government
from kerala_sim.world.engines.legislature import LegislatureMonthly
from kerala_sim.world.engines.negotiations import Negotiations
from kerala_sim.world.engines.params import ParamsEngine
from kerala_sim.world.engines.politics import Politics
from kerala_sim.world.events import make_event, reset_counters
from kerala_sim.world.params_tree import ParamTree


class W:
    def __init__(self, vals=None, engines=None):
        self.vals, self.put_log, self.by_key, self.halt = vals or {}, {}, engines or {}, None

    def get(self, path, reader):
        if path not in self.vals:
            raise KeyError(path)
        return self.vals[path]

    def put(self, path, value, writer):
        self.put_log[path] = value


def T(label):
    reset_counters(label)
    return Tick(int(label[:4]), int(label[5:]))


def gov(label="1952-01"):
    g = Government()
    w = W()
    g.init(w, T(label))
    return g, w


# ---- item 1: G01
def test_bill_introduced_event_carries_the_bill_fields_and_legislature_adds_it():
    g, w = gov()
    g.in_force = sorted(g._cat().in_force("1960-01"))
    w.by_key = {"legislature": NS(leg=NS(bills={}))}
    r = g.step(w, T("1960-01"), [], np.random.default_rng(3))
    intro = [e for e in r.bus if e["kind"] == "bill_introduced"]
    for e in intro:
        assert {"policy", "title", "domain", "shift", "controversy", "urgency", "priority", "earliest"} <= set(e)
    ev = make_event("bill_introduced", "government", T("1960-01"), size={"clauses": 3}, policy="land.x", title="Land X", domain="land",
                    shift={"econ": 0.2}, controversy=0.5, urgency=0.6, priority=1, earliest="1960-09")
    added = []
    leg = LegislatureMonthly()
    leg.leg = NS(add_agenda=lambda items: added.extend(items))
    leg.handle(None, T("1960-01"), ev, None)
    b = added[0]
    assert b["key"] == "cat-land.x" and b["title"] == "Land X Bill, 1960" and b["notes"] == "catalogue:land.x" and b["earliest"] == "1960-09"
    from kerala_sim.legislature import bills
    assert bills.make(dict(b)).shift == {"econ": 0.2}                    # a real Bill builds from it


def test_legislature_posts_act_passed_with_the_catalogue_id_once():
    leg = LegislatureMonthly()
    bill = NS(notes="catalogue:land.land_reforms_act_1963", divisions=[{"ayes": 99, "noes": 20}])
    leg.leg = NS(acts=[{"bill": "cat-x", "title": "Land Act 1960", "no": 1}], bills={"cat-x": bill})
    out = leg._catalogue_acts(W(), T("1960-05"))
    assert len(out) == 1 and out[0]["kind"] == "act_passed" and out[0]["policy"] == "land.land_reforms_act_1963"
    assert out[0]["size"] == {"votes_for": 99, "votes_against": 20} and leg.leg.acts[0]["catalogue"] == "land.land_reforms_act_1963"
    assert leg._catalogue_acts(W(), T("1960-06")) == []                     # posted once


def test_government_puts_a_passed_act_in_force_and_drops_defeated_bills():
    g, w = gov()
    g.bills = [{"id": "a", "introduced": "1960-01", "earliest": "1960-06"}, {"id": "b", "introduced": "1960-01", "earliest": "1960-06"}]
    g.cat = NS(by_id={"a": {"shift": {"econ": 0.1}}}, get=lambda i: {}, in_force=lambda lbl: set(), available=lambda *a, **k: [])
    g.handle(w, T("1960-07"), {"kind": "act_passed", "source": "legislature", "policy": "a"}, None)
    assert "a" in g.in_force and g.adopted_at["a"] == "1960-07" and [b["id"] for b in g.bills] == ["b"]
    assert g.s0[0] == 0.1
    w.by_key = {"legislature": NS(leg=NS(bills={"cat-b": NS(status="defeated")}))}
    ch = []
    g._sync_bills(w, T("1960-08"), ch)
    assert g.bills == [] and ch[0]["passed"] is False
    g.handle(w, T("1960-09"), {"kind": "act_passed", "source": "government", "policy": "zzz"}, None)     # not ours: ignored


def test_params_handler_sets_the_instrument_by_act_for_a_legislature_act():
    pe = ParamsEngine()
    pe.tree = ParamTree.load()
    ev = make_event("act_passed", "legislature", T("1960-05"), size={"votes_for": 99, "votes_against": 20}, policy="land.x",
                    instrument=[{"param": "hazard.fact.rss_ban", "value": True}], new_params=[], politics=None)
    pe.handle(W(), T("1960-06"), ev, None)
    assert pe.tree.params["hazard.fact.rss_ban"].changes[-1].by == "act:land.x"


# ---- item 2: F02
class FakePW:
    def __init__(self):
        self.shocks = []

    def apply_shock(self, sh, year, inp, force=False):
        self.shocks.append((sh, year, force))


def test_politics_gets_policy_and_repeal_shocks():
    p = Politics.__new__(Politics)
    p.pw = FakePW()
    ev = make_event("act_passed", "legislature", T("1960-05"), size={"votes_for": 1, "votes_against": 0}, policy="land.x", politics="land_ceiling_redistribution")
    p._enactment(T("1960-06"), ev)
    sh, year, force = p.pw.shocks[0]
    assert sh["type"] == "policy" and sh["policy"] == "land_ceiling_redistribution" and sh["approved"] and force and year == 1960
    p._enactment(T("1960-07"), {"kind": "policy_adopted", "policy": "q", "repeal": "land_ceiling_redistribution"})
    assert p.pw.shocks[-1][0]["type"] == "policy_repeal"
    p._enactment(T("1960-08"), {"kind": "policy_adopted", "policy": "q"})
    assert len(p.pw.shocks) == 2                                                    # no politics key: nothing


# ---- item 3: G04 and platforms
def _party(key, name, in_gov, pos, support=0.3):
    return NS(key=key, name=name, in_gov=in_gov, active=True, pos=np.array(pos, float), last_support=support)


def test_ministry_change_resets_family_and_promise_bias():
    g, w = gov()
    parties = [_party("ksc", "Kerala State Congress", True, [0.2] * 6, 0.4), _party("cpk", "Communist Party of Kerala", False, [0.8, 0, 0, 0, 0, 0], 0.3)]
    pw = NS(parties=parties, last_election=1951, X=None)
    w.by_key = {"politics": NS(pw=pw)}
    r = g.step(w, T("1952-02"), [], np.random.default_rng(1))
    assert g.family == "congress" and set(g.platforms) == {"ksc", "cpk"} and all(len(v) <= 6 for v in g.platforms.values())
    assert set(g.bias) == set(g.platforms["ksc"])      # T-0076 item 3: the government in office was elected in 1951, so its manifesto binds from the first month
    parties[0].in_gov, parties[1].in_gov = False, True                               # a new ministry
    g.step(w, T("1952-03"), [], np.random.default_rng(1))
    assert g.family == "communist" and g.ministry_changes == 1
    assert set(g.bias) == set(g.platforms["cpk"]) and all(v == g.cfg["promise_bias"] for v in g.bias.values())
    pw.last_election = 1956
    g.step(w, T("1952-04"), [], np.random.default_rng(1))                             # an election re-picks the platforms
    assert g.ministry_changes == 1


# ---- item 4: B2, L-1, F-1
def test_budget_recapitalises_the_industry_account_and_plans_financing():
    g, w = gov("1952-07")
    w.vals = {"~econ.budget": {"year": 1952, "revenue": 800, "expenditure": 1000, "heads": {"schools": 700.0, "works": 300.0}},
              "~development.month": {"accounts": {"industry_jv": 10.0}}}
    r = g.step(w, T("1952-07"), [], np.random.default_rng(2))
    b = w.put_log["government.budget"]
    assert b["recap"]["amount_lakh"] == 100.0 and w.put_log["government.recap"]["amount_lakh"] == 100.0
    assert any(x["kind"] == "set_head" for x in w.put_log["government.ledger_rows"])
    assert g.financing["left"] == 12 and set(g.financing["mix"]) == {"market", "ways_and_means"}
    wf = b["waterfall"]                                  # no sheet in this stub world: no deposits, so the market takes up to 25% of revenue (200), ways and means 10% (80), the rest is unfunded
    assert wf["deposits"] == 0 and wf["market"] == 200 and wf["ways_and_means"] == 80 and abs(wf["unfunded"] - (b["deficit_lakh"] + 100.0 - 280)) < 0.01 and wf["posted"]
    total = 0.0
    for m in range(8, 20):
        label = f"{1952 + (m - 1) // 12}-{(m - 1) % 12 + 1:02d}"
        res = NS(posts=[])
        Government._finance.__get__(g)(T(label), res)
        loans = [p for p in res.posts if p["kind"] == "loan"]
        total += sum(p["amount_lakh"] for p in loans)
        assert all(p["instrument"] == "gov_debt_dom" and p["to"] == "gov" for p in loans)
    assert abs(total - 280) < 0.01 and g.financing["left"] == 0 and abs(g.mkt["stock"] - 200 * (1 - 1 / 10 / 12 * 6.5 / 1)) < 20     # market stock, net of the amortisation of the months after each instalment
    assert any(p["kind"] == "interest:market_loans" for p in res.posts) and any(p["kind"] == "repay" for p in res.posts)
    g3, w3 = gov("1952-07")                              # a rich treasury and a cover above the floor: deposits pay the whole deficit
    w3.vals = {**w.vals, "~rbk.sheet": {"gov_deposits_lakh": 5000.0, "cover_months": 8.0}}
    g3.step(w3, T("1952-07"), [], np.random.default_rng(2))
    wf3 = w3.put_log["government.budget"]["waterfall"]
    assert wf3["deposits"] > 0 and wf3["market"] == 0 and wf3["ways_and_means"] == 0 and wf3["unfunded"] == 0
    g4, w4 = gov("1952-07")                              # cover under the floor shuts the deposit draw
    w4.vals = {**w.vals, "~rbk.sheet": {"gov_deposits_lakh": 5000.0, "cover_months": 4.0}}
    g4.step(w4, T("1952-07"), [], np.random.default_rng(2))
    assert w4.put_log["government.budget"]["waterfall"]["deposits"] == 0
    g2, w2 = gov("1952-07")
    w2.vals = {"~econ.budget": w.vals["~econ.budget"], "~development.month": {"accounts": {"industry_jv": 500.0}}}
    g2.step(w2, T("1952-07"), [], np.random.default_rng(2))
    assert "recap" not in w2.put_log["government.budget"]


def test_development_reads_the_recapitalisation_once():
    import inspect
    from kerala_sim.world.engines import development
    src = inspect.getsource(development.Development.step)
    assert "~government.recap" in src and "_recap_done" in src


def test_relief_is_an_executive_measure_with_urgency_from_damage():
    g, w = gov()
    cat = g._cat()
    assert cat.get("family.disaster_relief.relief")["repeatable"]
    w.vals = {"~disasters.ledger": [{"year": 1952, "lakh": 30.0}]}
    ctx = g._context(w, T("1952-09"))
    assert abs(ctx["disaster_damage"] - 0.75) < 1e-9
    ids = g._available(T("1952-09"), exclude_kinds=("act",), when_ctx={"disaster_damage": ctx["disaster_damage"]})
    assert "family.disaster_relief.relief" in ids
    assert "family.disaster_relief.relief" not in g._available(T("1952-09"), exclude_kinds=("act",), when_ctx={"disaster_damage": 0.0})
    from kerala_sim.world.kits import agent as ag
    assert ag.urgency(cat.get("family.disaster_relief.relief"), ctx, g.cfg) == 0.75


def test_ledger_legs_have_rules_for_the_new_posts():
    import yaml
    from kerala_sim import paths
    rules = yaml.safe_load((paths.SIM / "params" / "ledger_legs.yaml").read_text(encoding="utf-8"))["rules"]
    assert any(r["kind"] == "loan" and r.get("instrument") == "gov_debt_dom" for r in rules)
    assert any(r["kind"] == "wage:firms_agent" for r in rules) and any(r["kind"] == "gov_purchase:firms_agent" for r in rules)


# ---- item 8: strike risk
def test_strike_events_raise_the_sectors_hurdle_and_fade_after_a_year():
    f = FirmsAgent()
    w = W()
    assert f.strike_risk("coconut_coir", "1953-01") == 0.0
    f.handle(w, T("1953-02"), make_event("strike", "labour", T("1953-02"), size={"persons": 5000, "days": 20}, sector="coir, Travancore"), None)
    f.handle(w, T("1953-02"), {"kind": "strike", "source": "hazards", "size": {"persons": 9e9, "days": 9}}, None)
    risk = f.strike_risk("coconut_coir", "1953-03")
    assert risk > 0 and f.strike_risk("cashew", "1953-03") == 0.0
    f.step(w, T("1953-03"), [], np.random.default_rng(1))
    hs = w.put_log["firms_agent.hurdle"]
    assert hs["by_sector"]["coconut_coir"] > hs["by_sector"]["cashew"] and hs["strike_risk"]["coconut_coir"] == round(risk, 5)
    assert f.strike_risk("coconut_coir", "1954-03") == 0.0


def test_firms_post_wages_and_state_purchases_with_declared_kinds():
    f = FirmsAgent()
    f.cat = NS(by_id={"i1": {"domain": "industry", "kind": "programme"}})
    w = W(engines={"government": NS(adopted_at={"i1": "1953-01"}, bills=[])})
    r = f.step(w, T("1953-03"), [], np.random.default_rng(1))
    kinds = {p["kind"] for p in r.posts}
    assert kinds <= set(f.posts) and "gov_purchase:firms_agent" in kinds


# ---- item 9: templates
def test_a_1952_menu_gets_weights_that_move_with_relations():
    def menu_for(rel):
        fo = Foreign()
        fo.rel["usa"] = rel
        fo.ask("aid1", "aid_request", "1953-01", "usa", "wheat")
        w = W()
        fo.step(w, T("1953-01"), [], np.random.default_rng(1))
        return w.put_log["foreign.menus"][0]
    hi, lo = menu_for(0.9), menu_for(-0.9)
    assert hi["options"]["granted in full"] > lo["options"]["granted in full"] and hi["options"]["refused"] < lo["options"]["refused"]
    n = Negotiations()
    w = W({"~foreign.menus": [hi]})
    draws, props, res = [], [], []
    n._templated(w, T("1953-12"), np.random.default_rng(5), draws, props, res)
    assert draws and draws[0]["probs"] == {k: v / sum(hi["options"].values()) for k, v in sorted(hi["options"].items())}
    assert n.outcomes["aid1"] in hi["options"] and props[0]["kind"] == "negotiation"
    assert n.templated["aid1"]["done"]


# ---- item 10: capacity and identity
def test_executive_measure_waits_its_lead_and_ramps_the_change():
    g, w = gov()
    w.vals = {"~capacity_state.index": {"trade": 0.5}}
    e = {"domain": "trade", "id": "x"}
    res = NS(bus=[], draws=[])
    g.cat = NS(get=lambda i: {"title": "X", "instrument": [{"param": "p.q", "value": 10.0}], "domain": "trade"}, by_id={})
    g._queue_exec(w, T("1952-05"), "x", e, res)
    q = g.pending_exec[0]
    assert q["due"] == "1952-07" and q["ramp"] == 0.5                         # lead 1 / 0.5 = 2 months, ramp 0.5
    r = NS(bus=[], posts=[], draws=[])
    g._release_exec(T("1952-06"), r)
    assert not r.bus
    g._release_exec(T("1952-07"), r)
    assert r.bus[0]["ramp"] == 0.5
    pe = ParamsEngine()
    pe.tree = ParamTree.load()
    pe.tree.declare("p.q", "x", 2.0)
    pe.handle(W(), T("1952-08"), {"kind": "policy_adopted", "policy": "x", "ramp": 0.5, "instrument": [{"param": "p.q", "value": 10.0}]}, None)
    assert pe.tree.value("p.q", "1952-08") == 6.0                             # 2 + 0.5 x (10 - 2)


def test_identity_term_enters_the_utility_with_a_logged_weight():
    from kerala_sim.world.kits import agent as ag
    cfg = ag.load_config()
    w = ag.weights_for("congress", cfg)
    ctx = {"identity": {"travancore": 0.1, "malabar": 0.6, "canara": 0.4}}
    _, t_hi = ag.utility({"id": "a", "domain": "industry", "kind": "programme", "importance": "normal", "division": "malabar"}, ctx, w, cfg, {})
    _, t_lo = ag.utility({"id": "b", "domain": "industry", "kind": "programme", "importance": "normal", "division": "travancore"}, ctx, w, cfg, {})
    assert t_hi["ident"] > 0 > t_lo["ident"] and cfg["w_ident"] > 0
    u_hi = ag.utility({"id": "a", "domain": "industry", "kind": "programme", "importance": "normal", "division": "malabar"}, ctx, w, cfg, {})[0]
    u_no = ag.utility({"id": "a", "domain": "industry", "kind": "programme", "importance": "normal"}, ctx, w, cfg, {})[0]
    assert u_hi > u_no


# ---- item 11: priors
def test_priors_are_a_rule_not_an_entry_table():
    cat = Catalogue.load()
    filled = [e for e in cat.entries if e.get("prior_fields")]
    assert filled and all(e["origin"] in ("transplant", "mirror", "analogue", "family") for e in filled)
    assert not any(e.get("prior_fields") for e in cat.entries if e.get("canon"))
    cut = cat.get("family.spending_head_growth.public_works.cut10")
    up = cat.get("family.spending_head_growth.public_works.up10")
    assert cut["shift"]["econ"] < 0 < up["shift"]["econ"] and up["cost"]["annual_lakh"] > cut["cost"]["annual_lakh"] == 0
    e = {"id": "z", "origin": "transplant", "domain": "land", "kind": "act", "importance": "major", "shift": {"econ": 0.9}}
    apply_priors([e])
    assert e["shift"] == {"econ": 0.9} and "shift" not in e["prior_fields"] and e["stances"]["class"]["owner"] < 0
    assert cat.validate() == []
    nocost = Catalogue.load(priors=False)
    assert not nocost.get("land.land_reforms_act_1963").get("shift")

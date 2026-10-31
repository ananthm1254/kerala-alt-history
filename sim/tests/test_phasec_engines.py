from __future__ import annotations

import numpy as np

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.capacity_state import CapacityState, ramp, scale_lead
from kerala_sim.world.engines.community import Community
from kerala_sim.world.engines.firms_agent import FirmsAgent
from kerala_sim.world.engines.foreign import Foreign
from kerala_sim.world.engines.identity import Identity
from kerala_sim.world.events import make_event, reset_counters
from kerala_sim.world.kits import foreign as fk


class Stub:
    def __init__(self, vals=None, engines=None):
        self.vals, self.put_log, self.by_key, self.halt = vals or {}, {}, engines or {}, None

    def get(self, path, reader):
        if path not in self.vals:
            raise KeyError(path)
        return self.vals[path]

    def put(self, path, value, writer):
        self.put_log[path] = value


class FakeGov:
    def __init__(self, adopted=None, bills=None):
        self.adopted_at, self.bills = adopted or {}, bills or []


class FakeCat:
    def __init__(self, by_id):
        self.by_id = by_id


def T(label):
    reset_counters(label)
    return Tick(int(label[:4]), int(label[5:]))


def test_all_engines_inert_before_1952():
    for E in (Community, FirmsAgent, Foreign, CapacityState, Identity):
        e = E()
        w = Stub()
        r = e.step(w, T("1951-12"), [], np.random.default_rng(1))
        assert not r.bus and not r.draws and not w.put_log, E


# ---- T-0070 community
def test_community_mobilises_on_hurt_and_launches_campaigns():
    c = Community()
    c.cat = FakeCat({"p1": {"stances": {"orgs": {"org:nss": -0.9, "org:sndp": 0.5}}}})
    c.cfg["h0"] = 5.0
    gov = FakeGov(adopted={"p1": "1952-01"})
    w = Stub(engines={"government": gov})
    fired = 0
    for m in range(1, 13):
        r = c.step(w, T(f"1952-{m:02d}"), [], np.random.default_rng(m))
        fired += sum(1 for e in r.bus if e["org"] == "org:nss")
    assert fired > 0 and c.stock["org:sndp"] == 0.0           # only a hurt org mobilises
    assert w.put_log["community.pressure"]["org:nss"] > 0
    assert w.put_log["community.tension"]["savarna"] > 0


def test_community_quiet_without_stances_and_saves(tmp_path):
    c = Community()
    r = c.step(Stub(engines={"government": FakeGov(adopted={"x": "1952-01"})}), T("1952-02"), [], np.random.default_rng(1))
    assert not r.bus and max(c.stock.values()) == 0.0
    c.stock["org:nss"] = 0.4
    c.save(tmp_path)
    d = Community()
    d.load(tmp_path)
    assert d.stock["org:nss"] == 0.4


# ---- T-0071 firms
def test_firms_hurdle_rises_with_risks_and_investment_falls():
    f = FirmsAgent()
    calm = f.hurdle({"strike": 0, "power": 0, "credit": 0.05, "policy": 0, "riot": 0})
    bad = f.hurdle({"strike": 0.8, "power": 0.5, "credit": 0.1, "policy": 0.6, "riot": 0.3})
    assert bad > calm

    def invest(vals):
        g = FirmsAgent()
        tot = 0.0
        for s in range(20):
            w = Stub(vals)
            g2 = FirmsAgent()
            g2.step(w, T("1952-01"), [], np.random.default_rng(s))
            tot += sum(v for k, v in w.put_log["firms_agent.spend"]["lakh"].items() if k != "state_enterprises")
        return tot
    assert invest({}) > invest({"~labour.month": {"strike_intensity": 1.0}, "~development.power": {"shortfall": 1.0}, "~money.credit": {"lending_rate": 0.3}})


def test_firms_state_enterprises_follow_government_industry_choices():
    f = FirmsAgent()
    f.cat = FakeCat({"i1": {"domain": "industry", "kind": "programme"}, "e1": {"domain": "education", "kind": "programme"}})
    w = Stub(engines={"government": FakeGov(adopted={"i1": "1952-02", "e1": "1952-02"})})
    f.step(w, T("1952-06"), [], np.random.default_rng(1))
    assert abs(w.put_log["firms_agent.spend"]["lakh"]["state_enterprises"] - f.cfg["state_capex_lakh_per_entry"] / 12.0) < 1e-3


# ---- T-0072 foreign
def test_foreign_relations_move_to_target_and_policies_move_them():
    f = Foreign()
    f.rel["usa"] = 0.9
    w = Stub()
    f.step(w, T("1952-01"), [], np.random.default_rng(1))
    assert w.put_log["foreign.relations"]["usa"] < 0.9                  # pulled toward its target 0.25
    f.cat = FakeCat({"p": {"stances": {"foreign": {"usa": 1.0}}}})
    before = f.rel["usa"]
    ev = make_event("policy_adopted", "government", T("1952-02"), size={"budget_lakh": 0}, policy="p")
    f.handle(w, T("1952-02"), ev, None)
    f.step(w, T("1952-02"), [], np.random.default_rng(1))
    assert f.rel["usa"] > before - 0.01 * 0 and f.rel["usa"] > before * 0.97
    f.handle(w, T("1952-03"), {"kind": "treaty_denounced", "counterparty": "india"}, None)
    r0 = f.rel["india"]
    f.step(w, T("1952-03"), [], np.random.default_rng(1))
    assert f.rel["india"] < r0
    assert w.put_log["foreign.leverage"]["india"] > w.put_log["foreign.leverage"]["china"]


def test_k7_logit_weights_and_templates():
    betas = fk.load_config()["betas"]
    t = fk.load_template("treaty_request")
    good = fk.k7_weights(t["options"], {"relation": 0.8, "leverage": 0.0, "alignment": 0.5}, betas)
    bad = fk.k7_weights(t["options"], {"relation": -0.8, "leverage": 1.0, "pressure": 1.0}, betas)
    assert abs(sum(good.values()) - 1) < 1e-9 and good["signed as asked"] > bad["signed as asked"] and good["refused"] < bad["refused"]
    m = fk.instantiate(t, "k", "1953-11", "India", "a trade clause", {"relation": 0.5}, betas)
    assert m["month"] == "1954-02" and abs(sum(m["options"].values()) - 1) < 1e-4 and "India" in m["title"]
    for kind in ("aid_request", "membership_application"):
        assert fk.load_template(kind)["options"]
    f = Foreign()
    f.ask("q", "aid_request", "1952-02", "usa", "wheat")
    w = Stub()
    f.step(w, T("1952-02"), [], np.random.default_rng(1))
    assert w.put_log["foreign.menus"][0]["key"] == "q"


# ---- T-0073 capacity_state
def test_capacity_state_index_follows_budget_and_prices():
    def run(head, cpi):
        c = CapacityState()
        w = Stub({"~econ.budget": {"heads": {"schools and the university": head, "institutions (health, research, KIRI)": 100.0,
                                             "general administration and police": 100.0, "public works": 100.0, "food department (handling loss)": 100.0}},
                  "~money.month": {"cpi_kerala": cpi}})
        c.step(Stub({"~econ.budget": {"heads": {"schools and the university": 100.0, "institutions (health, research, KIRI)": 100.0,
                                                "general administration and police": 100.0, "public works": 100.0, "food department (handling loss)": 100.0}},
                     "~money.month": {"cpi_kerala": 100.0}}), T("1952-01"), [], None)
        for m in range(2, 61):
            c.step(w, T(f"{1952 + (m - 1) // 12}-{(m - 1) % 12 + 1:02d}"), [], None)
        c.step(w, T("1957-01"), [], None)
        return c
    up = run(150.0, 100.0)
    down = run(100.0, 200.0)                                       # prices double, pay does not: corruption rises
    assert up.stock["education"] > 1.0 and up.corr["education"] <= down.corr["education"]
    assert down.corr["education"] > up.corr["education"] or down.corr["education"] > 0.3


def test_capacity_state_scales_lead_and_ramp():
    assert scale_lead(6, 1.0) == 6 and scale_lead(6, 0.5) == 12 and scale_lead(6, 1.5) == 4
    assert ramp(1.4) == 1.0 and ramp(0.6) == 0.6
    c = CapacityState()
    w = Stub()
    c.step(w, T("1952-01"), [], None)
    idx = w.put_log["capacity_state.index"]
    assert set(idx) >= {"land", "health", "education", "food"} and all(0.3 <= v <= 1.5 for v in idx.values())


# ---- T-0074 identity
def test_identity_siting_grievance_lowers_national_identity_and_feeds_hazards():
    i = Identity()
    i.cat = FakeCat({"s1": {"domain": "industry", "kind": "programme", "division": "travancore"}})
    gov = FakeGov(adopted={"s1": "1952-03"})
    w = Stub(engines={"government": gov})
    base = Identity()
    wb = Stub()
    for m in range(1, 25):
        t = T(f"{1952 + (m - 1) // 12}-{(m - 1) % 12 + 1:02d}")
        i.step(w, t, [], np.random.default_rng(m))
        base.step(wb, t, [], np.random.default_rng(m))
    assert i.grief["malabar"] > 0 and i.grief["travancore"] == 0
    assert i.n["malabar"] < base.n["malabar"] and i.n["travancore"] == base.n["travancore"]
    assert w.put_log["identity.pressure"]["malabar"] > wb.put_log["identity.pressure"]["malabar"]
    assert w.put_log["identity.state"]["national"]["canara"] < w.put_log["identity.state"]["national"]["travancore"]


def test_identity_hazards_are_draws_and_save_load(tmp_path):
    i = Identity()
    r = i.step(Stub(), T("1952-01"), [], np.random.default_rng(1))
    assert len(r.draws) == sum(len(h["divisions"]) for h in i.cfg["hazards"].values())
    i.save(tmp_path)
    j = Identity()
    j.load(tmp_path)
    assert j.n == i.n

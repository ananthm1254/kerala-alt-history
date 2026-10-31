"""T-0075a (batch 2) government tests: the envelope as a choice, repeatable family steps, bank-failure opening, forks.json, treaty asks."""
from __future__ import annotations

from kerala_sim.world.catalogue import Catalogue
from kerala_sim.world.engines.government import Government
from kerala_sim.world.engines.params import ParamsEngine
from kerala_sim.world.kits import agent as ag
from test_government_b import T, W


def test_allocate_spends_the_whole_envelope_when_saving_has_no_value_and_less_when_it_does():
    heads = {"a": 1000.0, "b": 500.0}
    full = ag.allocate(500.0, heads, dict(heads), {}, 10.0, 0.5, 0.05)
    assert abs(sum(full.values()) - 500.0) < 1e-6
    part = ag.allocate(500.0, heads, dict(heads), {}, 10.0, 0.5, 0.05, 1.0, 2.0)
    assert 0 < sum(part.values()) < 500.0
    more = ag.allocate(500.0, heads, dict(heads), {}, 10.0, 0.5, 0.05, 1.0, 4.0)
    assert sum(more.values()) < sum(part.values())                 # a higher value of saving spends less
    cut = ag.allocate(-100.0, heads, dict(heads), {}, 10.0, 0.5, 0.05, 1.0, 2.0)
    assert sum(cut.values()) < 0                                   # negative room still cuts


def test_budget_pass_keeps_part_of_the_room_with_the_default_save_pressure():
    g = Government()
    assert g.cfg["budget"]["save_pressure"] > 0 and g.cfg["budget"]["spend_weight"] == 1.0
    w = W({"~econ.budget": {"revenue": 2700.0, "expenditure": 2800.0, "heads": {"schools and the university": 800.0, "public works": 300.0, "general administration and police": 1500.0}}})
    g._get = lambda world, path, default=None: w.vals.get(path, default)
    g.family = "congress"
    res = type("R", (), {"bus": [], "draws": [], "posts": []})()
    import numpy as np
    doc = g._budget(w, T("1953-07"), np.random.default_rng(1), res)
    assert doc["envelope_lakh"] > 0 and sum(doc["delta"].values()) < doc["envelope_lakh"]


def test_family_tax_and_wage_steps_are_repeatable_after_a_cooldown():
    cat = Catalogue.load()
    e = cat.get("family.tax_rate_step.tax.sales.rate.raise")
    assert e["repeatable"] is True and e["cooldown_months"] == 18 and e["politics"] == "tax_raised"
    assert cat.get("family.tax_rate_step.tax.sales.rate.cut")["politics"] == "tax_cut"
    wf = cat.get("family.wage_floor_step.labour.min_wage.coir.raise")
    assert wf["repeatable"] is True and wf["cooldown_months"] == 24
    g = Government()
    g.cat = cat
    g.in_force = ["canon.x"]
    t0, t1, t2 = T("1953-03"), T("1954-03"), T("1954-10")
    eid = "family.tax_rate_step.tax.sales.rate.raise"
    g.salience = {"finance": 1.0}                         # T-0076: a tax step is on the agenda when the finance issue is salient
    assert eid in g._available(t0)
    res = type("R", (), {"bus": [], "draws": []})()
    g._adopt(t0, eid, res)
    assert eid not in g.in_force                         # a repeatable step is not retired
    assert eid not in g._available(t1)                   # 12 months: inside the cooldown
    assert eid in g._available(t2)                       # 19 months: offered again


def test_a_tax_step_is_not_reversed_within_four_years():
    cat = Catalogue.load()                               # A-CT14: the gate C churn (a raise in 1955, a cut in 1956)
    up, down = "family.tax_rate_step.tax.excise.schedule.raise", "family.tax_rate_step.tax.excise.schedule.cut"
    assert cat.get(down)["reverse_cooldown_months"] == 48
    g = Government()
    g.cat = cat
    g.in_force = ["canon.x"]
    g.salience = {"finance": 1.0}
    res = type("R", (), {"bus": [], "draws": []})()
    g._adopt(T("1953-03"), up, res)
    assert down not in g._available(T("1956-02"))        # 35 months after the raise
    assert down in g._available(T("1957-04"))            # 49 months


def test_a_second_step_of_a_rate_adds_to_the_first():
    eng = ParamsEngine()
    w, ev = W(), {"kind": "policy_adopted", "policy": "f", "instrument": [{"param": "tax.sales.rate", "delta": 0.01}]}
    eng.handle(w, T("1953-03"), ev, None)
    eng.handle(w, T("1954-10"), ev, None)
    assert abs(eng.tree.value("tax.sales.rate", "1954-10") - 0.04) < 1e-12


def test_a_chosen_treaty_initiative_asks_foreign_and_a_menu_follows():
    from kerala_sim.world.engines.foreign import Foreign
    g, fo = Government(), Foreign()
    g.cat = Catalogue.load()
    eid = "industry.indo_norwegian_fisheries_project"
    assert g.cat.get(eid)["negotiation"]["counterparty"] == "india"
    w = W(engines={"foreign": fo})
    res = type("R", (), {"bus": [], "draws": [], "posts": []})()
    g._adopt(T("1952-10"), eid, res, world=w)
    assert len(fo.requests) == 1 and fo.requests[0]["template"] == "treaty_request" and fo.requests[0]["counterparty"] == "india"
    assert fo.requests[0]["label"] == "1952-10"


def test_the_firms_sales_receipts_are_posted_with_a_rule():
    from kerala_sim import paths
    text = (paths.SIM / "params" / "ledger_legs.yaml").read_text(encoding="utf-8")
    assert 'kind: "sales:firms_agent"' in text and 'kind: "wage:firms_agent"' in text

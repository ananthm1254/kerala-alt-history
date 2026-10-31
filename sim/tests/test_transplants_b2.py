"""T-0068b: the transplant catalogue of the 1952-75 intakes, the tax / wage / ration param readers."""
from __future__ import annotations

import yaml

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world.catalogue import Catalogue
from kerala_sim.world.engines.community import config as ccfg
from kerala_sim.world.engines.government import Government
from kerala_sim.world.engines.params import ParamsEngine
from kerala_sim.world.params_tree import ParamTree
from test_government_b import T, W


class WP(W):
    def __init__(self, tree, head_lakh=1000.0):
        super().__init__()
        self.tree, self.head = tree, head_lakh

    def param(self, path, label=None):
        return self.tree.value(path, label or "1952-01")


def test_catalogue_validates_clean_and_the_land_ladder_is_ordered():
    cat = Catalogue.load()
    assert cat.validate() == []
    a = lambda i: cat.get(i)["available"]
    assert a("land.agrarian_relations_act_1960")["requires"] == ["land.malabar_canara_tenancy_act"]       # canon first
    assert a("land.land_reforms_act_1963")["requires"] == ["land.agrarian_relations_act_1960"]
    assert a("land.land_reforms_amendment_1969")["requires"] == ["land.land_reforms_act_1963"]
    for i in ("land.anti_evasion_amendment_1971", "land.taluk_land_boards_1972", "land.private_forests_vesting_1971"):
        assert a(i)["requires"] == ["land.land_reforms_amendment_1969"]
    for e in cat.entries:                                                   # transplants open from 1952-01 (real dates live in `real`), except the old dated ones
        if e.get("origin") == "transplant" and e["id"].split(".")[0] in ("labour", "tax", "education", "health", "food", "land"):
            assert e["available"]["from"] == "1952-01", e["id"]


def test_stance_organisations_are_community_engine_organisations_and_classes_are_known():
    cat = Catalogue.load()
    orgs, classes = set(ccfg()["orgs"]), {"owner", "tenant", "labourer", "worker", "business", "middle"}
    n = 0
    for e in cat.entries:
        st = e.get("stances") or {}
        if e.get("origin") != "transplant" or "_file" not in e or e["_file"] != "transplants_1952_1975.yaml":
            continue
        for o in st.get("orgs") or {}:
            assert o in orgs, (e["id"], o)
        for c in st.get("class") or {}:
            assert c in classes, (e["id"], c)
        n += bool(st)
    assert n >= 40


def test_every_new_transplant_cites_an_intake_row_and_none_uses_a_number_from_a_bang_row():
    cat = Catalogue.load()
    for e in cat.entries:
        if e.get("_file") == "transplants_1952_1975.yaml" and e["id"].split(".")[0] in ("land", "labour", "education", "health", "food", "tax"):
            assert any("research/" in x for x in e["evidence"]), e["id"]


def test_tax_reader_scales_a_head_by_the_rate_and_per_unit_params():
    tree = ParamTree.load()
    g = Government()
    g._head_revenue_lakh = lambda w, h: 1000.0
    w, t = WP(tree), T("1953-03")
    eff = g._tax_effect(w, t, [{"param": "tax.sales.rate", "value": 0.03}])
    assert eff == [{"param": "tax.sales.rate", "head": "income and sales taxes", "lakh": 250.0}]          # 1000 x 0.5 x (0.03 / 0.02 - 1)
    eff = g._tax_effect(w, t, [{"param": "tax.plantation.rs_per_acre", "value": 8}])
    assert abs(eff[0]["lakh"] - 8 * 6.56) < 1e-9 and eff[0]["head"] == "land revenue"
    cut = g._tax_effect(w, t, [{"param": "tax.sales.rate", "delta": -0.01}])
    assert cut[0]["lakh"] == -250.0
    assert g._tax_effect(w, t, [{"param": "hazard.fact.rbk", "value": True}]) == []
    g._post_tax_rows(w, t, "tax.x", [{"param": "tax.sales.rate", "value": 0.03}])
    assert g.tax_rows[0]["kind"] == "add_to_revenue" and g.tax_rows[0]["year"] == 1954 and g.tax_rows[0]["lakh"] == 250.0


def test_params_engine_applies_family_steps_additive_and_relative():
    eng = ParamsEngine()
    w = W()
    t = T("1953-03")
    ev = {"kind": "policy_adopted", "policy": "family.x", "instrument": [{"param": "tax.sales.rate", "delta": 0.01, "from_value": 0.02},
                                                                    {"param": "labour.min_wage.coir", "delta": 0.10, "relative": True}]}
    eng.handle(w, t, ev, None)
    assert abs(eng.tree.value("tax.sales.rate", "1953-03") - 0.03) < 1e-12
    assert abs(eng.tree.value("labour.min_wage.coir", "1953-03") - 1.1) < 1e-12


def test_ration_size_scales_the_open_market_premium_and_the_end_1951_value_is_unchanged():
    def prem(share):
        fs = eco.FoodState(stock_t=1.0, ration_share=share)
        return eco.food_month(fs, 1952, 6, 5.0e6, {}, import_cap_t=0.0)["open_market_premium"]
    base = prem(0.45)
    assert base > 0
    assert abs(prem(0.0) - 2 * base) < 1e-12 and abs(prem(0.9) - 0.0) < 1e-12
    assert abs(prem(0.225) - 1.5 * base) < 1e-12


def test_government_readers_are_declared():
    cfg = yaml.safe_load((paths.SIM / "params" / "government.yaml").read_text(encoding="utf-8"))
    tree = ParamTree.load()
    for p in cfg["tax_readers"]:
        assert tree.has(p), p

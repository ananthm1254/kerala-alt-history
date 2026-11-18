from __future__ import annotations

from pathlib import Path
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.world import runner
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.params import ParamsEngine
from kerala_sim.world.errors import ParamError
from kerala_sim.world.params_tree import ParamTree


def test_load_all():
    tree = ParamTree.load()
    for k in (
        "adapter.politics.union",
        "adapter.politics.lang_status",
        "adapter.politics.food_premium_weight",
    ):
        assert tree.has(k), f"Missing adapter param: {k}"
    for fact in (
        "hazard.fact.cpk_parl",
        "hazard.fact.rss_ban",
        "hazard.fact.min_wages",
        "hazard.fact.tenancy_act",
        "hazard.fact.rbk",
        "hazard.fact.h2_drive",
        "hazard.fact.league_mult",
    ):
        assert tree.has(fact), f"Missing hazard fact: {fact}"
    assert len([p for p in tree.params if not p.startswith(("fiscal.", "payroll.", "prod.", "finance.", "acts."))]) == 10 + 12 + 9 + 4 + 1    # the adapters and facts, plus the health programmes (T-0054: 4 divisions x 3), plus the tax, wage-floor and ration params (T-0068b), plus the four 1952 premises and the ration issue price (T-0078); D21's levers (fiscal.*, payroll.*) are counted in the test below; D22's (finance.*, T-0133) in test_d22_g0; the generated production levers (prod.*) in test_prod_levers


def test_value_by_date():
    tree = ParamTree.load()
    assert tree.value("hazard.fact.cpk_parl", "1949-03") is False
    assert tree.value("hazard.fact.cpk_parl", "1949-04") is True
    assert tree.value("hazard.fact.rss_ban", "1948-12") is False
    assert tree.value("hazard.fact.rss_ban", "1949-01") is True
    assert tree.value("hazard.fact.rss_ban", "1949-02") is False


def test_set_appends_and_refuses_rewrite():
    tree = ParamTree.load()
    tree.set("hazard.fact.cpk_parl", "1952-01", False, by="canon:test")
    assert tree.value("hazard.fact.cpk_parl", "1952-01") is False
    with pytest.raises(ParamError):
        tree.set("hazard.fact.cpk_parl", "1951-06", True, by="canon:test")


def test_fact_specs_equal_old():
    tree = ParamTree.load()
    fixture_path = paths.SIM / "tests" / "fixtures" / "hazard_facts_before.yaml"
    old_facts = yaml.safe_load(fixture_path.read_text(encoding="utf-8"))
    assert tree.as_fact_specs("hazard.fact.") == old_facts


def test_world_param():
    w = runner.make_world(seed=1951)
    assert w.param("adapter.politics.union", "1950-01") == 0.37
    assert w.param("adapter.politics.lang_status", "1950-01") == 0.7
    assert w.param("adapter.politics.food_premium_weight", "1950-01") == 0.5
    w.tick = Tick(1950, 1)
    assert w.param("adapter.politics.union") == 0.37
    with pytest.raises(ParamError):
        w.param("nonexistent.param")


def test_roundtrip(tmp_path: Path):
    tree = ParamTree.load()
    plain = tree.to_plain()
    restored = ParamTree.from_plain(plain)
    assert restored == tree

    eng = ParamsEngine()
    eng.save(tmp_path)
    eng2 = ParamsEngine()
    eng2.load(tmp_path)
    assert eng2.tree == eng.tree


def test_load_old_world_gains_new_params(tmp_path: Path):
    """A World saved before a lever file existed (the approved 1958 World has no prod.*, fiscal.* or payroll.*) gains the new params on load;
    the saved history of the params it had wins."""
    eng = ParamsEngine()
    old = {k: v for k, v in eng.tree.params.items() if not k.startswith(("prod.", "fiscal.", "payroll."))}
    keep = next(iter(old))
    eng.tree.params = old
    eng.tree.set(keep, "2100-01", eng.tree.value(keep, "2099-12"), "test")
    eng.save(tmp_path)
    eng2 = ParamsEngine()
    eng2.load(tmp_path)
    assert eng2.tree.has("prod.adopt.k") and eng2.tree.has("fiscal.plan.on") and eng2.tree.has("payroll.da_pct")
    assert any(c.by == "test" for c in eng2.tree.params[keep].changes)


def test_public_finance_levers():
    tree = ParamTree.load()
    for k in ("fiscal.plan.on", "fiscal.plan.pace", "fiscal.plan.credit_share", "fiscal.plan.tilt.education", "fiscal.schemes.cost_mult"):
        assert tree.has(k), k

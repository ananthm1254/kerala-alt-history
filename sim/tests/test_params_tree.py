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
    # C11/D1 (1961 builds): the tree now holds every engine's lever file, so a whole-tree count is no rule. The rule is per file: each of the
    # first five files holds exactly its own levers (adapters, hazard facts, the health programmes 4 divisions x 3 (T-0054), the tax, wage-floor
    # and ration params (T-0068b, with the surcharge and agricultural-income levers added since, and the five ration levers of the 1961 C17 build), the four 1952 premises (T-0078)), and every
    # path of every lever file is in the tree. Other files are counted by their own tests (test_d22_g0, test_prod_levers, ...).
    import yaml
    from kerala_sim.world.params_tree import PARAMS_DIR
    expected = {"adapters": 4, "hazard_facts": 7, "health": 12, "tax_labour_food": 18, "premises_1952": 4}
    for name, n in expected.items():
        data = yaml.safe_load((PARAMS_DIR / f"{name}.yaml").read_text(encoding="utf-8")) or {}
        keys = [k for k, v in data.items() if isinstance(v, dict)]
        assert len(keys) == n, (name, len(keys))
    for f in sorted(PARAMS_DIR.glob("*.yaml")):
        data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        missing = [k for k, v in data.items() if isinstance(v, dict) and not tree.has(k)]
        assert not missing, (f.name, missing[:5])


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

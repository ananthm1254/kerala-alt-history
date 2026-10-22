from __future__ import annotations

from pathlib import Path
import pytest

from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import labels, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.effects import validate
from kerala_sim.world.kits.negotiate import load
from kerala_sim.world.engines.effects import Effects
from kerala_sim.world.engines.negotiations import Negotiations
from kerala_sim.world.engines.politics import Politics


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


@pytest.fixture(scope="module")
def run1950():
    canon = CanonSource()
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
    return w


def test_validate_rejects():
    # unknown option
    with pytest.raises(ValueError, match="unknown option"):
        validate({"unknown_opt": [{"kind": "fact", "name": "f", "value": 1}]}, "menu_k", {"opt_a": 1.0})

    # unknown kind
    with pytest.raises(ValueError, match="unknown effect kind"):
        validate({"opt_a": [{"kind": "not_a_kind"}]}, "menu_k", {"opt_a": 1.0})

    # mult 1.5
    with pytest.raises(ValueError, match="0 < mult <= 1"):
        validate({"opt_a": [{"kind": "import_cap", "mult": 1.5, "to": "1950-12"}]}, "menu_k", {"opt_a": 1.0})

    # news without months
    with pytest.raises(ValueError, match="months"):
        validate({"opt_a": [{"kind": "news", "approval": 0.05}]}, "menu_k", {"opt_a": 1.0})


def test_1950_file_valid():
    mf = load("1950")
    assert mf is not None
    burma = next(m for m in mf.menus if m.key == "burma_rice")
    assert len(burma.effects) == 3
    for opt, eff_list in burma.effects.items():
        assert isinstance(eff_list, list) and len(eff_list) >= 1
        assert eff_list[0]["kind"] == "import_cap"


def test_food_month_default_unchanged():
    fs1 = eco.FoodState()
    fs2 = eco.FoodState()
    pop = 12_000_000.0
    harvests = {(c, y): eco.crop_outcome(c, y) for c in eco.CROPS for y in (1949, 1950, 1951)}
    rec1 = eco.food_month(fs1, 1950, 6, pop, harvests)
    rec2 = eco.food_month(fs2, 1950, 6, pop, harvests, import_cap_t=60000.0)
    assert rec1 == rec2
    assert fs1.stock_t == fs2.stock_t
    assert fs1.imports_ytd_t == fs2.imports_ytd_t


def test_import_unchanged(run1950):
    canon = CanonSource()
    for lbl in labels("1947-08", "1949-12"):
        c_month = canon.month(lbl)
        hist = run1950.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]


def test_import_cap_applied(run1950):
    # Burma outcome month in seed 1950: 1950-06
    # From Burma outcome month to 1950-12, rice_imports_t <= 60000 x active caps (+1e-6)
    # and import_cap_mult is present
    for lbl in labels("1950-06", "1950-12"):
        hist = run1950.history[lbl]
        indicators = hist["indicators"]
        assert "import_cap_mult" in indicators
        mult = indicators["import_cap_mult"]
        assert indicators["rice_imports_t"] <= 60000.0 * mult + 1e-6


def test_facts_reach_state(run1950):
    facts = run1950.get("effects.facts", "test")
    assert "point_four" in facts
    assert "mahe_status" in facts


def test_registry_items(run1950):
    regs = [r for lbl in labels("1950-01", "1950-12") for r in run1950.history[lbl]["registry"]]
    assert any(r.get("registry") == "foreign_relations" for r in regs)


def test_news_reaches_politics(tmp_path, monkeypatch, run1950):
    tmp_menus = tmp_path / "menus"
    tmp_menus.mkdir(parents=True, exist_ok=True)
    menu_content = """year: "1950"
seed_offset: 2
menus:
  - key: bad_news_menu
    title: Bad News Menu
    options: {"bad": 1.0}
    month: "1950-02"
    effects:
      "bad":
        - {kind: news, months: 6, approval: -0.2}
"""
    (tmp_menus / "1950.yaml").write_text(menu_content, encoding="utf-8")
    monkeypatch.setattr(Negotiations, "FOLDER", tmp_menus)

    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1950-12", canon_source=CanonSource(), calendar_fn=None)

    app_test = w.history["1950-06"]["indicators"]["govt_approval_pct"]
    app_base = run1950.history["1950-06"]["indicators"]["govt_approval_pct"]
    print(f"1950-06 approval: test={app_test}, baseline={app_base}")
    assert app_test < app_base


def test_ledger_effect(tmp_path, monkeypatch):
    tmp_menus = tmp_path / "menus"
    tmp_menus.mkdir(parents=True, exist_ok=True)
    menu_content = """year: "1950"
seed_offset: 2
menus:
  - key: test_ledger_menu
    title: Test Ledger Menu
    options: {"enact": 1.0}
    month: "1950-06"
    effects:
      "enact":
        - kind: ledger
          entry:
            id: test-ledger-1951
            year: 1951
            kind: set_head
            head: test head
            lakh: 10.0
"""
    (tmp_menus / "1950.yaml").write_text(menu_content, encoding="utf-8")
    monkeypatch.setattr(Negotiations, "FOLDER", tmp_menus)

    tmp_adapters = tmp_path / "adapters.yaml"
    adapters_content = """politics:
  union: 0.37
  lang_status: 0.7
  food_premium_weight: 0.5
  elections:
    "1951": {month: null, system: null}
  autonomous: true
econ:
  mode: sovereign
  seed: 1949
  ledger: true
"""
    tmp_adapters.write_text(adapters_content, encoding="utf-8")
    monkeypatch.setattr(Politics, "ADAPTERS_PATH", tmp_adapters)

    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1951-02", canon_source=CanonSource(), calendar_fn=None)

    budget = w.get("econ.budget", "test")
    assert budget is not None
    assert budget["heads"].get("test head") == 10


def test_save_load(tmp_path):
    e = Effects()
    e.facts = {"status": "ok"}
    e.caps = [{"mult": 0.75, "to": "1950-12", "source": "k7:burma:1950-06"}]
    e.ledger = [{"id": "entry-1", "year": 1951, "kind": "set_head", "head": "roads"}]
    e.save(tmp_path)

    e2 = Effects()
    e2.load(tmp_path)
    assert e2.facts == e.facts
    assert e2.caps == e.caps
    assert e2.ledger == e.ledger

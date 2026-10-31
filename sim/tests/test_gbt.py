from __future__ import annotations

import json

from backtests.g_bt1 import run_bt1, fixture
from backtests.g_bt2 import run_bt2
from kerala_sim.world import propose
from kerala_sim.world.catalogue import Catalogue


def test_gbt1_runs_on_the_fixture_and_decoys_are_in_the_pool():
    cat = Catalogue.load()
    assert len(fixture(cat)) >= 10
    out = run_bt1(cat, n_seeds=20)
    assert out["rows"] and all(0 <= r["real_rate"] <= 1 and 0 <= r["decoy_rate"] <= 1 for r in out["rows"])
    assert any(r["decoy_rate"] > 0 for r in out["rows"])


def test_gbt2_ceylon_sequence_is_in_real_order():
    out = run_bt2()
    assert out["ok"], out


def test_propose_forks_section(tmp_path):
    (tmp_path / "forks.json").write_text(json.dumps([
        {"seed": 1, "choices": ["a", "b"], "forks": [{"id": "a", "importance": "major", "reasons": ["probability 0.40 under 0.6"], "stop": False}]},
        {"seed": 2, "choices": ["a"], "forks": []},
    ]), encoding="utf-8")
    text = "\n".join(propose.section_forks(tmp_path))
    assert "| a | major | 1/2 |" in text and "b (50%)" in text
    assert "No forks file" in propose.section_forks(tmp_path / "none")[0]

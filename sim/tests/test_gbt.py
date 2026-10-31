from __future__ import annotations

import json

import numpy as np

from backtests.g_bt1 import run_bt1
from backtests.g_bt2 import order_check, run_bt2
from backtests.gbt_real import Harness, fixture, labels, family_at
from kerala_sim.world import propose
from kerala_sim.world.catalogue import Catalogue
from kerala_sim.world.kits import agent as ag


def test_fixture_rows_are_in_the_catalogue_with_a_basis_and_a_known_family():
    cat = Catalogue.load()
    for name in ("kerala", "ceylon"):
        fx = fixture(name)
        assert len(fx["rows"]) >= 8
        for r in fx["rows"]:
            assert r["id"] in cat.by_id, r["id"]
            assert r["basis"] and r["family"] in ("communist", "congress", "socialist", "pr", "league", "regional")
            assert fx["start"] <= r["date"] <= fx["end"]
    k = fixture("kerala")
    assert family_at(k, "1958-01") == "communist" and family_at(k, "1959-10") is None and family_at(k, "1965-06") is None


def test_gbt1_runs_and_reports_agent_against_random_with_decoys_in_the_pool():
    out = run_bt1(n_seeds=3)
    assert 0 <= out["agent"]["score"] <= 1 and 0 <= out["random"]["score"] <= 1 and out["bar"] == 0.5
    assert out["agent"]["decoys_chosen_per_run"] >= 0 and out["n_rows"] >= 15


def test_gbt2_ceylon_sequence_is_in_real_order():
    assert order_check()["ok"]
    out = run_bt2(n_seeds=2)
    assert 0 <= out["agent"]["score"] <= 1


def test_combine_equals_utility_so_cached_terms_can_be_reweighted():
    cat = Catalogue.load()
    cfg, pol = ag.load_config(), ag.load_politics_policies()
    w = ag.weights_for("communist", cfg)
    ctx = {"s0": dict.fromkeys(ag.AXES, 0.0), "coalition": [{"pos": [0.8, 0.7, 0.4, -0.5, 0.0, -0.7], "seat_share": 1.0}], "fiscal_room_lakh": 700.0, "unrest": 0.5}
    for i in ("land.land_reforms_amendment_1969", "tax.general_sales_tax_act_1963"):
        U, t = ag.utility(cat.get(i), ctx, w, cfg, pol)
        assert abs(U - ag.combine(t, w, cfg)) < 1e-5
    cfg2 = dict(cfg, cost_scale=float(cfg.get("cost_scale", 1.0)) + 1.0)   # a different scale from the fitted one
    assert ag.combine(t, w, cfg2) != ag.combine(t, w, cfg)


def test_harness_is_deterministic_per_seed_and_random_mode_differs():
    h = Harness("kerala", ("transplant", "mirror"))
    a, b = h.simulate(3), h.simulate(3)
    assert a == b
    assert a != h.simulate(3, "random")
    assert list(labels("1957-11", "1958-02")) == ["1957-11", "1957-12", "1958-01", "1958-02"]


def test_propose_forks_section(tmp_path):
    (tmp_path / "forks.json").write_text(json.dumps([
        {"seed": 1, "choices": ["a", "b"], "forks": [{"id": "a", "importance": "major", "reasons": ["probability 0.40 under 0.6"], "stop": False}]},
        {"seed": 2, "choices": ["a"], "forks": []},
    ]), encoding="utf-8")
    text = "\n".join(propose.section_forks(tmp_path))
    assert "| a | major | 1/2 |" in text and "b (50%)" in text
    assert "No forks file" in propose.section_forks(tmp_path / "none")[0]

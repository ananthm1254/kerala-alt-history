"""1964 builds, Rust track (collab/BUILDS-BEFORE-1964.md A29, A24, A36, A17-A19, A23, A1): V3-398 onward, D-257 onward."""
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

pytestmark = pytest.mark.xdist_group("econ_rs")
pytest.importorskip("kerala_econ")


def _L2(**lv):
    L = Levers.load()
    L.set("econ_rs.mode", 2, "1962-01")
    for k, (v, frm) in lv.items():
        L.set(k.replace("__", "."), v, frm)
    return L


def _months(n, **lv):
    from kerala_sim.core_v3 import mode2_links
    sim = build(seed=1962, levers=_L2(**lv))
    rows = []
    with mode2_links.capture():
        for _ in range(n):
            sim.step()
            rows.append((sim.m["bank_rate"], sim.m.get("bank_rate_rs"), dict(sim.m.get("rs_out") or {}), sim.m.get("rs_division_output")))
    return sim, rows


def test_levers_are_off_before_1964_and_on_from_1964_01():
    L = Levers.load()
    assert float(L.at("fdi.strike_ref", "1963-12")) == 0.0 and float(L.at("fdi.strike_ref", "1964-01")) > 0.0
    assert float(L.at("econ_rs.rate_v3_base", "1963-12")) == 0.0 and float(L.at("econ_rs.rate_v3_base", "1964-01")) == 1.0


@pytest.fixture(scope="module")
def base():
    return _months(14)


@pytest.fixture(scope="module")
def rebased():
    return _months(14, econ_rs__rate_v3_base=(1, "1962-01"), fdi__strike_ref=(0.02, "1962-01"))


def test_a24_the_bank_rate_is_quoted_on_v3s_base(base, rebased):
    assert base[1][12][0] == pytest.approx(0.055)                       # 1963-01 off: Rust's own, one point over v3's 4.5%
    assert rebased[1][12][0] == pytest.approx(0.045) and rebased[1][12][1] == pytest.approx(0.055)
    assert rebased[1][0][0] == pytest.approx(0.04)
    assert [r[1] for r in base[1]] == [r[1] for r in rebased[1]]        # the Rust economy's own rate is unchanged


def test_a29_strike_intensity_uses_the_calibrated_reference(base, rebased):
    old, new = base[1][-1][2], rebased[1][-1][2]
    assert old["strike_intensity"] > 5.0 and old["fdi_strike_rep"] > 0.0          # the first-month base: 1963's drift read as unrest
    assert new["strike_intensity"] < 1.25 and new["fdi_strike_rep"] == 0.0


def test_a36_the_economy_by_place_sums_to_the_state(base):
    z = base[1][-1][3]
    assert z["names"][0] == "travancore" and len(z["names"]) == 5
    assert sum(z["output_nom"]) == pytest.approx(sum(z["taluk_output_nom"]), rel=1e-9)
    assert sum(z["employment"]) == pytest.approx(sum(z["taluk_employment"]), rel=1e-9) and sum(z["employment"]) > 1e5
    assert all(v > 0 for v in z["output_nom"])


# ---- A17: the steer route for a company in a named taluk
CANARA = {"company_id": "canara_pharma", "name": "Canara Pharmaceuticals Ltd", "recipe": "pharma_formulation", "taluk": "mangalore", "from": "1962-02",
          "equity_lakh": 30, "loan_lakh": 50, "capex_lakh": 70, "build_months": 6, "tranches": [{"from": "1962-04", "equity_lakh": 5, "loan_lakh": 10, "capex_lakh": 20}]}


def test_a17_spawn_company_steer_item_is_validated():
    from kerala_sim.core_v3 import cluster_firms as F
    for bad in ({"taluk": "nowhere"}, {"recipe": "no_such"}, {"ownership": {"state": 0.5}}, {"from": "1964-1"}, {"kind": "mixed"}, {"loan_lakh": -1}, {"bank": "x"},
                {"tranches": [{"from": "1962-01", "equity_lakh": 1}]}):
        with pytest.raises(ValueError):
            F.validate({**CANARA, **bad})
    assert "taluk = \"mangalore\"" in F.blueprint(F.validate(CANARA))


def test_a17_the_steer_route_spawns_the_company_in_its_taluk_in_its_month():
    from kerala_sim.core_v3 import econ_rs_core, year
    sim = build(seed=1962, levers=_L2())
    year.apply_steer(sim, {"year": 1962, "spawn_company": [{"id": "cl-canara", "spawn_company": CANARA}]}, "approved", 1962)
    assert len(sim.state.hist["rs_scheduled"]) == 5
    year.apply_steer(sim, {"year": 1962, "spawn_company": [{"id": "cl-canara", "spawn_company": CANARA}]}, "approved", 1962)   # applied once
    assert len(sim.state.hist["rs_scheduled"]) == 5
    seen = []
    orig = econ_rs_core._write
    econ_rs_core._write = lambda s, e, out: (orig(s, e, out), seen.append({c["id"]: c for c in out["companies"]}))
    try:
        for _ in range(5):
            sim.step()
    finally:
        econ_rs_core._write = orig
    assert "canara_pharma" not in seen[0] and "canara_pharma" in seen[1] and not sim.state.hist["rs_scheduled"]
    assert seen[1]["canara_pharma"]["deposits"] > 0.0


def test_a18_unlock_recipe_steer_item_opens_the_line_in_its_month():
    from kerala_sim.core_v3 import cluster_firms as F, year
    sim = build(seed=1962, levers=_L2())
    year.apply_steer(sim, {"year": 1962, "unlock_recipe": [{"id": "u1", "unlock_recipe": {"recipe": "latex_glove_line", "from": "1962-02"}}]}, "approved", 1962)
    assert F.due(sim, "1962-01") == [] and F.due(sim, "1962-02")[0]["kind"] == "UnlockRecipe"
    with pytest.raises(ValueError):
        F.schedule_unlock(sim, {"recipe": "nope", "from": "1962-02"})


def test_a19_a23_steer_items_are_validated_and_scheduled():
    from kerala_sim.core_v3 import cluster_firms as F, year
    sim = build(seed=1962, levers=_L2())
    steer = {"year": 1962,
             "recipe_variant": [{"id": "v1", "recipe_variant": {"recipe": "keltron_consumer_elec", "variant": "keltron_1960s", "from": "1962-02"}}],
             "cluster_estate": [{"id": "e1", "cluster_estate": {"taluk": "aluva", "tier": "major", "from": "1962-02"}}],
             "cluster_designate": [{"id": "d1", "cluster_designate": {"taluks": ["aluva", "thrissur"], "from": "1962-02"}}],
             "cluster_tax_holiday": [{"id": "t1", "cluster_tax_holiday": {"taluks": ["mangalore"], "recipes": ["pharma_formulation"], "months": 60, "from": "1962-02"}}],
             "cluster_supplier": [{"id": "s1", "cluster_supplier": {"taluk": "aluva", "from": "1962-02"}}],
             "cluster_anchor": [{"id": "a1", "cluster_anchor": {"recipe": "keltron_consumer_elec", "taluk": "aluva", "mandate": True, "pref_lakh": 2, "pref_months": 60, "from": "1962-02"}}]}
    year.apply_steer(sim, steer, "approved", 1962)
    kinds = sorted(d["kind"] for d in F.due(sim, "1962-02"))
    assert kinds == ["AddEstate", "AddSupplierProg", "DesignateCluster", "SetAnchor", "SetRecipeVariant", "SetSiteTaxHoliday"]
    for kind, bad in (("recipe_variant", {"recipe": "pharma_formulation", "variant": "keltron_1960s", "from": "1962-02"}),
                      ("cluster_estate", {"taluk": "nowhere", "from": "1962-02"}), ("cluster_designate", {"taluks": [], "from": "1962-02"}),
                      ("cluster_anchor", {"recipe": "nope", "taluk": "aluva", "from": "1962-02"})):
        with pytest.raises(ValueError):
            F.schedule_policy(sim, kind, bad)


def test_a19_variant_runs_through_the_bridge_and_cluster_levers_are_off_by_default():
    from kerala_sim.core_v3 import cluster_firms as F, econ_rs_core, year
    L = Levers.load()
    assert float(L.at("cluster.on", "1964-01")) == 0.0 and float(L.at("cluster.era_limits", "1964-01")) == 1.0
    sim = build(seed=1962, levers=_L2(**{"cluster__on": (1, "1962-01")}))
    year.apply_steer(sim, {"year": 1962, "unlock_recipe": [{"id": "u", "unlock_recipe": {"recipe": "keltron_consumer_elec", "from": "1962-01"}}],
                           "recipe_variant": [{"id": "v", "recipe_variant": {"recipe": "keltron_consumer_elec", "variant": "keltron_1960s", "from": "1962-01"}}]}, "approved", 1962)
    for _ in range(3):
        sim.step()
    eng = econ_rs_core._engine(sim)
    assert eng is not None and not sim.state.hist["rs_scheduled"]


def test_a19_a23_a1_the_approved_1963_snapshot_restores_and_steps_1964_with_the_cluster_and_local_bodies_on():
    import pickle
    from pathlib import Path
    from kerala_sim.core_v3 import year as Y
    p = Path(__file__).resolve().parents[1] / "runs" / "v3-approved" / "1963-12" / "sim.pkl"
    if not p.is_file():
        pytest.skip("approved 1963 pickle not present")
    sim = pickle.loads(p.read_bytes())
    Y.sync_levers(sim)
    sim.levers.set("cluster.on", 1, "1964-01")
    sim.levers.set("lb.on", 1, "1964-01")
    Y.apply_steer(sim, {"year": 1964,
                        "unlock_recipe": [{"id": "u", "unlock_recipe": {"recipe": "keltron_consumer_elec", "from": "1964-01"}}],
                        "recipe_variant": [{"id": "v", "recipe_variant": {"recipe": "keltron_consumer_elec", "variant": "keltron_1960s", "from": "1964-01"}}],
                        "cluster_estate": [{"id": "e", "cluster_estate": {"taluk": "aluva", "tier": "major", "from": "1964-01"}}]}, "approved", 1964)
    lb = []
    for _ in range(3):
        sim.step()
        lb.append(sim.m.get("rs_local_bodies"))
    assert sim.state.label == "1964-03" and sim.m.get("rs_out") is not None
    assert lb[-1] and lb[-1][4] > 0.0

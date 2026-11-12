"""T-0103 step 2b: commodity balances from made-up posts (pure tests, no World)."""
from __future__ import annotations

import pytest

from kerala_sim.world import balances as bal

SPEC = bal.load_spec()


def _exp(sector, amt):
    return {"kind": "export", "frm": "row", "to": "firm", "amount_lakh": amt, "sector": sector, "engine": "econ_m"}


def test_spec_loads():
    assert {"rubber", "rice", "coconut_oil", "copra", "cashew"} <= set(SPEC["goods"])
    assert SPEC["_lines"]["rubber"]["sector"] == "plantations"
    assert all(g.get("export_line") in SPEC["_lines"] for g in SPEC["goods"].values() if g.get("export_line"))


def test_mapped_export_splits_by_weights_and_conserves():
    m = bal.month_balances([_exp("plantations", 100.0)], {}, SPEC, year=1955)
    g = m["goods"]
    assert sum(g[x]["exports"] for x in ("rubber", "tea", "pepper")) == pytest.approx(100.0)
    assert g["tea"]["exports"] == pytest.approx(100 * 0.15 / 0.297)       # .25 x .60 of .297
    assert g["coffee"]["exports"] == 0.0                                   # not live before 1956
    assert m["totals"]["exports"] == 100.0 and m["unmapped"] == []


def test_late_weight_from_1956():
    m = bal.month_balances([_exp("plantations", 100.0)], {}, SPEC, year=1956)
    assert m["goods"]["rubber"]["exports"] == pytest.approx(100 * 0.0855 / (0.5935 - 0.285 + 0.0855)) and m["goods"]["coffee"]["exports"] > 0


def test_rice_import_with_tonnes():
    p = [{"kind": "import", "frm": "gov", "to": "row", "amount_lakh": 12.5, "engine": "agriculture"}]
    m = bal.month_balances(p, {"rice_imports_t": 2500}, SPEC, year=1955)
    r = m["goods"]["rice"]
    assert r["imports"] == 12.5 and r["imports_t"] == 2500.0 and r["exports"] == 0.0
    assert "agriculture" in r["source"]["imports"]


def test_unmapped_import_lands_in_unmapped_and_totals():
    p = [{"kind": "import", "frm": "firm", "to": "row", "amount_lakh": 60.0, "engine": "econ_m"},
         {"kind": "import", "frm": "hh", "to": "row", "amount_lakh": 1.0, "engine": "government", "ref": "financing:monetary_leak"}]
    m = bal.month_balances(p, {}, SPEC, year=1955)
    assert len(m["unmapped"]) == 2 and m["totals"]["imports"] == 61.0
    assert m["goods"]["rice"]["imports"] is None


def test_residual_arithmetic_when_complete():
    c = {"output": 10.0, "imports": 5.0, "exports": 3.0, "home_use": {u: None for u in SPEC["home_use_users"]}}
    c["home_use"].update({u: 2.0 for u in SPEC["home_use_users"]})
    bal._finish(c, SPEC["home_use_users"])
    assert c["residual_complete"] and c["residual"] == pytest.approx(10 + 5 - 8 - 3)


def test_none_cells_are_not_zero():
    m = bal.month_balances([_exp("fisheries", 4.0)], {}, SPEC, year=1955)
    f = m["goods"]["fish"]
    assert f["output"] is None and f["residual"] is None and not f["residual_complete"]
    assert "output" in f["missing"] and "imports" in f["missing"]


def test_consumption_post_is_household_home_use():
    p = [{"kind": "consumption:rice", "frm": "hh", "to": "firm", "amount_lakh": 7.0, "sector": "rice_food"}]
    m = bal.month_balances(p, {}, SPEC, year=1956)
    assert m["goods"]["rice"]["home_use"]["households"] == 7.0
    assert m["goods"]["rice"]["home_use"]["government"] is None


def test_year_sums_months_and_keeps_none():
    months = {f"1955-{i:02d}": {"posts": [_exp("cashew", 10.0)], "indicators": {"rubber_output_t": 100.0}} for i in (1, 2, 3)}
    y = bal.year_balances(months, SPEC)
    assert y["goods"]["cashew"]["exports"] == pytest.approx(30.0)
    assert y["goods"]["rubber"]["output_t"] == 300.0
    assert y["goods"]["tea"]["output_t"] is None and y["totals"]["exports"] == 30.0 and y["n_months"] == 3

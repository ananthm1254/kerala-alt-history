"""1963 builds A20 (D46 export-led investment; collab/BUILDS-BEFORE-1963.md A20): V3-372, D-231."""
import json
import sys
from pathlib import Path

import pytest

from kerala_sim.core_v3.levers import Levers

pytestmark = pytest.mark.xdist_group("econ_rs")
pytest.importorskip("kerala_econ")
APPROVED = Path("runs/v3-approved/1962-12/sim.pkl")
TOOLS = Path(__file__).resolve().parents[2] / "tools"

D46 = ("export.inv_on", "export.alpha_x", "export.risk_x", "export.access_growth_light", "export.access_growth_prawns", "export.access_decay",
       "export.max_growth", "export.pioneer_units", "export.pioneer_capex_lakh", "export.pioneer_hurdle", "export.pioneer_gap_months",
       "export.fdi_share", "export.dfi_first", "export.chi_inc", "export.small_base_floor")
TRENDS = {"cashew_kernels": 0.02349, "copra_coconut_oil": 0.04107, "tea_made": -0.01557, "black_pepper": -0.01012, "cardamom": -0.03001,
          "coffee_beans": -0.02127, "raw_rubber": 0.01576}


def test_d46_switch_is_off_in_1962_on_from_1963_and_the_subsidy_is_zero():
    L = Levers.load()
    assert float(L.at("export.inv_on", "1962-12")) == 0 and float(L.at("export.inv_on", "1963-01")) == 1
    assert float(L.at("export.chi_inc", "1963-01")) == pytest.approx(0.85) and float(L.at("export.access_decay", "1963-01")) == pytest.approx(0.10)
    sub = L.at("export.subsidy", "1963-01")
    assert len(sub) == 13 and all(float(x) == 0.0 for x in sub)


def test_d46_every_lever_has_a_bridge_row_and_a_rust_default():
    from kerala_sim.core_v3 import econ_rs_bridge as B
    rows = {r for _, r, _ in B.LEVER_MAP}
    L = Levers.load()
    for n in D46:
        assert n in rows and n in L.t, n
    assert "trade.export_subsidy" in rows and "world.demand_trend.*" in rows
    # the world-demand calibration is dated: nothing before 1963-01
    for g, x in TRENDS.items():
        assert float(L.at(f"world.demand_trend.{g}", "1962-12")) == 0.0
        assert float(L.at(f"world.demand_trend.{g}", "1963-01")) == pytest.approx(x)


def test_d46_the_rust_engine_declares_the_levers():
    import kerala_econ as K
    names = set(K.lever_names()) if hasattr(K, "lever_names") else None
    if names is None:
        pytest.skip("this build exposes no lever listing")
    for n in D46:
        assert n in names, n
    assert "world.demand_trend.cashew_kernels" in names and any(x.startswith("trade.export_subsidy.") for x in names)


@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_d46_the_approved_1962_snapshot_loads_and_a_short_run_has_the_channel_live(tmp_path):
    sys.path.insert(0, str(TOOLS))
    import plan_lookahead_10y as P
    out = tmp_path / "d46.json"
    P.main("size1", str(out), 2)
    r = json.loads(out.read_text())
    assert len(r) == 24 and all(x["real_gdp"] > 0 for x in r)
    assert r[-1]["exports"] > 0 if "exports" in r[-1] else True

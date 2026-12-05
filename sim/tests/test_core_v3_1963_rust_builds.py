"""1963 builds, Rust track (collab/BUILDS-BEFORE-1963.md A17, A18, A12-D, A5-A8, A14, A1): V3-329 onward, D-217 onward."""
import json
import sys
from pathlib import Path

import pytest

from kerala_sim.core_v3.levers import Levers

pytestmark = pytest.mark.xdist_group("econ_rs")
pytest.importorskip("kerala_econ")
APPROVED = Path("runs/v3-approved/1962-12/sim.pkl")
TOOLS = Path(__file__).resolve().parents[2] / "tools"

BUILDS_1963_SWITCHES = ("fx.priority_waterfall_on",)           # ON from 1963-01, off in the 1962 replay (mode 0 never reads them)


def test_w1_levers_off_in_1962_on_from_1963_and_the_crisis_route_is_neutral():
    L = Levers.load()
    assert float(L.at("fx.priority_waterfall_on", "1962-12")) == 0 and float(L.at("fx.priority_waterfall_on", "1963-01")) == 1
    for k in ("bop.imf_standby.on", "bop.consortium.on"):                 # canon choices, neutral until a halt sets them
        assert float(L.at(k, "1972-12")) == 0
    assert float(L.at("fx.export_input_retention", "1963-01")) == pytest.approx(0.65)
    assert float(L.at("fx.fuel_priority_share", "1963-01")) == pytest.approx(0.8)


def test_a18_the_rust_growth_and_fx_levers_have_bridge_rows():
    from kerala_sim.core_v3 import econ_rs_bridge as B
    rows = {r for _, r, _ in B.LEVER_MAP}
    for need in ("fx.regime", "fx.crawl_cover_k", "fx.auto_devalue_step", "fx.capital_licence_cap", "fx.gold_licence_cap", "tfp.on",
                 "tfp.edu_scale", "tfp.fdi_scale", "tfp.lbd_scale", "tfp.base_scale", "invest.scale", "labour.train_scale", "fiscal.rule_on",
                 "construction.plan_capital_share", "prod.tfp.*", "bop.imf_standby_on", "bop.consortium_on", "fx.priority_waterfall_on"):
        assert need in rows, need
    lv = Levers.load()
    for name in ("fx.crawl_cover_k", "tfp.edu_scale", "invest.scale"):
        assert B.ensure_lever(lv, name)


@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_t1_a_size2_plan_without_aid_does_not_collapse_through_the_port(tmp_path):
    """T1 (A17 guard): the 1968 spiral (exports -90% in a month, output -70%) does not happen. Exports never fall under half of their
    trailing three-month mean and the cover stays positive; January's dips are crop seasonality, not a fault (V3-329)."""
    sys.path.insert(0, str(TOOLS))
    import plan_lookahead_10y as P
    out = tmp_path / "t1.json"
    P.main("size2", str(out), 6)
    r = json.loads(out.read_text())
    ex = [x["export_value"] for x in r]
    assert min(ex[i] / (sum(ex[i - 3:i]) / 3) for i in range(3, len(ex))) > 0.5
    assert min(x["cover"] for x in r) > 0.8
    gdp = [x["real_gdp"] for x in r]
    assert min(gdp[24:]) > 0.5 * sum(gdp[:12]) / 12

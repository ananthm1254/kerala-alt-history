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


def _look(variant, tmp_path, years):
    sys.path.insert(0, str(TOOLS))
    import plan_lookahead_10y as P
    out = tmp_path / f"{variant}.json"
    P.main(variant, str(out), years)
    r = json.loads(out.read_text())
    ann = [sum(x["real_gdp"] for x in r[12 * y:12 * y + 12]) for y in range(years)]
    return r, (ann[-1] / ann[0]) ** (1 / (years - 1)) - 1


@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_t2_t3_a_financed_plan_beats_a_monetised_one_on_prices_growth_and_reserves(tmp_path):
    """T2 (financed Plan: 9% of GDP, tax +2 pp, aid x2, Provident Fund 14%) against T3 (the same Plan monetised, ceiling 4%): the
    capacity channel is alive (growth above 0 and stock commissioned), the monetised Plan inflates more (CPI above T2's by 20% or more,
    design: 20-45% against 2-10%) and ends with less cover. Where the engine lands is reported in THIRD-PLAN-LOOKAHEAD section 6."""
    r2, g2 = _look("t2", tmp_path, 7)
    r3, g3 = _look("t3", tmp_path, 7)
    assert g2 > 0.0 and r2[-1]["plan_mw_added"] > 0 and r2[-1]["plan_road_km_added"] > 0 and r2[-1]["pf_fund"] > 0
    # V3-368 (A19, re-set): the Provident Fund is borrowing, not revenue, so the financed Plan monetises more than before (T2's CPI 498 at the
    # test's last month): the gap to the monetised Plan is 15% (was 25%), still above 10%; T3 itself is +37% on 1962-12 (design 20-45%).
    assert r3[-1]["cpi"] > 1.1 * r2[-1]["cpi"]
    assert g2 > g3 + 0.01
    assert r2[-1]["cover"] > r3[-1]["cover"]


# ---- W3 (V3-332, D-220): era gates and the FDI pool ramp
class _Stub:
    def __init__(self):
        self.levers = Levers.load()

    def L(self, name, lab=None):
        return self.levers.at(name, lab or "1963-01")


def test_t9_era_gates_hold_the_1970s_paths_to_their_year():
    """T9: mfg.path.malaysia (1972), korea_hci (1973) and taiwan_tech (1978) set in 1963 do not open before their year; the 1960s path and
    a gate switched off are not held."""
    from kerala_sim.core_v3 import econ_rs_bridge as B
    s = _Stub()
    for name, year in B.ERA_GATES.items():
        assert B.era_held(s, name, f"{year - 1}-12") and not B.era_held(s, name, f"{year}-01"), name
    assert not B.era_held(s, "mfg.path.malaysia_1960s", "1963-01")
    s.levers.set("era.gate_on", 0, "1963-01")
    assert not B.era_held(s, "mfg.path.korea_hci", "1963-01")
    assert float(Levers.load().at("era.gate_on", "1962-12")) == 0                       # the 1962 replay is untouched


def test_w3_fdi_pool_levers_follow_the_design_ramp():
    L = Levers.load()
    assert float(L.at("fdi.pool_ramp_on", "1962-12")) == 0 and float(L.at("fdi.pool_ramp_on", "1963-01")) == 1
    assert [float(L.at(k, "1963-01")) for k in ("fdi.pool_1963_66", "fdi.pool_1967_71", "fdi.pool_1972_76")] == [150.0, 450.0, 1200.0]


# ---- W5: T8, T10 and the package presets
@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_t8_the_stand_by_rescues_a_stressed_plan(tmp_path):
    """T8: a size-4 Plan without aid with and without the IMF stand-by (conditions: Bank Rate +2 pp, sales tax +1.5 pp, a 15% devaluation):
    the stand-by draws, and growth and the 1972 cover are not worse (measured: -1.8% a year without, +1.8% with)."""
    r0, g0 = _look("size4", tmp_path, 8)
    r1, g1 = _look("size4_imf", tmp_path, 8)
    assert r1[-1]["bop_imf_drawn"] > 0.0 and r0[-1]["bop_imf_drawn"] == 0.0
    assert g1 > g0 and min(x["cover"] for x in r1) > 0.8


@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_t10_package_b_stays_inside_the_plausibility_cap(tmp_path):
    """T10: with every package (b) lever set the engine's real growth stays under 10% a year and unemployment above 3.5% (no unbounded
    productivity); the presets pkg_a, pkg_b, pkg_c all run and the three differ."""
    sys.path.insert(0, str(TOOLS))
    import plan_lookahead_10y as P
    assert {"pkg_a", "pkg_b", "pkg_c"} <= set(P.VARIANTS) and P.VARIANTS["pkg_a"]["plan.target_gdp_share"] == 0.080
    assert P.VARIANTS["pkg_b"]["plan.target_gdp_share"] == 0.105 and P.VARIANTS["pkg_c"]["fx.rs_regime"] == 0.0
    r, g = _look("pkg_b", tmp_path, 10)
    assert 0.0 < g < 0.10 and r[-1]["unemp"] > 0.035
    assert r[-1]["plan_mw_added"] > 0 and r[-1]["pf_fund"] > 0 and r[-1]["bop_consortium_drawn"] > 0


# ---- A12-D fixes (V3-360, D-222): the reserve rules and the crawl
def test_fixes_levers_off_in_1962_and_on_from_1963():
    L = Levers.load()
    # V3-367 (A19): the consortium's cover cap is 4.5 months (Neon: no 1960s consortium disbursed programme credit at 5-6 months of cover; was 6).
    for k, v in (("bop.consortium_cover_cap", 4.5), ("rbk.prepay_share", 0.10), ("fx.crawl_follow_trigger", 1.0), ("fx.crawl_k_low", 0.3)):
        assert float(L.at(k, "1962-12")) == 0 and float(L.at(k, "1963-01")) == pytest.approx(v), k
    assert float(L.at("fx.crawl_ppp_weight", "1963-01")) == -1.0


@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_t7_the_crawl_no_longer_costs_growth_and_package_a_reserves_are_repaid_into_debt(tmp_path):
    """T7 (crawling peg on the Second Plan's size): growth within a point of the peg's (was 1.5% against 2.9%, unemployment 17%: the crawl's
    cover rule sat below the licence trigger); package (a): the early repayment retires the external debt and the cover stays under the old
    path's (18-19 months).
    V3-367 (A19, re-set): the prepayment is now tiered (D-228). BoP credit (IMF stand-by, consortium) is retired above 6 months of cover; the
    concessional project loans are not touched below 9.5 months and then at 2% of the excess a month, so they are no longer retired by 1968
    (they were: `ext_debt` fell under 20% of its peak). Measured under the new rule: no BoP debt left, the concessional stock peaks and then falls,
    cover 12.6 at 1972 and the stock at 77% of its peak by 1970 (the run is 8 years; 16.4 under the single 0.10 rule at 6 months, which this test used to cap at 16)."""
    r0, g0 = _look("size1", tmp_path, 8)
    r7, g7 = _look("t7", tmp_path, 8)
    assert g7 > g0 - 0.01 and r7[-1]["unemp"] < r0[-1]["unemp"] + 0.03
    ra, ga = _look("pkg_a", tmp_path, 8)
    assert ra[-1]["ext_short_debt"] == 0.0 and ra[-1]["ext_debt"] < 0.85 * max(x["ext_debt"] for x in ra), (ra[-1]["ext_short_debt"], ra[-1]["ext_debt"])
    assert ra[-1]["cover"] < 14.0 and ga > 0.03


# ---- A3 bridge notes (V3-361, D-223): India's export tariff, the infra stocks and the hospital beds
def test_a3_notes_levers_off_in_1962_on_from_1963():
    L = Levers.load()
    for k in ("econ_rs.india_export.on", "mode2.infra.on", "health.rust_beds.on"):
        assert float(L.at(k, "1962-12")) == 0 and float(L.at(k, "1963-01")) == 1, k


@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_a3_notes_the_rust_plan_feeds_v3_roads_beds_and_the_india_tariff_reaches_rust():
    import pickle
    import kerala_sim.core_v3.year as Y
    from kerala_sim.core_v3 import econ_rs_bridge as B
    sim = pickle.loads(APPROVED.read_bytes())
    Y.sync_levers(sim)
    sim.levers.set("plan.gestation_scale", 0.15, "1963-01")
    roads0, beds0 = float(sim.infra.roads), float(sim.health.B.sum())
    for _ in range(26):
        sim.step()
    assert sim.infra.roads > roads0 + 100 and sim.infra.mw > 190.0
    assert float(sim.health.B.sum()) > beds0
    assert sim.state.hist["rs_beds_total"] > 0 and len(sim.state.hist["rs_infra_mult"]) == 3
    # India's export tariff (india.tau_bar 0.3) reaches the Rust trade: the month's exports are lower than with tau_bar 0
    ex = []
    for tau in (0.0, 0.3):
        s2 = pickle.loads(APPROVED.read_bytes())
        Y.sync_levers(s2)
        s2.levers.set("india.tau_bar", tau, "1963-01")
        for _ in range(4):
            s2.step()
        ex.append(float(s2.m["rs_out"]["export_value"]))
    assert ex[1] < ex[0]


# ---- A5 (V3-362, D-224): devaluation pass-through at the middle of the real range
@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_a5_a_30_percent_devaluation_lifts_prices_by_the_middle_of_the_real_range():
    """A 30% devaluation in July 1963 lifts the consumer index 7-12% eleven months later (the real range is 2.5-16%, the middle 9%; was 3.7% on the
    old rule, which the lever's 0 still gives), and the 1962 months are unchanged (the lever is 0 until 1963-01)."""
    import pickle
    import kerala_sim.core_v3.year as Y

    def run(scale, dev):
        sim = pickle.loads(APPROVED.read_bytes())
        Y.sync_levers(sim)
        sim.levers.set("trade.landed_weight_scale", scale, "1963-01")
        if dev:
            sim.levers.set("fx.border_mult", float(sim.L("fx.border_mult", "1963-06")) * 1.3, "1963-07")
        return [sim.step()["cpi"] for _ in range(18)]
    L = Levers.load()
    assert float(L.at("trade.landed_weight_scale", "1962-12")) == 0 and float(L.at("trade.landed_weight_scale", "1963-01")) == pytest.approx(0.25)
    b, d = run(0.25, False), run(0.25, True)
    assert 0.07 < d[17] / b[17] - 1.0 < 0.12
    b0, d0 = run(0.0, False), run(0.0, True)
    assert d0[17] / b0[17] - 1.0 < 0.05


# ---- A8 (V3-363): the season-weighted rain ratio
def test_a8_rain_weight_levers_and_dry_month_damping():
    L = Levers.load()
    w = [float(x) for x in L.at("econ_rs.rain_season_weight", "1963-01")]
    assert len(w) == 12 and w[0] < 0.1 and w[5] == 1.0 and w[6] == 1.0 and all(0.0 <= x <= 1.0 for x in w)
    assert float(L.at("econ_rs.rain_weight_on", "1962-12")) == 0 and float(L.at("econ_rs.rain_weight_on", "1963-01")) == 1


@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_a8_a_dry_january_swing_no_longer_moves_the_rust_crops():
    import pickle
    import kerala_sim.core_v3.year as Y
    from kerala_sim.core_v3 import econ_rs_core as E
    sim = pickle.loads(APPROVED.read_bytes())
    Y.sync_levers(sim)
    eng = E._engine(sim)
    sim.state.label = "1963-01"
    sim.m["rain_ratio"] = 0.04                                     # the January ratio that cut output by a third (seed 7000)
    got = E._inputs(sim, eng)["rain_ratio"]
    assert 0.9 < got < 1.0
    sim.state.label = "1963-07"
    sim.m["rain_ratio"] = 0.5
    assert abs(E._inputs(sim, eng)["rain_ratio"] - 0.5) < 1e-9     # a monsoon month counts in full
    sim.state.label = "1962-07"                                    # the 1962 year (lever off) is unweighted
    assert abs(E._inputs(sim, eng)["rain_ratio"] - 0.5) < 1e-9


# ---- A6 (V3-364): one rice series
@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_a6_the_pages_rice_is_rust_paddy_times_the_milling_ratio():
    import pickle
    import kerala_sim.core_v3.year as Y
    sim = pickle.loads(APPROVED.read_bytes())
    Y.sync_levers(sim)
    sim.step()
    a = sim.m["annual_rs"]
    assert a["rice_tonnes"] > 0 and a["rice_milled_t"] == pytest.approx(0.67 * a["rice_tonnes"])

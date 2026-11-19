"""T-0051: econ_m native from 1952 (plan before the market phase, flows by sector, the input registry, the strike input, the
export duty, labour from demography, the rice profile, the plan on load)."""
from __future__ import annotations

import sys

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.econ import monthly
from kerala_sim.econ.pipeline import Model, PlanError
from kerala_sim.econ.state import SECTORS
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.engines.econ_m import EconMonthly
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

PERIODS_DIR = str(paths.SIM / "periods")
BT_DIR = str(paths.SIM / "backtests")
if BT_DIR not in sys.path:
    sys.path.insert(0, BT_DIR)
if PERIODS_DIR not in sys.path:
    sys.path.insert(0, PERIODS_DIR)
import y1951 as K  # noqa: E402

J = {s: i for i, s in enumerate(SECTORS)}


def _w1952(econ_m: EconMonthly | None = None) -> World:
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    if econ_m is not None:
        w.engines[[e.key for e in w.engines].index("econ_m")] = econ_m
        w.by_key["econ_m"] = econ_m
    return w


@pytest.fixture(scope="module")
def year1952():
    w = _w1952()
    runner.run(w, "1952-01", "1952-12", canon_source=CanonSource())
    return w


def _model() -> Model:
    return Model.new(mode="sovereign", seed=0)


def _planned(years: int = 3):
    m = _model()
    for _ in range(years):
        m.advance()
    return m, m.plan()


# ------------------------------------------------------------------------------------------------------ item 1 and 2
def test_january_is_posted_and_the_plan_is_made_before_the_market_phase(year1952):
    rec = year1952.history["1952-01"]
    kinds = {p["kind"] for p in rec["posts"] if p["engine"] == "econ_m"}
    assert {"wage:private", "wage:public", "tax:direct", "tax:indirect", "gov_purchase:budget", "export", "import",
            "transfer:remittance"} <= kinds
    assert rec["by_engine"]["econ_plan"]["stepped"] and rec["by_engine"]["econ_plan"]["mode"] == "native"
    assert rec["by_engine"]["econ_m"]["mode"] == "native"
    # econ's own January step makes no plan from the v2 month (econ_plan did)
    assert year1952.mode_of("econ_plan", 1951) == "off" and year1952.v2("econ", "1952-01")


def test_planning_twice_without_a_close_raises():
    m = _model()
    m.plan()
    with pytest.raises(PlanError):
        m.plan()
    m = _model()
    plan = m.plan()
    m.close(plan, None)
    m.plan()                                   # the next year plans once the first is closed


def test_realised_is_the_sum_of_the_posted_months_exactly(year1952):
    s = year1952.by_key["econ"].states[1952]
    realised = s.meta["realised"]
    posts = [p for lbl in labels("1952-01", "1952-12") for p in year1952.history[lbl]["posts"] if p["engine"] == "econ_m"]
    for kind, key in (("wage:private", "wage"), ("wage:public", "wage_public"), ("tax:direct", "tax_direct"),
                      ("tax:indirect", "tax_indirect"), ("gov_purchase:budget", "gov_purchase")):
        posted = sum(p["amount_lakh"] for p in posts if p["kind"] == kind)
        assert posted == pytest.approx(float(realised[key][0]) * 100.0, rel=1e-12, abs=1e-9), kind
    # and the year closed at December: econ.year of 1952 is published then
    assert year1952.state["econ"]["year"]["year"] == 1952


def test_partial_year_realised_sums_only_posted_months():
    m, plan = _planned()
    season = monthly.flat_profiles()
    months = [monthly.sector_month(plan, m, k, season) for k in range(1, 13)]
    posted = months[3:]                                    # a World loaded in April posts April..December
    r = monthly.year_totals(posted)
    assert float(np.asarray(r["wage"])[0]) == pytest.approx(sum(float(mo["wage"][0]) for mo in posted), rel=1e-12)
    assert float(np.asarray(r["wage"])[0]) < sum(float(mo["wage"][0]) for mo in months)


def test_plan_on_load_makes_econ_m_active_and_matches_the_continuous_run():
    """A World reloaded in 1951-03 re-plans 1951 (the plan is not saved): econ_m is active from the first month, and the plan
    is the one a run made in January 1951 (the fresh run halts at the February 1951 election, after planning the year)."""
    import bt_phaseA_1949_51 as B
    from kerala_sim.monthly import economy_m as eco
    w = K.load_world(1951)
    w.run_id = "world-run"
    runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())
    posts = {l: w.history[l]["shadow"]["econ_m"]["posts"] for l in labels("1951-03", "1951-12")}
    assert all(posts.values())                                       # active in every month of the replay
    replanned = w.by_key["econ"].replanned
    assert replanned is not None and replanned.year == 1951
    assert "plan" not in w.state["econ"]                             # kept on the engine: the saved and compared state is as before
    saved = dict(eco.WPI_ANCHORS)
    try:
        c = runner.make_world(seed=B.SEED)
        B.step_range(c, "1947-08", "1951-02", CanonSource(), {})
    finally:
        eco.WPI_ANCHORS.clear()
        eco.WPI_ANCHORS.update(saved)
    january = c.state["econ"]["plan"]
    assert january.year == 1951
    a, b = monthly.annual_flows(january.plan, january), monthly.annual_flows(replanned.plan, replanned)
    for key in a:
        np.testing.assert_allclose(a[key], b[key], rtol=1e-12, atol=0.0, err_msg=key)
    # and the twelve posted months of 1951 add up to the year (the posts of March..December are ten of them)
    wage = sum(p["amount_lakh"] for l in labels("1951-03", "1951-12") for p in posts[l] if p["kind"] == "wage:private")
    assert 0.8 * float(b["wage"][0]) * 100 < wage < float(b["wage"][0]) * 100


# ------------------------------------------------------------------------------------------------------ item 3
def test_year_total_of_every_flow_is_the_annual_flow_with_flat_inputs():
    m, plan = _planned()
    flows = monthly.annual_flows(plan, m)
    months = [monthly.sector_month(plan, m, k, monthly.flat_profiles(), flows=flows) for k in range(1, 13)]
    for key in ("wage", "wage_public", "tax_direct", "tax_indirect", "gov_purchase", "transfer"):
        assert sum(mo[key] for mo in months)[0] == pytest.approx(flows[key][0], rel=1e-9, abs=1e-12), key
    # seasonal profiles keep the year too
    season = monthly.profiles_v2()
    months = [monthly.sector_month(plan, m, k, season, flows=flows) for k in range(1, 13)]
    for key in ("wage", "tax_indirect", "tax_direct", "wage_public", "gov_purchase"):
        assert sum(mo[key] for mo in months)[0] == pytest.approx(flows[key][0], rel=1e-9), key


def test_validator_probe_public_cut_leaves_private_wages_and_cashew_cut_gives_its_share():
    m, plan = _planned()
    season = monthly.flat_profiles()
    flows = monthly.annual_flows(plan, m)
    base = monthly.sector_month(plan, m, 6, season, flows=flows)
    lab = np.ones(len(SECTORS))
    lab[J["public_admin_edu_health"]] = 0.5
    cut = monthly.sector_month(plan, m, 6, season, {"labour_days": lab}, flows=flows)
    assert cut["wage"][0] == pytest.approx(base["wage"][0], rel=1e-12)            # private wages unchanged
    lab = np.ones(len(SECTORS))
    lab[J["cashew"]] = 0.5
    cut = monthly.sector_month(plan, m, 6, season, {"labour_days": lab}, flows=flows)
    j = J["cashew"]
    assert cut["wage_s"][0, j] == pytest.approx(0.5 * base["wage_s"][0, j], rel=1e-12)
    assert cut["wage"][0] == pytest.approx(base["wage"][0] - 0.5 * base["wage_s"][0, j], rel=1e-12)


def test_government_flows_do_not_follow_the_rice_harvest():
    m, plan = _planned()
    flows = monthly.annual_flows(plan, m)
    season = monthly.profiles_v2()
    months = [monthly.sector_month(plan, m, k, season, flows=flows, release=monthly.release_weights()) for k in range(1, 13)]
    rice = [mo["value"][0, J["rice_food"]] for mo in months]
    assert max(rice) / min(rice) > 1.2                                            # the harvest shows in rice
    for key in ("gov_purchase", "wage_public", "transfer"):
        vals = [mo[key][0] for mo in months]
        assert max(vals) == pytest.approx(min(vals), rel=1e-12), key


def test_posts_carry_sector_and_the_trade_flows_are_posted(year1952):
    posts = [p for p in year1952.history["1952-06"]["posts"] if p["engine"] == "econ_m"]
    wages = [p for p in posts if p["kind"] == "wage:private"]
    assert wages and all(p["sector"] in SECTORS for p in wages)
    exports = [p for p in posts if p["kind"] == "export"]
    assert exports and all(p["frm"] == "row" and p["to"] == "firm" for p in exports)
    assert any(p["kind"] == "transfer:remittance" and p["frm"] == "row" and p["to"] == "hh" for p in posts)
    sm = year1952.state["econ_m"]["sector_month"]
    assert set(sm["sectors"]) == set(SECTORS) and sm["label"] == "1952-12"
    assert year1952.state["econ_m"]["inputs_applied"]["label"] == "1952-12"


def test_exports_remittances_and_imports_keep_the_ledger_reserves_with_money(year1952):
    """The ledger's RBK reserves follow money's owner figure within a lakh: the exports and remittances refill what the
    rice and other imports spend (T-0052 review note)."""
    ext = 0.0
    for lbl in sorted(year1952.history):
        if not lbl.startswith("1952"):
            continue
        # A-NG6: external development finance (Canada's Sengulam grant, Nov 1952) adds foreign exchange the trade flows did not earn
        ext += float(year1952.history[lbl]["indicators"].get("dev_external_secured_lakh") or 0.0)
        if lbl not in ("1952-01", "1952-06", "1952-12"):
            continue
        drift = year1952.history[lbl]["indicators"]["ledger_rbk_reserves_lakh"] - 4900.0 - ext
        assert abs(drift) < 140.0, (lbl, drift)   # T-0079 J4: the export-promotion demand lift adds about 3 lakh by December 1952 (123 with it, under 120 without); T-0060: the plantations supply response lifts exports (about 2% of the 4,900 lakh reserves by December 1952; was 25)


# ------------------------------------------------------------------------------------------------------ items 4 and 5
def _stub_world(state: dict):
    class W:
        def __init__(self):
            self.state, self.shadow, self.lag = state, {}, {}

        def get(self, path, reader):
            parts = path.lstrip("~").split(".")
            cur = self.state
            for p in parts:
                if not isinstance(cur, dict) or p not in cur:
                    raise KeyError(path)
                cur = cur[p]
            return cur

    return W()


def test_empty_registry_has_no_inputs():
    eng = EconMonthly(inputs=[], impacts={})
    assert eng.handles == () and eng.reads == ("~econ.year", "~econ.plan", "~commodities.month", "~rbk_policy.policy", "~phase3.month", "~phase4.month",
                                         "~builds.new_land", "~money.month", "~development.flows", "~abroad.month", "~prod.year",
                                         "plantations.output", "drivers.month")
    mult, applied = eng._channel_multipliers(_stub_world({}))
    assert applied == {} and all(np.all(v == 1.0) for v in mult.values())


def test_channel_input_power_cuts_one_sector_only():
    inp = [{"name": "toy_power", "multiplier": "power", "channel": "toy.power", "lag": 0, "sectors": ["cashew"],
            "form": "identity", "params": {}, "assumption": "A-TOY"}]
    eng = EconMonthly(inputs=inp, impacts={})
    assert "toy.power" in eng.reads
    mult, applied = eng._channel_multipliers(_stub_world({"toy": {"power": 0.9}}))
    assert applied == {"toy_power": {"cashew": 0.9}}
    m, plan = _planned()
    season, flows = monthly.flat_profiles(), monthly.annual_flows(plan, m)
    base = monthly.sector_month(plan, m, 4, season, flows=flows)
    cut = monthly.sector_month(plan, m, 4, season, mult, flows=flows)
    j = J["cashew"]
    assert cut["output"][0, j] == pytest.approx(0.9 * base["output"][0, j], rel=1e-12)
    other = [i for i in range(len(SECTORS)) if i != j]
    np.testing.assert_allclose(cut["output"][0, other], base["output"][0, other], rtol=1e-12)


def test_strike_event_reaches_labour_days_in_its_sector():
    w = _w1952()
    runner.step_month(w, Tick(1952, 1), canon_source=CanonSource())
    eng = w.by_key["econ_m"]
    assert set(eng.handles) == {"strike", "riot", "hartal", "police_firing", "epidemic_outbreak", "flood", "landslide", "cyclone"}   # T-0055 rows
    view = w.by_key["econ"].plan_view(w, 1952)
    coir_workers = float(np.asarray(view.plan.core.L)[0, J["coconut_coir"]]) * 1000.0
    ev = {"id": "ev-test-0001", "kind": "strike", "sector": "coir (Alappuzha)", "size": {"persons": 0.2 * coir_workers, "days": 25}}
    base_value = w.state["econ_m"]["sector_month"]["sectors"]["coconut_coir"]["value_lakh"]
    eng.handle(w, Tick(1952, 2), ev, None)
    runner.step_month(w, Tick(1952, 2), canon_source=CanonSource())
    feb = w.state["econ_m"]["sector_month"]["sectors"]
    applied = w.state["econ_m"]["inputs_applied"]
    assert applied["applied"]["strike"]["coconut_coir"] == pytest.approx(0.8, abs=1e-9)
    assert feb["coconut_coir"]["utilisation"] == pytest.approx(0.8, rel=1e-3)         # a flat seasonal profile; T-0062: coir also feels the IO demand of its users (0.99983 in January), so not exact
    assert feb["cashew"]["utilisation"] == pytest.approx(1.0, rel=1e-3)           # T-0062: IO demand from its user (transport-trade) moves it by 5e-5
    others = [s for s in SECTORS if s not in ("coconut_coir",)]
    assert all(applied["applied"]["strike"].get(s) is None for s in others)
    assert base_value > 0


def test_unmapped_strike_label_is_counted_not_applied():
    eng = EconMonthly(inputs=[], impacts=None)
    ev = {"id": "ev-x", "kind": "strike", "sector": "ferry boats", "size": {"persons": 10, "days": 3}}
    eng.handle(_stub_world({}), Tick(1952, 2), ev, None)
    assert eng._ev_log[0]["sector"].startswith("unmapped:") and not eng._ev_mult


def test_hazard_sector_labels_are_all_mapped():
    from kerala_sim.world.engines.econ_m import load_impacts
    import re
    src = (paths.SIM / "kerala_sim" / "world" / "kits" / "hazard_outcomes.py").read_text(encoding="utf-8")
    labels_ = re.findall(r'"((?:coir|cashew|plantations|state transport|textile mills)[^"]*)": 0\.\d+', src)
    assert len(labels_) == 5
    smap = load_impacts()["sector_map"]
    assert all(l in smap and smap[l] in SECTORS for l in labels_)


# ------------------------------------------------------------------------------------------------------ item 6
def test_export_duty_is_deducted_from_the_sector_surplus():
    m, plan = _planned()
    view = type("V", (), {"ecal": m.ecal})()
    eng = EconMonthly(inputs=[], impacts={})
    w = _stub_world({})
    w.state["commodities"] = {"month": {"duty_lakh": {"rubber": 100.0, "pepper": 20.0, "coir": 5.0}}}
    w.get = lambda path, reader, _s=w.state: _s["commodities"]["month"] if path == "~commodities.month" else (_ for _ in ()).throw(KeyError(path))
    duty = eng._duty_by_sector(w, view)
    assert duty["plantations"] == pytest.approx(120.0) and duty["coconut_coir"] == pytest.approx(5.0)


def test_surplus_after_duty_in_the_sector_month(year1952):
    sm = year1952.state["econ_m"]["sector_month"]["sectors"]
    for s, row in sm.items():
        assert row["surplus_lakh"] == pytest.approx(row["value_lakh"] - row["wage_lakh"] - row["export_duty_lakh"], abs=0.01)


# ------------------------------------------------------------------------------------------------------ item 7
def test_labour_comes_from_demography_from_1952(year1952):
    lab = year1952.state["econ"]["check"]["labour"]
    assert lab["year"] == 1952 and "demography" in lab["source"]
    dem = year1952.by_key["demography"]
    assert year1952.mode_of("demography", 1952) == "native" and year1952.mode_of("demography", 1951) == "shadow"
    # the figures econ used are demography's, and the jump against its own path is on the record
    assert lab["pop_thousand"] != lab["own_pop_thousand"]
    assert lab["wpr_pct"] == pytest.approx(lab["own_wpr_pct"], rel=1e-9)         # level unchanged at the handover (A-EC43b)
    assert dem.core is not None


def test_no_literacy_jump_at_the_handover(year1952):
    """Literacy keeps econ's level at 1952-01 (A-EC43b: the measures differ in definition) and moves with demography's schooled share."""
    lab = year1952.state["econ"]["check"]["labour"]
    assert lab["literacy"] == pytest.approx(lab["own_literacy"], abs=1e-5)   # own_literacy is stored to 5 places
    assert lab["demography_literacy"] != pytest.approx(lab["own_literacy"], abs=0.01)     # the raw measures do differ
    assert lab["lit_dem_ref"] == pytest.approx(lab["demography_literacy"], abs=1e-5)


def test_literacy_moves_by_demographys_change_only():
    """1952-53: econ's literacy input of 1953 minus that of 1952 equals the change of demography's schooled share (the own path
    does not add its trend: the level is frozen at the handover, T-0051 review)."""
    w = _w1952()
    runner.run(w, "1952-01", "1953-01", canon_source=CanonSource())
    lab = w.state["econ"]["check"]["labour"]
    assert lab["year"] == 1953
    first = w.by_key["econ"].model.ext_labour[1952]["literacy"]
    assert lab["own_lit_ref"] == pytest.approx(first, abs=1e-9)
    assert lab["literacy"] - first == pytest.approx(lab["demography_literacy"] - lab["lit_dem_ref"], abs=1e-9)
    assert lab["literacy"] != pytest.approx(first, abs=1e-9)


def test_january_plan_sees_the_december_debt_service_entry():
    """The load at the turn of the year has no lagged values; the plan reads the held ledger instead (T-0051 review)."""
    w = _w1952()
    runner.run(w, "1952-01", "1952-01", canon_source=CanonSource())
    assert "DEV-1952-debt" in [e.id for e in w.by_key["econ"].model.ledger]


# ------------------------------------------------------------------------------------------------------ item 8
def test_rice_profile_applies_to_the_paddy_share_only():
    k = monthly.paddy_share()
    assert k == pytest.approx(779.0 / (779.0 + 242.0), rel=1e-12)                 # A-EC9 crop areas
    legacy, v2 = monthly.profiles_from(), monthly.profiles_v2()
    j = J["rice_food"]
    assert v2[:, j].mean() == pytest.approx(1.0, rel=1e-12)
    assert v2[:, j].min() >= (1.0 - k) - 1e-12 and v2[:, j].min() > 0.0
    np.testing.assert_allclose(v2[:, [i for i in range(len(SECTORS)) if i != j]],
                               legacy[:, [i for i in range(len(SECTORS)) if i != j]])
    # no month's rice_food value falls to zero in the native year
    m, plan = _planned()
    flows = monthly.annual_flows(plan, m)
    vals = [monthly.sector_month(plan, m, k_, v2, flows=flows)["value"][0, j] for k_ in range(1, 13)]
    assert min(vals) > 0.0


def test_demography_anchor_is_the_end_1951_population():
    """The 1952-01 anchor of the native demography equals the legacy population's end-1951 state (1 January 1952), not the
    year before (T-0051 review): within 0.1% of its `next` groups, and within one month of growth (0.3%) of the canon population_m of 1951-12 (17.983 m)."""
    w = _w1952()
    runner.run(w, "1952-01", "1952-01", canon_source=CanonSource())
    assert w.by_key["population"].groups_by_year[1952]["jan"] == w.by_key["population"].groups_by_year[1951]["next"]
    jan1952 = sum(sum(d.values()) for d in w.by_key["population"].groups_by_year[1951]["next"].values())
    lab = w.state["econ"]["check"]["labour"]
    assert lab["pop_thousand"] * 1000.0 == pytest.approx(jan1952, rel=1e-3)
    # population_m of 1951-12 (17.983 m) is the December point of the interpolation to this January: one month of growth below it
    assert jan1952 / 1e6 == pytest.approx(17.983, rel=3e-3)

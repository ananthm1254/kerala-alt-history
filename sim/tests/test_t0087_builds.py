"""Tests for T-0087, the 1954 builds: irrigation and flood control, W-1E, foreign loans and the debt-service check, the hidden high-range items,
the Liberation Day and the SRC news."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import highrange
from kerala_sim.world import news as NEWS
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.engines.builds import Builds
from kerala_sim.world.kits import development as dk
from kerala_sim.world.kits import first_plan as fp
from kerala_sim.world.runner import step_month


class FixedRNG:
    def __init__(self, x, n=4):
        self.x, self.n = x, n

    def random(self):
        return self.x

    def integers(self, lo, hi):
        return self.n


@pytest.fixture(scope="module")
def world_1954_09():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1954.yaml", 1954), 1954)
    src = CanonSource()
    for lb in labels(ST.first_label(w), "1954-09"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
    return w


# ---- item 1: irrigation and flood control
def test_projects_load_and_are_hidden_before_1954():
    cfg = dk.load()
    ids = {p["id"] for p in cfg["projects"]}
    assert {"tc_irrigation_batch", "malampuzha", "thottappally_spillway", "neriamangalam_investigation", "transmission_line", "rhc_batch_4", "engineering_college"} <= ids
    assert {p["id"] for p in dk.live_cfg(cfg, "1953-12")["projects"]} == {p["id"] for p in cfg["projects"] if "active_from" not in p}
    assert "tc_irrigation_batch" not in dk.new_state(cfg)["projects"]          # the approved 1951-53 state files are unchanged


def test_review_figures_are_in_the_batch_rows():
    p = {x["id"]: x for x in dk.load()["projects"]}
    assert p["tc_irrigation_batch"]["cost_lakh"] == 578.0 and p["tc_irrigation_batch"]["irrigated_acres"] == 109800 and p["tc_irrigation_batch"]["stabilised_acres"] == 56000
    assert p["thottappally_spillway"]["protected_acres"] == 125000 and p["thottappally_spillway"]["kind"] == "flood_control"


def test_works_output_ramps_after_completion():
    cfg = dk.live_cfg(dk.load(), "1955-01")
    st = dk.new_state(cfg)
    for p in cfg["projects"]:
        st["projects"].setdefault(p["id"], dk._fresh_project_state(p))
    assert dk.works_output(cfg, st, "1955-01", 36)["protected_acres"] == 0.0
    st["projects"]["thottappally_spillway"].update(status="open", done_label="1954-12")
    assert dk.works_output(cfg, st, "1955-06", 36)["protected_acres"] == pytest.approx(125000 * 6 / 36)
    assert dk.works_output(cfg, st, "1960-01", 36)["protected_acres"] == pytest.approx(125000)
    assert dk.works_output(dk.live_cfg(dk.load(), "1953-12"), st, "1953-12", 36) is None       # no key before 1954


def test_rice_yield_and_flood_loss_follow_the_acres():
    w = {"irrigated_acres": 109800.0, "stabilised_acres": 56000.0, "protected_acres": 121000.0}
    assert fp.rice_multiplier(None, 766800.0) == 1.0 and fp.flood_loss_factor(None) == 1.0
    m = fp.rice_multiplier(w, 766800.0)
    assert 1.01 < m < 1.05
    assert fp.flood_loss_factor({"protected_acres": 125000.0}) == pytest.approx(0.5)
    assert fp.flood_loss_factor({"protected_acres": 62500.0}) == pytest.approx(0.75)


def test_thottappally_completes_in_december_1954(world_1954_09):
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1954.yaml", 1954), 1954)
    src = CanonSource()
    for lb in labels(ST.first_label(w), "1955-02"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
    st = w.by_key["development"].state["projects"]["thottappally_spillway"]
    assert st["done_label"] == "1954-12"
    irr = w.get("development.irrigation", "agriculture")
    assert irr["protected_acres"] > 0 and irr["irrigated_acres"] == 0.0


# ---- item 2: W-1E
def test_land_sales_total_100k_acres_by_crop():
    tot, per_year = {}, 0.0
    for i in range(80):
        lb = fp.label_of(fp.month_index("1954-08") + i)
        for k, v in fp.monthly_acres(lb).items():
            tot[k] = tot.get(k, 0.0) + v
    assert sum(tot.values()) == pytest.approx(100000)
    assert tot["rubber"] == pytest.approx(62000) and tot["coffee"] == pytest.approx(12000) and tot["pepper_spices"] == pytest.approx(6000)
    assert sum(sum(fp.monthly_acres(fp.label_of(fp.month_index("1955-01") + i)).values()) for i in range(12)) == pytest.approx(20000)
    assert fp.monthly_acres("1954-07") == {}
    ha = fp.plant_ha({"rubber": 1000.0, "cardamom": 500.0})
    assert ha["rubber"] == pytest.approx(1000 * 0.9 * 0.404686) and ha["tea"] == 0.0 and "cardamom" not in ha


def test_pfc_line_follows_the_fact():
    assert fp.pfc_line("arranged") == 400.0 and fp.pfc_line("partly") == 200.0 and fp.pfc_line("not arranged") == 0.0 and fp.pfc_line(None) == 0.0


def test_builds_engine_sells_land_and_plants_it(world_1954_09):
    b = world_1954_09.by_key["builds"]
    assert b.s["sold"]["rubber"] == pytest.approx(2 * 1033.33333, rel=1e-3) or b.s["sold"]["rubber"] > 0
    assert "pfc" in world_1954_09.get("builds.institutions", "x")["founded"]
    # the lagged planting: nothing is planted in 1954 (the first sale is August 1954, the lag 12 months)
    assert sum(world_1954_09.get("builds.plantings", "plantations")["ha"].values()) == 0.0


def test_plantings_reach_the_plantations_engine():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1954.yaml", 1954), 1954)
    src = CanonSource()
    for lb in labels(ST.first_label(w), "1955-10"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
    pl = w.by_key["plantations"]
    assert pl.new_ha.get("rubber", 0.0) > 0.0                     # sold 1954-08, planted from 1955-09
    assert w.by_key["builds"].s["proceeds_lakh"] > 0
    assert any(e["id"] == "BLD-1955-landsales" for e in w.by_key["builds"].ledger)


# ---- item 3: foreign loans and the debt-service check
def test_transmission_line_reads_the_three_menu_facts():
    cfg = dk.live_cfg(dk.load(), "1954-01")
    st = dk.new_state(cfg)
    for p in cfg["projects"]:
        st["projects"].setdefault(p["id"], dk._fresh_project_state(p))
    facts = {"london_loan_1954": "raised", "colombo_transmission": "granted", "wb_power_1954": "approved"}
    rng = np.random.default_rng(1)
    st, out = dk.month_step(cfg, st, "1954-01", 0.0, facts, None, None, rng)
    assert st["projects"]["transmission_line"]["status"] == "building"
    fin = st["projects"]["transmission_line"]["finance"]
    assert fin == {"0": "secured", "1": "secured", "2": "secured", "3": "refused"}      # the smaller London loan is refused when the full one is raised
    assert out["external_loan_lakh"] > 0 and out["external_grant_lakh"] > 0
    assert any(l["source"] == "london_market" for l in st["loans"])


def test_debt_ratio_and_breach():
    assert fp.debt_ratio(5.0, 100.0) == 0.05 and not fp.breach(0.05, 0.05) and fp.breach(0.0501, 0.05)
    assert fp.debt_ratio(1.0, 0.0) == 0.0


class _W:
    def __init__(self, paid):
        self.halt = None
        self.by_key = {"development": type("D", (), {"state": {"debt_paid": {"1956": paid}}})()}
        self.out = {}

    def put(self, k, v, who):
        self.out[k] = v


def _check(paid, exports):
    from kerala_sim.world.contract import Result
    b = Builds()
    b.s["exports"]["1956"] = exports
    w, res, ind = _W(paid), Result(), {}
    b._debt_check(w, Tick(1957, 1), fp.cfg(), res, ind)
    return w, res, ind


def test_debt_check_halts_above_five_percent():
    w, res, ind = _check({"interest_lakh": 30.0, "principal_lakh": 30.0}, 1000.0)           # 6%
    assert ind["ext_debt_service_ratio"] == pytest.approx(0.06)
    assert w.halt and "exceeds 5%" in w.halt["reason"] and res.proposals[0]["kind"] == "debt_service_breach"


def test_debt_check_passes_below_five_percent():
    w, res, ind = _check({"interest_lakh": 20.0, "principal_lakh": 20.0}, 1000.0)           # 4%
    assert w.halt is None and not res.proposals and w.out["builds.debt_check"]["breach"] is False


# ---- items 4-5: the hidden high-range settlement and its exposure
def _pw(w):
    return w.by_key["politics"].pw


def test_settlement_pace():
    assert sum(fp.families_in(fp.label_of(fp.month_index("1954-08") + i)) for i in range(53)) == pytest.approx(8000)
    assert fp.families_in("1954-07") == 0.0 and fp.families_in("1960-01") == 80.0


def test_settlement_moves_adults_into_the_high_range_cells(world_1954_09):
    pw = _pw(world_1954_09)
    names = list(pw.E.seats["name"])
    d, p = names.index("Devikulam"), names.index("Peerumade")
    hr = pw.highrange
    assert hr["settled"]["Devikulam"] > 0 and hr["settled"]["Peerumade"] > hr["settled"]["Devikulam"]
    assert pw.E.seats.at[d, "malayalam"] > 0.186 and pw.E.seats.at[p, "malayalam"] > 0.525
    # people are moved, not made: what the high ranges gained the midland seats lost
    assert hr["removed_from"] == pytest.approx(sum(hr["adults"].values()))
    # the language correction (A-RG13) runs every month and must not undo it: one more month, the share holds
    held = float(pw.E.seats.at[d, "malayalam"])
    from kerala_sim.politics import regional
    assert regional.correct_languages(pw) == [] and float(pw.E.seats.at[d, "malayalam"]) == held


def test_the_tamil_share_of_the_high_range_seats_falls_with_the_settlement():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1954.yaml", 1954), 1954)
    src = CanonSource()
    for lb in labels(ST.first_label(w), "1954-07"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
    pw = _pw(w)
    m = next(x for x in pw.movements if x.key == "tamil_taluk")
    names = list(pw.E.seats["name"])
    d = names.index("Devikulam")
    share = lambda: (pw.E.W[d] * m.target_mask(pw)[d]).sum() / pw.E.W[d].sum()      # the movement's target population is read live from the cells
    before, mal0 = share(), float(pw.E.seats.at[d, "malayalam"])
    for _ in range(12):
        highrange._settle(pw, Tick(1954, 8), 600.0, highrange.cfg())
    assert share() < before and float(pw.E.seats.at[d, "malayalam"]) > mal0
    assert share() == pytest.approx(1.0 - float(pw.E.seats.at[d, "malayalam"]))


def test_hidden_items_leave_no_trace_in_indicators_or_events(world_1954_09):
    words = ("settle", "colonis", "practice", "bias", "highrange", "high_range", "patta", "minority")
    for lb in labels("1954-01", "1954-09"):
        h = world_1954_09.history[lb]
        for k in h["indicators"]:
            assert not any(x in k.lower() for x in words), k
        for e in h.get("events", []):
            if "Colonisation Scheme" in e["text"]:
                continue                                              # the public face is a visible fact
            assert "bias" not in e["text"].lower() and "favoured" not in e["text"].lower()
        for p in h.get("proposals", []) or []:
            assert p.get("kind") != "highrange_exposed"


def test_exposure_hazard_rises_and_is_base_five_percent():
    assert fp.exposure_probability(1.0) == pytest.approx(1 - np.exp(-0.05 / 12))
    assert fp.cfg()["high_range"]["hazard"]["mult_cap"] == 1.0           # A-HX1d: the user's flat 5% a year
    assert fp.exposure_multiplier(5.0, 1.0, 1e6) == 1.0
    import copy
    c = copy.deepcopy(fp.cfg()); c["high_range"]["hazard"]["mult_cap"] = 4.0   # the rises still work if uncapped
    lo = fp.exposure_multiplier(0.25, 0.2, 0.0, c)
    assert lo == 1.0
    assert fp.exposure_multiplier(0.5, 0.2, 0.0, c) > lo and fp.exposure_multiplier(0.25, 0.4, 0.0, c) > lo and fp.exposure_multiplier(0.25, 0.2, 4000.0, c) > lo
    assert fp.exposure_multiplier(5.0, 1.0, 1e6, c) == 4.0


def test_exposure_unhides_and_fires_the_shocks():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1954.yaml", 1954), 1954)
    src = CanonSource()
    for lb in labels(ST.first_label(w), "1954-08"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
    pw = _pw(w)
    m = next(x for x in pw.movements if x.key == "tamil_taluk")
    org0, rad0 = m.org, m.radicalism
    out = highrange.step(pw, Tick(1954, 9), FixedRNG(0.0))                 # u = 0 is always below the hazard
    assert pw.highrange["exposed"] == "1954-09"
    assert m.org > org0 and m.radicalism > rad0
    news = out["news"][0]["event"]
    assert news["grievance"]["language"] > 0 and news["grievance"]["india"] > 0 and news["approval"] < 0
    kinds = [p["kind"] for p in pw.proposals]
    assert "highrange_exposed" in kinds and "assembly_inquiry" in kinds
    assert out["draws"][0]["outcome"] == "exposed" and out["events"] and "Colonisation" in out["events"][0]
    again = highrange.step(pw, Tick(1954, 10), FixedRNG(0.0))              # only once
    assert not again["news"]


def test_no_exposure_without_the_draw():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1954.yaml", 1954), 1954)
    src = CanonSource()
    for lb in labels(ST.first_label(w), "1954-08"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
    pw = _pw(w)
    out = highrange.step(pw, Tick(1954, 9), FixedRNG(0.999))
    assert pw.highrange["exposed"] is None and not out["news"] and not out["draws"]


# ---- item 6: the practice gap
def test_practice_gap_is_constant_inputs_from_1954():
    assert highrange.gap_events("1953-12") == []
    ev = highrange.gap_events("1954-01")
    assert len(ev) == 3
    assert ev[0]["grievance"]["jobs"] == pytest.approx(0.4 * 0.15)
    assert ev[1]["grievance"]["language"] == 0.06 and ev[2]["target"]["seats"] == ["Devikulam", "Peerumade", "Udumbanchola"]
    assert all(set(e["target"]).issubset({"language", "division", "seats"}) for e in ev)


def test_practice_gap_raises_the_language_grievance_of_the_other_cells():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1954.yaml", 1954), 1954)
    src = CanonSource()
    for lb in labels(ST.first_label(w), "1954-03"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
    pw = _pw(w)
    lang = pw.griev["language"]
    mal, oth = lang[..., 0], lang[..., 1]
    tr = np.array(pw.E.div) == 0
    assert oth[tr].mean() > mal[tr].mean()


# ---- item 7: the Liberation Day
def test_police_weights_follow_restraint_and_radicalism():
    assert fp.police_restraint() == 0.6
    w = fp.police_weights(0.6, 0.2)
    assert sum(w.values()) == pytest.approx(1.0)
    assert fp.police_weights(0.6, 0.8)["firing"] > w["firing"]
    assert fp.police_weights(0.3, 0.2)["firing"] < w["firing"]
    assert fp.draw_outcome(w, 0.0) == "dispersal" and fp.draw_outcome(w, 0.999) == "firing"


def test_liberation_day_is_drawn_and_goes_to_the_user():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1954.yaml", 1954), 1954)
    src = CanonSource()
    for lb in labels(ST.first_label(w), "1954-07"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
    pw = _pw(w)
    m = next(x for x in pw.movements if x.key == "tamil_taluk")
    out = highrange.step(pw, Tick(1954, 8), FixedRNG(0.999, n=5))
    assert pw.highrange["liberation"]["outcome"] == "firing" and pw.highrange["liberation"]["deaths"] == 5
    assert m.repression == pytest.approx(0.6)
    assert any(p["kind"] == "liberation_day" and p["shock"]["deaths"] == 5 for p in pw.proposals)
    assert "5 die" in out["events"][0] and out["news"][0]["event"]["approval"] < 0


def test_liberation_day_draw_in_the_run(world_1954_09):
    lib = _pw(world_1954_09).highrange["liberation"]
    assert lib["label"] == "1954-08" and lib["outcome"] in ("dispersal", "lathi_charge", "firing")
    assert any(p.get("kind") == "liberation_day" for p in _pw(world_1954_09).proposals)


# ---- item 8: the SRC news
def test_src_news_1954_05():
    cfg = NEWS.load(paths.SIM / "params" / "news_1954.yaml")
    items = NEWS.dated_for("1954-05", cfg)
    assert len(items) == 1 and items[0]["event"]["grievance"]["language"] > 0 and items[0]["left"] == 6
    assert NEWS.dated_for("1954-04", cfg) == []


# ---- B5: the growth refit (A-EC-G3)
def test_growth_refit_starts_in_1954():
    gr = fp.cfg()["growth_refit"]
    assert gr["from"] == 1954 and 0.0 < gr["trend_add"] < 0.02
    import yaml
    tp = yaml.safe_load((paths.SIM / "params" / "econ_production.yaml").read_text(encoding="utf-8"))["tfp"]
    assert tp["trend_add"] == 0.0                                  # the standalone model does not move


def test_finance_answer_wording_and_silent_leg():
    from kerala_sim.world.engines import development as dev
    base = {"kind": "finance refused", "name": "Line", "source": "world_bank"}
    assert "declines" in dev.event_text({**base, "outcome": "declined"})
    assert "declines" in dev.event_text({**base, "outcome": None})
    assert "makes no commitment (study first)" in dev.event_text({**base, "outcome": "study first"})
    tl = {p["id"]: p for p in dk.load()["projects"]}["transmission_line"]
    legs = [f for f in tl["finance"] if f["fact"] == "london_loan_1954"]
    assert [f.get("silent_on", []) for f in legs] == [[], ["raised"]]


def test_frontier_smoothed_from_1956_only():
    # A-EC-G4: India's yearly TFP swings no longer pass into Kerala from 1956; the approved years keep the raw series
    from kerala_sim.econ import drivers as D, production as P
    gr = fp.cfg()["growth_refit"]["frontier_smooth"]
    assert gr["from"] == 1956 and gr["window"] == 11 and -0.01 < gr["trend_add"] < 0.0
    par = P.load_params()
    raw = {y: D.drivers(y, par).g_india for y in (1955, 1958)}
    par["tfp"]["frontier_smooth_from"] = 1956
    sm = {y: D.drivers(y, par).g_india for y in (1955, 1958)}
    assert sm[1955] == raw[1955]                                    # before `from`, unchanged
    assert raw[1958] > 0.05 and 0.005 < sm[1958] < 0.025            # the 1958 jump is smoothed away

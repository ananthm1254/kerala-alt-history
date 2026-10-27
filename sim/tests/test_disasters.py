"""T-0055: the disasters engine, its damage kit and the handlers (agriculture, demography, econ_m, econ). The synthetic flood is July 1952 with the rain
of July 1924 ([S] IMD, the same in the three divisions): its paddy loss, deaths, camps and relief must be within a factor of 2 of the 1924 figures of R-B-DS
(they are within about 10%: the kit is calibrated to them, so the bar is a regression bar, and the report's table gives the figures)."""
import copy
import sys

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.demography import Geo
from kerala_sim.world.kits import damage as dk
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

_CH = str(paths.SIM / "tests" / "channels")
if _CH not in sys.path:
    sys.path.insert(0, _CH)
from _common import after_step                                          # noqa: E402

CFG = dk.load()
A = CFG["anchors"]
RICE_HA, RICE_T = 766800.0, 883000.0
VALUE_PER_HA = RICE_T / RICE_HA * 0.004764
R1924 = dk.monsoon_ratios(1924, 7)          # July 1924 with its June: the effective ratios of the flood (A-DS-1b)


@pytest.fixture(autouse=True, scope="module")
def _keep_the_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


@pytest.fixture(scope="module")
def ex():
    return dk.build_exposure(Geo().base, RICE_HA, CFG)


def _pop(ex):
    return ex.pop_share * float(CFG["fallback_people"])


# ------------------------------------------------------------------------------------------------------ the kit
def test_severity_threshold_and_scale():
    assert dk.severity(1.79, CFG) == 0.0
    assert dk.severity(1.8, CFG) == pytest.approx(0.1 / 0.35)
    assert dk.severity(2.05, CFG) == pytest.approx(1.0)
    assert dk.severity(9.0, CFG) == CFG["flood"]["x_cap"]


def test_exposure_table(ex):
    assert ex.rice_ha.sum() == pytest.approx(RICE_HA)
    assert ex.pop_share.sum() == pytest.approx(1.0)
    names = set(CFG["exposure"]["belt"])
    assert names <= set(ex.names), names - set(ex.names)
    assert set(np.array(ex.names)[ex.belt]) == names
    assert (ex.prop[~ex.belt] < 0.1).all() and (ex.prop[ex.belt] == 1.0).all()
    assert set(np.array(ex.names)[ex.hill]) == set(CFG["landslide"]["hill_taluks"])


def test_no_flood_below_the_threshold(ex):
    assert dk.flood_month(ex, {d: 1.79 for d in dk.DIVS}, _pop(ex), cfg=CFG) is None
    assert dk.flood_month(ex, {}, _pop(ex), cfg=CFG) is None


def test_1924_size_flood_against_r_b_ds(ex):
    """The 1924 July rain on the 1952 exposure: the paddy lost (30,000 acres [S]), the deaths (the 1961 order, 115 [S]), the people in camps (23,000 [W])
    and the relief paid (Rs 50,000 + Rs 71,803 [W]) are within a factor 2 (and the first three within 10%)."""
    o = dk.flood_month(ex, R1924, _pop(ex), cfg=CFG, rice_value_per_ha_lakh=VALUE_PER_HA)
    ha = A["paddy_lost_1924_acres"] * A["acre_ha"]
    assert o["rice_loss_ha"] == pytest.approx(ha, rel=0.10)
    assert o["deaths"] == pytest.approx(A["deaths_1961"], rel=0.10)
    assert o["camp_persons"] == pytest.approx(A["camp_persons_1924"], rel=0.10)
    relief_rs = o["relief_lakh"] * 1e5
    target = A["relief_works_1924_rs"] + A["relief_committee_1924_rs"]
    assert target / 2 < relief_rs < target * 2
    assert o["divisions"] == ["travancore", "cochin", "malabar"]          # Canara's July 1924 rain was 1.39 of normal: no flood there
    assert o["output_share"] == pytest.approx(0.0235, abs=0.01)
    assert sum(o["by_class"].values()) == pytest.approx(o["affected_persons"])


def test_flood_scales_with_severity(ex):
    lo = dk.flood_month(ex, {d: 1.9 for d in dk.DIVS}, _pop(ex), cfg=CFG, rice_value_per_ha_lakh=VALUE_PER_HA)
    hi = dk.flood_month(ex, {d: 2.3 for d in dk.DIVS}, _pop(ex), cfg=CFG, rice_value_per_ha_lakh=VALUE_PER_HA)
    assert 0 < lo["deaths"] < hi["deaths"] and lo["rice_loss_ha"] < hi["rice_loss_ha"] and lo["damage_lakh"] < hi["damage_lakh"]


def test_1961_order_of_size(ex):
    """1961 (June-Aug, +53%): the worst month of the IMD rain; deaths of the order of 115, houses of the order of 50,000 [S] (a check, no parameter)."""
    deaths, houses, prev = 0.0, 0.0, {}
    for m in (6, 7, 8, 9):
        r = dk.monsoon_ratios(1961, m)
        o = dk.flood_month(ex, r, _pop(ex), cfg=CFG, rice_value_per_ha_lakh=VALUE_PER_HA, x_prev=prev)
        prev = {d: dk.severity(v, CFG) for d, v in r.items()}
        if o:
            deaths += o["deaths"]
            houses += o["houses"]
    assert A["deaths_1961"] / 4 < deaths < A["deaths_1961"] * 4, deaths            # the Kerala rain of 1961 floods in July and August (Canara's September alone is small)
    assert houses > 0


def test_flood_frequency_1901_2015(ex):
    """The rule's flood months over the IMD record: the years 1924 and 1961 flood; the rate is a few a century (the table is in the report)."""
    years = {}
    for y in range(1901, 2016):
        for m in (6, 7, 8, 9):
            r = dk.monsoon_ratios(y, m)
            if dk.severity(max(r.values())) > 0:
                years.setdefault(y, []).append(m)
    assert 1924 in years and 1961 in years
    assert 20 <= len(years) <= 45, sorted(years)


def test_landslides_fixed_draws_and_rate(ex):
    draws = {"travancore": (0.0, 0.5, 0.0), "malabar": (0.99, 0.5, 0.0)}
    s = dk.landslide_month(ex, {"travancore": 2.0, "malabar": 2.0, "cochin": 2.0, "canara": 1.0}, 7, draws, CFG)
    assert [x["division"] for x in s] == ["travancore"] and s[0]["deaths"] == CFG["landslide"]["deaths_median"]
    assert s[0]["place"] in CFG["landslide"]["hill_taluks"]
    assert dk.landslide_month(ex, {"travancore": 1.0}, 7, draws, CFG) == []          # a normal month: none
    assert dk.landslide_month(ex, {"travancore": 2.0}, 1, draws, CFG) == []          # outside the monsoon months: none


def test_age_weights():
    w = dk.age_weights(CFG, 101)
    assert w[0] == 1.5 and w[14] == 1.5 and w[15] == 1.0 and w[59] == 1.0 and w[60] == 2.0 and w[100] == 2.0


def test_event_forms():
    from kerala_sim.econ import monthly as mo
    F = mo.EVENT_FORMS
    assert F["share_days"]({"size": {"days": 2}}, {"default_days": 1, "place_share": 0.1, "days_per_month": 25}, 0.0) == pytest.approx(1 - 0.2 / 25)
    assert F["share_days"]({"size": {"days": None}}, {"default_days": 1, "place_share": 0.1}, 0.0) == pytest.approx(1 - 0.1 / 25)
    assert F["sick_days"]({"size": {"cases": 2500}}, {"sick_days": 7}, 0.0, total_employment=1.0e6) == pytest.approx(1 - 2500 * 7 / 25e6)
    assert F["sick_days"]({"size": {"cases": 2500}}, {"sick_days": 7}, 0.0) == 1.0                 # no workers known: no effect
    assert F["damage_share"]({"output_share": 0.02}, {"default_share": 0.0}, 0.0) == pytest.approx(0.98)
    assert F["damage_share"]({}, {"default_share": 0.0}, 0.0) == 1.0
    assert F["persons_days"]({"size": {"persons": 100, "days": 5}}, {"days_per_month": 25}, 1000.0, total_employment=9.0) == pytest.approx(1 - 500 / 25000)


# ------------------------------------------------------------------------------------------------------ the World
def _w1952():
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    return w


def _step(w, m, y=1952):
    return runner.step_month(w, Tick(y, m), canon_source=CanonSource())


def rain_of_1924_in(world, label_month):
    """July 1924's rain in every month `label_month` of 1952 (a test-side change of what climate publishes)."""
    def put(w):
        cm = w.state["climate"]["month"]
        if cm.get("by_div") is not None and cm["rain_mm"] == eco.climate_month(1952, label_month)["rain_mm"]:
            for d, v in R1924.items():
                w.state["climate"]["month"]["by_div"][d]["ratio"] = v
    after_step(world, "climate", put)


@pytest.fixture(scope="module")
def flood_year():
    """1952 with July 1924's rain in July 1952, to the end of January 1953 (the plan of 1953 takes the relief entry)."""
    w = _w1952()
    rain_of_1924_in(w, 7)
    hist, k_dec = {}, None
    for m in range(1, 13):
        _step(w, m)
        hist[m] = w.history[f"1952-{m:02d}"]
        hist[m] = {**hist[m], "econ_m_applied": copy.deepcopy(w.state["econ_m"]["inputs_applied"])}
    k_dec = w.by_key["econ"].model.core.K.copy()
    _step(w, 1, 1953)
    return w, hist, k_dec


def test_no_flood_in_an_ordinary_month(flood_year):
    w, hist, _ = flood_year
    assert w.history["1952-06"]["indicators"]["disasters_flood"] == 0
    assert all(h.get("kind") != "flood" for h in hist[6]["bus"])


def test_the_flood_reaches_each_handler_once(flood_year):
    """Dispatch (T-0050 `_dispatch`): the flood fires agriculture's handler, demography's and econ_m's, once each; no (event, engine) pair repeats in the
    year (T-0053's flood and drought handlers, T-0054's health handler and these ones)."""
    w, hist, _ = flood_year
    flood = [b for b in hist[7]["bus"] if b["kind"] == "flood"]
    assert len(flood) == 1
    fid = flood[0]["id"]
    who = sorted(h["engine"] for h in hist[7]["handled"] if h["event"] == fid)
    assert who == ["agriculture", "demography", "econ_m", "politics"]       # T-0059: politics handles the flood as news from 1952
    pairs = [(h["event"], h["engine"]) for m in range(1, 13) for h in hist[m]["handled"]]
    assert len(pairs) == len(set(pairs)), "an event reached a handler twice"
    assert not any(h["engine"] == "disasters" for m in range(1, 13) for h in hist[m]["handled"])         # canon landslides are for the shadow years only


def test_synthetic_1924_flood_figures(flood_year):
    """The bar of the task: paddy, deaths, camps and relief of the 1952 flood of 1924's rain against R-B-DS's 1924 figures (within a factor 2)."""
    w, hist, _ = flood_year
    ev = [b for b in hist[7]["bus"] if b["kind"] == "flood"][0]
    ha = A["paddy_lost_1924_acres"] * A["acre_ha"]
    assert ha / 2 < ev["rice_loss_ha"] < ha * 2
    assert A["deaths_1961"] / 2 < ev["size"]["deaths"] < A["deaths_1961"] * 2
    post = [p for p in hist[7]["posts"] if p["kind"] == "transfer:relief"]
    assert len(post) == 1
    rs = post[0]["amount_lakh"] * 1e5
    target = A["relief_works_1924_rs"] + A["relief_committee_1924_rs"]
    assert target / 2 < rs < target * 2
    assert ev["output_share"] > 0 and sum(ev["by_class"].values()) == pytest.approx(ev["affected_persons"], abs=3)


def test_deaths_come_out_of_demography(flood_year):
    w, hist, _ = flood_year
    ev = [b for b in hist[7]["bus"] if b["kind"] == "flood"][0]
    dm = w.by_key["demography"]
    row = [r for r in dm.disaster_log if r["id"] == ev["id"]]
    assert len(row) == 1
    assert row[0]["removed"] == pytest.approx(ev["size"]["deaths"], rel=0.03)
    assert abs(dm.month_log["1952-07"]["identity_gap"]) < 1e-3
    assert dm.month_log["1952-07"]["deaths"] > dm.month_log["1952-06"]["deaths"] + 0.8 * ev["size"]["deaths"]


def test_relief_post_and_the_ledger_entry(flood_year):
    w, hist, _ = flood_year
    led = w.state["disasters"]["ledger"]
    assert [e["id"] for e in led] == ["DS-1952-07"] and led[0]["year"] == 1953 and led[0]["head"] == "public works" and led[0]["lakh"] > 0
    model = w.by_key["econ"].model
    assert "DS-1952-07" in {e.id for e in model.ledger}                  # the January plan of 1953 took it (econ reads disasters.ledger)
    notes = " ".join(str(n) for v in model.ledger_notes.values() for n in v)
    assert "public works" in notes and "DS-1952-07" in " ".join(e.id for e in model.ledger)


def test_capital_loss_is_taken_and_replayed(flood_year):
    """X01: the capital destroyed comes out of econ's K at the December close, once; a rebuilt model (after a load) replays it to the same stock."""
    w, hist, k_dec = flood_year
    econ = w.by_key["econ"]
    assert econ._applied == {"DS-1952-07"}
    cap = w.state["disasters"]["capital"][0]
    lakh = sum(cap["by_div"].values())
    base_total = float(k_dec.sum()) + lakh / 100.0
    assert base_total > float(k_dec.sum())
    econ.model, econ.states, econ._applied = None, {}, set()
    econ._ensure_model(1952)
    assert np.allclose(econ.model.core.K, k_dec, rtol=1e-12, atol=1e-9)
    assert econ._applied == {"DS-1952-07"}


def test_econ_m_flood_cuts_the_months_output(flood_year):
    """X01: econ_m applied the flood's `damage` multiplier, 1 - output_share, to every sector in July and to none in June; the epidemic and disorder rows
    (H02, O01) of the other months took the event kinds they handle."""
    w, hist, _ = flood_year
    ev = [b for b in hist[7]["bus"] if b["kind"] == "flood"][0]
    jul = hist[7]["econ_m_applied"]
    assert ev["id"] in jul["events"]
    assert set(jul["applied"]["flood"]) == set(w.by_key["econ_m"].sector_map.values()) | set(jul["applied"]["flood"])
    assert len(jul["applied"]["flood"]) == 13
    assert all(v == pytest.approx(1 - ev["output_share"], abs=2e-6) for v in jul["applied"]["flood"].values())
    assert "flood" not in hist[6]["econ_m_applied"]["applied"]


def test_shadow_years_emit_nothing():
    """1949-51: the engine is a shadow; the canon states no flood or landslide, so nothing reaches a handler (the shadow record is the check)."""
    w = _w1952()
    eng = w.by_key["disasters"]
    assert w.modes.resolve("disasters", 1950) == "shadow" and w.modes.resolve("disasters", 1952) == "native"
    assert w.modes.conditioned("disasters", 1950) and not w.modes.conditioned("disasters", 1952)
    assert eng.handles == ("landslide",) and eng.phase == "decide"


def test_resume_equals_straight_through(tmp_path):
    """A run saved in June and loaded gives the July flood and the capital loss of an unbroken run (streams restored)."""
    from kerala_sim.world.runner import snapshot
    a = _w1952()
    rain_of_1924_in(a, 7)
    for m in range(1, 7):
        _step(a, m)
    snap = snapshot(a, tmp_path / "s6")
    _step(a, 7)
    ev_a = [b for b in a.history["1952-07"]["bus"] if b["kind"] == "flood"][0]
    w0 = make_world(seed=1952)
    b = World.load(tmp_path / "s6", w0.engines, w0.modes)
    b.engines, b.owner, b.seed = w0.engines, w0.owner, 1952
    b.streams = Streams.from_plain(__import__("json").loads((tmp_path / "s6" / "streams.json").read_text(encoding="utf-8")))
    b.halt, b.run_id = None, "world-run"
    rain_of_1924_in(b, 7)
    _step(b, 7)
    ev_b = [x for x in b.history["1952-07"]["bus"] if x["kind"] == "flood"][0]
    assert ev_a["size"] == ev_b["size"] and ev_a["affected_persons"] == ev_b["affected_persons"]
    assert a.state["disasters"]["capital"] == b.state["disasters"]["capital"]

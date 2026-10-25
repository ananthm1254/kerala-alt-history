"""T-0054: the health engine (engines/health.py) with the disease kit; the demography intake (item 4); the hazards' native_until (item 5)."""
import csv

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import health as hl
from kerala_sim.world.engines.demography import Demography, DemographyCore, Offsets
from kerala_sim.world.events import make_event
from kerala_sim.world.kits.hazard import draw_month, facts_at, load_catalogue
from kerala_sim.world.rng import stream
from test_world_resume import _fresh

DIVS = hl.DIVS


class StubWorld:
    """Just enough World for one health step: a state dict, a mode, a lag store; no parameter tree (the policy file's defaults apply)."""

    def __init__(self, mode="native", ratio=1.0, cut=0.0, params=None):
        self.state, self._mode, self._params = {}, mode, params or {}
        self.lag = {"climate.month": {"ratio": ratio}, "development.health": {"cdr_cut_per_1000": cut}}
        self.by_key = {}

    def mode_of(self, key, year):
        return self._mode

    def get(self, path, reader):
        if path.startswith("~"):
            if path[1:] not in self.lag:
                raise KeyError(path)
            return self.lag[path[1:]]
        cur = self.state
        for k in path.split("."):
            if not isinstance(cur, dict) or k not in cur:
                raise KeyError(path)
            cur = cur[k]
        return cur

    def put(self, path, value, writer):
        parts = path.split(".")
        cur = self.state
        for k in parts[:-1]:
            cur = cur.setdefault(k, {})
        cur[parts[-1]] = value

    def param(self, path, label=None):
        if path in self._params:
            return self._params[path]
        raise KeyError(path)


class FixedRng:
    """poisson() returns 1 for the listed call indexes and 0 otherwise; the engine draws disease-major, division-minor."""

    def __init__(self, hits=(), z=0.0):
        self.hits, self.i, self.z = set(hits), 0, z

    def standard_normal(self):
        return self.z                                        # the focus size is median x exp(sigma z)

    def poisson(self, lam):
        self.i += 1
        return 1 if (self.i - 1) in self.hits else 0


class NoRng:
    def poisson(self, lam):
        raise AssertionError("a shadow year draws nothing")


# ------------------------------------------------------------------------------------------------------ the data and the tables
def test_data_rows_are_tagged_and_sourced():
    rows = list(csv.DictReader((paths.SIM / "data" / "manual" / "health_1945_1965.csv").open(encoding="utf-8")))
    assert len(rows) > 60
    assert all(r["tag"] in ("[S]", "[W]") and r["url"] and r["quote"] for r in rows)
    ceylon = {int(r["year"]): float(r["value"]) for r in rows if r["region"] == "ceylon" and r["measure"] == "cdr"}
    assert ceylon[1946] == 19.8 and ceylon[1947] == 14.0 and ceylon[1950] == 12.6


def test_malaria_band_shares_give_the_all_age_share_on_keralas_death_mix():
    eng = hl.Health()
    n_b, mx_b = eng._tables(StubWorld())
    deaths = n_b[2] * mx_b[2]
    w = np.array(eng.cfg["malaria"]["band_share"])
    assert float((w * deaths).sum() / deaths.sum()) == pytest.approx(eng.cfg["malaria"]["death_share_ref"], abs=0.02)


# ------------------------------------------------------------------------------------------------------ the native engine
def test_first_native_month_changes_nothing():
    eng, w = hl.Health(), StubWorld()
    res = eng.step(w, Tick(1952, 1), [], FixedRng())
    mm = w.state["health"]["mort_mult"]
    assert mm.shape == (4, 101) and np.array_equal(mm, np.ones((4, 101)))             # the status quo is the base rate
    assert res.bus == [] and res.indicators["health_epidemic_deaths"] == 0.0


def test_programmes_are_canons_status_quo_and_an_act_can_change_them():
    eng = hl.Health()
    assert eng._programme(StubWorld(), "spray_coverage").tolist() == [1.0, 1.0, 1.0, 0.0]
    assert eng._programme(StubWorld(), "vaccination_coverage").tolist() == [0.65, 0.65, 0.60, 0.55]
    w = StubWorld(params={"health.spray_coverage.canara": 0.5})
    assert eng._programme(w, "spray_coverage")[3] == 0.5


def test_more_spray_lowers_malaria_deaths_most_among_infants():
    eng = hl.Health()
    w = StubWorld()
    eng.step(w, Tick(1952, 1), [], FixedRng())
    w._params = {"health.spray_coverage.canara": 1.0}                        # an act extends the spraying to Canara (the reference r0 stays)
    for k in range(1, 13):
        eng.step(w, Tick(1952 + k // 12, k % 12 + 1), [], FixedRng())
    mm = w.state["health"]["mort_mult"]
    assert (mm[3] < 1).all() and mm[3, 0] < mm[3, 30] < 1                      # Canara, infants most
    assert np.abs(mm[0] - 1).max() < 1e-12                                     # Travancore stayed at the status quo


def test_doubled_malaria_prevalence_raises_mortality_by_age():
    eng, w = hl.Health(), StubWorld()
    eng.step(w, Tick(1952, 1), [], FixedRng())
    eng.r = eng.r * 2.0                                                          # H01's perturbation
    eng.step(w, Tick(1952, 2), [], FixedRng())
    mm = w.state["health"]["mort_mult"]
    assert (mm[:3] > 1).all() and mm[2, 0] > mm[2, 30] > mm[2, 100]            # infants carry most
    assert mm[2, 0] == pytest.approx(1 + eng.omega()[2, 0] * (2.0 - 1.0), rel=0.05)


def test_a_rainy_month_raises_cholera_beta_next_month():
    a, b = StubWorld(ratio=1.0), StubWorld(ratio=1.3)
    hl.Health().step(a, Tick(1952, 7), [], FixedRng())
    hl.Health().step(b, Tick(1952, 7), [], FixedRng())
    ba, bb = a.state["health"]["month"]["transmission"]["cholera_beta"], b.state["health"]["month"]["transmission"]["cholera_beta"]
    assert all(bb[d] > ba[d] for d in DIVS) and bb["malabar"] / ba["malabar"] == pytest.approx(1.3 ** 0.5, rel=1e-9)


def test_a_cholera_outbreak_is_emitted_runs_its_course_and_ends():
    eng, w = hl.Health(), StubWorld()
    results = []
    for m in range(7, 13):                                   # July: the first poisson call of the month is (cholera, travancore)
        results.append(eng.step(w, Tick(1952, m), [], FixedRng(hits={0}, z=1.5) if m == 7 else FixedRng()))
    bus = [b for r in results for b in r.bus]
    kinds = [b["kind"] for b in bus]
    assert kinds[0] == "epidemic_outbreak" and "epidemic_end" in kinds
    start = bus[0]
    assert start["division"] == "Travancore" and start["disease"] == "cholera" and start["size"]["cases"] > 0
    end = next(b for b in bus if b["kind"] == "epidemic_end")
    deaths = sum(r.indicators["health_epidemic_deaths"] for r in results)
    assert 100 <= deaths < 8000 and end["size"]["total_cases"] > deaths
    assert results[0].draws and results[0].draws[0]["kind"] == "health_import"
    assert eng.focus == {}                                                      # the focus is gone
    # the month of the outbreak carries an excess in the division of the deaths and nowhere else
    w2, eng2 = StubWorld(), hl.Health()
    eng2.step(w2, Tick(1952, 7), [], FixedRng(hits={0}, z=1.5))
    mm = w2.state["health"]["mort_mult"]
    assert mm[0].max() > 1.005 and np.array_equal(mm[1], np.ones(101))
    seen = []
    for m in range(8, 13):                                  # the outbreak is declared in the month the focus passes 100 deaths
        eng2.step(w2, Tick(1952, m), [], FixedRng())
        seen += w2.state["health"]["month"]["new_outbreaks"]
    assert len(seen) == 1 and seen[0]["division"] == "Travancore" and seen[0]["deaths"] >= 100


def test_vaccination_and_sanitation_shrink_the_outbreaks():
    eng = hl.Health()
    base = eng.simulate_focus_deaths("smallpox", 0, 1.0, 1, vacc=np.array([0.65, 0.65, 0.60, 0.55]))
    better = eng.simulate_focus_deaths("smallpox", 0, 1.0, 1, vacc=np.full(4, 0.9))
    assert better < 0.2 * base
    c0 = eng.simulate_focus_deaths("cholera", 0, 1.0, 7, san=np.full(4, 0.30))
    c1 = eng.simulate_focus_deaths("cholera", 0, 1.0, 7, san=np.full(4, 0.50))
    assert c1 < c0


def test_capacity_term_carries_the_development_cut():
    eng, w = hl.Health(), StubWorld(cut=0.89)
    eng.step(w, Tick(1952, 1), [], FixedRng())
    assert w.state["health"]["mort_mult"] == pytest.approx(np.full((4, 101), 0.95), abs=1e-9)


def test_save_and_load_keep_the_stock_and_the_foci(tmp_path):
    eng, w = hl.Health(), StubWorld()
    eng.step(w, Tick(1952, 7), [], FixedRng(hits={0}, z=1.5))
    eng.save(tmp_path / "h")
    eng2 = hl.Health()
    eng2.load(tmp_path / "h")
    assert eng2.focus == eng.focus and np.array_equal(eng2.r, eng.r) and np.array_equal(eng2.omega(), eng.omega())


# ------------------------------------------------------------------------------------------------------ 1949-51: conditioning
def _canon_item(deaths, disease="cholera", division="cochin", year=1950, month=7):
    return make_event("epidemic_outbreak", "hazards", Tick(year, month), day=3, size={"cases": None, "deaths": deaths},
                      hazard="epidemic", disease=disease, division=division)


def test_a_canon_epidemic_is_conditioned_by_a_beta_multiplier():
    eng, w = hl.Health(), StubWorld(mode="shadow")
    eng.handle(w, Tick(1950, 8), _canon_item(500, month=8), None)
    assert len(eng.pending) == 1
    res = eng.step(w, Tick(1950, 8), [], NoRng())
    assert "A-CC-health-1950" in res.assumptions and eng.clashes == []
    ob = eng.offsets["A-CC-health-1950"]["outbreaks"][0]
    assert ob["reached"] and 0.5 <= ob["beta_mult"] <= 3.0
    # the median focus (312 people) cannot carry 500 deaths at any beta in bounds, so the size is solved too
    assert ob["focus_pop"] and ob["focus_pop"] > 312
    assert eng.simulate_focus_deaths("cholera", 1, ob["beta_mult"], 8, pop=ob["focus_pop"]) == pytest.approx(500.0, rel=1e-6)


def test_an_outbreak_out_of_reach_is_a_clash_not_clipped():
    eng, w = hl.Health(), StubWorld(mode="shadow")
    eng.handle(w, Tick(1950, 8), _canon_item(60000, month=8), None)
    eng.step(w, Tick(1950, 8), [], NoRng())
    assert len(eng.clashes) == 1 and eng.clashes[0]["beta_mult"] == 3.0
    assert eng.offsets["A-CC-health-1950"]["outbreaks"][0]["reached"] is False


def test_health_ignores_its_own_items_and_native_years():
    eng = hl.Health()
    eng.handle(StubWorld(mode="native"), Tick(1952, 8), _canon_item(500, year=1952), None)
    eng.handle(StubWorld(mode="shadow"), Tick(1950, 8), {**_canon_item(500), "source": "health"}, None)
    assert eng.pending == []


# ------------------------------------------------------------------------------------------------------ item 4: demography
def _core():
    core = DemographyCore()
    div = {d: {"hindu": 1.2e6, "christian": 4e5, "muslim": 4e5} for d in DIVS}
    core.init_state(div, {d: 1.0 for d in div})
    return core


def test_mort_extra_of_ones_leaves_a_demography_month_unchanged():
    core = _core()
    base = core.N.copy()
    core.step_full(Offsets.unit())
    plain = core.N.copy()
    core.N = base.copy()
    core.step_full(Offsets.unit(), mort_extra=np.ones((4, 101)))
    assert np.array_equal(core.N, plain)
    core.N = base.copy()
    core.step_full(Offsets.unit(), mort_extra=np.full((4, 101), 1.2))
    assert core.N.sum() < plain.sum()


def test_mort_inputs_apply_from_1952_01_only():
    eng = Demography()
    w = StubWorld()
    w.state["health"] = {"mort_mult": np.full((4, 101), 1.3)}
    assert eng.mort_extra(w, Tick(1951, 12)) is None
    assert eng.mort_extra(w, Tick(1952, 1)) == pytest.approx(np.full((4, 101), 1.3))


def test_native_1952_with_mort_mult_one_equals_the_demography_without_the_input(monkeypatch):
    monkeypatch.setattr(hl.dk, "mort_mult", lambda malaria, other, epidemic: np.ones((4, 5)))      # health says 1 everywhere
    w, _ = _fresh()
    runner.run(w, "1952-01", "1952-01", canon_source=CanonSource())
    n_with = w.by_key["demography"].core.N.copy()
    assert np.array_equal(w.state["health"]["mort_mult"], np.ones((4, 101)))
    w2, _ = _fresh()
    w2.by_key["demography"].mort_extra = lambda world, tick: None
    runner.run(w2, "1952-01", "1952-01", canon_source=CanonSource())
    assert np.array_equal(n_with, w2.by_key["demography"].core.N)


# ------------------------------------------------------------------------------------------------------ item 5: hazards
def test_native_until_leaves_every_other_hazards_draw_where_it_was():
    cat = load_catalogue()
    spec = cat.hazards["epidemic"]
    assert spec.native_until == "1951-12"
    ctx = {**facts_at(cat.facts, "1952-03"), "infl_yoy": 0.02, "food_short": 0.0, "flood": False, "strike_now": False}
    for y, m in ((1951, 12), (1952, 1), (1952, 7)):
        a = draw_month(cat, dict(ctx), y, m, stream(7, y, "x"), stream(7, y, "y"), f"{m} {y}")
        object.__setattr__(spec, "native_until", None)
        b = draw_month(cat, dict(ctx), y, m, stream(7, y, "x"), stream(7, y, "y"), f"{m} {y}")
        object.__setattr__(spec, "native_until", "1951-12")
        da = {d["hazard"]: d for d in a["draws"]}
        db = {d["hazard"]: d for d in b["draws"]}
        assert ("epidemic" in da) == (f"{y}-{m:02d}" <= "1951-12") and "epidemic" in db
        for k in da:
            if k != "epidemic":
                assert da[k]["draw"] == db[k]["draw"] and da[k]["p"] == db[k]["p"] and da[k]["fired"] == db[k]["fired"], (y, m, k)
        assert "epidemic" not in a["fired"] or f"{y}-{m:02d}" <= "1951-12"


def test_the_hazards_engine_draws_no_epidemic_in_1952():
    w, _ = _fresh()
    runner.run(w, "1952-01", "1952-03", canon_source=CanonSource())
    for lbl in ("1952-01", "1952-02", "1952-03"):
        assert all(d.get("hazard") != "epidemic" for d in w.history[lbl]["draws"])
    assert "epidemic" not in (w.state["hazards"].get("fired") or {})


# ------------------------------------------------------------------------------------------------------ item 6: the backtests
def _bt():
    import importlib.util
    spec = importlib.util.spec_from_file_location("bt_health_ceylon", paths.SIM / "backtests" / "bt_health_ceylon.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_ceylon_backtest_meets_its_bars_with_the_named_parameters_and_misses_without():
    bt = _bt()
    named = bt.run_ceylon(named=True)["bars"]
    same = bt.run_ceylon(named=False)["bars"]
    assert named["each_year_within_2"] and named["fall_1946_48_within_25pct"]
    assert not same["each_year_within_2"] and not same["fall_1946_48_within_25pct"]       # reported as a miss, not tuned away
    c = bt.run_ceylon(named="C", other_trend=bt.health_cfg()["backtest"]["ceylon"]["run_c"]["other_trend"])["bars"]
    assert c["fall_1946_48_within_25pct"]                                                      # run C: the fitted trend meets the fall; its yearly bar is reported, not asserted


def test_kerala_backtest_mean_cdr_is_within_two_points_of_the_intercensal_value():
    res = _bt().run_kerala()
    assert res["within_2"] and abs(res["canon_mean"] - res["target"]) <= 2.0


# ------------------------------------------------------------------------------------------------------ politics hears of an outbreak
def test_politics_gets_epidemic_news_only_in_the_month_after_an_outbreak():
    w, _ = _fresh()
    runner.run(w, "1952-01", "1952-03", canon_source=CanonSource())
    pol = w.by_key["politics"]
    assert not [n for n in pol.news_active if str(n.get("source", "")).startswith("hazard:epidemic")]       # no outbreak, no news
    w.state["health"]["month"]["new_outbreaks"] = [{"disease": "cholera", "division": "Travancore", "cases": 100, "deaths": 10}]
    runner.run(w, "1952-04", "1952-04", canon_source=CanonSource())
    assert [n for n in pol.news_active if n["source"] == "hazard:epidemic:1952-03"]                         # the month after
    runner.run(w, "1952-05", "1952-05", canon_source=CanonSource())
    assert len([n for n in pol.news_active if str(n.get("source", "")).startswith("hazard:epidemic")]) == 1   # not repeated


# ------------------------------------------------------------------------------------------------------ review: size and rate
def _native_outbreaks(years=500, seed=3):
    rng = np.random.default_rng(seed)
    eng, w = hl.Health(), StubWorld()
    deaths, n_out, foci_deaths = [], 0, {}
    for k in range(years * 12):
        r = eng.step(w, Tick(1952 + k // 12, k % 12 + 1), [], rng)
        w.lag["climate.month"] = {"ratio": 1.0}
        for b in r.bus:
            if b["kind"] == "epidemic_outbreak":
                n_out += 1
        for key, f in eng.focus.items():
            foci_deaths[key] = f["deaths"]
        for b in r.bus:
            if b["kind"] == "epidemic_end":
                deaths.append(b["size"]["total_cases"])
    return n_out / years, rng


def test_native_outbreak_rate_is_the_catalogues_effective_rate():
    rate, _ = _native_outbreaks()
    assert 0.27 * 0.8 <= rate <= 0.27 * 1.25, rate          # 0.5 x 0.6 x 0.8 x the monsoon, no food stress


def test_outbreak_deaths_reproduce_the_catalogues_median_and_p90():
    rng = np.random.default_rng(11)
    eng = hl.Health()
    pd = {f"{d}": 0 for d in DIVS}
    deaths = []
    vacc = np.array([0.65, 0.65, 0.60, 0.55])
    fp = eng.cfg["diseases"]["focus_pop"]
    for i in range(1500):
        disease = "cholera" if rng.random() < 0.55 else "smallpox"
        d = int(rng.choice(4, p=[0.35, 0.15, 0.40, 0.10]))
        pop = fp["median"] * np.exp(fp["sigma"] * rng.standard_normal())
        dth = eng.simulate_focus_deaths(disease, d, 1.0, int(rng.integers(1, 13)), vacc=vacc, pop=pop)
        if dth >= 100:
            deaths.append(dth)
    assert len(deaths) > 200
    assert np.median(deaths) == pytest.approx(250.0, rel=0.15)
    assert np.quantile(deaths, 0.9) == pytest.approx(1200.0, rel=0.15)


def test_food_stress_and_the_drive_multiply_the_import_rate():
    eng = hl.Health()
    w = StubWorld()
    base = eng._import_mult(w, 1)
    assert base == pytest.approx(0.6 * 0.8)                    # public health x the H2 drive (the stub has no parameter tree: the drive is on)
    assert eng._import_mult(w, 7) == pytest.approx(base * 1.5)
    w.lag["agriculture.food"] = {"shortfall": 0.2}
    assert eng._import_mult(w, 1) == pytest.approx(base * 1.4)

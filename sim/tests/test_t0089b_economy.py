"""Tests for T-0089 part B, the 1955 economy builds: C1 light manufacturing, C2 the exchange kit, G4 the PL 480 fork, the export-credit hook."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.catalogue import Catalogue, eval_when
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.engines.exchanges import Exchanges, damp_prices
from kerala_sim.world.engines.firms_agent import FirmsAgent
from kerala_sim.world.runner import step_month


class Stub:
    """A minimal world: get/put by path; '~' reads the same store."""
    def __init__(self, data=None):
        self.d = dict(data or {})
        self.by_key = {}
        self.run_id = "t"

    def get(self, path, who=None):
        return self.d[path.lstrip("~")]

    def put(self, path, val, who=None):
        self.d[path] = val


def _econ(world, g=1000.0, pop=1.0e6):
    world.d["econ.year"] = {"gdp_crore": g}
    world.d["demography.N"] = np.full((1, 1, 1, 1, 10), pop / 10)


def _risks(**kw):
    r = {"power": 0.0, "credit": 0.07, "policy": 0.0, "riot": 0.0}
    r.update(kw)
    return r


@pytest.fixture(scope="module")
def world_1955_03():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1955.yaml"), 1955)
    src = CanonSource()
    for lb in labels(ST.first_label(w), "1955-03"):
        step_month(w, Tick(int(lb[:4]), int(lb[5:])), canon_source=src)
    return w


# ---- nothing before 1955
def test_nothing_before_1955():
    f, w = FirmsAgent(), Stub()
    _econ(w)
    r = {}
    from kerala_sim.world.contract import Result
    res = Result()
    f._light_step(w, Tick(1954, 12), _risks(), 0.0, res, np.random.default_rng(1))
    assert not res.indicators and f.light is None and "firms_agent.light" not in w.d
    ex = Exchanges()
    out = ex.step(w, Tick(1954, 12), [], np.random.default_rng(1))
    assert not out.indicators and not out.events and "exchanges.month" not in w.d


def test_the_new_engine_is_off_in_approved_years_and_native_in_1955():
    from kerala_sim.world.modes import Modes
    m = Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml")
    assert m.resolve("exchanges", 1954) == "off" and m.resolve("exchanges", 1955) == "native"


# ---- C1
def _entries(risks, strike=0.0, idx=1.0, seeds=40):
    from kerala_sim.world.contract import Result
    tot = 0
    for s in range(seeds):
        f, w = FirmsAgent(), Stub()
        _econ(w, g=1000.0 * idx)
        f.light = {"n": 1100.0, "ref": 1000.0 / 1.0e6, "entries": 0, "exits": 0, "wage_ref_jobs": 33000.0}
        res = Result()
        f._light_step(w, Tick(1955, 3), risks, strike, res, np.random.default_rng(s))
        tot += res.indicators["firms_light_entries"]
    return tot


def test_light_entry_responds_to_the_hurdle():
    base = _entries(_risks())
    assert _entries(_risks(power=0.5)) < base                    # a power shortfall raises the hurdle
    assert _entries(_risks(credit=0.15)) < base                  # dearer credit
    assert _entries(_risks(), strike=1.0) < base                 # a bad strike year
    assert _entries(_risks(), idx=1.3) > base                    # a bigger market (income per head)


def test_treaty_competition_lowers_the_return():
    f, w = FirmsAgent(), Stub()
    _econ(w)
    from kerala_sim.world.contract import Result
    f.light = {"n": 1100.0, "ref": 1000.0 / 1.0e6, "entries": 0, "exits": 0, "wage_ref_jobs": 33000.0}
    f._light_step(w, Tick(1955, 3), _risks(), 0.0, Result(), np.random.default_rng(0))
    c = f.cfg["light_mfg"]
    assert w.d["firms_agent.light"]["ret"] == pytest.approx(c["ret"] - c["treaty_competition"])


def test_light_mfg_starts_at_1100_and_publishes_jobs(world_1955_03):
    L = world_1955_03.get("firms_agent.light", "t")
    assert 1100 <= L["units"] <= 1200 and L["jobs_k"] == pytest.approx(L["units"] * 30 / 1000, rel=1e-3)
    ind = world_1955_03.history["1955-03"]["indicators"]
    assert {"firms_light_units", "firms_light_jobs", "firms_light_entries"} <= set(ind)
    assert "firms_light_units" not in world_1955_03.history["1954-12"]["indicators"] if "1954-12" in world_1955_03.history else True


def test_jobs_reach_labour(world_1955_03):
    w = world_1955_03
    lab = w.by_key["labour"]
    extra = w.get("firms_agent.light", "t")["extra_jobs_k"]       # published in 1955-03, read by labour in 1955-04 (lag)
    base = float(np.sum(lab.emp_sector)) / 1000.0
    assert extra > 0
    _, _, emp = lab._unemployment(w, None)
    assert 0.0 < emp - base <= extra + 1e-9                            # labour reads last month's figure, so it is the earlier (smaller) extra


def test_wage_post_only_on_added_jobs():
    from kerala_sim.world.contract import Result
    f, w = FirmsAgent(), Stub()
    _econ(w)
    f.light = {"n": 1100.0, "ref": 1000.0 / 1.0e6, "entries": 0, "exits": 0, "wage_ref_jobs": 1100.0 * 30}
    res = Result()
    f._light_step(w, Tick(1955, 3), _risks(), 0.0, res, np.random.default_rng(3))
    extra = w.d["firms_agent.light"]["extra_jobs_k"]
    posts = [p for p in res.posts if p["kind"] == "wage:firms_agent"]
    assert (extra > 0) == bool(posts)


# ---- the export-credit hook (off by default)
def test_export_credit_hook_is_off_by_default_and_cuts_the_exported_share():
    f = FirmsAgent()
    r = _risks()
    assert f.cfg["export_credit"]["from"] is None
    assert f._credit_for("plantations", "1957-01", r, 0.8) == r
    f.cfg["export_credit"] = {"from": "1956-01", "rate_discount": 0.04, "eligible_sectors": ["plantations"]}
    assert f._credit_for("plantations", "1955-12", r, 0.8) == r                      # before the start
    assert f._credit_for("cashew", "1956-06", r, 0.8) == r                           # not eligible
    assert f._credit_for("plantations", "1956-06", r, 0.8)["credit"] == pytest.approx(0.07 - 0.04 * 0.8)


# ---- C2
def _exchange_world(gap_hurdle=-0.034):
    from kerala_sim.world.engines.firms_agent import config as fcfg
    w = Stub()
    by = {k: float(v["ret"]) - gap_hurdle for k, v in fcfg()["sectors"].items()}
    w.d["firms_agent.hurdle"] = {"by_sector": by}
    w.d["money.credit"] = {"lending_rate": 0.07}
    w.d["drivers.month"] = {"prices": {"pepper": 100.0, "rubber": 50.0, "coconut_oil": 80.0}}
    return w


def test_exchange_founding_months_and_listings():
    ex, w, rng = Exchanges(), _exchange_world(), np.random.default_rng(5)
    ev = {}
    for lb in labels("1955-01", "1956-02"):
        r = ex.step(w, Tick(int(lb[:4]), int(lb[5:])), [], rng)
        ev[lb] = [e["text"] for e in r.events]
        if lb == "1955-12":
            assert r.indicators["exch_listings"] == 0 and r.indicators["exch_futures_oi_t"] > 0
    assert "Securities and Forward Contracts Act 1955 comes into force" in ev["1955-08"][0]      # A-LG-P2: passed by the legislature in July, in force in August
    assert "Commodity Exchange" in ev["1955-10"][0]
    assert "Stock Exchange opens" in ev["1956-01"][0] and "32" in ev["1956-01"][0]
    assert ev["1955-07"] == [] and ev["1955-11"] == []
    assert w.d["exchanges.month"]["listings"] >= 32


def test_futures_start_in_october_and_hedging_damps_the_move():
    ex, w, rng = Exchanges(), _exchange_world(), np.random.default_rng(5)
    for lb in labels("1955-01", "1955-09"):
        ex.step(w, Tick(int(lb[:4]), int(lb[5:])), [], rng)
    assert w.d["exchanges.hedge"] == {}                                      # no futures yet
    for lb in labels("1955-10", "1957-01"):
        ex.step(w, Tick(int(lb[:4]), int(lb[5:])), [], rng)
    h = w.d["exchanges.hedge"]
    assert "pepper" in h and "rubber" in h and "coconut_oil" in h and h["pepper"]["damp"] > 0
    shocked = damp_prices(w, {"pepper": h["pepper"]["ref"] * 1.5, "rubber": 50.0}, "x")
    assert h["pepper"]["ref"] < shocked["pepper"] < h["pepper"]["ref"] * 1.5      # the spike is damped, not removed
    assert damp_prices(Stub(), {"pepper": 9.0}, "x") == {"pepper": 9.0}            # no exchange, no change


def test_index_follows_returns_and_crash_hazard_rises_with_the_trend_gap():
    def run(gap, seeds=20):
        idx = []
        for s in range(seeds):
            ex, w, rng = Exchanges(), _exchange_world(gap), np.random.default_rng(s)
            for lb in labels("1955-01", "1957-06"):
                ex.step(w, Tick(int(lb[:4]), int(lb[5:])), [], rng)
            idx.append(w.d["exchanges.month"]["index"])
        return float(np.median(idx))
    assert run(0.0) > run(-0.30)                      # a wider return gap over the hurdle means a higher index
    ex = Exchanges()
    ex.s.update(index=100.0, hist=[100.0] * 24, listings=32)
    w = _exchange_world()
    p_flat = [d for d in ex.step(w, Tick(1956, 6), [], np.random.default_rng(0)).draws if d["what"] == "exchange crash"][0]["p"]
    ex.s.update(index=300.0, hist=[100.0] * 24)
    w2 = _exchange_world()
    p_hot = [d for d in ex.step(w2, Tick(1956, 6), [], np.random.default_rng(0)).draws if d["what"] == "exchange crash"][0]["p"]
    assert p_hot > p_flat


def test_new_issues_lower_the_hurdle_relief_in_the_published_month():
    ex, w = Exchanges(), _exchange_world()
    ex.s.update(index=100.0, hist=[100.0] * 24, listings=32, issue_labels=["1956-04", "1956-05", "1956-05"])
    ex.step(w, Tick(1956, 6), [], np.random.default_rng(1))
    m = w.d["exchanges.month"]
    assert m["hurdle_relief_large"] > 0 and m["hurdle_relief_light"] == pytest.approx(m["hurdle_relief_large"] * 0.6, rel=1e-3)


# ---- G4
def test_pl480_precondition_needs_a_shortage_from_1955():
    when = Catalogue.load().by_id["food.concessional_grain_imports_pl480"]["available"]["when"]
    glut = {"year": 1955, "food_stock_months": 6.0, "cpi_rise_12m": 0.12, "rice_open_market_premium": 0.03}
    assert not eval_when(when, glut)                                          # a glut with rising prices no longer opens it
    assert not eval_when(when, {**glut, "food_stock_months": 1.5})            # the November seasonal dip in a glut (premium ~0) does not
    assert eval_when(when, {**glut, "food_stock_months": 1.5, "rice_open_market_premium": 0.1})   # a low stock with a scarcity premium does
    assert eval_when(when, {**glut, "rice_open_market_premium": 0.4})         # a scarcity premium does
    assert eval_when(when, {**glut, "year": 1954})                            # 1954 and before: the old condition
    assert not eval_when(when, {"year": 1954, "food_stock_months": 6.0, "cpi_rise_12m": 0.02})

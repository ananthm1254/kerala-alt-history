"""1963 builds, Python track (V3-340 and after): A9 the Rust Treasury on the June halt card, A13 year_annual, A11 the steer spend route, A15 drawn
medals, A16 Senate reapportionment, A4 and A3. Needs the approved 1962 pickle (`runs/v3-approved/1962-12/sim.pkl`, not committed)."""
import json
import pickle
import tempfile
from pathlib import Path

import pytest

import kerala_sim.core_v3.year as Y
from kerala_sim.core_v3 import budget_rs, econ_rs_core

APPROVED = Path(__file__).resolve().parents[1] / "runs" / "v3-approved" / "1962-12" / "sim.pkl"
needs = pytest.mark.skipif(not APPROVED.is_file(), reason="approved 1962 pickle not present")


def load():
    return pickle.loads(APPROVED.read_bytes())


@needs
def test_sync_levers_adds_new_switches_to_an_approved_table():
    sim = load()
    sim.levers.t.pop("year.halt.rs_budget", None)
    added = Y.sync_levers(sim)
    assert "year.halt.rs_budget" in added
    assert float(sim.levers.at("year.halt.rs_budget", "1963-06")) == 1.0 and float(sim.levers.at("year.halt.rs_budget", "1962-06")) == 0.0
    before = float(sim.L("econ_rs.mode"))
    assert Y.sync_levers(sim) == [] and float(sim.L("econ_rs.mode")) == before


@needs
def test_a9_budget_preview_reads_the_rust_treasury_and_leaves_the_sim_alone():
    sim = load()
    label = sim.state.label
    n_hist = len(sim.state.hist["fy_rs"])
    b = budget_rs.preview(sim, 12)
    assert sim.state.label == label and len(sim.state.hist["fy_rs"]) == n_hist          # the copy was stepped, not the sim
    assert econ_rs_core._write.__name__ == "_write"                                       # the wrapper is put back
    assert b["months"] == 12
    assert 3000 < b["revenue"] < 15000 and 5000 < b["spending"] < 20000                   # lakh, a year of the 1962-63 Treasury, never 0
    assert abs(sum(b["spending_heads"].values()) + b["spending_other"] - b["spending"]) < 1e-6
    assert abs(sum(b["revenue_heads"].values()) - b["revenue"]) < 1e-6
    assert abs(b["deficit"] - (b["spending"] - b["revenue"])) < 1e-6
    assert len(b["cover_path"]) == 12 and b["cover_min"] <= min(b["cover_path"]) + 1e-9
    assert b["plan_purchases"] > 0


@needs
def test_a9_halt_card_shows_the_draft_budget_not_zero():
    sim = load()
    Y.sync_levers(sim)
    sim.levers.set("year.halt.rs_budget", 1, sim.state.label)                              # the dated switch (1963-01) held from this month
    rec = sim.step()                                                                        # 1963-01
    with tempfile.TemporaryDirectory() as d:
        card = Y.halt_card(sim, rec, [("session", "the budget halt")], Path(d))
        txt = card.read_text(encoding="utf-8")
        assert "Draft budget" in txt and "Public wage bill" in txt and "Reserve cover over the 12 months" in txt
        assert "revenue 0;" not in txt
        j = json.loads((Path(d) / "halts" / f"{sim.state.label}-budget.json").read_text(encoding="utf-8"))
        assert j["revenue"] > 3000
    # switched off: the old v3 preview
    sim.levers.set("year.halt.rs_budget", 0, sim.state.label)
    with tempfile.TemporaryDirectory() as d:
        txt = Y.halt_card(sim, rec, [("session", "x")], Path(d)).read_text(encoding="utf-8")
        assert "Budget preview (the last six months" in txt


# ---------------------------------------------------------------- A13: year_annual reads a mode-2 year (V3-341)
RUN1962 = Path(__file__).resolve().parents[1] / "runs" / "v3-1962-01_1962-12-steer-s1962"


@needs
def test_a13_month_json_carries_the_rust_month_and_the_vitals():
    sim = load()
    with Y.rs_capture():
        rec = sim.step()
    assert econ_rs_core._write.__name__ == "_write"
    mj = Y.month_json(sim, rec)
    rs = mj["rs"]["out"]
    assert rs["fiscal_revenue"] > 0 and rs["public_debt"] > 0 and rs["banks"]["loans"] > 0 and "export_value" in rs
    v = mj["vitals"]
    assert v["births"] > 40000 and v["deaths"] > 20000 and v["education"]["teachers"]["lp"] > 0 and v["health"]["imr"] > 0
    json.dumps(mj, default=Y._jsonable)                                                        # months.json can hold it


@pytest.mark.skipif(not (RUN1962 / "snapshots" / "1962-12" / "sim.pkl").is_file(), reason="the approved 1962 run dir is not present")
def test_a13_year_annual_1962_has_no_blanks_and_matches_the_run_review():
    import importlib.util
    spec = importlib.util.spec_from_file_location("year_annual", Path(__file__).resolve().parents[2] / "tools" / "year_annual.py")
    ya = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ya)
    cur = ya.load("v3-1962-01_1962-12-steer-s1962", 1962)
    prev = ya.load("world-1961-01_1961-12-steer-s1961", 1961)
    ya.chain_rs(cur, prev)
    R = cur["rs"]
    assert round(cur["econ"]["gdp_crore"] * 100) == 75891
    assert round(R["rev"]) == 6558 and round(R["spend"]) == 9186 and round(R["expo"]) == 12920 and round(R["impo"]) == 16857
    assert round(cur["births"], -3) == 771000 and round(cur["deaths"], -3) == 386000
    assert round(R["ca"]) in (-2958, -2959) and round(R["public_debt"]) == 16862 and round(R["ext_debt"]) == 2194
    txt = ya.table(1962, cur, prev) + "\n" + ya.accounts_table(1962, cur, prev)
    assert "0 |" not in txt.replace("0.0", "x").split("Exports")[1].split("\n")[0]             # the exports row is not 0
    assert "**0**" not in txt


# ---------------------------------------------------------------- A11: steer `spend` items (V3-342)
def _apply_spend(sim, items):
    from kerala_sim.core_v3 import steer_v3
    Y.sync_levers(sim)
    return steer_v3.apply(sim, {"year": 1963, "spend": items}, path="approved", budget=False)


def test_a11_validation_rejects_bad_items():
    from kerala_sim.core_v3 import steer_v3
    ok = {"id": "x", "head": "relief", "lakh": 100, "from": "1963-03", "months": 4}
    assert steer_v3.validate_spend(ok) is None
    for bad in ({**ok, "head": "bribes"}, {**ok, "lakh": 0}, {**ok, "months": 0}, {**ok, "from": "1963-13"}, {**ok, "id": ""}, {**ok, "lakh": "a"}):
        assert steer_v3.validate_spend(bad)


@needs
def test_a11_spend_reaches_the_rust_treasury_in_its_months():
    base = load()
    Y.sync_levers(base)
    sim = pickle.loads(pickle.dumps(base, protocol=4))
    ref = pickle.loads(pickle.dumps(base, protocol=4))
    rows = _apply_spend(sim, [{"id": "flood-relief", "head": "works", "lakh": 1200, "from": "1963-02", "months": 3},
                              {"id": "dole", "head": "relief", "lakh": 600, "from": "1963-02", "months": 3},
                              {"id": "bad", "head": "nope", "lakh": 1, "from": "1963-02", "months": 1}])
    assert [r["status"] for r in rows] == ["applied", "applied", "not supported"]
    trans, works, plan = [], [], []
    for _ in range(5):                                                                 # 1963-01 .. 1963-05; the items run in 02, 03, 04
        sim.step(); ref.step()
        trans.append(sim.state.hist["acts_transfers"])
        works.append(sim.state.hist["acts_spend"] - ref.state.hist["acts_spend"])
        sent = sum(v for _, v in (sim.m["econ_rs_input"]["gov_extra_spend"] or []))      # V3-331: split over the works, civic and admin goods
        plan.append(sent)
    assert [round(x) for x in trans] == [0, 200, 200, 200, 0]
    assert [round(x) for x in works] == [0, 400, 400, 400, 0]
    assert [round(x) for x in plan] == [0, 400, 400, 400, 0]                            # the bridge's `gov_extra_spend` carries the Government purchases to the Rust Treasury
    # NOTE (bridge patch, report): the Rust engine fills extra purchases of the one plan good at the market's ratio (about 3 of 400 lakh in February), and the
    # household heads (acts_transfers) are not read by `econ_rs_bridge.spending` yet; both are the Rust worker's file.


@needs
def test_a11_lever_off_means_nothing_paid():
    sim = load()
    _apply_spend(sim, [{"id": "relief1", "head": "other", "lakh": 300, "from": "1963-01", "months": 1}])
    sim.levers.set("spend.steer.on", 0, "1963-01")
    sim.step()
    ref = load()
    Y.sync_levers(ref); ref.step()
    assert sim.state.hist["acts_spend"] == pytest.approx(ref.state.hist["acts_spend"])


# ---------------------------------------------------------------- A15: drawn Games results (V3-343)
def _games_month(sim, label, on):
    s = pickle.loads(pickle.dumps(sim, protocol=4))
    Y.sync_levers(s)
    s.levers.set("sport.draw.on", on, "1963-01")
    s.step()                                                                                # fills m (cpi, gdp, literacy) for the core
    s.state.label = label
    s.sport.step(s)
    return s.m["sport"]["results"]


@needs
def test_a15_drawn_results_are_keyed_by_seed_and_games():
    sim = load()
    sim.seed = 1962
    a = _games_month(sim, "1964-10", 1)                                                    # the Tokyo Olympics' month
    b = _games_month(sim, "1964-10", 1)
    assert a and [(r["sport"], r["placing"], r["medals"]) for r in a] == [(r["sport"], r["placing"], r["medals"]) for r in b]   # same seed, same result
    assert all(float(r["medals"]).is_integer() and float(r["placing"]).is_integer() for r in a)                              # drawn, not expectations
    sim.seed = 7
    c = _games_month(sim, "1964-10", 1)
    assert [(r["placing"], r["medals"]) for r in a] != [(r["placing"], r["medals"]) for r in c]
    e = _games_month(sim, "1964-10", 0)                                                    # lever off: the expectations, as before
    assert any(not float(r["placing"]).is_integer() for r in e)


# ---------------------------------------------------------------- A16: Senate reapportionment (V3-344)
def test_a16_largest_remainder_and_transition():
    from kerala_sim.core_v3 import senate_apportion as SA
    # the 1953 shares reproduce the 1953 split: Travancore 16, Malabar 11, Cochin 4, Canara 4
    assert SA.largest_remainder({"travancore": 16, "cochin": 4, "malabar": 11, "canara": 4}) == SA.SPLIT_1953
    sp = SA.largest_remainder({"travancore": 10.75, "cochin": 2.73, "malabar": 7.76, "canara": 2.03})
    assert sum(sp.values()) == 35 and sp == {"travancore": 16, "cochin": 4, "malabar": 12, "canara": 3}
    new = SA.transition(sp, {"travancore": 8, "cochin": 2, "malabar": 6, "canara": 2}, 17)
    assert new == {"travancore": 8, "cochin": 2, "malabar": 6, "canara": 1} and sum(new.values()) == 17
    over = SA.transition({"travancore": 16, "cochin": 4, "malabar": 12, "canara": 3}, {"travancore": 8, "cochin": 2, "malabar": 4, "canara": 3}, 18)   # canara overhang
    assert sum(over.values()) == 18 and over["canara"] == 0 and all(v >= 0 for v in over.values())


@needs
def test_a16_the_1961_census_split_and_the_lever_at_a_renewal():
    from kerala_sim.core_v3 import senate_apportion as SA
    sim = load()
    Y.sync_levers(sim)
    pops = SA.division_pops(sim)
    assert SA.largest_remainder(pops) == {"travancore": 16, "cochin": 4, "malabar": 12, "canara": 3}
    assert abs(sum(Y._division_pop(sim).values()) - sum(pops.values())) < 1e-6
    leg = sim.legislature
    sim.state.label = "1965-03"
    # off: the 1953 split stands
    ref = pickle.loads(pickle.dumps(sim, protocol=4))
    ref.legislature._senate_renewal(ref)
    cnt = lambda s: {d: sum(1 for m in s.legislature.leg.senate["members"] if m["division"] == d) for d in SA.DIVS}
    assert cnt(ref) == SA.SPLIT_1953 and "senate_apportion" not in ref.state.hist
    sim.levers.set("leg.senate.reapportion", 1, "1965-03")
    leg._senate_renewal(sim)
    assert cnt(sim) == {"travancore": 16, "cochin": 4, "malabar": 12, "canara": 3}
    assert sim.state.hist["senate_apportion"][0]["elected"] == {"travancore": 8, "cochin": 2, "malabar": 6, "canara": 1}


# ---------------------------------------------------------------- A3: links under mode 2 (V3-347)
@needs
def test_a3_wage_index_and_ration_frac_follow_the_rust_month_when_the_lever_is_on():
    on, off = load(), load()
    Y.sync_levers(on); Y.sync_levers(off)
    off.levers.set("mode2.links.on", 0, "1963-01")
    for _ in range(3):
        on.step(); off.step()
    out = on.m["rs_out"]
    assert on.state.hist["wi"] == pytest.approx(out["wage_index"]) and abs(out["wage_index"] - 1.0) > 1e-4   # a live number, not the cutover 1.0
    assert on.m["ration_frac"] == pytest.approx(min(1.5, out["ration_issued"] / out["ration_entitled"]))
    assert off.state.hist["wi"] == 1.0 and "ration_frac" not in off.m                                          # off: the stale v3 values of the skipped cores
    # the feeds touch nothing else in the Rust month
    assert off.m["rs_out"]["nominal_gdp"] == pytest.approx(on.m["rs_out"]["nominal_gdp"])


@needs
def test_v3_384_a_static_set_lever_reaches_rust_when_it_differs_from_the_rust_default():
    """V3-384 (1963 kickoff): tax.resid_rate (static 0.0129, Rust default 0) was never mirrored, so A7 levied nothing."""
    from kerala_sim.core_v3 import econ_rs_bridge as bridge
    sim, _ = Y.start_sim(1963, 1963, False)
    sim.step()
    cat = econ_rs_core._catalogue(sim, econ_rs_core._engine(sim))
    patches, _, _ = bridge.lever_mirror(sim, cat)
    got = {p["key"]: p["value"] for p in patches}
    assert abs(got.get("tax.resid_rate", 0.0) - 0.0129) < 1e-9


@needs
def test_v3_385_nutrition_reads_what_households_eat_not_output():
    """V3-385 (1963 kickoff): under mode 2 the health core's calorie index read the food-crops sector's output (rice) and the plantation sector's
    (other food), so the weak 1963 monsoon lifted infant mortality 90 to 97 though households ate as much. With health.food_rs it reads the
    households' staple and other-food spending in real terms; switched off, the old stand-in remains."""
    out = {}
    for on in (1, 0):
        sim, _ = Y.start_sim(1963, 1963, False)
        if not on:
            sim.levers.set("health.food_rs", 0, "1963-01")
        for _ in range(12):
            sim.step()
        fr = sim.m.get("food_real")
        assert fr is not None and len(fr) == 2 and min(fr) > 0.0
        out[on] = float(sim.m["health"]["imr"])
    assert out[1] < 92.0 < out[0]                                                   # on: no harvest-driven rise; off: the 1963 artefact


@needs
def test_v3_386_mortality_reset_puts_1963_on_the_real_path():
    """V3-386: from 1963-01 the death rate starts near real Kerala's (about 12, not 16) and infant mortality near 84; off, the 1950s schedule."""
    got = {}
    for on in (1, 0):
        sim, _ = Y.start_sim(1963, 1963, False)
        if not on:
            sim.levers.set("health.rebase_on", 0, "1963-01")
        for _ in range(12):
            sim.step()
        got[on] = (float(sim.m["health"]["cdr"]), float(sim.m["health"]["imr"]))
    assert 11.0 < got[1][0] < 13.0 and 80.0 < got[1][1] < 88.0
    assert got[0][0] > 15.0


@needs
def test_v3_387_the_mortality_reset_is_not_read_as_less_sickness():
    """V3-387: the bridge's work capacity divides the reset level out of the death rate, so the reset moves unemployment only through
    population (1963: 8.47% against 8.42% off; 9.99% before the fix)."""
    u = {}
    for on in (1, 0):
        sim, _ = Y.start_sim(1963, 1963, False)
        if not on:
            sim.levers.set("health.rebase_on", 0, "1963-01")
        for _ in range(12):
            r = sim.step()
        u[on] = float(Y.indicators(sim, r)["labour_unemployment_pct"])
    assert abs(u[1] - u[0]) < 0.5

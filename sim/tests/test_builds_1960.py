"""Functional tests for the builds before 1960 (collab/BUILDS-BEFORE-1960.md, skill year-builds): each lever, pin or halt form must reach
the World, not only validate. One shared run (1960-01..1960-07 from the approved end-1959 World, about a minute) carries every directive;
each test reads the channels it recorded."""
import copy

import pytest

from conftest import shared_once

START = "world-1959-01_1959-12-steer-s1959/world_approved"
END = "1960-11"

# every build's directive goes here; a test names the one it checks
DIRECTIVES = [
    # A2: the ration offset switched off from July, so June shows the offset and July the bare repricing
    {"id": "T-A2-off", "set_param": "food.ration.offset_anchor", "value": 0.0, "from": "1960-07", "reason": "test A2 off arm"},
    # A5: the budget chooses a Rs 350 lakh recapitalisation in the budget month
    {"id": "T-A5-recap", "set_param": "fiscal.recap.forced_lakh", "value": 350.0, "from": "1960-07", "reason": "test A5"},
    # A8: a buffer-stock policy: imports defend 3 months of need from March
    {"id": "T-A8-floor", "set_param": "food.imports.floor_months", "value": 3.0, "from": "1960-03", "reason": "test A8"},
    {"id": "T-A5-recap-off", "set_param": "fiscal.recap.forced_lakh", "value": 0.0, "from": "1960-08", "reason": "test A5"},
]
# A9: the Soviet credit for Kayamkulam unit 2, drawn over two budgets from July 1960
CREDITS = [{"id": "T-A9-soviet", "donor": "USSR", "signed": "1959-05", "amount_lakh": 248.0, "draw_from": "1960-07", "draw_years": 2,
            "rate": 0.025, "term_years": 12}]
# B5: a budget pin on a head
BUDGET = [{"id": "T-B5-works", "head": "public works", "from": "1960-07", "add": 75.0}]

CHANNELS = ("agriculture.ration", "government.budget", "government.recap", "development.month", "econ.budget", "government.ledger_rows", "agriculture.food", "government.plan")
GOV_ATTRS = ("credits", "financing")


def _compute():
    from kerala_sim import paths
    from kerala_sim.world import steer as S
    from kerala_sim.world.runner import run, CanonSource
    from kerala_sim.world.contract import labels
    st = S.validate({"year": 1960, "seeds": {"canon": 1960}, "start_from": str(paths.RUNS / START), "reseed": True,
                     "clear_halt": True, "autonomy": {"autonomous": True}, "directives": copy.deepcopy(DIRECTIVES),
                     "budget": copy.deepcopy(BUDGET), "credits": copy.deepcopy(CREDITS)})
    w = S.load_world(st)
    w.steer = st
    gov = w.by_key.get("government")
    if gov is not None:
        gov.stop_on_fork = False
    out = {}
    for lbl in labels("1960-01", END):
        run(w, lbl, lbl, canon_source=CanonSource())
        rec = {}
        for c in CHANNELS:
            try:
                rec[c] = copy.deepcopy(w.get(c, "test"))
            except Exception:
                rec[c] = None
        for a in GOV_ATTRS:
            rec["gov." + a] = copy.deepcopy(getattr(gov, a, None))
        out[lbl] = rec
    return out


@pytest.fixture(scope="module")
def run1960():
    return shared_once("builds_1960_run", _compute)


@pytest.mark.xdist_group("builds1960")
def test_a2_ration_cut_acts_as_offset_to_repricing(run1960):
    """A2 (A-RT9c): from 1960-01 the issue price is the January cost-recovery price plus (lever 18.32 - anchor 20.32) = -Rs 2 a maund;
    with the anchor at 0 (July) the bare repricing returns."""
    from kerala_sim.world.kits import ration as rt
    from kerala_sim.world.engines.agriculture import landed_cost_lakh_per_tonne, rt_cfg
    jan_cost = rt.start_issue_price(landed_cost_lakh_per_tonne("1960-01") * 1e5, rt_cfg())
    for lbl in ("1960-01", "1960-06"):
        r = run1960[lbl]["agriculture.ration"]
        assert r["issue_price"] == pytest.approx(jan_cost - 2.0, abs=0.01)
        assert r["subsidy_lakh"] > 0
    assert run1960["1960-07"]["agriculture.ration"]["issue_price"] == pytest.approx(jan_cost, abs=0.01)


@pytest.mark.xdist_group("builds1960")
def test_a5_forced_recap_reaches_the_industry_account(run1960):
    """A5 (A-GV21b): fiscal.recap.forced_lakh in the budget month puts that sum into the Development Fund's industry account whatever its level."""
    doc = run1960["1960-07"]["government.budget"]
    assert doc and doc.get("label") == "1960-07"
    assert doc["recap"]["forced"]
    rc = doc["recap"]                 # the month's KIDC capital and Development Loan twelfths ride on the same channel (T-0125)
    assert float(rc["amount_lakh"]) - float(rc.get("kidc_lakh", 0.0)) - float(rc.get("development_loan_lakh", 0.0)) == pytest.approx(350.0)
    jul = float(run1960["1960-07"]["development.month"]["accounts"]["industry_jv"])
    aug = float(run1960["1960-08"]["development.month"]["accounts"]["industry_jv"])
    assert aug - jul > 250.0          # the deposit lands (less the month's project draws)


@pytest.mark.xdist_group("builds1960")
def test_b5_budget_pin_reaches_the_july_budget(run1960):
    """B5 (Q4): a steer `budget` pin in the budget month moves the head in the published budget document by the pinned amount."""
    doc = run1960["1960-07"]["government.budget"]
    assert doc["delta"].get("public works") == pytest.approx(75.0, abs=0.01)
    base = run1960["1960-07"]["econ.budget"]["heads"]["public works"]
    assert doc["heads"]["public works"] == pytest.approx(float(base) + 75.0, abs=0.02)


@pytest.mark.xdist_group("builds1960")
def test_a6_plan_revenue_money_skips_the_food_handling_head(run1960):
    """A6 (A-PF-P3b): from the 1960 budget the Annual Plan's revenue money in works goes to public works, none to the food department's head."""
    rows = [r for r in run1960["1960-07"]["government.ledger_rows"] if str(r.get("id", "")).startswith("AP-1960-rev")]
    assert rows, "the 1960 Annual Plan adds Plan revenue money"
    assert not [r for r in rows if str(r["head"]).startswith("food department")]
    assert any(r["head"] == "public works" for r in rows)


@pytest.mark.xdist_group("builds1960")
def test_a8_import_floor_lever_raises_the_rice_stock(run1960):
    """A8 (A-AG6b): food.imports.floor_months = 3 from March makes the imports defend three months of need (within the cap)."""
    nov = run1960["1960-11"]["agriculture.food"]     # the lean month: 1.5 months under the old rule (the 1960-61 backtest before the builds)
    assert float(nov["stock_t"]) / float(nov["need_t"]) > 2.9


@pytest.mark.xdist_group("builds1960")
def test_a9_signed_credit_draws_through_the_annual_plan(run1960):
    """A9 (A-PF-P6b): a steer `credits` entry is recorded and draws amount / draw_years in the July budget's Plan credit; the year's
    external instalments carry the blended rate."""
    cr = run1960["1960-07"]["gov.credits"]["T-A9-soviet"]
    assert cr["drawn_lakh"] == pytest.approx(124.0)
    fin = run1960["1960-07"]["gov.financing"]
    assert fin["mix"]["external"] >= 124.0 - 1e-6
    assert fin["ext_rate"] < 0.03                    # blended towards the Soviet 2.5% (the pooled credits' rate is 3%)
    assert run1960["1960-06"]["gov.credits"] == {}   # nothing before the budget month


def test_b1_declined_draw_is_neither_applied_nor_halted():
    """B1: a steer `declined` entry for a drawn party split stops both the halt (non-autonomous run) and the unapproved application (autonomous)."""
    from types import SimpleNamespace
    from kerala_sim.world import steer as S
    from kerala_sim.world.contract import Tick
    from kerala_sim.world.engines.politics import Politics as PoliticsEngine
    st = S.validate({"year": 1960, "seeds": {"canon": 1960}, "declined": [{"id": "no-ksc-split", "kind": "party_split", "label": "1960-03", "party": "KSC"}]})
    applied = []
    for autonomous in (False, True):
        eng = object.__new__(PoliticsEngine)
        eng.pw = SimpleNamespace(apply_shock=lambda *a, **k: applied.append(a))
        eng._election_cfg = lambda year, world, a=autonomous: (None, None, a)
        world = SimpleNamespace(steer=st, halt=None)
        prop = {"id": "split-1", "kind": "party_split", "text": "KSC splits", "shock": {"party": "KSC"}}
        draws = [{"id": "split-1", "text": "KSC splits"}]
        eng._apply_drawn_foundings(world, Tick(1960, 3), [prop], draws)
        assert world.halt is None and prop["declined_by_steer"] == "no-ksc-split" and draws[0]["declined"]
        other = {"id": "split-2", "kind": "party_split", "text": "CPK splits", "shock": {"party": "CPK"}}   # another party: not covered
        eng._apply_drawn_foundings(world, Tick(1960, 3), [other], [])
        assert (world.halt is not None) != autonomous
    assert len(applied) == 1                      # only the CPK split, in the autonomous arm


@pytest.mark.xdist_group("builds1960")
def test_b2_forbid_and_bias_directives_reach_the_agent():
    """B2 (Q5): a steer `forbid` keeps a catalogue entry (or a prefix ending in '.') off the government's menu until `until`; a `bias`
    adds `logit` to its log-odds. The directives are read from the steer in the month; the menu and scores are checked on the
    government of the approved end-1959 World after one month."""
    from kerala_sim import paths
    from kerala_sim.world import steer as S
    from kerala_sim.world.runner import run, CanonSource
    from kerala_sim.world.contract import Tick
    st = S.validate({"year": 1960, "seeds": {"canon": 1960}, "start_from": str(paths.RUNS / START), "reseed": True, "clear_halt": True,
                     "autonomy": {"autonomous": True},
                     "directives": [{"id": "T-B2-f", "forbid": "land.", "until": "1961-01", "reason": "test"},
                                    {"id": "T-B2-old", "forbid": "money.", "until": "1960-01", "reason": "test: expired"},
                                    {"id": "T-B2-b", "bias": "tax.", "logit": 2.0, "reason": "test"}]})
    w = S.load_world(st)
    w.steer = st
    gov = w.by_key["government"]
    gov.stop_on_fork = False
    run(w, "1960-01", "1960-01", canon_source=CanonSource())
    assert gov._steer_forbid == ("land.",) and gov._steer_bias == (("tax.", 2.0),)
    t = Tick(1960, 2)
    gov._steer_forbid = ()
    menu = gov._available(t, gate=False)
    assert len(menu) >= 3
    prefix = menu[0].split(".")[0] + "."
    gov._steer_forbid = (prefix, menu[1])
    after = gov._available(t, gate=False)
    assert not [i for i in after if i.startswith(prefix)] and menu[1] not in after
    gov._steer_bias = ((menu[2], 2.0),)
    ctx = gov._context(w, t)
    biased = dict(gov._score(menu[2:4], ctx))
    gov._steer_bias = ()
    plain = dict(gov._score(menu[2:4], ctx))
    temp = float(gov.cfg["choice"]["temperature"])
    assert biased[menu[2]] - plain[menu[2]] == pytest.approx(2.0 * temp)
    if len(menu) > 3:
        assert biased[menu[3]] == pytest.approx(plain[menu[3]])

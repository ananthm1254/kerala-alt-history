"""T-0105 step 6: the closure on the RBK sheet, the RBK policy rule, notes through the Reserve Bank."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.econ import external
from kerala_sim.world import steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import imports as I
from kerala_sim.world.engines.econ_m import EconMonthly
from kerala_sim.world.engines.rbk_policy import RBKPolicy, load_pol
from kerala_sim.world.runner import run

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
needs_world = pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World")


# ---- the closure
def state(Y=550.0, Y_prev=540.0, Mc=70.0, need=-0.002):
    return external.ExternalState(1955, *([None] * 17), need=np.array([need]), Mc=np.array([Mc]), Y=np.array([Y]), Y_prev=np.array([Y_prev]))


def test_closure_money_growth_and_a_higher_target_raise_the_planned_surplus():
    pol = load_pol()
    base = external.closure_ca(state(), 55.0, pol, 1956)
    assert base[0] > -0.002                                                        # money-demand growth and the cover gap are both positive
    pol12 = {**pol, "closure": {**pol["closure"], "target_months": 12}}
    assert external.closure_ca(state(), 55.0, pol12, 1956)[0] > base[0]            # a higher cover target raises next year's planned surplus
    assert external.closure_ca(state(), 55.0, pol, 1961)[0] > base[0]              # 12 months from 1961
    cap = pol["closure"]["cap_share_gdp"]
    big = external.closure_ca(state(Mc=7000.0), 5.0, pol, 1956)[0]
    assert big == pytest.approx(-0.002 + cap + pol["closure"]["money_income_k"] * 10.0 / 550.0)       # the build is capped at 2 percent of GDP


# ---- the rule, branch by branch
def decide_months(cover_by_month, ratio_by_month=None, year=1956):
    pol = load_pol()
    s = RBKPolicy.new_state()
    out = []
    for i, cover in enumerate(cover_by_month, start=1):
        label = f"{year + (i - 1) // 12}-{(i - 1) % 12 + 1:02d}"
        ratio = ratio_by_month[i - 1] if ratio_by_month else 1.0
        out.append((label, RBKPolicy.decide(s, label, cover, ratio, pol)))
    return s, out


def kinds(out):
    return [(lbl, d["kind"]) for lbl, ds in out for d in ds]


def test_comfortable_cover_does_nothing_and_never_revalues():
    s, out = decide_months([9.0] * 12)
    assert kinds(out) == [] and s["peg_rate"] == 1.0


def test_under_four_months_tightens_each_quarter_then_devalues_ten_percent():
    s, out = decide_months([3.5] * 12)
    k = kinds(out)
    assert k[:2] == [("1956-03", "tighten"), ("1956-06", "tighten")]
    assert ("1956-09", "devalue") in k
    assert s["peg_rate"] == pytest.approx(1.10) and s["bank_rate_add"] >= 2.0 and s["licence_cut"] >= 0.2
    dev = [d for _, ds in out for d in ds if d["kind"] == "devalue"][0]
    assert dev["size"] == 0.10 and not dev["flag"]


def test_under_three_months_devalues_twenty_percent_and_is_flagged():
    s, out = decide_months([2.5] * 9)
    dev = [d for _, ds in out for d in ds if d["kind"] == "devalue"][0]
    assert dev["size"] == 0.20 and dev["flag"] and s["peg_rate"] == pytest.approx(1.20)


def test_a_price_gap_of_ten_percent_devalues_with_ample_cover():
    ratios = [1.0] * 5 + [1.12] * 7
    s, out = decide_months([9.0] * 12, ratios)
    assert [k for k in kinds(out) if k[1] == "devalue"] and s["peg_rate"] == pytest.approx(1.10)


def test_the_peg_takes_effect_the_month_after_and_tightening_is_withdrawn():
    s, out = decide_months([3.5] * 9 + [7.0] * 3)
    assert s["peg_effective"] == s["peg_rate"]
    assert ("1956-12", "relax") in kinds(out)
    s2, out2 = decide_months([3.0] * 9 + [16.0] * 3)
    assert s2["licence_cut"] == 0.0 and s2["bank_rate_add"] == 0.0 and s2["peg_rate"] >= 1.10                 # eased above 15 months; the peg is never revalued


def test_devalued_peg_scales_import_and_export_prices_and_licences_cut_consumer_imports():
    class W:
        month_record = {"posts": [{"kind": "consumption:clothing", "frm": "hh", "to": "firm", "amount_lakh": 300.0}]}
        by_key = {"econ": type("E", (), {"plan_view": lambda s, w, y: None})()}
        def __init__(self, rp): self.rp = rp; self.p = {}
        def get(self, path, who=None):
            if path == "~rbk_policy.policy":
                return self.rp
            raise KeyError(path)
        def put(self, path, value, who=None): self.p[path] = value
    e = I.ImportsByGood()
    a = e.step(W({}), Tick(1956, 4), [], None)
    b = e.step(W({"peg_rate": 1.10, "licence_cut": 0.2}), Tick(1956, 4), [], None)
    cloth = lambda r: sum(p["amount_lakh"] for p in r.posts if p["good"] == "cloth")
    assert cloth(b) == pytest.approx(cloth(a) * 1.10 ** (1 - I.load_policy()["elasticity"]["cloth"]) * 0.8)


# ---- the books
@needs_world
def test_year_run_bop_identity_notes_and_the_treasury():
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    led = w.by_key["ledger"].ledger
    run(w, "1956-01", "1956-01", canon_source=CanonSource(runs_root=paths.RUNS))
    gov_notes = led.balance("gov", "currency", sub="main")
    run(w, "1956-02", "1956-12", canon_source=CanonSource(runs_root=paths.RUNS))
    assert led.balance("gov", "currency", sub="main") == pytest.approx(gov_notes)                    # the treasury holds no notes after January
    sheet = w.get("rbk.sheet", "econ")
    assert sheet["notes_lakh"] == pytest.approx(w.get("money.month", "econ")["rbk_notes_crore"] * 100.0, rel=0.05)      # notes in issue: the RBK's figure
    resid = [abs(r["indicators"].get("acc_bop_residual_lakh", 0.0)) for r in w.history.values()]
    assert max(resid) < 1e-3                                                                           # reserves change by the overall balance every month
    assert w.halt is None


@needs_world
def test_a_rubber_boom_raises_reserves(monkeypatch):
    def reserves(boost):
        orig = EconMonthly._export_factor

        def boosted(self, world, tick):
            f, d = orig(self, world, tick)
            if f is not None and boost != 1.0 and tick.month >= 3:
                f = f.copy()
                from kerala_sim.econ.state import COMMODITIES
                f[COMMODITIES.index("rubber")] *= boost
            return f, d

        monkeypatch.setattr(EconMonthly, "_export_factor", boosted)
        w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
        run(w, "1956-01", "1956-08", canon_source=CanonSource(runs_root=paths.RUNS))
        monkeypatch.setattr(EconMonthly, "_export_factor", orig)
        return w.get("rbk.sheet", "econ")["reserves_lakh"], w.get("rbk_policy.policy", "econ")["sterilised_fund_lakh"]

    r0, f0 = reserves(1.0)
    r1, f1 = reserves(1.5)
    assert r1 > r0 + 100.0


# ---- step 8 (T-0105): the food account, the currency-board link, the loan rule, world exposure
def test_world_exposure_is_year_aware_and_1955_is_unchanged():
    from kerala_sim.econ import prices
    old, x55, x56 = prices.world_exposure({}), prices.world_exposure({}, 1955), prices.world_exposure({}, 1956)
    assert x55 == old                                              # 1955 and before: the eight base rows only
    assert "forestry_mining" not in old and "forestry_mining" in x56      # the lines that start in 1956 (A-EC-G6) are in
    assert x56["coconut_coir"] != old["coconut_coir"] or x56["plantations"] != old["plantations"]       # and the `late` partners are in force


def test_ration_issue_price_is_reset_to_january_cost():
    from kerala_sim.world.kits import ration as rt
    from kerala_sim.world.engines.agriculture import landed_cost_lakh_per_tonne, rt_cfg
    assert rt_cfg()["repricing_from"] == "1956-01"
    issue = rt.start_issue_price(landed_cost_lakh_per_tonne("1956-01") * 1e5, rt_cfg())
    cost_jan = rt.economic_cost_rs_maund(landed_cost_lakh_per_tonne("1956-01") * 1e5, rt_cfg()["start_premium"], rt_cfg())
    assert issue == pytest.approx(cost_jan)                        # cost recovery in the year's first month, not the 1951-12 price (22.32)
    assert issue < 22.32


@needs_world
def test_notes_have_one_owner_and_loans_follow_last_months_deposits():
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    m, led = w.by_key["money"], w.by_key["ledger"].ledger
    assert led.currency_board("1956-01") and not led.currency_board("1955-12")
    dep0, loans0 = m.v2["dep"], m.v2["loans"]
    run(w, "1956-01", "1956-01", canon_source=CanonSource(runs_root=paths.RUNS))
    ref = m.v2["cd_ref"]
    assert ref == pytest.approx(loans0 / dep0)
    # the target is the opening ratio on LAST month's deposits (so the opening loans, less any panic), reached 25% of the gap a month: loans cannot move more than a quarter
    assert 0.75 * loans0 <= m.v2["loans"] <= loans0 * (1 + 1e-9)
    run(w, "1956-02", "1956-06", canon_source=CanonSource(runs_root=paths.RUNS))
    notes = [r["posts"] for r in w.history.values()]
    issued = sum(p["amount_lakh"] * (1 if p["kind"] == "currency" else -1) for ps in notes for p in ps if p["kind"] in ("currency", "repay") and p.get("engine") == "money")
    assert issued == pytest.approx(0.0, abs=1e-6)             # no price-level issue of notes: the only money posts are the cash a bank run takes out and its return
    sheet = w.get("rbk.sheet", "econ")
    assert sheet["notes_lakh"] == pytest.approx(w.get("money.month", "econ")["rbk_notes_crore"] * 100.0, rel=0.05)


def test_1956_posted_net_lending_equals_the_budget_balance():
    """T-0105 step 9 (A-FL-6..8): the year's posted government flows against the budget's own balance (the plan made in January, the one the
    1955 speech set up). Compared like with like: the Stabilisation Fund's accumulation (its own account) is taken out of the posted figure,
    the intra-government recapitalisation (treasury to Development Fund) out of the budget's spending, and the ration head, a forecast made
    under the pre-1956 issue price, is replaced by the food account's outturn. What is left (tax outturn against the plan, state
    enterprises' capex, Fund projects against the capital items) is within 60 lakh (about 0.1% of GDP)."""
    import collections
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    run(w, "1956-01", "1956-12", canon_source=CanonSource(runs_root=paths.RUNS))
    t = collections.defaultdict(float)
    for r in w.history.values():
        for p in r["posts"]:
            if p.get("engine") in ("commodities", "agriculture"):
                t[p["kind"] + "/" + str(p.get("frm"))] += p["amount_lakh"]
    nl = sum(r["indicators"]["ledger_gov_net_lending_lakh"] for r in w.history.values())
    fund_net = t["fund/gov"] - t["transfer:fund_release/gov"]      # the windfall duty placed in the Fund less what it pays growers
    margin = t["sales:ration/hh"] - t["trade:ration_procurement/gov"] - t["import/gov"]
    fs = w.by_key["econ"].plan_view(w, 1956).plan.fs
    spend = {k: float(v[0]) * 100.0 for k, v in fs.spend.items()}
    bal = float((fs.revenue - fs.rev_spend - fs.capital)[0]) * 100.0
    ration = spend["Ration subsidy (new)"]
    recap = spend["Development Fund industry recapitalisation (new)"]
    budget = bal + recap + ration + margin
    assert nl - fund_net == pytest.approx(budget, abs=60.0)
    assert margin > 0 and abs(margin + ration) > 25.0        # the food account earns a margin, and the stale forecast differs from it (reported, not tuned)

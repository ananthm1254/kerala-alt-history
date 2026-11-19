"""T-0052: the financial legs of the ledger's current flows, the I-3 bar, stock owners, I-5 and I-6, the A-FB4 index and
the interest_due rebuild. Rules: params/ledger_legs.yaml. D11 R4: one test per rule, the gap is 0 for both sides."""
from __future__ import annotations

import json
import sys
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.errors import InvariantError
from kerala_sim.world.ledger import INSTITUTIONS, Ledger, check_totals, load_leg_spec, load_owners

PERIODS_DIR = str(paths.SIM / "periods")
BT_DIR = str(paths.SIM / "backtests")
for _p in (PERIODS_DIR, BT_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import y1951 as K  # noqa: E402

SPEC = load_leg_spec()
CASH = SPEC["cash_share"]["value"]
LABEL = "1952-01"


def _opening() -> list[dict]:
    """Enough of a balance sheet for every leg to find its accounts; amounts are large so nothing is near zero."""
    return [
        {"institution": "rbk", "sub": "main", "instrument": "reserves", "amount_lakh": 5000.0, "side": "asset"},
        {"institution": "row", "sub": "main", "instrument": "reserves", "amount_lakh": 5000.0, "side": "liability"},
        {"institution": "hh", "sub": "main", "instrument": "deposits", "amount_lakh": 5000.0, "side": "asset"},
        {"institution": "bank", "sub": "main", "instrument": "deposits", "amount_lakh": 5000.0, "side": "liability"},
        {"institution": "rbk", "sub": "main", "instrument": "currency", "amount_lakh": 300.0, "side": "liability"},
        {"institution": "hh", "sub": "main", "instrument": "currency", "amount_lakh": 300.0, "side": "asset"},
        {"institution": "rbk", "sub": "stabilisation_fund", "instrument": "fund", "amount_lakh": 100.0, "side": "liability"},
        {"institution": "gov", "sub": "stabilisation_fund", "instrument": "fund", "amount_lakh": 100.0, "side": "asset"},
        {"institution": "gov", "sub": "main", "instrument": "gov_debt_ext", "amount_lakh": 100.0, "side": "liability"},
        {"institution": "row", "sub": "main", "instrument": "gov_debt_ext", "amount_lakh": 100.0, "side": "asset"},
    ]


def _ledger() -> Ledger:
    led = Ledger(opening=_opening())
    led.set_legs(SPEC)
    return led


def _post(kind, frm, to, amt=10.0, **kw) -> dict:
    return {"kind": kind, "frm": frm, "to": to, "amount_lakh": amt, **kw}


def _assert_closed(led: Ledger, posts: list[dict], label: str = LABEL) -> None:
    led.apply(posts, label)
    led.check(label)                                    # I-1, I-2 and I-4 hold
    gaps = led.i3_gaps(label)
    assert {k: v for k, v in gaps.items() if abs(v) > 1e-9} == {}, gaps
    assert led.missing_legs(label) == {}


# one current post per leg rule, with the engine that posts it (the pay rule and the explicit ones)
PAY_CASES = [
    ("import", "gov", "row", {}),
    ("tax:export_duty", "firm", "gov", {}),
    ("wage:private", "firm", "hh", {}),
    ("wage:public", "gov", "hh", {}),
    ("tax:direct", "hh", "gov", {}),
    ("tax:indirect", "firm", "gov", {}),
    ("gov_purchase:budget", "gov", "firm", {}),
    ("transfer:other", "gov", "hh", {}),
    ("transfer:fund_release", "gov", "hh", {}),
    ("interest:fund_reserve", "rbk", "gov", {}),
    ("interest:external_debt", "gov", "row", {}),
    ("aid_grant", "row", "gov", {"capital": True}),
]


@pytest.mark.parametrize("kind,frm,to,extra", PAY_CASES, ids=[c[0] for c in PAY_CASES])
def test_leg_closes_i3(kind, frm, to, extra):
    led = _ledger()
    _assert_closed(led, [_post(kind, frm, to, 12.5, engine="x", **extra)])
    legs = [p for p in led._posts_by_label[LABEL] if p.get("leg_of") == kind]
    assert legs, kind                                      # every leg is tagged with the kind it belongs to


def test_financial_posts_with_cash_legs_close():
    led = _ledger()
    _assert_closed(led, [
        _post("loan", "row", "gov", 40.0, instrument="gov_debt_ext", engine="development"),
        _post("repay", "gov", "row", 15.0, instrument="gov_debt_ext", direction="decrease", engine="development"),
    ])
    assert led.balance("gov", "gov_debt_ext") == pytest.approx(125.0)
    assert led.balance("gov", "deposits", sub="treasury") == pytest.approx(25.0)


def test_commodities_fund_posts_close():
    led = _ledger()
    sub = {"frm_sub": "stabilisation_fund", "to_sub": "stabilisation_fund"}
    _assert_closed(led, [
        _post("tax:export_duty", "firm", "gov", 30.0, engine="commodities"),
        _post("fund", "gov", "rbk", 30.0, sub=sub, instrument="fund", direction="increase", engine="commodities"),
        _post("fund_release", "rbk", "gov", 12.0, sub=sub, instrument="fund", direction="decrease", engine="commodities"),
        _post("transfer:fund_release", "gov", "hh", 12.0, engine="commodities"),
        _post("interest:fund_reserve", "rbk", "gov", 2.0, engine="commodities"),
        _post("fund", "gov", "rbk", 2.0, sub=sub, instrument="fund", direction="increase", ref="interest", engine="commodities"),
    ])
    assert led.balance("rbk", "fund", sub="stabilisation_fund") == pytest.approx(120.0)
    # duty and interest go into the Fund, the release comes out and is paid on as a transfer: the treasury keeps the
    # part of the transfer that is paid in currency, which the government drew from its currency holding
    assert led.balance("gov", "deposits", sub="treasury") == pytest.approx(12.0 * CASH)
    assert led.balance("gov", "currency") == pytest.approx(-12.0 * CASH)


def test_development_fund_posts_close():
    # the Fund's account credit (fund rbk -> gov, engine leg bank -> gov) and the engine's own legs for spending
    led = _ledger()
    fsub = {"frm_sub": "development_fund", "to_sub": "edu_health"}
    spend = {"frm_sub": "edu_health", "to_sub": "main"}
    _assert_closed(led, [
        _post("fund", "rbk", "gov", 50.0, instrument="fund", direction="decrease", ref="edu_health", engine="development",
              sub={"frm_sub": "stabilisation_fund", "to_sub": "stabilisation_fund"}),
        _post("dev_deposit:credit", "bank", "gov", 50.0, instrument="deposits", direction="increase", sub=fsub, engine="development"),
        _post("gov_purchase:development", "gov", "firm", 20.0, engine="development"),
        _post("dev_deposit:spend", "gov", "firm", 20.0, instrument="deposits", direction="transfer", sub=spend, engine="development"),
    ])
    # the spending and the credit each carry exactly one engine leg; the ledger added legs only for the Fund
    assert {p["leg_of"] for p in led._posts_by_label[LABEL] if p.get("leg_of")} == {"fund"}


def test_own_leg_kinds_add_nothing():
    led = _ledger()
    own = [("gov_purchase:development", "gov", "firm"), ("interest:overdraft", "gov", "bank"),
           ("interest:private_credit", "firm", "gov")]
    for kind, frm, to in own:
        assert led.legs_for(_post(kind, frm, to, engine="development")) == []
    assert led.missing_legs(LABEL) == {}


def test_missing_leg_reported_not_guessed():
    led = _ledger()
    led.apply([_post("royalty:new", "firm", "gov", 5.0, engine="x")], LABEL)
    led.check(LABEL)
    assert led.missing_legs(LABEL) == {"royalty:new": 1}
    assert led.i3_gaps(LABEL)["gov"] == pytest.approx(-5.0)      # the gap shows; nothing was invented


def test_no_rules_no_legs():
    led = Ledger(opening=_opening())
    led.apply([_post("import", "gov", "row", 10.0)], LABEL)
    assert not led.has_legs() and led.i3_gaps(LABEL)["gov"] == pytest.approx(10.0)


def test_cash_share_a_ld2():
    led = _ledger()
    led.apply([_post("wage:private", "firm", "hh", 100.0, engine="econ_m")], LABEL)
    assert led.balance("hh", "currency") == pytest.approx(300.0 + 100.0 * CASH)
    assert led.balance("hh", "deposits") == pytest.approx(5000.0 + 100.0 * (1.0 - CASH))
    assert 0.60 < CASH < 0.62 and SPEC["cash_share"]["weak"] is True
    # the share is 1405 / (1405 + 906.21), the R-B1 rows
    assert CASH == pytest.approx(1405.0 / (1405.0 + 906.21), abs=5e-5)


def test_overdraft_declared_not_hidden():
    led = _ledger()
    led.apply([_post("import", "gov", "row", 10.0, engine="agriculture"),
               _post("tax:direct", "hh", "hh", 1.0, engine="x")], LABEL)       # a hh -> hh post has no payer deficit
    led.check(LABEL)
    rows = led.overdrafts(LABEL)
    assert {"institution": "gov", "sub": "treasury", "instrument": "deposits", "amount_lakh": -10.0} in rows
    assert led.negative_stocks(LABEL) == []
    # a balance that is not declared stays a warning
    led2 = _ledger()
    led2.apply([_post("tax:direct", "hh", "gov", 9000.0, engine="x")], LABEL)    # more than the households hold
    led2.check(LABEL)
    assert any(r["institution"] == "hh" and r["instrument"] == "deposits" for r in led2.negative_stocks(LABEL))


def test_legs_survive_save_and_load():
    led = _ledger()
    led.apply([_post("import", "gov", "row", 10.0, engine="agriculture")], LABEL)
    led2 = Ledger.from_plain(json.loads(json.dumps(led.to_plain())))
    led2.set_legs(SPEC)
    led2.apply([_post("import", "gov", "row", 10.0, engine="agriculture")], "1952-02")
    led2.check("1952-02")
    assert led2.i3_gaps("1952-02")["gov"] == pytest.approx(0.0, abs=1e-9)
    assert led2.balance("rbk", "deposits", sub="gov_treasury") == pytest.approx(-20.0)   # the side was kept: a liability


def test_every_declared_post_kind_has_a_rule():
    """No engine kind may be MISSING-LEG: the kinds engines declare, plus the ones they post, all match a rule."""
    from kerala_sim.world.engines import agriculture, commodities, development, econ_m, money
    led = _ledger()
    kinds = ["currency", "repay", "import", "tax:export_duty", "fund", "fund_release", "transfer:fund_release",
             "interest:fund_reserve", "gov_purchase:development", "loan", "interest:external_debt", "aid_grant", "deposit",
             "dev_deposit:credit", "dev_deposit:reimbursed", "dev_deposit:spend", "dev_deposit:overdraft",
             "dev_deposit:private_lend", "dev_deposit:private_receipts", "interest:overdraft", "interest:private_credit",
             "default:private_credit", "loan:private_credit", "repay:private_credit",
             "wage:private", "wage:public", "tax:direct", "tax:indirect", "gov_purchase:budget", "transfer:other"]
    for k in kinds:
        instrument = {"currency": "currency", "repay": "gov_debt_ext", "loan": "gov_debt_ext"}.get(k)
        post = _post(k, "gov", "row", 1.0, **({"instrument": instrument} if instrument else {}))
        assert led._match_rule(post) is not None, k
    for eng in (agriculture.Agriculture, commodities.Commodities, development.Development, econ_m.EconMonthly, money.Money):
        for declared in eng.posts:
            if declared.endswith(":") or declared == "dev_deposit":
                continue                                       # a prefix: the kinds under it are in the list above
            instrument = {"currency": "currency", "loan": "gov_debt_ext", "repay": "gov_debt_ext", "currency_firm": "currency", "repay_firm": "currency"}.get(declared)
            post = _post(declared, "gov", "row", 1.0, **({"instrument": instrument} if instrument else {}))
            assert led._match_rule(post) is not None, (eng.key, declared)


# ----------------------------------------------------------------------------------------------------- the I-3 bar
BASE_I3_SUM = 7140.0          # collab/reports/T-0049.md finding 2 (the spec's baseline); 8,087 by the absolute sum per month


def test_i3_bar_1951_03_05():
    """The summed absolute I-3 gap on the 1951 replay (3 months here, 10 in the backtest) is below 5% of the baseline."""
    import bt_phaseA_1949_51 as B
    w = K.load_world(1951)
    w.run_id = "world-run"
    per: dict = {}
    B.step_range(w, "1951-03", "1951-05", CanonSource(), per)
    total = sum(abs(v) for m in per.values() for v in m["i3"].values())
    assert total < 0.05 * BASE_I3_SUM, total
    for m in per.values():
        assert m["negative_stocks"] == []
    led = w.by_key["ledger"]
    assert led.ledger.missing_legs("1951-05") == {}


# ----------------------------------------------------------------------------------------------------- A-FB4
def test_import_cost_indexed_to_rice_price():
    from kerala_sim.world.engines.agriculture import (RICE_BASE_LABEL, import_cost_lakh_per_tonne,
                                                      landed_cost_lakh_per_tonne, rice_price_index)
    assert rice_price_index(RICE_BASE_LABEL) == pytest.approx(1.0)
    assert landed_cost_lakh_per_tonne(RICE_BASE_LABEL) == pytest.approx(import_cost_lakh_per_tonne())
    # Thailand 5% broken, Baht per 60 kg: 86.1 in 1948, 79.1 in 1950, 78.9 in 1951 (UN Monthly Bulletin, [S])
    assert rice_price_index("1950-07") == pytest.approx(79.1 / 86.1, abs=1e-6)
    assert rice_price_index("1951-07") == pytest.approx(78.9 / 86.1, abs=1e-6)
    assert landed_cost_lakh_per_tonne("1951-07") * 1e5 == pytest.approx(600.0 * 78.9 / 86.1, abs=1e-3)


def test_import_post_amount_follows_the_index():
    from kerala_sim.world.engines.agriculture import landed_cost_lakh_per_tonne
    w = K.load_world(1951)
    w.run_id = "world-run"
    for m in (3, 4, 5):
        rec = runner.step_month(w, Tick(1951, m), canon_source=CanonSource())
        tonnes = rec["indicators"]["rice_imports_t"]
        posts = [p for p in rec["posts"] if p["kind"] == "import" and p["engine"] == "agriculture"]
        if tonnes:
            assert posts[0]["amount_lakh"] == pytest.approx(tonnes * landed_cost_lakh_per_tonne(f"1951-{m:02d}"), rel=2e-3)
        else:
            assert posts == []


# ----------------------------------------------------------------------------------------------------- owners
def test_stock_owners_file():
    own = load_owners()
    assert {s["owner"] for s in own["stocks"].values()} <= {"money", "econ", "development", "commodities", "agriculture"}
    assert own["stocks"]["rbk_notes"]["owner"] == "money" and own["stocks"]["rbk_reserves"]["owner"] == "money"
    assert own["stocks"]["gov_debt_dom"]["owner"] == "econ" and own["stocks"]["gov_debt_ext"]["owner"] == "development"
    assert own["stocks"]["rice_stock"]["owner"] == "agriculture"
    assert any(o["engine"] == "econ" and o["stock"] == "rbk_reserves" for o in own["others"])


def test_owner_conflicts_listed_on_the_replay():
    w = K.load_world(1951)
    w.run_id = "world-run"
    runner.step_month(w, Tick(1951, 3), canon_source=CanonSource())
    oc = w.state["ledger"]["month"]["owner_conflicts"]
    # econ holds Rs 20.62 crore of reserves against money's 49.0 (validator F8): listed, nobody's number changed
    row = oc["others"]["rbk_reserves|econ"]
    assert row["other"] == pytest.approx(2062.18, abs=0.01)
    # the stabilisation fund, the external debt and the rice stock equal their owners'
    assert not any(k.startswith(("stabilisation_fund", "gov_debt_ext", "rice_stock")) for k in oc["owner_drift"])


# ----------------------------------------------------------------------------------------------------- I-5, I-6
class _ToyWorld:
    def __init__(self, state: dict, shadow: dict | None = None, engines: dict | None = None) -> None:
        self.state = state
        self.shadow = shadow or {}
        self.by_key = engines or {}


def test_i5_population_disagreement_recorded():
    w = _ToyWorld({"population": {"total": 1000.0}}, shadow={"demography": {"N": np.array([[400.0, 400.0]])}})
    res = check_totals(w, "1951-05")
    f = res["failures"]
    assert len(f) == 1 and f[0]["check"] == "population" and f[0]["pair"] == ["demography", "population"]
    assert f[0]["known"] is False and f[0]["rel"] == pytest.approx(0.2)
    assert res["i5"]["population"]["diffs"]["demography~population"]["fail"] is True


def test_i5_known_conflict_does_not_raise_and_unknown_does():
    w = _ToyWorld({"population": {"total": 1000.0}}, shadow={"demography": {"N": np.array([[400.0, 400.0]])}})
    known = load_owners()["known_conflicts"]
    assert check_totals(w, "1952-02", strict=True, known=known)["failures"][0]["known"] is True
    with pytest.raises(InvariantError):
        check_totals(w, "1952-02", strict=True, known=[])
    check_totals(w, "1951-02", strict=False, known=[])        # report-only in 1947-51


def test_i5_agreeing_totals_pass():
    w = _ToyWorld({"population": {"total": 1000.0}}, shadow={"demography": {"N": np.array([[500.0, 500.0]])}})
    assert check_totals(w, "1952-02", strict=True, known=[])["failures"] == []


def test_i6_mismatch_in_december_raises_from_1952(monkeypatch):
    from kerala_sim.econ import monthly
    flows = {k: np.array([10.0]) for k in ("wage", "wage_public", "tax_direct", "tax_indirect", "gov_purchase", "transfer")}
    monkeypatch.setattr(monthly, "annual_flows", lambda plan, model: flows)
    plan = SimpleNamespace(plan=object(), model=object())
    w = _ToyWorld({"econ": {"plan": plan}})
    led = Ledger(opening=[])
    led.set_legs(SPEC)
    # eleven months of posts: January missing, as with the econ_m before T-0051
    for m in range(2, 13):
        led.apply([_post(k, "firm", "hh", 1000.0 / 12.0, engine="econ_m") for k in
                   ("wage:private", "wage:public", "tax:direct", "tax:indirect", "gov_purchase:budget", "transfer:other")],
                  f"1952-{m:02d}")
    res = check_totals(w, "1952-12", ledger=led, strict=False, known=[])
    assert res["i6"]["applicable"] and res["i6"]["months_posted"] == 11
    assert {f["check"] for f in res["failures"]} == {"i6"}
    with pytest.raises(InvariantError):
        check_totals(w, "1952-12", ledger=led, strict=True, known=[])
    check_totals(w, "1952-12", ledger=led, strict=True, known=[{"check": "i6", "pair": ["econ_m", "econ"]}])   # a listed pair
    # since T-0051 January is posted; T-0053 lists only the sized A02 residual (the index, A-AG-v2-10): no other i6 conflict
    assert all(k["reason"].startswith("T-0053 A02") for k in load_owners()["known_conflicts"] if k["check"] == "i6")
    # with all twelve months it passes
    led.apply([_post(k, "firm", "hh", 1000.0 / 12.0, engine="econ_m") for k in
               ("wage:private", "wage:public", "tax:direct", "tax:indirect", "gov_purchase:budget", "transfer:other")], "1952-01")
    assert check_totals(w, "1952-12", ledger=led, strict=True, known=[])["failures"] == []


def test_i6_not_applicable_when_econ_m_is_shadow():
    w = _ToyWorld({})
    led = Ledger(opening=[])
    led.set_legs(SPEC)
    res = check_totals(w, "1952-12", ledger=led, strict=True, known=[])
    assert res["i6"]["applicable"] is False and res["failures"] == []


def test_i5_i6_on_the_replay_are_report_only():
    w = K.load_world(1951)
    w.run_id = "world-run"
    runner.step_month(w, Tick(1951, 3), canon_source=CanonSource())
    lm = w.state["ledger"]["month"]
    assert "population" in lm["i5"] and lm["i6"]["applicable"] is False
    assert all(f["known"] for f in lm["totals_failures"]), lm["totals_failures"]     # every disagreement is a listed one


# ----------------------------------------------------------------------------------------------------- interest_due
def test_interest_due_rebuilt_from_the_kit_record():
    from kerala_sim.world.kits import development as devkit
    state = {"debt_paid": {"1951": {"interest_lakh": 1.5, "principal_lakh": 0.0},
                           "1952": {"interest_lakh": 2.5, "principal_lakh": 1.0},
                           "1953": {"interest_lakh": 0.0, "principal_lakh": 0.0}}}
    assert devkit.interest_due_from_state(state, "1951-02") == {1951: 1.5, 1952: 2.5}      # 1951's December is still ahead
    assert devkit.interest_due_from_state(state, "1951-12") == {1952: 2.5}                 # 1951's December was stepped
    assert devkit.interest_due_from_state(state, None) == {1951: 1.5, 1952: 2.5}


def test_old_world_gets_interest_due_on_load(tmp_path):
    from kerala_sim.world.engines.development import Development
    eng = Development()
    eng.state = {"loans": [], "debt_paid": {"1952": {"interest_lakh": 3.25, "principal_lakh": 0.0}}}
    eng.history = {"1951-11": {}, "1951-12": {}}
    eng.save(tmp_path)
    data = json.loads((tmp_path / "development.json").read_text(encoding="utf-8"))
    data.pop("interest_due")                               # what a World saved before T-0048 item 8 holds
    (tmp_path / "development.json").write_text(json.dumps(data), encoding="utf-8")
    fresh = Development()
    fresh.load(tmp_path)
    assert fresh._legacy_interest == {1952: 3.25}
    assert fresh.interest_due == {}                        # the saved dict is as saved: re-saving the World unrun changes nothing
    # a World saved after T-0048 keeps what it saved, even an empty dict
    eng2 = Development()
    eng2.state = {"loans": [], "debt_paid": {"1952": {"interest_lakh": 3.25, "principal_lakh": 0.0}}}
    eng2.history = {"1951-12": {}}
    eng2.interest_due = {}
    eng2.save(tmp_path / "new")
    fresh2 = Development()
    fresh2.load(tmp_path / "new")
    assert fresh2.interest_due == {}


def test_1952_reference_world_posts_the_1952_interest_in_december():
    """The approved end-1951 World was saved before interest_due existed. Loaded, it owes the 1952 interest the kit
    computed in December 1951, and the ledger gets it in December 1952."""
    from kerala_sim.world.runner import APPROVED_END_1951, make_world
    from kerala_sim.world.state import World
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    dev = w.by_key["development"]
    owed = float(dev.state["debt_paid"].get("1952", {}).get("interest_lakh", 0.0))
    assert dev._legacy_interest.get(1952, 0.0) == pytest.approx(owed)
    if owed <= 0.0:
        pytest.skip("no external loan carries interest in 1952 on this World")
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    from kerala_sim.world.rng import Streams
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    runner.run(w, "1952-01", "1952-12", canon_source=CanonSource())
    for lbl in [f"1952-{m:02d}" for m in range(1, 12)]:
        assert not [p for p in w.history[lbl]["posts"] if p["kind"] == "interest:external_debt"]
    dec = [p for p in w.history["1952-12"]["posts"] if p["kind"] == "interest:external_debt"]
    assert len(dec) == 1 and dec[0]["amount_lakh"] == pytest.approx(owed)


def test_interest_survives_a_save_in_the_middle_of_the_year(tmp_path):
    """Load the approved end-1951 World, run 1952-01..06, save, load, run 1952-07..12: the December interest is the same as in
    the unbroken run (the first step moves the rebuilt interest into the saved dict)."""
    from kerala_sim.world.rng import Streams
    from kerala_sim.world.runner import APPROVED_END_1951, make_world
    from kerala_sim.world.state import World

    def fresh():
        w0 = make_world(seed=1952)
        w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
        w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
        w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
        return w, w0

    def dec_interest(w):
        return [p["amount_lakh"] for p in w.history["1952-12"]["posts"] if p["kind"] == "interest:external_debt"]

    w, _ = fresh()
    runner.run(w, "1952-01", "1952-12", canon_source=CanonSource())
    whole = dec_interest(w)
    if not whole:
        pytest.skip("no external-loan interest in 1952 on this World")
    w, w0 = fresh()
    runner.run(w, "1952-01", "1952-06", canon_source=CanonSource())
    w.save(tmp_path / "w")
    saved = json.loads((tmp_path / "w" / "development" / "development.json").read_text(encoding="utf-8"))         if (tmp_path / "w" / "development" / "development.json").is_file() else None
    w2 = World.load(tmp_path / "w", w0.engines, w0.modes)
    w2.run_id = "world-run"
    runner.run(w2, "1952-07", "1952-12", canon_source=CanonSource())
    assert dec_interest(w2) == pytest.approx(whole)

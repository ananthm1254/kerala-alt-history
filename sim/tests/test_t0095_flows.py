"""T-0095: consumption and profit posts (D14 phase 1, items 1, 2, 3 and 8).

The ledger's `cash_payer` rule (a household pays part of a purchase in notes, A-FL-2), the two new leg rules, the pure
`flow_posts` function and the goods-to-sector bridge (A-FL-1), the accounts' `expenditure` block and the consumption gap,
and the engine's switch month. The facts checked are the task file's; no World is run here (the one allowed month is the
run of step 9 of the task, reported in collab/reports/T-0095.md).
"""
from __future__ import annotations

import json

import pytest

from kerala_sim import paths
from kerala_sim.econ.state import SECTORS
from kerala_sim.world import accounts as A
from kerala_sim.world.engines import households as hh
from kerala_sim.world.ledger import Ledger, load_leg_spec

SPEC = load_leg_spec()
CASH = SPEC["cash_share"]["value"]
LABEL = "1956-01"
GOODS = ("rice", "other_food", "clothing", "fuel_light", "housing_services", "other")


# ---------------------------------------------------------------------------------------- the ledger: households pay in notes
def _opening() -> list[dict]:
    """Enough of a balance sheet for every leg to find its accounts (the same shape test_ledger_legs.py uses)."""
    return [
        {"institution": "rbk", "sub": "main", "instrument": "reserves", "amount_lakh": 5000.0, "side": "asset"},
        {"institution": "row", "sub": "main", "instrument": "reserves", "amount_lakh": 5000.0, "side": "liability"},
        {"institution": "hh", "sub": "main", "instrument": "deposits", "amount_lakh": 5000.0, "side": "asset"},
        {"institution": "bank", "sub": "main", "instrument": "deposits", "amount_lakh": 5000.0, "side": "liability"},
        {"institution": "rbk", "sub": "main", "instrument": "currency", "amount_lakh": 300.0, "side": "liability"},
        {"institution": "hh", "sub": "main", "instrument": "currency", "amount_lakh": 300.0, "side": "asset"},
    ]


def _ledger() -> Ledger:
    led = Ledger(opening=_opening())
    led.set_legs(SPEC)
    return led


def _post(kind, frm, to, amt=100.0, **kw) -> dict:
    return {"kind": kind, "frm": frm, "to": to, "amount_lakh": amt, **kw}


def _nfa(led: Ledger) -> dict:
    return led.net_financial_assets()


def _check_closed(led: Ledger, label: str = LABEL) -> None:
    led.check(label)                                          # I-1, I-2 and I-4
    gaps = led.i3_gaps(label)
    assert {k: v for k, v in gaps.items() if abs(v) > 1e-9} == {}, gaps
    assert led.missing_legs(label) == {}


@pytest.mark.parametrize("kind,frm,to,sign", [("consumption:rice", "hh", "firm", -1.0),
                                              ("profit:drawings", "firm", "hh", 1.0)])
def test_consumption_and_profit_close_with_the_cash_split(kind, frm, to, sign):
    led = _ledger()
    before = _nfa(led)
    led.apply([_post(kind, frm, to, 100.0, sector="rice_food", engine="households")], LABEL)
    _check_closed(led)
    cash, dep = 100.0 * CASH, 100.0 * (1.0 - CASH)
    if frm == "hh":                                           # hh pays: its notes and deposits fall, the firm's rise
        assert led.balance("hh", "currency") == pytest.approx(300.0 - cash)
        assert led.balance("firm", "currency") == pytest.approx(cash)
        assert led.balance("hh", "deposits") == pytest.approx(5000.0 - dep)
        assert led.balance("firm", "deposits") == pytest.approx(dep)
    else:                                                     # the firm pays: the reverse, in the same split
        assert led.balance("hh", "currency") == pytest.approx(300.0 + cash)
        assert led.balance("firm", "currency") == pytest.approx(-cash)      # a firm has no notes: an overdraft, listed
        assert led.balance("hh", "deposits") == pytest.approx(5000.0 + dep)
        assert led.balance("firm", "deposits") == pytest.approx(-dep)       # the firm's overdraft, listed too
    now = _nfa(led)
    assert now["hh"] - before["hh"] == pytest.approx(100.0 * sign)
    assert now["firm"] - before["firm"] == pytest.approx(-100.0 * sign)
    assert now["bank"] - before["bank"] == pytest.approx(0.0)
    assert sum(now.values()) == pytest.approx(sum(before.values()))     # every instrument balances (I-2)


def test_the_consumption_post_moves_60_79_notes_and_39_21_deposits():
    led = _ledger()
    led.apply([_post("consumption:rice", "hh", "firm", 100.0, sector="rice_food", engine="households")], LABEL)
    assert led.balance("hh", "currency") == pytest.approx(300.0 - 60.79, abs=1e-9)
    assert led.balance("firm", "currency") == pytest.approx(60.79, abs=1e-9)
    assert led.balance("hh", "deposits") == pytest.approx(5000.0 - 39.21, abs=1e-9)
    assert led.balance("firm", "deposits") == pytest.approx(39.21, abs=1e-9)
    legs = [p for p in led._posts_by_label[LABEL] if p.get("leg_of") == "consumption:rice"]
    assert {p["instrument"] for p in legs} == {"currency", "deposits"}
    cash_leg = [p for p in legs if p["instrument"] == "currency"]
    assert len(cash_leg) == 1 and cash_leg[0]["frm"] == "hh" and cash_leg[0]["to"] == "firm"


def test_sales_firms_agent_still_moves_deposits_only():
    """The approved behaviour: `cash: true` with a household payer keeps moving deposits only (T-0075a item 7)."""
    led = _ledger()
    led.apply([_post("sales:firms_agent", "hh", "firm", 100.0, engine="firms_agent")], LABEL)
    _check_closed(led)
    assert led.balance("hh", "currency") == pytest.approx(300.0)
    assert led.balance("firm", "currency") == pytest.approx(0.0)
    assert led.balance("hh", "deposits") == pytest.approx(4900.0)
    assert led.balance("firm", "deposits") == pytest.approx(100.0)


@pytest.mark.parametrize("kind,frm,to", [("consumption:rice", "hh", "firm"), ("profit:drawings", "firm", "hh")])
def test_delta_after_agrees_with_apply(kind, frm, to):
    """`delta_after` reads the same `legs_for`, so it must give the same answer as `apply` for the new legs too."""
    led = _ledger()
    post = _post(kind, frm, to, 100.0, sector="rice_food")
    want = {(inst, instr): led.delta_after([post], inst, instr, "main")
            for inst in ("hh", "firm", "bank") for instr in ("currency", "deposits")}
    before = {(inst, instr): led.balance(inst, instr) for inst in ("hh", "firm", "bank") for instr in ("currency", "deposits")}
    led.apply([post], LABEL)
    for key, delta in want.items():
        inst, instr = key
        assert led.balance(inst, instr) - before[key] == pytest.approx(delta), key


def test_cash_payer_fires_for_gov_but_not_for_a_household_payee():
    """T-0099: a household may pay the treasury in notes (the ration sale); a household paying a household pays deposits only."""
    led = _ledger()
    led.apply([_post("consumption:rice", "hh", "gov", 100.0, sector="rice_food")], LABEL)
    assert led.balance("hh", "currency") == pytest.approx(300.0 - 60.79)
    led2 = _ledger()
    led2.apply([_post("consumption:rice", "hh", "hh", 100.0, sector="rice_food")], LABEL)
    assert led2.balance("hh", "currency") == pytest.approx(300.0)


# ---------------------------------------------------------------------------------------- the pure function
def test_flow_posts_splits_consumption_over_goods_and_sectors():
    bridge = hh.config()["goods_to_sector"]
    good_totals = {g: 10.0 * (i + 1) for i, g in enumerate(GOODS)}
    posts = hh.flow_posts(1000.0, good_totals, 0.0, 40.0, bridge)
    cons = [p for p in posts if p["kind"].startswith("consumption:")]
    assert sum(p["amount_lakh"] for p in cons) == pytest.approx(960.0, abs=1e-4)      # cons_total - already_paid
    total = sum(good_totals.values())
    for good in GOODS:
        want = 960.0 * good_totals[good] / total
        got = sum(p["amount_lakh"] for p in cons if p["kind"] == "consumption:" + good)
        assert got == pytest.approx(want, abs=1e-4), good
        row = bridge[good]
        for p in (q for q in cons if q["kind"] == "consumption:" + good):
            assert p["sector"] in row and p["to"] == "firm" and p["frm"] == "hh"
        by_sector = {p["sector"]: p["amount_lakh"] for p in cons if p["kind"] == "consumption:" + good}
        assert sum(by_sector.values()) == pytest.approx(want, abs=1e-4)
        for sector, weight in row.items():
            assert by_sector.get(sector, 0.0) == pytest.approx(want * weight, abs=1e-4)


def test_flow_posts_have_the_required_fields_and_no_zero_posts():
    bridge = hh.config()["goods_to_sector"]
    posts = hh.flow_posts(500.0, {g: 1.0 for g in GOODS}, 25.0, 0.0, bridge)
    for p in posts:
        assert {"kind", "frm", "to", "amount_lakh"} <= set(p)
        assert p["amount_lakh"] > 0.0
        if p["kind"].startswith("consumption:"):
            assert p["sector"] in SECTORS and p["frm"] == "hh" and p["to"] == "firm"
    profits = [p for p in posts if not p["kind"].startswith("consumption:")]
    assert len(profits) == 1 and profits[0] == {"kind": "profit:drawings", "frm": "firm", "to": "hh", "amount_lakh": 25.0}


def test_flow_posts_edges():
    bridge = hh.config()["goods_to_sector"]
    # already paid more than the cells consume: no consumption posts, but the drawings still go
    posts = hh.flow_posts(100.0, {g: 1.0 for g in GOODS}, 15.0, 120.0, bridge)
    assert [p for p in posts if p["kind"].startswith("consumption:")] == []
    assert [p["kind"] for p in posts] == ["profit:drawings"]
    # a zero basket posts no consumption
    assert [p for p in hh.flow_posts(100.0, {g: 0.0 for g in GOODS}, 0.0, 0.0, bridge)] == []
    # zero or negative drawings post no profit
    for d in (0.0, -5.0):
        assert [p for p in hh.flow_posts(10.0, {g: 1.0 for g in GOODS}, d, 0.0, bridge)
                if p["kind"].startswith("profit:")] == []


def test_goods_to_sector_rows_sum_to_one_and_name_known_goods_and_sectors():
    cfg = hh.config()
    bridge = cfg["goods_to_sector"]
    assert sorted(bridge) == sorted(cfg["goods"])                   # one row per good of the basket
    for good, row in bridge.items():
        assert good in cfg["goods"]
        assert sum(row.values()) == pytest.approx(1.0, abs=1e-9), good
        assert set(row) <= set(SECTORS), good
        assert "it_business" not in row, good                       # the 12 sectors of the plan, not the v2 line


def test_the_switch_month_and_the_two_declared_kinds():
    assert hh.config()["flow_posts_from"] == "1956-01"
    assert "consumption:" in hh.Households.posts and "profit:drawings" in hh.Households.posts
    cfg = hh.config()
    assert hh.flows_on(cfg, "1955-12", True) is False               # the approved year: the engine returns no posts
    assert hh.flows_on(cfg, "1956-01", True) is True
    assert hh.flows_on(cfg, "1956-01", False) is False              # a shadow month posts nothing
    assert hh.flows_on({}, "1956-01", True) is False                # no switch month, no flows


def test_the_two_leg_rules_are_declared():
    rules = {(r["kind"], r.get("type")): r for r in SPEC["rules"]}
    assert rules[("consumption:", "pay")]["cash_payer"] is True
    assert rules[("profit:", "pay")]["cash"] is True
    assert rules[("profit:", "pay")].get("why") and rules[("consumption:", "pay")].get("why")
    assert SPEC["cash_share"]["assumption"] == "A-LD2"


# ---------------------------------------------------------------------------------------- the accounts
def _accounts_posts(with_consumption: bool = True) -> list[dict]:
    posts = [
        {"kind": "wage:private", "frm": "firm", "to": "hh", "amount_lakh": 100.0, "sector": "rice_food"},
        {"kind": "profit:drawings", "frm": "firm", "to": "hh", "amount_lakh": 20.0},
        {"kind": "tax:direct", "frm": "hh", "to": "gov", "amount_lakh": 5.0},
        {"kind": "sales:firms_agent", "frm": "hh", "to": "firm", "amount_lakh": 2.0},
    ]
    if with_consumption:
        posts.append({"kind": "consumption:rice", "frm": "hh", "to": "firm", "amount_lakh": 90.0, "sector": "rice_food"})
    return posts


def test_accounts_income_and_expenditure_on_a_hand_made_month():
    got = A.month_accounts({"label": "1956-01", "posts": _accounts_posts(), "indicators": {}})
    inc, exp = got["income"], got["expenditure"]
    assert inc["consumption_total"] == pytest.approx(92.0)             # consumption:rice 90 + sales 2
    assert inc["consumption"] == {"consumption:rice": 90.0}
    assert inc["drawings"] == pytest.approx(20.0)
    assert inc["household_balance"] == pytest.approx(23.0)             # 120 received less 97 paid
    assert exp["consumption"] == pytest.approx(92.0)
    assert exp["consumption_by_sector"] == {"rice_food": 90.0}
    assert exp["posted_demand"] == pytest.approx(92.0 + exp["government"] + exp["exports"] - exp["imports"])
    assert exp["output"] is None and exp["not_posted"] is None          # no output channel
    assert got["unclassified"] == {}
    assert got["gaps"] and not any(g.startswith("household consumption") for g in got["gaps"])


def test_accounts_consumption_gap_listed_without_a_consumption_post():
    got = A.month_accounts({"label": "1955-12", "posts": _accounts_posts(with_consumption=False), "indicators": {}})
    assert got["income"]["consumption"] == {} and got["income"]["consumption_total"] == pytest.approx(2.0)
    assert any(g.startswith("household consumption") for g in got["gaps"])


def test_expenditure_against_output_and_what_is_not_posted():
    channels = {"econ_m.sector_month": {"label": "1956-01", "sectors": {"rice_food": {"value_lakh": 300.0},
                                                                       "trade_transport_tourism": {"value_lakh": 100.0}}}}
    got = A.month_accounts({"label": "1956-01", "posts": _accounts_posts(), "indicators": {}}, channels=channels)
    exp = got["expenditure"]
    assert exp["output"] == pytest.approx(400.0)
    assert exp["posted_demand"] == pytest.approx(92.0)
    assert exp["not_posted"] == pytest.approx(400.0 - 92.0)            # private investment and stock changes


def test_year_accounts_sums_expenditure():
    months = [A.month_accounts({"label": f"1956-{m:02d}", "posts": _accounts_posts(), "indicators": {}})
              for m in range(1, 4)]
    year = A.year_accounts(months)
    assert year["expenditure"]["consumption"] == pytest.approx(3 * 92.0)
    assert year["expenditure"]["posted_demand"] == pytest.approx(3 * 92.0)
    assert year["expenditure"]["output"] is None                        # never a number: kept None
    assert year["income"]["consumption"]["consumption:rice"] == pytest.approx(3 * 90.0)


def test_1955_fixture_keeps_the_t094_blocks_and_has_no_new_kinds():
    """The 1955 run posts no `consumption:` or `profit:` kind, so T-0094's numbers cannot have moved."""
    fixture = paths.SIM / "runs" / "world-1955-01_1955-12-steer-s1955" / "months.json"
    data = json.loads(fixture.read_text(encoding="utf-8"))
    for label in sorted(data):
        rec = dict(data[label])
        rec["label"] = label
        got = A.month_accounts(rec)
        assert got["unclassified"] == {}, label
        assert got["income"]["consumption"] == {} and got["income"]["drawings"] == 0.0, label
        assert got["income"]["consumption_total"] == pytest.approx(
            sum(float(p["amount_lakh"]) for p in rec["posts"]
                if p.get("frm") == "hh" and not p.get("kind", "").startswith("tax:")
                and A.is_current(p)))
        assert got["expenditure"]["posted_demand"] == pytest.approx(
            got["income"]["consumption_total"] + got["expenditure"]["government"]
            + got["expenditure"]["exports"] - got["expenditure"]["imports"])
        assert any(g.startswith("household consumption") for g in got["gaps"]), label

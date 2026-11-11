"""T-0096: the money-stock re-basing in January 1956 and the households' money memo (D15 phase 1 items 4 and 5).

Pure tests on a hand-built Ledger with the January 1956 balances of the T-0095 check run; no World is run here (the one allowed
month is step 8 of the task, reported in collab/reports/T-0096.md). The memo update was factored into `update_memo` and the switch
into `memo_on` so they can be tested without a World.
"""
from __future__ import annotations

import numpy as np
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.world import accounts as A
from kerala_sim.world.engines import households as hh
from kerala_sim.world.ledger import Ledger, load_leg_spec, rebase_hh_money, rebase_posts

SPEC = load_leg_spec()
CFG = SPEC["rebase"]
LABEL = "1956-01"


def _open(hh_c, firm_c, gov_c, hh_d, firm_d, notes=4722.0) -> Ledger:
    """Balances with both sides, so I-2 holds: notes issued by rbk, deposits issued by the bank."""
    def e(inst, instr, amt, side):
        return {"institution": inst, "sub": "main", "instrument": instr, "amount_lakh": amt, "side": side}
    rows = [e("rbk", "reserves", 5000.0, "asset"), e("row", "reserves", 5000.0, "liability"),
            e("rbk", "currency", notes, "liability"), e("bank", "deposits", hh_d + firm_d, "liability")]
    for inst, c, d in (("hh", hh_c, hh_d), ("firm", firm_c, firm_d), ("gov", gov_c, 0.0)):
        if c:
            rows.append(e(inst, "currency", c, "asset"))
        if d:
            rows.append(e(inst, "deposits", d, "asset"))
    return Ledger(opening=rows)


def _january() -> Ledger:
    led = _open(72874.0, -63469.0, -4683.0, 51444.0, -42993.0)
    led.set_legs(SPEC)
    return led


def _bal(led, inst, instr):
    return led.balance(inst, instr, sub="main")


def _close(led, label=LABEL):
    gaps = led.i3_gaps(label)
    assert {k: v for k, v in gaps.items() if abs(v) > 1e-6} == {}, gaps
    assert led.missing_legs(label) == {}


def test_rebase_hits_the_targets_and_leaves_issuers_alone():
    led = _january()
    bank_before = led.balance("bank", "deposits")
    posts = rebase_posts(led, CFG)
    assert posts and all(p["kind"] == "rebase:money_stock" for p in posts)
    led.apply(posts, LABEL)
    n, dsum = 4722.0, 51444.0 - 42993.0
    assert _bal(led, "firm", "currency") == pytest.approx(0.15 * n, abs=1e-5)
    assert _bal(led, "gov", "currency") == pytest.approx(0.0, abs=1e-5)
    assert _bal(led, "hh", "currency") == pytest.approx(0.85 * n, abs=1e-5)
    assert _bal(led, "hh", "deposits") == pytest.approx(0.5 * dsum, abs=1e-5)
    assert _bal(led, "firm", "deposits") == pytest.approx(0.5 * dsum, abs=1e-5)
    assert _bal(led, "rbk", "currency") == pytest.approx(n)
    assert led.balance("bank", "deposits") == pytest.approx(bank_before)
    led.check(LABEL)
    _close(led)


def test_a_second_application_gives_no_posts():
    led = _january()
    led.apply(rebase_posts(led, CFG), LABEL)
    assert rebase_posts(led, CFG) == []


def test_the_swapped_direction_case():
    # no artefact: firms hold more notes than their target, the government holds notes, firms hold more than half the deposits
    led = _open(1000.0, 2000.0, 100.0, 300.0, 700.0, notes=3100.0)
    led.set_legs(SPEC)
    posts = rebase_posts(led, CFG)
    cur_firm = [p for p in posts if p.get("instrument") == "currency" and "firm" in (p["frm"], p["to"])][0]
    assert cur_firm["frm"] == "firm" and cur_firm["to"] == "hh"          # firms give notes back to households
    dep = [p for p in posts if p.get("instrument") == "deposits"][0]
    assert dep["frm"] == "firm" and dep["to"] == "hh"                    # 700 -> 500: firms pay households
    assert all(p["amount_lakh"] > 0 for p in posts)
    led.apply(posts, LABEL)
    assert _bal(led, "firm", "currency") == pytest.approx(0.15 * 3100.0, abs=1e-5)
    assert _bal(led, "gov", "currency") == pytest.approx(0.0, abs=1e-5)       # the government hands its 100 to households
    assert _bal(led, "hh", "deposits") == pytest.approx(500.0, abs=1e-5)
    led.check(LABEL)
    _close(led)


def test_rebase_hh_money_is_the_households_notes_plus_deposits_after_the_posts():
    led = _january()
    target = rebase_hh_money(led, CFG)
    assert target == pytest.approx(0.85 * 4722.0 + 0.5 * (51444.0 - 42993.0))
    led.apply(rebase_posts(led, CFG), LABEL)
    assert _bal(led, "hh", "currency") + _bal(led, "hh", "deposits") == pytest.approx(target, abs=1e-5)


def test_the_parameters_are_declared_as_the_assumption():
    assert CFG["month"] == "1956-01" and CFG["assumption"] == "A-FL-3" and CFG["weak"] is True
    assert CFG["hh_deposit_share"] == 0.50 and CFG["firm_notes_share"] == 0.15
    assert any(r["kind"] == "rebase:" for r in SPEC["rules"])


def _month_posts(with_rebase: bool) -> list[dict]:
    base = [{"kind": "wage:public", "frm": "gov", "to": "hh", "amount_lakh": 50.0},
            {"kind": "tax:direct", "frm": "hh", "to": "gov", "amount_lakh": 10.0},
            {"kind": "consumption:rice", "frm": "hh", "to": "firm", "amount_lakh": 30.0, "sector": "rice_food"},
            {"kind": "export", "frm": "row", "to": "firm", "amount_lakh": 20.0}]
    if with_rebase:
        base += rebase_posts(_january(), CFG)
    return base


def test_accounts_place_the_rebase_posts_in_financial_other_only():
    a = A.month_accounts({"label": LABEL, "posts": _month_posts(False), "indicators": {}})
    b = A.month_accounts({"label": LABEL, "posts": _month_posts(True), "indicators": {}})
    assert b["unclassified"] == {}
    assert b["financial_other"].get("rebase:money_stock", 0.0) > 0.0
    assert "rebase:money_stock" not in a["financial_other"]
    for path in (("government", "net_lending"), ("income", "household_balance"), ("external", "overall")):
        assert b[path[0]][path[1]] == pytest.approx(a[path[0]][path[1]]), path
    assert A.blocks_of("rebase:money_stock") == ("financial_other",)
    assert all(not A.is_current(p) for p in _month_posts(True)[4:])        # the capital posts are not current flows


# ---------------------------------------------------------------------------------------------- the households' memo
def test_memo_on_is_false_before_the_switch_and_in_a_non_native_month():
    cfg = {"memo_from": "1956-01"}
    assert hh.memo_on(cfg, "1956-01", True) is True and hh.memo_on(cfg, "1957-06", True) is True
    assert hh.memo_on(cfg, "1955-12", True) is False
    assert hh.memo_on(cfg, "1956-01", False) is False
    assert hh.memo_on({}, "1956-01", True) is False


def test_the_memo_update_with_and_without_the_switch():
    dep = np.array([[100.0, 200.0], [300.0, 400.0]])
    sav = np.array([[10.0, -50.0], [-400.0, 20.0]])
    # before the switch: floored at zero and rescaled to the ledger's deposits
    depn, drift = hh.update_memo(dep, sav, 500.0, False)
    assert depn.sum() == pytest.approx(500.0) and depn.min() >= 0.0
    assert drift == pytest.approx(np.maximum(dep + sav, 0.0).sum() - 500.0)
    # from the switch: floored at zero, not rescaled; the drift is the memo at the start less the ledger's money
    depn, drift = hh.update_memo(dep, sav, 900.0, True)
    assert np.allclose(depn, np.maximum(dep + sav, 0.0))
    assert drift == pytest.approx(dep.sum() - 900.0)
    depn, drift = hh.update_memo(dep, sav, None, True)
    assert drift is None and depn.sum() == pytest.approx(np.maximum(dep + sav, 0.0).sum())


def test_households_yaml_declares_the_switch():
    cfg = yaml.safe_load((paths.SIM / "params" / "households.yaml").read_text(encoding="utf-8"))
    assert cfg["memo_from"] == "1956-01"

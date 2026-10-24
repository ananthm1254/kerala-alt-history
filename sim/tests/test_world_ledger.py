from __future__ import annotations

import copy
import random
import sys
from pathlib import Path

import pytest
import yaml

from kerala_sim import paths
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.errors import InvariantError
from kerala_sim.world.ledger import INSTITUTIONS, INSTRUMENTS, Ledger

PERIODS_DIR = str(paths.SIM / "periods")
if PERIODS_DIR not in sys.path:
    sys.path.insert(0, PERIODS_DIR)
import y1951 as K


def test_double_entry():
    # random posts: sum of net lending over institutions == 0
    ledger = Ledger(opening={})
    rng = random.Random(42)
    insts = list(INSTITUTIONS)
    posts = []
    for _ in range(50):
        frm, to = rng.sample(insts, 2)
        amt = round(rng.uniform(1.0, 1000.0), 2)
        posts.append({
            "kind": "gov_purchase",
            "frm": frm,
            "to": to,
            "amount_lakh": amt,
        })
    ledger.apply(posts, "1952-01")
    nl = ledger.net_lending("1952-01")
    assert sum(nl.values()) == pytest.approx(0.0, abs=1e-9)
    ledger.check("1952-01")


def test_instrument_balance():
    # deposits as asset of hh equal liability of bank after deposit posts
    ledger = Ledger(opening={})
    post = {
        "kind": "deposit",
        "frm": "hh",
        "to": "bank",
        "amount_lakh": 50.0,
        "instrument": "deposits",
    }
    ledger.apply([post], "1952-01")
    assert ledger.balance("hh", "deposits") == 50.0
    assert ledger.balance("bank", "deposits") == 50.0
    assert ledger.balance("hh", "deposits") == ledger.balance("bank", "deposits")
    ledger.check("1952-01")


def test_invariant_failure_raises():
    # a one-sided physical rice entry raises InvariantError naming the account
    ledger = Ledger(opening={})
    ledger.post_physical("rice", "1952-01", harvest=100.0, consumption=30.0, stock=200.0)
    with pytest.raises(InvariantError) as exc_info:
        ledger.check("1952-01")
    assert "rice" in str(exc_info.value)


def test_opening_balances():
    # ledger_opening.yaml loads; every line has source or assumption
    p = paths.SIM / "params" / "ledger_opening.yaml"
    assert p.is_file()
    raw = yaml.safe_load(p.read_text(encoding="utf-8"))
    assert isinstance(raw, list)
    assert len(raw) > 0
    for row in raw:
        assert "institution" in row
        assert "instrument" in row
        assert "amount_lakh" in row
        assert "source" in row or "assumption" in row

    ledger = Ledger(opening=raw)
    ledger.check("1951-12")


def test_shadow_posts_not_applied():
    # an engine in shadow mode posting tax:x: the ledger's net lending is unchanged
    w = K.load_world(1951)
    # Set commodities and development engines to shadow mode for 1951 to avoid unlagged shadow leak
    w.modes.rules.insert(0, {"years": "1951", "engines": ["commodities", "development"], "mode": "shadow"})
    tick = Tick(1951, 3)
    rec = runner.step_month(w, tick, canon_source=CanonSource())

    # Commodities was in shadow mode: its posts are in shadow record, not record["posts"]
    assert "commodities" in rec["shadow"]
    shadow_posts = rec["shadow"]["commodities"]["posts"]
    assert any(p["kind"].startswith("tax:") for p in shadow_posts)
    assert not any(p.get("engine") == "commodities" for p in rec["posts"])

    # Net lending in ledger does not include commodities' tax:export_duty
    by = {e.key: e for e in w.engines}
    led = by["ledger"].ledger
    nl = led.net_lending(tick.label)
    # Duty was not applied to net lending (row net lending only reflects imports)
    assert nl["row"] == pytest.approx(rec["indicators"].get("rice_imports_t", 0.0) * 0.006, abs=1e-5)


def test_native_1951_closes():
    # the 1951 native replay (parity harness) with the ledger engine: check() passes
    # every month; fund balance equals commodities' own state each month
    w = K.load_world(1951)
    w.run_id = "world-run"
    runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())
    all_months = labels("1951-03", "1951-12")
    for lbl in all_months:
        rec = w.history[lbl]
        ind = rec["indicators"]
        assert "ledger_fund_lakh" in ind
        assert "stabilisation_fund_lakh" in ind
        assert ind["ledger_fund_lakh"] == pytest.approx(ind["stabilisation_fund_lakh"], abs=0.1)

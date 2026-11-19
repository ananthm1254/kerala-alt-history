"""Pilot fixes 1959-1978 (sim/ENGINES.md "Pilot fixes", 2026-11-19): unit checks of each new mechanism on fake worlds, so they run without a full World.
A-BK-13 portfolio, A-BK-12e loan supply room, A-HH-2c firm liquidity, A-FL-2b premium cap, A-EX3b index anchor."""
import math
import types

import numpy as np

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import exchanges as ex, firms_agent as fa
from kerala_sim.world.engines.households import Households
from kerala_sim.world.engines.money import Money
from kerala_sim.world import phase567
from kerala_sim.world.kits import banking as bk


class FakeWorld:
    def __init__(self, store=None):
        self.store, self.by_key = dict(store or {}), {}

    def get(self, key, who=None):
        if key not in self.store:
            raise KeyError(key)
        return self.store[key]

    def put(self, key, value, who=None):
        self.store[key] = value


def _bal(hh_c, hh_d, f_c, f_d):
    return {"~ledger.balances": {"hh": {"main": {"currency": hh_c, "deposits": hh_d}}, "firm": {"main": {"currency": f_c, "deposits": f_d}}}}


def test_portfolio_holds_each_holders_opening_note_share():
    m = Money()
    cfg = {"portfolio": {"from": "1959-01", "speed": 0.25, "drift_year": {"hh": 0.0, "firm": 0.0}}}
    v = {}
    assert m._portfolio(FakeWorld(_bal(100, 100, 50, 50)), Tick(1958, 12), cfg, v) == []      # before `from`: nothing
    m._portfolio(FakeWorld(_bal(100, 100, 50, 50)), Tick(1959, 1), cfg, v)                    # fixes the opening shares at 0.5
    posts = m._portfolio(FakeWorld(_bal(160, 40, 50, 50)), Tick(1959, 2), cfg, v)             # households now hold 80% in notes
    assert [p["kind"] for p in posts] == ["repay"]                                            # notes back into deposits ...
    assert abs(posts[0]["amount_lakh"] - 0.25 * (160 - 0.5 * 200)) < 1e-9                     # ... a quarter of the gap a month
    posts = m._portfolio(FakeWorld(_bal(100, 100, 10, 90)), Tick(1959, 3), cfg, v)            # firms short of notes
    assert [p["kind"] for p in posts] == ["currency_firm"] and posts[0]["to"] == "firm"


def test_loan_supply_is_the_room_after_paper_scaled_by_conditions():
    fin, bcfg = phase567.block("phase5")["finance"], bk.load()
    room = fin["ceiling"] * 8000.0 - 2000.0
    full = bk.loan_supply(fin, bcfg, 8000.0, 0.0, 0.2, 0.15, 0.03, 2000.0)
    assert 0.0 < full <= room + 1e-9
    assert bk.loan_supply(fin, bcfg, 8000.0, 0.0, 0.2, 0.15, 0.03, fin["ceiling"] * 8000.0 + 1.0) == 0.0     # paper fills the ceiling
    # A-BK-12e: panic scales the room, it is not leveraged onto deposits: a half-sized room gives half the supply
    half = bk.loan_supply(fin, bcfg, 8000.0, 0.0, 0.2, 0.15, 0.03, 2000.0 + room / 2.0)
    assert abs(half - full / 2.0) < 1e-6


def test_firm_liquidity_retains_towards_the_opening_ratio():
    h = Households.__new__(Households)
    h.liq0 = None
    lg = types.SimpleNamespace(balance=lambda who, inst, sub: {"currency": 20.0, "deposits": 80.0}[inst])
    w = FakeWorld()
    w.by_key = {"ledger": types.SimpleNamespace(ledger=lg)}
    cfg = {"firm_liquidity": {"from": "1959-01", "speed": 0.25}}
    val = {"agri": 900.0, "public_admin_edu_health": 50.0, "trade": 100.0}
    assert h._liquidity_retention(w, Tick(1958, 6), cfg, val) == 0.0
    assert abs(h._liquidity_retention(w, Tick(1959, 1), cfg, val)) < 1e-9                    # first month sets ratio0 = 100/1000
    assert abs(h.liq0 - 0.1) < 1e-12
    lg.balance = lambda who, inst, sub: {"currency": 10.0, "deposits": 40.0}[inst]            # firms' money halves
    assert abs(h._liquidity_retention(w, Tick(1959, 2), cfg, val) - 0.25 * 50.0) < 1e-9      # retain a quarter of the shortfall


def test_credit_premium_is_capped_and_defined_as_loans_vanish(monkeypatch):
    from kerala_sim.world import fin_links as fl
    par = {"F2": {"k_ad": 0.05, "ad_ref": 0.6, "k_bad": 0.5, "bad_ref": 0.05, "failure_add": 0.01, "max_premium": 0.10}}
    monkeypatch.setattr(fl, "par", lambda world, label: par)
    for loans, bad in ((1e-6, 500.0), (0.0, 500.0), (1000.0, 50000.0)):
        monkeypatch.setattr(fl, "read", lambda w, k, l, f, _s={"sums": {"deposits": 9000.0, "loans": loans, "bad": bad}, "failures_12m": 1}: _s)
        p = fa.credit_premium(None, "1965-01")
        assert 0.0 <= p <= 0.10 and math.isfinite(p)


def _run_index(gap, lend, months, anchor):
    e = ex.Exchanges()
    cfg = dict(ex.config())
    cfg["index"] = dict(cfg["index"], sigma_month=0.0, anchor=anchor)
    cfg["crash"] = dict(cfg["crash"], base=0.0, k=0.0)
    e.cfg = cfg
    e.s.update({"listings": 32, "cap_lakh": 2560.0, "index": 200.0})
    e._large_gap = lambda world: gap
    w = FakeWorld({"~money.credit": {"lending_rate": lend}})
    rng = np.random.default_rng(1)
    y, m = 1959, 1
    for _ in range(months):
        e.step(w, Tick(y, m), [], rng)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return e.s["index"]


def test_index_anchor_moves_the_level_once_not_for_ever():
    ix = ex.config()["index"]
    gap = float(ix["gap_ref"]) - 0.10                                                          # a lasting 10-point shortfall
    old = _run_index(gap, float(ix["rate_ref"]), 240, {})                                      # integrator: compounds every year
    new = _run_index(gap, float(ix["rate_ref"]), 240, {"from": "1959-01", "kappa": 0.5})
    trend = 200.0 * math.exp(float(ix["drift_year"]) * 20.0)
    assert old < 0.1 * trend                                                                  # the old index decays far below trend
    target = trend * math.exp(-float(ix["beta_gap"]) * 0.10)
    assert abs(math.log(new / target)) < 0.15                                                 # the anchored one settles near its fair level

"""D22 G2: company accounts, Lintner dividends, finance of investment, consolidation, promotion and naming."""
from __future__ import annotations

import numpy as np
import pytest

from kerala_sim.world import companies as co
from kerala_sim.world import register as rg
from kerala_sim.world import register_opening as ro

LEV = {"delta": 0.05, "r_loan": 0.065, "r_debenture": 0.055, "tax": 0.45, "leverage_cap": 1.0, "issue_cap": 0.25, "parent_share": 0.5,
       "capex_growth_cap": 0.15, "fee_share": 0.10, "line": 10.0, "max_new": 2}
HAVE_FIRMS = (ro.FIRMS_RUN / "sectors.json").is_file()


def small():
    r = rg.Register()
    r.add_owner({"id": "group:x", "class": "kerala_private", "name": "X group"})
    r.add_owner({"id": "public:kerala", "class": "public", "name": "public"})
    r.add_entity({"id": "P", "name": "Parent Co", "kind": "company", "sector": "textiles", "capital": 100.0, "listed": True})
    r.add_entity({"id": "S", "name": "Sub Co", "kind": "company", "sector": "coir", "capital": 50.0})
    r.add_entity({"id": "Q", "name": "Assoc Co", "kind": "company", "sector": "tiles", "capital": 40.0})
    L = lambda s, d, x: r.add_link({"type": "holds", "src": s, "dst": d, "share": x, "from": "1950-01", "source": "t"})  # noqa: E731
    L("group:x", "P", 0.6); L("public:kerala", "P", 0.4)
    L("P", "S", 0.8); L("public:kerala", "S", 0.2)
    L("group:x", "Q", 0.3); L("public:kerala", "Q", 0.7)
    return r


def test_accounts_balance_every_year_and_lintner_moves_part_way():
    reg, par = small(), co.load_params()
    an = rg.analyse(reg, "1959-12")
    acc = co.opening_accounts(reg, an, par, LEV)
    for a in acc.values():
        assert co.balance_check(a) == pytest.approx(0.0, abs=1e-9)
    prev = {e: a["dividend"] for e, a in acc.items()}
    for y, act in ((1959, 1.0), (1960, 1.2), (1961, 0.7)):
        co.year_step(reg, an, acc, par, LEV, {"textiles": act, "coir": act, "tiles": act}, True, y)
        for e, a in acc.items():
            assert co.balance_check(a) == pytest.approx(0.0, abs=1e-6), (e, y)
            assert a["dividend"] >= 0
            p, s = par["lintner"]["kerala_private"]["payout"], par["lintner"]["kerala_private"]["speed"]
            if e == "P" and a["profit"] > 0 and y == 1959:
                assert a["dividend"] == pytest.approx(prev[e] + s * (p * a["profit"] - prev[e]))
            assert a["capex"] == pytest.approx(a["built"] + a["unfinanced"])


def test_finance_of_investment_order_and_unfinanced_capex():
    reg, par = small(), co.load_params()
    an = rg.analyse(reg, "1959-12")
    acc = co.opening_accounts(reg, an, par, LEV)
    tight = dict(LEV, leverage_cap=0.0, parent_share=0.0, issue_cap=0.0)
    acc["S"]["fixed"] *= 1.0
    res = co.year_step(reg, an, acc, par, tight, {"textiles": 1.15, "coir": 1.15, "tiles": 1.15}, False, 1959)
    for e, a in acc.items():
        assert a["borrowed"] == 0 and a["issued"] == 0 and a["parent_funds"] == 0
    # the capex the internal funds cannot cover is reported, never built
    assert all(a["built"] <= a["capex"] + 1e-9 for a in acc.values())
    short = [ev for ev in res["events"] if ev["kind"] == "unfinanced"]
    assert all(ev["short"] > 0 for ev in short)


def test_consolidation_eliminates_intra_group_holdings_and_splits_minority():
    reg, par = small(), co.load_params()
    an = rg.analyse(reg, "1959-12")
    acc = co.opening_accounts(reg, an, par, LEV)
    g = co.consolidate(reg, an, acc, "1959-12")["group:x"]
    assert g["members"] == ["P", "S"] and g["associates"] == ["Q"]
    assert g["eliminated_holdings"] == 1                                  # P's 80% of S
    own = acc["P"]["own_equity"] + acc["S"]["own_equity"]
    q = 0.3 * acc["Q"]["own_equity"]
    # net assets = members' own equity (P's stake in S is not counted twice) + the associate at equity value
    assert g["net_assets"] == pytest.approx(own + q)
    assert g["attributable"] + g["minority"] == pytest.approx(g["net_assets"])
    assert g["minority"] == pytest.approx(0.4 * acc["P"]["own_equity"] + (1 - 0.48) * acc["S"]["own_equity"])


def test_names_are_unique_and_never_real():
    reg, par = small(), co.load_params()
    namer = co.Namer(reg, par)
    rng = np.random.default_rng(1)
    names = [namer.company(rng, "cashew", "syrian_christian") for _ in range(60)] + [namer.house(rng, "nair") for _ in range(20)]
    assert len(set(n.lower() for n in names)) == len(names)
    for n in names:
        assert not any(b.lower() in n.lower() for b in par["blocklist"])


@pytest.mark.skipif(not HAVE_FIRMS, reason="the approved firms run is not in this checkout")
def test_promotion_keeps_bins_positive_and_names_unique():
    op = ro.build()
    reg, bins, par = op["register"], op["bins"], co.load_params()
    before = {s: dict(r) for s, r in bins.items()}
    floor = co.bin_floor(bins, par)
    namer = co.Namer(reg, par)
    rng = np.random.default_rng(7)
    n0 = len(reg.entities)
    ev = []
    for y in range(1959, 1975):
        ev += co.promote(reg, bins, par, dict(LEV, line=5.0), rng, y, floor, namer)
    assert len(reg.entities) == n0 + len(ev) and len(ev) > 0
    for s, row in bins.items():
        for c, v in row.items():
            assert v > 0 or before[s][c] == 0
    names = [e["name"].lower() for e in reg.entities.values()]
    assert len(names) == len(set(names))
    moved = sum(sum(before[s].values()) - sum(bins[s].values()) for s in bins)
    assert moved == pytest.approx(sum(reg.entities[e["entity"]]["capital"] for e in ev))   # capital moves from the bins, none is created
    assert all(e["sector"] in par["promotable_sectors"] for e in ev)


@pytest.mark.skipif(not HAVE_FIRMS, reason="the approved firms run is not in this checkout")
def test_pending_houses_get_names_and_chronicles_read_the_register():
    op = ro.build()
    reg, par = op["register"], co.load_params()
    ev = co.name_pending_houses(reg, np.random.default_rng(3), co.Namer(reg, par))
    assert len(ev) == 9 and not any(o.get("name_pending") for o in reg.owners.values())
    ch = co.chronicle(reg, "firm:tcc")
    texts = " ".join(c["text"] for c in ch)
    assert "state:kerala holds 53%" in texts and "managing agents: group:seshasayee" in texts and "operates work:tcc" in texts

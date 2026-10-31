from __future__ import annotations

from kerala_sim.world import india_calendar
from kerala_sim.world.catalogue import Catalogue


def test_calendar_rows_have_dates_and_existing_sources():
    rows = india_calendar.load()
    assert len(rows) >= 8
    assert india_calendar.check(rows) == []


def test_mirror_entries_open_on_the_calendar_date():
    rows = india_calendar.load()
    cat = Catalogue.load()
    mirrors = [e for e in cat.entries if e.get("mirror")]
    assert mirrors
    for e in mirrors:
        assert e["available"]["from"] == rows[e["mirror"]]["date"], e["id"]
    # nothing opens before its real date
    inf = cat.in_force("1952-01")
    ctx = {"reserve_cover_months": 2.0}                 # T-0076 item 1: the entry answers a reserve crisis, and opens no earlier than its India date
    assert "money.devaluation_1966" not in cat.available("1965-12", inf, ctx)
    assert "money.devaluation_1966" in cat.available("1966-06", inf, ctx)
    assert "money.devaluation_1966" not in cat.available("1966-06", inf, {"reserve_cover_months": 8.0})


def test_decoys_are_hidden_from_the_agent_and_visible_to_the_backtest():
    cat = Catalogue.load()
    decoys = {e["id"] for e in cat.entries if e.get("decoy")}
    assert len(decoys) >= 5
    inf = cat.in_force("1952-01")
    assert not decoys & set(cat.available("1970-01", inf))
    assert decoys <= set(cat.available("1970-01", inf, include_decoys=True))


def test_transplants_and_analogues_carry_evidence_in_repo_research():
    cat = Catalogue.load()
    for e in cat.entries:
        if e.get("origin") in ("transplant", "mirror", "analogue"):
            assert e.get("evidence"), e["id"]
    assert "land.land_reforms_amendment_1969" in cat.by_id
    assert cat.get("land.land_reforms_amendment_1969")["available"]["requires"] == ["land.land_reforms_act_1963"]


def test_analogues_hidden_from_live_choice():
    """Analogue entries are other states' laws: the backtests see them, the live agent never does."""
    from kerala_sim.world.catalogue import Catalogue
    cat = Catalogue.load()
    inf = cat.in_force("1955-01")
    ana = {e["id"] for e in cat.entries if e.get("origin") == "analogue"}
    assert ana
    assert not ana & set(cat.available("1955-01", inf))

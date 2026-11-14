"""Calendar registry and planner. Run from sim/:  ../.venv/Scripts/python -m pytest tests -q"""
import copy
import importlib.util
from pathlib import Path

import pytest

from kerala_sim import calendar as cal, shocks

ITEMS = cal.load_items()
REGS = cal.load_registries()


def ids(year, month, regs=REGS, **kw):
    return [d.item["id"] for d in cal.due(year, month, ITEMS, regs, **kw)]


def test_registry_validates_and_every_requirement_exists():
    assert len({i["id"] for i in ITEMS}) == len(ITEMS)
    for it in ITEMS:
        for req in it.get("requires", []):
            assert req.split(":", 1)[1] in REGS["memberships"], it["id"]


def test_census_every_ten_years_in_march():
    assert "census" in ids(1951, 3) and "census" in ids(1961, 3)
    assert "census" not in ids(1955, 3) and "census" not in ids(1951, 4) and "census" not in ids(1941, 3)


def test_term_rule_counts_from_the_last_election():
    assert "general-election" in ids(1951, 2)          # February 1946 + 5 (user 2026-10-20, D8)
    assert "general-election" not in ids(1951, 1)
    regs = copy.deepcopy(REGS)
    del regs["offices"]["legislature"]["assembly"]["general_elections"]
    regs["offices"]["legislature"]["assembly"]["last_general_election"] = "1951-11"
    assert "general-election" in ids(1956, 11, regs) and "general-election" not in ids(1956, 1, regs)


def test_term_rule_uses_the_election_in_force_in_the_planned_month():
    # the registry's dated list: re-simulating 1951-02 still sees the 1946 election, and 1956-02 is due after 1951's
    assert REGS["offices"]["legislature"]["assembly"]["general_elections"][:2] == ["1946-02", "1951-02"]
    assert "general-election" in ids(1951, 2) and "general-election" in ids(1956, 2)
    assert "general-election" not in ids(1951, 3) and "general-election" not in ids(1956, 3)
    regs = copy.deepcopy(REGS)
    regs["offices"]["legislature"]["assembly"]["general_elections"] = ["1951-02"]
    assert "general-election" not in ids(1951, 2, regs)            # no election before the month: nothing due


def test_membership_status_is_the_one_in_force_in_the_planned_month():
    def olympics(year, month, regs=REGS):
        return [d for d in cal.due(year, month, ITEMS, regs) if d.item["id"] == "olympics"][0].eligibility
    assert olympics(1952, 7).startswith(cal.DECIDE)                # applied Jan 1948, recognised Apr 1953
    assert olympics(1956, 11) == cal.OK
    regs = copy.deepcopy(REGS)
    regs["memberships"]["ioc"]["history"] = [{"from": "1953-04", "status": "member"}]
    assert "ioc (undecided)" in olympics(1948, 7, regs)            # before the first entry: undecided
    del regs["memberships"]["ioc"]["history"]
    regs["memberships"]["ioc"]["status"] = "member"                # no history: the single status, every month
    assert olympics(1948, 7, regs) == cal.OK


def test_real_events_fall_in_their_months():
    jul, aug, sep = ids(1948, 7), ids(1948, 8), ids(1948, 9)
    assert "olympics" in jul and "olympics" in aug and "olympics" not in sep
    assert "asian-games" in ids(1951, 3) and "asian-games" not in ids(1950, 3)
    d = [d for d in cal.due(2021, 7, ITEMS, REGS) if d.item["id"] == "olympics"][0]
    assert "Tokyo" in d.when                          # the postponed 2020 Games


def test_month_only_rows_cover_the_whole_month():
    assert "asian-cup" in ids(2027, 1)


def test_eligibility_follows_memberships():
    d = [d for d in cal.due(1948, 7, ITEMS, REGS) if d.item["id"] == "olympics"][0]
    assert d.eligibility.startswith(cal.DECIDE)
    regs = copy.deepcopy(REGS)
    del regs["memberships"]["ioc"]["history"]
    regs["memberships"]["ioc"]["status"] = "member"
    d = [d for d in cal.due(1948, 7, ITEMS, regs) if d.item["id"] == "olympics"][0]
    assert d.eligibility == cal.OK
    regs["memberships"]["ioc"]["status"] = "none"     # context: true -> still listed as world context
    d = [d for d in cal.due(1948, 7, ITEMS, regs) if d.item["id"] == "olympics"][0]
    assert d.eligibility.startswith(cal.CONTEXT)
    regs["memberships"]["fide"].pop("history", None)   # dated history (1954 canon) overrides status, as for the IOC above
    regs["memberships"]["fide"]["status"] = "none"    # no context flag -> hidden
    assert "chess-olympiad" not in ids(1950, 8, regs)
    assert "chess-olympiad" in ids(1950, 8, regs, show_hidden=True)


def test_body_must_exist():
    assert "saarc-summit" not in ids(1984, 12) and "nam-summit" not in ids(1960, 9)


def test_shock_months_are_optional():
    s = [{"id": "x", "years": [1948], "engine": "money", "target": "cpi", "value": 2.0, "months": [7]}]
    assert shocks.apply(1.0, s, "money", "cpi", 1948, month=7) == 2.0
    assert shocks.apply(1.0, s, "money", "cpi", 1948, month=8) == 1.0
    assert shocks.apply(1.0, s, "money", "cpi", 1948) == 2.0          # annual callers see the year


def test_planner_skeleton_keeps_only_due_sections():
    path = Path(__file__).resolve().parents[2] / "tools" / "month_plan.py"
    spec = importlib.util.spec_from_file_location("month_plan", path)
    mp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mp)
    jul = mp.month_skeleton(1948, 7)
    assert "## Sport" in jul and "London" in jul and "## Headlines" in jul and "## Draws and decisions" in jul
    assert "## Culture and media" not in mp.month_skeleton(1948, 2)
    assert "15–31 August 1947" in mp.month_skeleton(1947, 8)

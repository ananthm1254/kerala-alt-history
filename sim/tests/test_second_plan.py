"""T-0132 (A-J3j): a plan sized by the user in the Planning Board working session (steer `plans`) replaces the running plan in its adopt month,
keeps the user's outlay through budgets and its own review year, and is validated."""
import types

import pytest

from kerala_sim.world import steer as S
from kerala_sim.world.contract import Result, Tick
from kerala_sim.world.engines.government import Government

PLAN = {"id": "second", "title": "Second Five-Year Plan", "start": "1958-08", "end": "1963-07", "adopt": "1958-12", "review_year": 1961,
        "outlay_lakh": 19200, "core_lakh": 15700, "reserve_lakh": 3500, "shares": {"social": 0.33, "industry": 0.345, "works": 0.325}}
FIRST = {"id": "first", "start": "1953-08", "end": "1958-07", "drafted": "1952-07", "reviewed": "1956-07", "fulfilment": 0.72, "departure": 0.07,
         "shares": {"social": 0.41, "industry": 0.22, "works": 0.37}, "history": [], "outlay_lakh": 7751.44,
         "outlay_by_sector_lakh": {"social": 3160.18, "industry": 1704.43, "works": 2886.83}}


def _gov():
    g = Government()
    g.plan = dict(FIRST)
    g.in_force = ["planning.kerala_planning_board"]
    return g


def test_the_plan_is_adopted_in_its_month_only_and_once():
    g, w = _gov(), types.SimpleNamespace(steer={"plans": [PLAN]})
    res = Result()
    g._steer_plan(w, Tick(1958, 11), res)
    assert g.plan["id"] == "first" and not res.bus
    g._steer_plan(w, Tick(1958, 12), res)
    p = g.plan
    assert p["id"] == "second" and p["by"] == "steer" and p["review_year"] == 1961 and p["reviewed"] is None
    assert p["outlay_lakh"] == 19200 and abs(sum(p["outlay_by_sector_lakh"].values()) - 19200) < 1e-6
    assert p["outlay_by_sector_lakh"]["social"] == pytest.approx(6336.0)
    assert p["fulfilment"] == 0.72 and p["previous"]["id"] == "first"       # no approval step from the change of plan alone
    assert len(res.bus) == 1 and "Second Five-Year Plan" in res.bus[0]["text"]
    g._steer_plan(w, Tick(1958, 12), res)
    assert len(res.bus) == 1


def test_the_user_plan_keeps_its_outlay_and_waits_for_its_own_review_year():
    g, w = _gov(), types.SimpleNamespace(steer={"plans": [PLAN]})
    g._steer_plan(w, Tick(1958, 12), Result())
    heads = {"schools and the university": 800.0, "public works": 150.0, "food department (handling loss)": 380.0}
    assert g._plan_pre(Tick(1959, 7), heads) == "pull"                       # the first plan's 1956 review year does not trigger a review
    doc = g._plan_post(Tick(1959, 7), heads, "pull", dev_spending_lakh=500.0)
    assert doc["outlay_lakh"] == 19200 and g.plan["fulfilment"] is not None
    assert g._plan_pre(Tick(1961, 7), heads) == "reviewed"
    g._plan_post(Tick(1961, 7), heads, "reviewed", dev_spending_lakh=500.0)
    assert g.plan["outlay_lakh"] == 19200


def test_plans_are_validated():
    base = {"year": 1958, "status": "approved", "seeds": {"canon": 1, "ensemble": 2}, "plans": [dict(PLAN)]}
    S.validate(base)
    for bad in ({"shares": {"social": 0.5, "industry": 0.5}}, {"shares": {"social": 0.5, "industry": 0.3, "works": 0.3}},
                {"adopt": "1958-8"}, {"review_year": "1961"}, {"outlay_lakh": 0}, {"bogus": 1}):
        b = {**base, "plans": [{**PLAN, **bad}]}
        with pytest.raises(S.SteerError):
            S.validate(b)


def test_the_1958_steer_carries_the_second_plan():
    st = S.load(1958)
    p = next(p for p in st.get("plans") or [] if p["id"] == "second")
    assert p["adopt"] == "1958-12" and p["start"] == "1958-08" and p["end"] == "1963-07"
    assert p["core_lakh"] + p["reserve_lakh"] == p["outlay_lakh"]

"""T-0076: preconditions on every transplant and mirror, the issue-salience stock, and the platform bypass."""
from __future__ import annotations

import yaml

from kerala_sim.world.catalogue import Catalogue, when_names
from kerala_sim.world.kits import agent as ag

CFG = yaml.safe_load(open(ag.CONFIG_PATH, encoding="utf-8"))


def test_every_transplant_and_mirror_states_its_problem():
    cat = Catalogue.load()
    bare = [e["id"] for e in cat.entries
            if e.get("origin") in ("transplant", "mirror") and not (e.get("available") or {}).get("when") and not (e.get("available") or {}).get("requires")]
    assert bare == []                                    # a `when` on a channel, or a `requires` ladder
    assert cat.validate() == []


def test_unset_premise_params_keep_an_entry_closed():
    cat = Catalogue.load()
    inf = cat.in_force("1952-01")
    ctx = {"deficit_share": 0.5, "g_wages": 0.1}
    assert "tax.end_prohibition_unify_abkari" not in cat.available("1960-01", inf, ctx)                                  # canon does not say Kerala is dry
    assert "tax.end_prohibition_unify_abkari" in cat.available("1960-01", inf, dict(ctx, **{"param.excise.prohibition": 1.0}))
    assert "labour.coir_defibring_machine_ban" not in cat.available("1960-01", inf, ctx)
    short = {"food_stock_months": 1.0, "cpi_rise_12m": 0.0, "year": 1956, "rice_open_market_premium": 0.1}     # T-0089 G4: the entry now reads year and the premium too
    assert "food.concessional_grain_imports_pl480" not in cat.available("1955-12", inf, short)     # a mirror opens on its India date
    assert "food.concessional_grain_imports_pl480" in cat.available("1956-01", inf, short)


def test_backtest_harness_takes_the_problem_as_present_but_keeps_premises():
    from backtests.gbt_real import open_when
    from kerala_sim.world.catalogue import eval_when
    t = open_when("param.excise.prohibition == 1 and deficit_share > 0.08")
    assert t == "param.excise.prohibition == 1 and 1 == 1"
    assert eval_when(t, {"param.excise.prohibition": 1.0}) and not eval_when(t, {})
    assert open_when("food_stock_months < 1.8 and g_land > 0.08") == "food_stock_months < 1.8 and 1 == 1"      # the fixture supplies food


def test_when_names_reads_channels():
    assert when_names("g_land > 0.1 and (org_sndp > 1 or param.x.y == 1)") == ["g_land", "org_sndp", "param.x.y"]


def test_salience_rises_with_grievance_and_falls_when_answered():
    inp = {"grievance": 0.15, "movement": 0.02, "orgs": 0.0, "extra": 0.0}
    hi = ag.salience_target("land", inp, CFG, 0.0)
    assert 0.0 < hi <= 1.0
    assert ag.salience_target("land", dict(inp, grievance=0.03), CFG, 0.0) < hi
    assert ag.salience_target("land", inp, CFG, 0.35) < hi
    s = ag.salience_step(None, hi, CFG)
    assert s == hi and ag.salience_step(s, 0.0, CFG) < s


def test_agenda_pool_needs_salience_or_a_platform():
    e = {"id": "land.x", "domain": "land"}
    assert not ag.in_pool(e, {"land": 0.1}, set(), CFG)
    assert ag.in_pool(e, {"land": 0.9}, set(), CFG)
    assert ag.in_pool(e, {"land": 0.0}, {"land.x"}, CFG)                       # a platform item enters regardless
    assert ag.in_pool({"id": "r", "domain": "spending", "relief": True}, {}, set(), CFG)       # an event-driven measure is not gated
    assert ag.in_pool({"id": "z", "domain": "unmapped"}, {}, set(), CFG)


def test_answered_share_counts_recent_non_canon_adoptions():
    ent = {"land.a": {"id": "land.a", "domain": "land", "importance": "major"}, "tax.b": {"id": "tax.b", "domain": "tax", "importance": "major"}}
    a = ag.answered_share([("land.a", "1953-01"), ("tax.b", "1953-01")], "land", "1954-06", ent, CFG)
    assert a == CFG["salience"]["answer_weight"]["major"]
    assert ag.answered_share([("land.a", "1953-01")], "land", "1957-06", ent, CFG) == 0.0

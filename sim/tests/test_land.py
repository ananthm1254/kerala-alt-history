"""K1 land and tenure (sim/design/D26-land-tenure.md). The pure model (kerala_sim/land/core.py) on a synthetic household grid, and the
engine's switches (params/land.yaml `links`), all off by default."""
import copy

import numpy as np
import pytest

from kerala_sim.land import core
from kerala_sim.world.engines import land

DIVS = ["travancore", "cochin", "malabar", "canara", "islands"]
COMS = ["savarna", "avarna", "dalit", "christian", "muslim"]
SETS = ["rural", "town", "city"]


def _hh(seed=0):
    rng = np.random.default_rng(seed)
    return rng.uniform(1_000, 50_000, (core.D, core.U, core.C, 6))


def _open(p=None):
    p = p or copy.deepcopy(land.base())
    return core.opening(_hh(), p, COMS, SETS, DIVS), p


def _inp(label="1959-01", **kw):
    d = {"label": label, "customary": np.full(core.D, 0.4), "org": 0.03, "bill_pending": False, "tenant_surplus": None,
         "saving_growth": 0.0, "price_rise_12m": 0.0}
    d.update(kw)
    return d


def test_every_switch_is_off_by_default():
    for name, v in land.base()["links"].items():
        assert int(v["live_from"]) == 9999, name
        assert not land.live(None, name, "2020-01")
        assert land.read(None, "2020-01", name) is None


def test_levers_mirror_the_file():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()

    def walk(pre, x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield from walk(pre + [k], v)
        elif not isinstance(x, list):
            yield "land." + ".".join(pre), x
    for path, v in walk([], land.base()):
        assert t.has(path), path
        assert t.params[path].default == v, path


def test_opening_leases_balance_and_area():
    st, p = _open()
    assert abs(core.sum_gap(st)) < 1e-6 * st["lease_in"].sum()
    # Malabar's leased share is the parameter's
    m = DIVS.index("malabar")
    op = st["own_op"][m].sum() + st["lease_in"][m].sum()
    assert st["lease_in"][m].sum() / op == pytest.approx(p["leased_share"]["malabar"], rel=1e-9)
    # Malabar tenants are all protected (canon: the 1948 Act and its 1953 amendment)
    assert st["lease_in"][m, ..., core.WILL].sum() == pytest.approx(0.0)


def test_sum_rule_holds_through_a_year_of_reforms():
    st, p = _open()
    p["tenant"]["purchase_multiple_of_fair_rent"] = 12
    p["ceiling"]["cap_acres"] = 25
    p["hutment"]["purchase_share_of_market_value"] = 0.5
    area0 = st["own_op"].sum() + st["lease_in"].sum()
    for m in range(1, 13):
        core.month(st, p, _inp(f"1960-{m:02d}"), DIVS)
        assert abs(core.sum_gap(st)) < 1e-6 * max(st["lease_in"].sum(), 1.0)
        assert (st["ten_hh"] >= -1e-9).all() and (st["lease_in"] >= -1e-9).all()
    area1 = st["own_op"].sum() + st["lease_in"].sum()
    # land leaves farming only by the ceiling's surplus taken before it is assigned (none by month 12 with a 12-month lag)
    assert area1 == pytest.approx(area0, rel=1e-6)


def test_stay_of_eviction_stops_evictions_of_tenants_at_will():
    st, p = _open()
    p["eviction"]["stay"] = 1
    will0 = st["ten_hh"][..., core.WILL].sum()
    f = core.month(st, p, _inp(), DIVS)
    assert st["ten_hh"][..., core.WILL].sum() == pytest.approx(will0)
    st2, p2 = _open()
    f2 = core.month(st2, p2, _inp(), DIVS)
    assert f2["evicted_hh"].sum() > f["evicted_hh"].sum()


def test_a_pending_bill_raises_evictions():
    st, p = _open()
    a = core.month(st, p, _inp(), DIVS)["evicted_hh"].sum()
    st, p = _open()
    b = core.month(st, p, _inp(bill_pending=True), DIVS)["evicted_hh"].sum()
    assert b > a * 1.5


def test_fair_rent_lowers_the_rent_share():
    st, p = _open()
    t = DIVS.index("travancore")
    before = core.rent_share(st, p, np.full(core.D, 0.4), 0.03, DIVS)[t].mean()
    p["fair_rent"]["in_force"]["travancore"] = 1
    after = core.rent_share(st, p, np.full(core.D, 0.4), 0.03, DIVS)[t].mean()
    assert after < before


def test_purchase_moves_households_and_land_together():
    st, p = _open()
    p["tenant"]["purchase_multiple_of_fair_rent"] = 12
    own_hh0, own0 = st["own_hh"].sum(), st["own_op"].sum()
    f = core.month(st, p, _inp(), DIVS)
    moved = f["purchased_hh"].sum()
    assert moved > 0
    assert st["own_hh"].sum() - own_hh0 == pytest.approx(moved)
    assert f["purchased_acres"] > 0
    # the purchased acres (and the evicted, resumed by their owners) are now owner-operated
    assert st["own_op"].sum() - own0 == pytest.approx(f["purchased_acres"] + f["evicted_acres"], rel=1e-6)


def test_no_purchase_right_no_cases():
    st, p = _open()
    for m in range(1, 7):
        f = core.month(st, p, _inp(f"1959-{m:02d}"), DIVS)
        assert f["purchased_hh"].sum() == 0
    assert st["cases"]["filed"] == 0


def test_ceiling_evasion_at_the_real_lead_is_the_instruments():
    p = land.base()
    assert core.evasion(p, 70) == pytest.approx(0.92, abs=0.01)
    assert core.evasion(p, 0) == 0.0
    p2 = copy.deepcopy(p)
    p2["boards"]["active"] = 1
    assert core.evasion(p2, 70) < core.evasion(p, 70)


def test_ceiling_takes_declared_surplus_after_the_lag():
    st, p = _open()
    p["ceiling"]["cap_acres"] = 5
    st["bill_since"] = "1957-01"
    core.month(st, p, _inp("1963-01"), DIVS)
    su = st["surplus"]
    assert su["potential"] > 0 and su["declared"] < su["potential"]
    assert su["taken"] == 0
    for m in range(2, 13):
        core.month(st, p, _inp(f"1963-{m:02d}"), DIVS)
    f = core.month(st, p, _inp("1964-01"), DIVS)
    assert su["taken"] == pytest.approx(su["declared"])
    assert f["assigned_hh"].sum() > 0


def test_land_price_follows_rent_and_a_pending_bill():
    st, p = _open()
    ts = np.full((core.D, core.U, core.C), 10.0)
    for m in range(1, 13):
        core.month(st, p, _inp(f"1959-{m:02d}", tenant_surplus=ts), DIVS)
    assert st["rent_pa0"] is not None
    assert np.allclose(st["price_index"][:4], 100.0, atol=1.0)
    st2 = copy.deepcopy(st)
    for m in range(1, 13):
        core.month(st2, p, _inp(f"1960-{m:02d}", tenant_surplus=ts, bill_pending=True), DIVS)
    assert (st2["price_index"][:4] < 95).all()


def test_calibrated_customary_reproduces_the_target_rent():
    st, p = _open()
    target = np.array([0.35, 0.50, 0.55, 0.40, 0.35])
    c = core.calibrate_customary(st, p, target, 0.03, DIVS)
    rs = core.rent_share(st, p, c, 0.03, DIVS)
    li = st["lease_in"].sum(-1)
    blended = (rs * li).sum(axis=(1, 2)) / np.maximum(li.sum(axis=(1, 2)), 1e-12)
    assert np.allclose(blended[:4], target[:4], atol=1e-9)
    assert np.allclose(c[:2], target[:2])          # no fair rent in force in Travancore and Cochin

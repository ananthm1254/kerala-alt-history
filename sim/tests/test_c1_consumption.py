"""C1 household consumption v2 (sim/design/D31-consumption-v2.md): the QUAIDS kit (kits/quaids.py), the spending kit (kits/c1_spend.py)
and the households switches (params/households_v2.yaml), shadow from 1959-01 and off as a live link (9999) by default."""
import copy

import numpy as np
import pytest

from kerala_sim.world.kits import c1_spend, quaids

COMS = ["savarna", "avarna", "dalit", "christian", "muslim"]
LES = ["rice", "other_food", "clothing", "fuel_light", "housing_services", "other"]


def _sys():
    cfg = c1_spend.config()
    return cfg, c1_spend.system(cfg, COMS)


def _cells(n=10, seed=0, scale=1.0):
    rng = np.random.default_rng(seed)
    P = rng.uniform(1e4, 1e5, n)
    y = rng.uniform(8, 40, n) * scale                       # Rs per head a month
    inc = y * P / 1e5
    v1 = 0.93 * inc
    prot = 0.4 * v1
    return P, inc, v1, prot


def _step(c, label, P, inc, v1, prot, idx=1.0, rate=0.03, goods=None, remit=None, comm=None):
    return c.step(label=label, income=inc, remit=np.zeros_like(inc) if remit is None else remit, persons=P, cons_v1=v1, protected=prot,
                  idx=idx, bank_rate=rate, comm_idx=np.zeros(len(P), int) if comm is None else comm, goods=goods)


# ---------------------------------------------------------------- the demand system
def test_quaids_restrictions_and_targets_hold_on_the_25_groups():
    cfg, s = _sys()
    par = s["par"]
    assert quaids.checks(par) == {"adding_up": True, "homogeneity": True, "symmetry": True}
    own = np.array([float(v["own"]) for v in cfg["groups"].values()])
    ex, P = quaids.elasticities(par, np.zeros(len(own)), float(cfg["x0_rs_head"]))
    assert np.allclose(np.diag(P), own, atol=1e-4)
    w0 = par["alpha"]
    assert float((w0 * ex).sum()) == pytest.approx(1.0, abs=1e-4)          # Engel aggregation
    for c in range(len(COMS)):
        assert s["alpha_c"][c].sum() == pytest.approx(1.0)


@pytest.mark.parametrize("x", [8.0, 12.0, 17.49, 30.0])
def test_slutsky_negativity_in_the_regular_region(x):
    _, s = _sys()
    assert quaids.slutsky_ok(s["par"], np.zeros(25), x)


def test_a_fish_price_rise_lowers_fish_within_the_elasticity_band():
    cfg, s = _sys()
    par, names = s["par"], s["names"]
    f = names.index("fish")
    lnp = np.zeros(25)
    x = float(cfg["x0_rs_head"])
    q0 = quaids.shares(par, lnp, np.array(x))[f] * x
    lnp[f] = np.log(1.10)
    w1 = quaids.shares(par, lnp, np.array(x))[f]
    q1 = w1 * x / 1.10
    el = np.log(q1 / q0) / np.log(1.10)
    assert el == pytest.approx(float(cfg["groups"]["fish"]["own"]), abs=0.05)
    assert w1 > quaids.shares(par, np.zeros(25), np.array(x))[f]          # inelastic (|own| < 1): the share rises


def test_a_fall_in_income_raises_the_food_share():
    _, s = _sys()
    food = [i for i, l in enumerate(s["les"]) if l in ("rice", "other_food")]
    sh = [quaids.shares(s["par"], np.zeros(25), np.array(x))[food].sum() for x in (30.0, 17.49, 10.0)]
    assert sh[0] < sh[1] < sh[2]


def test_community_shifters_move_diet_and_balance_on_rice():
    cfg, s = _sys()
    n = s["names"]
    sav, mus = s["alpha_c"][COMS.index("savarna")], s["alpha_c"][COMS.index("muslim")]
    assert mus[n.index("meat_eggs")] > sav[n.index("meat_eggs")]
    assert np.allclose(s["alpha_c"][COMS.index("avarna")], s["par"]["alpha"])


# ---------------------------------------------------------------- the spending decision
def test_calibration_window_passes_the_les_through_then_holds_its_ratio():
    cfg = copy.deepcopy(c1_spend.config())
    cfg.update({"calibrate_months": 3, "habit": 0.0, "infl_sens": 0.0, "rate_sens": 0.0})
    c = c1_spend.C1(cfg, COMS)
    P, inc, v1, prot = _cells()
    for m in range(1, 4):
        o = _step(c, f"1959-{m:02d}", P, inc, v1, prot)
        assert np.allclose(o["cons"], v1)                                   # the collapse: v2 is the LES while calibrating
        assert o["summary"]["calibrating"]
    o = _step(c, "1959-04", P, inc, v1, prot)
    assert not o["summary"]["calibrating"]
    assert np.allclose(o["cons"], v1, rtol=1e-9)                             # steady income: v2 keeps the LES's ratio
    # adding-up: the 25 groups sum to the cell's spending, and added up into the six LES goods they still do
    assert np.allclose(o["spend"].sum(axis=1), o["cons"])
    assert np.allclose(c.to_les(o["spend"], LES).sum(axis=1), o["cons"])


def test_permanent_income_smooths_a_lean_month():
    cfg = copy.deepcopy(c1_spend.config())
    cfg.update({"calibrate_months": 2})
    c = c1_spend.C1(cfg, COMS)
    P, inc, v1, prot = _cells()
    for m in (1, 2):
        _step(c, f"1959-{m:02d}", P, inc, v1, prot)
    o = _step(c, "1959-03", P, 0.7 * inc, 0.7 * v1, 0.4 * v1)
    assert (o["cons"] > 0.7 * v1).all()                                      # spends more than the LES would in the lean month
    assert (o["cons"] >= 0.4 * v1 - 1e-12).all()


def test_the_floor_and_the_cap_hold():
    cfg = copy.deepcopy(c1_spend.config())
    cfg.update({"calibrate_months": 1})
    c = c1_spend.C1(cfg, COMS)
    P, inc, v1, prot = _cells()
    _step(c, "1959-01", P, inc, v1, prot)
    o = _step(c, "1959-02", P, 0.01 * inc, 0.01 * v1, prot)
    assert (o["cons"] >= prot - 1e-12).all()


def test_expected_inflation_rises_with_prices_and_raises_spending():
    cfg = copy.deepcopy(c1_spend.config())
    cfg.update({"calibrate_months": 1, "habit": 0.0, "rate_sens": 0.0, "infl_sens": 0.5})
    c = c1_spend.C1(cfg, COMS)
    P, inc, v1, prot = _cells()
    _step(c, "1959-01", P, inc, v1, prot)
    idx = 1.0
    for m in range(2, 13):
        idx *= 1.01
        o = _step(c, f"1959-{m:02d}", P, inc * idx, v1 * idx, prot * idx, idx=idx)
    assert o["summary"]["pi_e"] > 0.02
    assert o["cons"].sum() > (v1 * idx).sum()


# ---------------------------------------------------------------- durables
def test_durables_are_bought_in_lumps_and_ownership_stays_in_bounds():
    cfg = copy.deepcopy(c1_spend.config())
    cfg.update({"calibrate_months": 1, "habit": 0.0})
    c = c1_spend.C1(cfg, COMS)
    P, inc, v1, prot = _cells()
    o = _step(c, "1959-01", P, inc, v1, prot)
    own0 = o["own"].copy()
    assert (o["lump"] >= 0).all() and (own0 >= 0).all() and (own0 <= 1).all()
    for m in range(2, 13):                                                   # income doubles: ownership climbs toward a higher target
        o = _step(c, f"1959-{m:02d}", P, 2 * inc, 2 * v1, prot)
        assert (o["own"] >= 0).all() and (o["own"] <= 1).all() and (o["lump"] >= 0).all()
        assert (o["lump"] <= float(cfg["durables_max_share"]) * o["cons"] + 1e-12).all()
    assert (o["own"] > own0).all()
    for m in range(1, 13):                                                   # income collapses: no purchases beyond replacement, never negative
        o = _step(c, f"1960-{m:02d}", P, 0.2 * inc, 0.2 * v1, 0.1 * v1)
        assert (o["own"] >= 0).all()


def test_durables_target_at_the_base_point_is_the_survey_ownership():
    cfg = c1_spend.config()
    t = c1_spend.durables_target(cfg, np.array([float(cfg["x0_rs_head"])]))[0]
    assert np.allclose(t, [float(d["own_at_x0"]) for d in cfg["durables"].values()])


# ---------------------------------------------------------------- persistence and switches
def test_state_round_trips():
    c = c1_spend.C1(None, COMS)
    P, inc, v1, prot = _cells()
    for m in range(1, 15):
        _step(c, f"1959-{m:02d}" if m <= 12 else f"1960-{m - 12:02d}", P, inc, v1, prot)
    d = c.to_plain()
    c2 = c1_spend.C1(None, COMS)
    c2.from_plain(d)
    a = _step(c, "1960-03", P, inc, v1, prot)
    b = _step(c2, "1960-03", P, inc, v1, prot)
    assert np.allclose(a["cons"], b["cons"]) and np.allclose(a["spend"], b["spend"])


def test_live_is_off_and_shadow_opens_in_1959_by_default():
    cfg = c1_spend.config()
    assert int(cfg["live_from"]) == 9999
    assert not c1_spend.on_from(cfg["live_from"], "2020-01")
    assert c1_spend.on_from(cfg["shadow_from"], "1959-01") and not c1_spend.on_from(cfg["shadow_from"], "1958-12")


def test_groups_map_covers_every_consumer_good_once():
    import csv
    from kerala_sim import paths
    goods = [r["id"] for r in csv.DictReader(open(paths.SIM / "params" / "prod" / "goods.csv", encoding="utf-8")) if r["les_cat"]]
    gm = c1_spend.group_map()
    tot = {}
    for grp, m in gm.items():
        assert grp in c1_spend.config()["groups"], grp
        for g, sh in m.items():
            tot[g] = tot.get(g, 0.0) + sh
    assert set(tot) == set(goods)
    assert all(abs(v - 1.0) < 1e-9 for v in tot.values())


def test_levers_mirror_the_file():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()

    def walk(pre, x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield from walk(pre + [k], v)
        elif not isinstance(x, list):
            yield "households_v2." + ".".join(pre), x
    n = 0
    for path, v in walk([], c1_spend.config()):
        assert t.has(path), path
        assert t.params[path].default == v, path
        n += 1
    assert n > 100

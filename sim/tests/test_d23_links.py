"""D23 production links (sim/design/D23-production-links.md; T-0142)."""
import numpy as np
import pytest

from kerala_sim.econ import regions
from kerala_sim.world import links


def test_every_switch_is_off_by_default():
    p = links.base()
    for name, v in p.items():
        if isinstance(v, dict) and "live_from" in v:
            assert int(v["live_from"]) == 9999, name
            assert not links.live(None, name, "2020-01")


def test_levers_mirror_the_file():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()
    def walk(p, x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield from walk(p + [k], v)
        else:
            yield "links." + ".".join(p), x
    for path, v in walk([], links.base()):
        assert t.has(path), path
        assert t.params[path].default == v, path


def test_l2_without_population_equals_2011():
    a, b = regions.build(1959), regions.build(1959, taluk_pop=None)
    assert np.array_equal(a.share, b.share)


def test_l2_weights_add_to_each_division():
    r0 = regions.build(1959)
    tp = {tid: float(p) * (1.5 if i % 3 == 0 else 0.8) for i, (tid, p) in enumerate(zip(r0.taluks.taluk_id, r0.taluks["pop"]))}
    r1 = regions.build(1959, taluk_pop=tp)
    for r in np.unique(r1.taluks.region):
        k = (r1.taluks.region == r).to_numpy()
        assert np.allclose(r1.share[k].sum(axis=0), 1.0)
    assert not np.allclose(r1.share, r0.share)


def test_l2_missing_taluks_keep_their_2011_weight_scaled():
    r0 = regions.build(1959)
    t = r0.taluks
    tp = {tid: float(p) * 2.0 for tid, p in zip(t.taluk_id, t["pop"])}
    drop = t.taluk_id.iloc[0]
    tp.pop(drop)
    r1 = regions.build(1959, taluk_pop=tp)
    assert r1.taluks["pop"].iloc[0] == pytest.approx(2.0 * t["pop"].iloc[0])
    assert np.allclose(r1.share, r0.share)


# ---------------------------------------------------------------- L1 (households, labour)
def _hh():
    from kerala_sim.world.engines.households import Households
    h = Households()
    rng = np.random.default_rng(1)
    P = rng.uniform(1, 10, (h.D, h.U, h.C, h.K))
    P[4] = 0.0                                                       # nobody on the islands
    return h, P


def _dist(h, wage_div, tiers_k, surplus):
    tiers = ["unskilled", "semiskilled", "skilled", "technical", "managerial"]
    owners = ["household", "domestic_group", "state", "foreign", "cooperative"]
    row = {"wage_div": wage_div, "emp_div": wage_div, "workers_k": 100.0, "tier_div_k": tiers_k,
           "surplus_div_owner": surplus, "displaced_div_k": [0.0] * 5}
    return {"year": 1959, "divisions": ["travancore", "cochin", "malabar", "canara", "islands"], "tiers": tiers, "owners": owners,
            "sectors": {"modern_mfg": row}}


def test_l1_division_shares_follow_production_and_weights_sum_to_one():
    h, P = _hh()
    lp = links.base()["hh_income"]
    tk = [[50, 30, 15, 4, 1]] * 4 + [[0] * 5]
    sur = [[0.2, 0.1, 0.1, 0.05, 0.05]] * 4 + [[0] * 5]
    d = _dist(h, [0.1, 0.6, 0.2, 0.1, 0.0], tk, sur)
    for which in ("E", "O"):
        w = h._sector_weights(which, P, ["modern_mfg"], d, lp)[0]
        assert w.sum() == pytest.approx(1.0)
    w = h._sector_weights("E", P, ["modern_mfg"], d, lp)[0]
    assert np.allclose(w.sum(axis=(1, 2, 3)), [0.1, 0.6, 0.2, 0.1, 0.0])


def test_l1_class_rows_unchanged_when_the_link_starts_and_move_with_skills():
    h, P = _hh()
    lp = links.base()["hh_income"]
    tk = [[50, 30, 15, 4, 1]] * 4 + [[0] * 5]
    sur = [[0.2, 0.1, 0.1, 0.05, 0.05]] * 4 + [[0] * 5]
    lam = h.cfg["sector_division"].get("cashew")
    d = _dist(h, lam, tk, sur)
    d["sectors"] = {"cashew": d["sectors"]["modern_mfg"]}
    w_off = h._sector_weights("E", P, ["cashew"])[0]
    w_on = h._sector_weights("E", P, ["cashew"], d, lp)[0]
    assert np.allclose(w_on, w_off)                                # first year: production's mix is the base, factor 1
    tk2 = [[30, 30, 25, 10, 5]] * 4 + [[0] * 5]                      # more skilled work
    d2 = _dist(h, lam, tk2, sur)
    d2["sectors"] = {"cashew": d2["sectors"]["modern_mfg"]}
    w2 = h._sector_weights("E", P, ["cashew"], d2, lp)[0]
    k = h.cfg["class_order"]
    assert w2[..., k.index("labourer")].sum() < w_off[..., k.index("labourer")].sum()
    assert w2[..., k.index("owner")].sum() > 0                       # family labour on owners' land keeps its share of the rest


def test_l1_off_reads_nothing():
    assert links.read(None, "prod.dist", "households", "1965-01", "hh_income") is None


# ---------------------------------------------------------------- L4 (household demand by class)
class _W:
    def __init__(self, d):
        self.d = d
    def get(self, path, key):
        return self.d


def _demand(year, spend, income):
    return {"year": year, "classes": ["a", "b"], "goods": ["rice", "other"], "real_spend": spend, "real_income": income,
            "persons": [10.0, 10.0], "months": 12}


class _T:
    def __init__(self, y):
        self.year, self.month, self.label = y, 12, f"{y}-12"


def test_l4_first_year_changes_nothing_then_mix_and_income_move(monkeypatch):
    from kerala_sim.world.engines.prod import Prod
    monkeypatch.setattr(links, "live", lambda w, n, l: True)
    p = Prod.__new__(Prod)
    p.l4_base = None
    inp = {"hh_growth": {"all": 1.05}, "income_pc": 1.02}
    p._hh_demand(_W(_demand(1960, [[50, 10], [30, 10]], [100, 300])), _T(1960), inp)
    assert inp["hh_growth"]["rice"] == pytest.approx(1.05) and inp["hh_growth"]["other"] == pytest.approx(1.05)
    assert inp["income_pc"] == pytest.approx(1.02)
    inp = {"hh_growth": {"all": 1.10}, "income_pc": 1.06}
    p._hh_demand(_W(_demand(1961, [[50, 20], [30, 20]], [100, 400])), _T(1961), inp)    # spending shifts to `other`; class b richer
    assert inp["hh_growth"]["other"] > 1.10 > inp["hh_growth"]["rice"]
    assert inp["income_pc"] > 1.02


# ---- L5 (T-0142 P9)
def test_l5_place_conserves_and_stays_without_p():
    from kerala_sim.prod import kernel
    assert kernel.place(10.0, 2, None, 0.3) == [(2, 10.0)]
    parts = dict(kernel.place(10.0, 2, [0.5, 0.5, 0, 0, 0], 0.3))
    assert sum(parts.values()) == pytest.approx(10.0)
    assert parts[2] == pytest.approx(7.0) and parts[0] == pytest.approx(1.5)


def test_l5_cluster_only_reproduces_capacity_shares():
    from kerala_sim.prod import kernel
    rng = np.random.default_rng(1)
    cl = rng.random((5, 7))
    cl /= cl.sum(axis=0)
    P = kernel.location_probs({"cluster": 1.0}, np.full(5, 1.3), rng.random(5), rng.random(5) + 0.5, rng.random((5, 7)), cl)
    assert np.allclose(P, cl)                                   # design L5 test: beta 0 except clustering = placement as today
    P2 = kernel.location_probs({"cluster": 1.0, "unemp": 2.0}, np.ones(5), np.array([0.2, 0, 0, 0, 0]), np.ones(5), np.zeros((5, 7)), cl)
    assert (P2[0] > cl[0]).all()                                 # higher unemployment draws growth


def test_l5_off_by_default():
    from kerala_sim.world import links
    assert not links.live(None, "location", "1990-01")

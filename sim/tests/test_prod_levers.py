"""D20 section 10: production levers (policy/params/prod_levers.yaml, kerala_sim/world/levers.py)."""
import numpy as np

from kerala_sim.prod import catalog, kernel
from kerala_sim.world.levers import overlay
from kerala_sim.world.params_tree import ParamTree


class _P:
    def __init__(self, v, start="1960-01"):
        self.v, self.changes = v, [type("C", (), {"start": start})()]


class _Tree:
    def __init__(self, d, start="1960-01"):
        self.params = {k: _P(v, start) for k, v in d.items()}

    def value(self, path, label):
        return self.params[path].v


def test_overlay_greedy_ids_open_maps_and_unmatched():
    par = {"invest": {"rate": 0.1}, "income_elasticity": {"paddy.rice": 0.5}}
    tree = _Tree({"prod.invest.rate": 0.2, "prod.income_elasticity.paddy.rice": 0.7, "prod.tech_first.paddy.hyv": 1962, "prod.nope.x": 1})
    out, applied = overlay(par, tree, "prod", "1960-06", ("tech_first",))
    assert out["invest"]["rate"] == 0.2 and out["income_elasticity"]["paddy.rice"] == 0.7
    assert out["tech_first"]["paddy.hyv"] == 1962
    assert "!prod.nope.x" in applied and par["invest"]["rate"] == 0.1          # the engine's own dict is untouched


def test_overlay_inactive_before_change_and_without_tree():
    par = {"invest": {"rate": 0.1}}
    out, applied = overlay(par, _Tree({"prod.invest.rate": 0.2}, start="1965-01"), "prod", "1960-06")
    assert out is par and applied == []
    assert overlay(par, None, "prod", "1960-06") == (par, [])


def test_tech_first_and_capital_mult():
    par = catalog.load_params()
    cat = catalog.load(par)
    t = next(i for i in range(cat.T) if not cat.ancestors[i])
    tid = cat.tech_ids[t]
    p2 = {**par, "tech_first": {tid: 1999}, "tech_capital_mult": {tid: 0.5}}
    assert catalog.load(p2).first_year("sovereign", p2)[t] >= 1999
    assert np.isclose(cat.cap_rel_at(1958, "sovereign", p2)[t], 0.5 * cat.cap_rel_at(1958, "sovereign", par)[t])


def test_numeric_ban():
    par = catalog.load_params()
    cat = catalog.load(par)
    tid = cat.tech_ids[0]
    assert kernel.banned_mask(cat, {tid: 1}, 1960)[0] and not kernel.banned_mask(cat, {tid: 0}, 1960)[0]


def test_generated_levers_load_and_cover_every_technique():
    tree = ParamTree.load()
    cat = catalog.load(catalog.load_params())
    for t in cat.tech_ids:
        for k in ("tech_first", "tech_capital_mult", "banned"):
            assert f"prod.{k}.{t}" in tree.params
    assert all(not p.changes or (k.startswith("prod.live.") and all(c.by.startswith(("claude (D42", "user 2026-11-20 (1959 pilot")) for c in p.changes))
               for k, p in tree.params.items() if k.startswith("prod."))     # nothing acts until a session sets it, but the D42 live dates

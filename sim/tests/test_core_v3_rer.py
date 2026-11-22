"""V3-56: real exchange rate q, tradable margin, export elasticity, wage spillover, labour composition; crawl and sterilisation are off by default and keep the invariants when on."""
import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def mk(n, **kw):
    L = Levers.load()
    for k, v in kw.items():
        if isinstance(v, tuple):
            L.set(k.replace("__", "."), v[1], v[0])
        else:
            L.set(k.replace("__", "."), v, "1961-12")
    sim = build(levers=L)
    return sim, sim.run(n)


def ok(h):
    return all(abs(r["checks"][k]) < 1e-9 for r in h for k in ("I-1", "I-2", "I-3", "I-4"))


def test_defaults_off_and_report():
    sim, h = mk(24)
    assert ok(h) and Levers.load().at("rer.crawl_on", "1962-01") == 0 and Levers.load().at("rer.zeta", "1962-01") == 0
    r = h[-1]["rer"]
    assert r["E_crawl"] == 1.0 and 0.8 < r["q"] < 1.2 and 0.3 < r["mu_T"] < 0.7


def test_devaluation_raises_q_and_exports_through_eps_x():
    a, ha = mk(24, fx__border_mult=("1962-06", 1.3))
    b, hb = mk(24, fx__border_mult=("1962-06", 1.3), rer__eps_x=0.0)
    assert ha[-1]["rer"]["q"] > 1.1
    assert float(a.m["X_s"].sum()) > float(b.m["X_s"].sum())


def test_wage_spillover_and_composition_total_unchanged():
    sim, h = mk(24, rer__omega_u=0.5)
    assert sim.state.hist["rel"][8:].mean() != 1.0 or sim.state.hist["rel"][:8].mean() != 1.0
    off, ho = mk(24, rer__on=0)
    assert np.allclose(off.state.hist["rel"], 1.0)
    assert ok(h)


def test_crawl_and_sterilisation_when_switched_on_keep_invariants():
    a, ha = mk(24, rer__crawl_on=1)
    assert ok(ha)
    b, hb = mk(24, rer__zeta=0.5)
    assert ok(hb)

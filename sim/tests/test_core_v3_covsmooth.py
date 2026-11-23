"""V3-251: the reserve-cover rule as a smooth band (fx.cover.smooth.on). Off is bit-identical to the commit before (checked by hand in a throwaway worktree,
ASSUMPTIONS.md V3-251); in the tree on and off are compared here."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def run(months, sets=(), **kw):
    lv = Levers.load()
    for name, val in sets:
        lv.set(name, val, "1961-12")
    sim = build(levers=lv, **kw)
    rows = []
    for _ in range(months):
        r = sim.step()
        rows.append({"label": sim.state.label, "gdp": r["gdp"], "lic": float(sim.m["lic"]), "c12": float(sim.m["cover12"]), "add": float(sim.state.hist["bank_rate_add"])})
    return sim, rows


def quarters(rows):
    return [r for r in rows if r["label"][5:7] in ("03", "06", "09", "12")]


def test_off_moves_in_whole_steps_and_on_is_continuous():
    _, off = run(60, (("fx.cover.smooth.on", 0.0),))
    _, on = run(60)
    assert all(abs(r["lic"] * 10 - round(r["lic"] * 10)) < 1e-9 for r in off)                   # a whole 10 percent at a time
    assert any(abs(r["lic"] * 10 - round(r["lic"] * 10)) > 1e-3 for r in on)                    # partial cuts in the band
    assert max(r["lic"] for r in on) <= 0.4 + 1e-12


def test_no_cut_at_or_above_the_trigger_and_no_ratchet_in_a_stationary_shock_stream():
    for kw in ({}, {"shocks": True, "seed": 7}):
        sim, on = run(48, **kw)
        thr = float(sim.L("rbk.cover_trigger"))
        q = quarters(on)
        for a, b in zip(q, q[1:]):
            assert b["lic"] <= a["lic"] + float(sim.L("rbk.lic_step")) + 1e-12                # never faster than a step a quarter
            if b["c12"] >= thr + 0.0 and a["c12"] >= thr:
                assert b["lic"] <= a["lic"] + 1e-12 and b["add"] <= a["add"] + 1e-12          # at or above the trigger nothing rises
        assert q[0]["lic"] <= 0.1 + 1e-12


def test_licence_target_rises_with_the_shortfall():
    sim, on = run(3)
    h = sim.state.hist
    # a lever-built cover shortfall: the band width sets how fast a given shortfall bites
    _, wide = run(24, (("rbk.cover_band", 2.0),))
    _, narrow = run(24, (("rbk.cover_band", 0.1),))
    assert max(r["lic"] for r in wide) <= max(r["lic"] for r in narrow) + 1e-12
    assert sum(r["lic"] for r in wide) < sum(r["lic"] for r in narrow)

"""Spread of new methods (collab/core-v3/ROUND3-ENGINES.md section 3, V3-70): the policy path against the 1961-policy reference path."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state


def lv(**kw):
    v = Levers.load()
    v.set("diffusion.on", 1, "1961-12")
    for k, (val, frm) in kw.items():
        v.set(k.replace("__", "."), val, frm)
    return v


def lv_off(*keys):
    """V3-77: the round-3 cores are on by default; the off path is set explicitly."""
    v = Levers.load()
    for k in keys:
        v.set(k, 0, "1961-12")
    return v


@pytest.fixture(scope="module")
def runs():
    d = build(levers=lv(), state=load_state())
    hyv = {}
    for _ in range(60):
        r = d.step()
        hyv[r["label"]] = d.m["diffusion"]["methods"]["hyv"]["pol"]
    e = build(levers=lv(diffusion__extension=(1.0, "1962-01"), diffusion__subsidy=(0.3, "1962-01")), state=load_state())
    e.run(60)
    return d, e, hyv


def test_off_is_the_old_path():
    sim = build(levers=lv_off("diffusion.on"), state=load_state())
    sim.step()
    assert "diff_tfp" not in sim.m and "diffusion" in sim.m


def test_default_policy_is_near_one(runs):
    d, _, _ = runs
    assert np.all(np.abs(d.m["diffusion"]["tfp"] - 1.0) < 0.01)          # only the reserve rule's licence cuts and rate adds move it


def test_extension_spreads_methods(runs):
    _, e, _ = runs
    mt, tfp = e.m["diffusion"]["methods"], e.m["diffusion"]["tfp"]
    assert mt["fertiliser"]["pol"] > mt["fertiliser"]["ref"] and mt["boats"]["pol"] > 2 * mt["boats"]["ref"]
    assert tfp[0] > 1.005 and tfp[4] > 1.03 and tfp[1] == 1.0               # clones act only after their 84-month lag
    assert mt["electronics"]["pol"] == 0.0
    worst = max(abs(v) for r in e.history for k, v in r["checks"].items() if isinstance(v, float) and k != "negative")
    assert worst < 1e-6


def test_hyv_waits_for_the_seed(runs):
    _, _, hyv = runs
    assert hyv["1965-12"] == 0.0 and hyv["1966-12"] > 0.0


def test_adoption_is_keyed_on_taluk_slots():
    """BRIEF section 11: the adoption state lives on the 80 taluk slots; divisions are reports."""
    sim = build(state=load_state())
    sim.step()
    d = sim.diffusion
    assert all(a.shape == (80,) for a in d.pol.values()) and abs(d.w.sum() - 1.0) < 1e-12
    assert set(sim.m["diffusion"]["methods"]["fertiliser"]["by_region"]) == {"travancore", "cochin", "malabar", "canara"}

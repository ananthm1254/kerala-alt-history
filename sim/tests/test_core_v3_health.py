"""Health core (collab/core-v3/HEALTH-EDUCATION.md, V3-79 to V3-82): off is the old path, month 1 is neutral, the signs of the mechanism, the ledger, keyed draws."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state


def lv(on=1, **kw):
    v = Levers.load()
    v.set("health.on", on, "1961-12")
    for k in ("health.fp_index", "health.campaign"):                                 # V3-206: the tests below are written for the flat 1961 levels; the real paths are the default
        v.t[k]["changes"] = []
    for k, (val, frm) in kw.items():
        v.set(k.replace("__", "."), val, frm)
    return v


@pytest.fixture(scope="module")
def runs():
    on = build(levers=lv(1), state=load_state())
    off = build(levers=lv(0), state=load_state())
    out = {"on": [], "off": []}
    for _ in range(24):
        out["on"].append(on.step())
        out["off"].append(off.step())
    return on, off, out


def test_off_is_the_old_path(runs):
    _, off, _ = runs
    assert off.m["health"]["acting"] is False and "health_mort" not in off.m and "health_fert" not in off.m
    assert off.m["health"]["imr"] > 0                                           # the report is still published


def test_cutover_is_neutral(runs):
    _, _, o = runs
    a, b = o["on"][0], o["off"][0]
    for k in ("gdp", "cpi", "pop", "births", "cover"):
        assert abs(a[k] - b[k]) <= 1e-4 * abs(b[k]) + 1e-12, k                  # factors are exactly 1 in month 1: rounding only


def test_on_acts_after_the_cutover(runs):
    on, off, o = runs
    assert on.m["health_mort"].shape == (4, 101)
    assert o["on"][-1]["pop"] != o["off"][-1]["pop"] or o["on"][-1]["births"] != o["off"][-1]["births"]


def test_ledger_checks_stay_small(runs):
    _, _, o = runs
    worst = max(abs(v) for r in o["on"] for k, v in r["checks"].items() if isinstance(v, float) and k != "negative")
    assert worst < 1e-6


def _imr_after(mut):
    sim = build(levers=lv(1), state=load_state())
    sim.step()
    mut(sim.health, sim)
    sim.health.rates(sim)
    return float(np.mean(sim.health.F["inf"])), float(np.mean(sim.health.F["adu"]))


def test_more_beds_water_literacy_lower_infant_mortality():
    base = _imr_after(lambda h, s: None)
    assert abs(base[0] - 1.0) < 0.01                                               # one month of completions only
    assert _imr_after(lambda h, s: setattr(h, "B", h.B * 2.0))[0] > 0.93 * base[0]          # beds alone: the staff arm of the Leontief min binds
    def beds_staff(h, s):
        h.B, h.D, h.N = h.B * 2.0, h.D * 2.0, h.N * 2.0
    assert _imr_after(beds_staff)[0] < 0.85 * base[0]
    assert _imr_after(lambda h, s: setattr(h, "water", np.minimum(1.0, h.water * 2.0)))[0] < 0.95 * base[0]
    def lit(h, s):
        e = s.education
        e.LIT = np.minimum(e.n_prev, e.LIT + 0.2 * e.n_prev)
    assert _imr_after(lit)[0] < 0.9 * base[0]


def test_fewer_drugs_and_staff_raise_mortality():
    base = _imr_after(lambda h, s: None)[0]
    assert _imr_after(lambda h, s: setattr(h, "N", h.N * 0.3))[0] > 1.05 * base            # the staff arm binds (Leontief)
    assert _imr_after(lambda h, s: s.state.hist.__setitem__("lic", 0.6))[0] > base


def test_fertility_falls_with_outlay_and_schooling():
    sim = build(levers=lv(1, health__fp_index=(4.0, "1962-01")), state=load_state())
    sim.step()
    sim.step()
    assert float(np.mean(sim.health.f_fert)) < 0.85
    sim2 = build(levers=lv(1), state=load_state())
    sim2.step()
    sim2.education.YR = sim2.education.YR * 1.5
    sim2.health.rates(sim2)
    assert float(np.mean(sim2.health.f_fert)) < 1.0


def test_smallpox_eradication_is_irreversible():
    sim = build(levers=lv(1, health__campaign=({"cholera": 1.0, "smallpox": 200.0, "malaria": 1.0}, "1962-01")), state=load_state())
    for k in sim.health.E:
        sim.health.E[k] = np.where(sim.health.ok, 0.97, sim.health.E[k])             # the campaign has already taken hold (reaching 0.95 from 0.4 takes about 8 years)
    for _ in range(27):
        sim.step()
    assert sim.health.eradicated and sim.health.epi_deaths["smallpox"] == 0.0
    sim.levers.set("health.campaign", {"cholera": 1.0, "smallpox": 1.0, "malaria": 1.0}, sim.state.label)
    sim.step()
    assert sim.health.eradicated


def test_draws_are_keyed_and_only_in_ensembles():
    rate = {"cholera": {"deaths0": 185, "E0": 0.3, "delta": 0.03, "outbreak_rate": 3.0, "outbreak_deaths": 1500},
            "smallpox": {"deaths0": 940, "E0": 0.4, "delta": 0.03, "outbreak_rate": 3.0, "outbreak_deaths": 3000},
            "malaria": {"deaths0": 32, "E0": 0.6, "delta": 0.03, "outbreak_rate": 3.0, "outbreak_deaths": 300}}
    def run(seed, shocks):
        sim = build(levers=lv(1, health__epi=(rate, "1962-01")), state=load_state(), seed=seed, shocks=shocks)
        tr = []
        for _ in range(12):
            sim.step()
            tr.append((sim.health.epi_extra.copy(), len(sim.health.waves)))
        return tr
    a, b, c, p = run(7, True), run(7, True), run(8, True), run(7, False)
    assert all(np.array_equal(x[0], y[0]) and x[1] == y[1] for x, y in zip(a, b))
    assert any(not np.array_equal(x[0], y[0]) for x, y in zip(a, c))
    assert max(x[1] for x in a) > 0 and all(x[1] == 0 for x in p) and all(np.abs(x[0]).max() < 1e-6 for x in p[:1])

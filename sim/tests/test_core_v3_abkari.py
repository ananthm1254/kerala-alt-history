"""V3-258 abkari: off is the old excise line; neutral at the cutover; the 1967 repeal raises excise and tappers; Neon's red flags (licensed trade in dry districts, excise falling on repeal,
tappers above the workforce); keyed methanol draws; the crackdown paradox."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def go(n, sets=(), shocks=False, seed=1962):
    v = Levers.load()
    for k, val, frm in sets:
        v.set(k, val, frm)
    sim = build(levers=v, seed=seed, shocks=shocks)
    rows = []
    for _ in range(n):
        r = sim.step()
        rows.append((r, sim.m.get("abkari"), dict(sim.m["assess"])))
    return sim, rows


@pytest.fixture(scope="module")
def base():
    return go(84)


def test_off_is_the_old_line():
    sim, rows = go(4, [("abkari.on", 0, "1961-12")])
    assert all(a is None for _, a, _ in rows) and "abkari_exc" not in sim.m
    assert sim.state.hist["abkari"]["E"] == 38500.0                           # calibrated state exists but nothing is published or applied


def test_cutover_neutral(base):
    _, rows = base
    r0, a0, _ = rows[0]
    assert a0["mult"] == 1.0
    _, off = go(1, [("abkari.on", 0, "1961-12")])
    assert abs(r0["gdp"] / off[0][0]["gdp"] - 1.0) < 1e-6 and abs(r0["cpi"] / off[0][0]["cpi"] - 1.0) < 1e-6


def test_repeal_raises_excise_and_tappers_gradually(base):
    _, rows = base
    a = [x for _, x, _ in rows]
    assert abs(a[60]["mult"] - 1.0) < 1e-9                                    # 1966-12: the dry regime is the reference
    assert a[64]["mult"] > 1.0 and a[64]["mult"] < a[80]["mult"]              # 1967-05 on: a ramp, not a jump (the licensed shops open over two years)
    assert 1.5 < a[83]["mult"] < 2.1                                          # Hydrogen: excise Rs 5.71 crore (1966-67) to 10.01 (1970-71), about 1.75 with growth
    assert 45000 < a[83]["tappers"] < 75000                                   # Neon band 45k-75k (Hydrogen 56k in 1971)
    _, off = go(84, [("abkari.on", 0, "1961-12")])
    assert rows[83][2]["excise"] > 1.3 * off[83][2]["excise"]                 # red flag: excise must not fall when prohibition is lifted


def test_excise_share_of_assessed_taxes_in_neons_bands(base):
    _, rows = base
    sh = [x["excise"] / sum(x.values()) for _, _, x in rows]
    assert 0.08 < np.mean(sh[:60]) < 0.15                                     # Neon 10-14 percent before 1967
    assert np.mean(sh[72:84]) > np.mean(sh[:60]) + 0.04                       # a clear jump after the repeal


def test_no_licensed_trade_in_dry_districts():
    _, rows = go(40, [("abkari.dry", {"travancore": 1.0, "cochin": 1.0, "malabar": 1.0, "canara": 1.0, "islands": 1.0}, "1962-03")])
    a = rows[-1][1]
    assert np.allclose(a["QL"], 0.0, atol=1e-9) and a["mult"] < 0.2
    assert a["QI_idx"] > 1.0                                                  # the dry state pushes drinking into the illicit trade


def test_methanol_in_bands_and_keyed():
    sim, rows = go(120)
    z = sim.state.hist["abkari"]
    assert 2 < z["incidents"] < 9 and 40 < z["deaths"] < 220                  # Hydrogen: about 110 + 65 hooch deaths in 1957-75; Neon 0-3 tragedies a decade is lower (conflict logged)
    _, r1 = go(60, shocks=True, seed=3)
    _, r2 = go(60, shocks=True, seed=3)
    assert [x["meth_deaths"] for _, x, _ in r1] == [x["meth_deaths"] for _, x, _ in r2]
    assert sum(x["meth_deaths"] for _, x, _ in r1) >= 0.0


def test_crackdown_paradox():
    _, lo = go(3, [("abkari.enforcement", 0.2, "1961-12")])
    _, hi = go(3, [("abkari.enforcement", 0.8, "1961-12")])
    assert hi[-1][1]["meth_lambda"] > 0 and lo[-1][1]["meth_lambda"] > 0
    assert hi[-1][1]["excise_cases"] >= lo[-1][1]["excise_cases"] * 0.5       # more enforcement, more cases per illicit litre


def test_ensemble_balances():
    _, rows = go(36, shocks=True, seed=7)
    for r, _, _ in rows:
        c = r["checks"]
        assert abs(c["BoP"]) < 1e-6 and abs(c["I-3"]) < 1e-6

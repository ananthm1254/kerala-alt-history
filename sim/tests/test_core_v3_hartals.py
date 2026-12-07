"""V3-255 hartals_core (hartals.on): two unrest stocks, lost days combined once, the hurdle premium, entry and exit. Off is the old path."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def lv(_at="1961-12", **kw):
    v = Levers.load()
    for k, val in kw.items():
        v.set(k.replace("__", "."), val, _at)
    return v


def _nofood(v):
    v.set("food.on", 0, "1964-01")                                                       # V3-433: food agitation (from 1964-01) off, for tests that compare runs by prices
    return v


def run(n, levers=None, surge=0.0, seed=7):
    """surge: multiplies the facades' expected protest intensity from month 3 (a hartal wave injected through the core's own input)."""
    sim = build(levers=levers or Levers.load(), seed=seed)
    rows = []
    for i in range(n):
        r = sim.step()
        if surge and i >= 2 and "society_facades" in sim.m:
            sim.m["society_facades"]["exp_protests"] = float(sim.m["society_facades"]["exp_protests"]) * surge
            sim.hartals.after(sim)                                                         # the same month again with the injected intensity
        z = sim.m.get("hartals")
        rows.append({"label": r["label"], "gdp": float(r["gdp"]), "z": None if z is None else {k: (np.copy(v) if isinstance(v, np.ndarray) else v) for k, v in z.items()},
                     "fdi": sim.m.get("fdi"), "chk": r["checks"], "q": np.asarray(sim.m["q"]).copy()})
    return sim, rows


@pytest.fixture(scope="module")
def on():
    return run(36)


@pytest.fixture(scope="module")
def off():
    return run(36, lv(hartals__on=0))


@pytest.fixture(scope="module")
def wave():
    return run(36, surge=60.0)


def test_off_publishes_nothing(off):
    assert all(r["z"] is None for r in off[1])


def test_cutover_is_neutral(on, off):
    assert on[1][0]["gdp"] == pytest.approx(off[1][0]["gdp"], rel=1e-4)
    z = on[1][0]["z"]
    assert float(np.abs(z["lost"]).max()) == 0.0 and z["rho_bar"] == 0.0
    assert z["mil"] == pytest.approx(450.0)


def test_risk_stays_at_its_start_with_baseline_hartal_days(on):
    risk = [r["z"]["risk_rel"] for r in on[1][:12]]
    assert max(abs(x) for x in risk) < 0.01


def test_a_hartal_wave_costs_output_by_sector_vulnerability(wave, on):
    lost = wave[1][-1]["z"]["lost"]
    phi = np.asarray(Levers.load().at("hartals.phi", "1962-06"), float)
    assert lost.max() > 0.01 and lost.max() <= 0.6
    assert lost[9] > lost[0] and lost[7] > lost[4]                                        # trade and factories lose more than rice and fisheries
    assert np.allclose(lost[phi > 0] / phi[phi > 0], (lost[phi > 0] / phi[phi > 0])[0], rtol=1e-9)
    # The loss reaches production (lagged a month). Real output is the measure (A4, 1963 builds): current-price GDP is 1.4-2.5% lower in the first year and
    # then catches up as scarcity raises prices (+0.4% in month 36 on real output 1.4% lower), so the last month's nominal GDP does not show the loss.
    assert wave[1][11]["gdp"] < on[1][11]["gdp"]
    assert wave[1][-1]["q"].sum() < on[1][-1]["q"].sum() * 0.99


def test_wave_raises_risk_premium_and_lowers_fdi(wave, on):
    z = wave[1][-1]["z"]
    assert z["risk_rel"] > 0.05 and z["rho_bar"] > 0.0
    assert wave[1][-1]["fdi"]["pol"] < on[1][-1]["fdi"]["pol"]                            # FDI reads the hartal risk through POL
    assert 0.0 < z["rho"] < float(Levers.load().at("hartals.beta_r", "1962-06"))


def test_footloose_firms_exit_others_stay(wave):
    N = wave[1][-1]["z"]["N"]
    foot = np.asarray(Levers.load().at("hartals.footloose", "1962-06"), float) > 0
    assert (N[~foot] == 1.0).all()
    assert N[foot].min() <= 1.0 and N.min() >= 0.3 and N.max() <= 1.5


def test_ftz_curb_offsets_the_strike_reputation_not_the_risk():
    _, a = run(30, _nofood(lv("1962-02", fdi__ftz=1, fdi__ftz__ucurb=1.0)), surge=60.0)       # food.on (V3-433, 1964-01) off: the test isolates the zone's curb
    z = a[-1]["z"]
    assert z["mil_ftz"] < z["mil"] and z["mil_ftz"] >= 450.0
    _, b = run(30, _nofood(lv("1962-02")), surge=60.0)
    assert z["risk"] == pytest.approx(b[-1]["z"]["risk"], rel=1e-9)                         # the zone's curb does not touch the hartal risk


def test_justice_hooks_are_neutral_when_justice_is_off_and_live_when_on(wave):
    _, rows = run(6, lv(justice__on=0))
    for r in rows:
        assert r["z"]["police_posture"] == 1.0 and r["z"]["emits"] == []              # V3-261: with justice off the hooks emit nothing
    assert all(r["z"]["police_posture"] == 1.0 and r["z"]["emits"] for r in wave[1])   # on, at the default posture: protest days are emitted


def test_lost_days_enter_production_once():
    sim, rows = run(6, lv("1962-02", hartals__phi=[0.5] * 13), surge=300.0)
    q = rows[-1]["q"]
    assert (q[:12] > 0).all() and np.isfinite(q).all()                                          # m_work stays positive: the combined loss is capped at 0.6


def test_ledger_balances(on):
    for r in on[1]:
        assert abs(r["chk"]["BoP"]) < 1e-6 and abs(r["chk"]["I-3"]) < 1e-6

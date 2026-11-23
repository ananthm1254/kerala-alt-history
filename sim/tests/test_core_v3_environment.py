"""V3-260 environment: off is the old path; neutral at the cutover; the default run sits on the record (puncha multiplier exactly 1); the bund lever, colonisation and reservoirs act with the right sign;
Neon's red flags (forest outside [0, F0] or zero, salinity in the monsoon, an exploding sand deficit, puncha at zero)."""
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
        rows.append((r, sim.m.get("environment"), sim.m.get("env_puncha")))
    return sim, rows


@pytest.fixture(scope="module")
def base():
    return go(120)


def test_off_publishes_nothing_and_adds_no_keys():
    sim, rows = go(3, [("env.on", 0, "1961-12")])
    assert all(e is None for _, e, _ in rows)
    assert not any(k in sim.m for k in ("env_puncha", "env_haz", "env_prawn_est"))


def test_cutover_neutral(base):
    _, rows = base
    r0, e0, p0 = rows[0]
    assert e0["flood_mult"] == pytest.approx(1.0, abs=1e-12) and e0["slide_mult"] == pytest.approx(1.0, abs=1e-12) and p0 == 1.0 and e0["prawn_est"] == 1.0
    _, off = go(1, [("env.on", 0, "1961-12")])
    assert abs(r0["gdp"] / off[0][0]["gdp"] - 1.0) < 1e-6 and abs(r0["cpi"] / off[0][0]["cpi"] - 1.0) < 1e-6


def test_default_sits_on_the_record_and_forest_in_bounds(base):
    _, rows = base
    F0 = 10110.0 * np.array([0.06, 0.109, 0.004, 0.235, 0.06, 0.09, 0.122, 0.205, 0.115])
    assert all(p == 1.0 for _, _, p in rows)                                    # the bund lever follows its record: no double count with rice.crop_real
    for _, e, _ in rows:
        f = e["forest_d_km2"]
        assert (f >= 0.0).all() and (f <= F0 + 1e-6).all() and f.sum() > 0.0
        assert abs(e["forest_km2"] - f.sum()) < 1e-6
    fs = [e["forest_share"] for _, e, _ in rows]
    assert 0.25 <= fs[0] <= 0.265 and 0.225 <= rows[-1][1]["forest_share"] <= 0.245      # Neon: 25-26 percent in 1962 to 21-23 percent by 1975; 1971 interpolates Hydrogen tree cover to 23.6 percent
    assert all(a >= b - 1e-12 for a, b in zip(fs, fs[1:])) or fs[-1] < fs[0]


def test_salinity_zero_in_the_monsoon_and_puncha_never_zero(base):
    _, rows = base
    for r, e, _ in rows:
        mo = int(r["label"][5:7])
        if 6 <= mo <= 11:
            assert e["salinity"] == 0.0
        assert 0.0 <= e["salinity"] <= 1.0 and e["puncha_loss"] < 0.5
    apr = {r["label"][:4]: e["puncha_loss"] for r, e, _ in rows if r["label"][5:7] == "04"}
    assert apr["1963"] > 1.2 * apr["1971"]                                              # the bund: 12-25 percent before it, 3-8 percent after (Neon)
    assert 0.10 <= apr["1963"] <= 0.30 and apr["1971"] < 0.15


def test_sand_deficit_does_not_explode(base):
    _, rows = base
    d = [e["sand_deficit_t"] for _, e, _ in rows]
    assert max(d) < float(Levers.load().at("env.sand_dref", "1961-12"))              # Hydrogen: negligible mining 1955-75
    _, big = go(60, [("env.sand_t_year0", 800000.0, "1961-12")])
    assert big[-1][1]["sand_deficit_t"] > rows[59][1]["sand_deficit_t"]
    assert big[-1][1]["flood_mult"] > rows[59][1]["flood_mult"]


def test_hazard_multipliers_rise_with_loss_and_reach_the_hazard_core(base):
    sim, rows = base
    e = rows[-1][1]
    assert 1.0 < e["flood_mult"] < 1.3 and 1.0 < e["slide_mult"] < 1.4
    assert e["slide_d"][3] > e["slide_d"][0] == pytest.approx(1.0, abs=0.05)         # the High Range loses most
    h_on = go(96)[0].m["hazard"]["events"]
    sim_off = go(96, [("env.on", 0, "1961-12")])[0]
    assert float(np.sum(h_on)) >= float(np.sum(sim_off.m["hazard"]["events"])) * 0.999


def test_colonisation_reservoirs_and_guards_move_forest():
    _, a = go(48)
    _, b = go(48, [("env.colonisation_ha_yr", 20000.0, "1962-01")])
    _, c = go(48, [("env.guard_share", 0.004, "1962-01")])
    assert b[-1][1]["forest_km2"] < a[-1][1]["forest_km2"] - 100.0
    assert b[-1][1]["flood_mult"] > a[-1][1]["flood_mult"] and b[-1][1]["slide_mult"] > a[-1][1]["slide_mult"]
    assert c[-1][1]["forest_km2"] > a[-1][1]["forest_km2"]                         # guards stop encroachment and add regrowth
    assert c[-1][1]["capex_lakh"] > 0.0                                            # the budget deviation is posted
    assert a[-1][1]["capex_lakh"] == pytest.approx(0.0, abs=1e-12)


def test_bund_lever_early_and_never(base):
    _, rows = base
    _, early = go(48, [("env.bund", 1.0, "1962-01")])
    _, never = go(96, [("env.bund", 0.0, "1965-06"), ("env.bund", 0.0, "1975-06")])
    def at(rs, lab):
        return next((r, e, p) for r, e, p in rs if r["label"] == lab)
    assert at(early, "1963-04")[2] > 1.0 and at(early, "1963-04")[1]["salinity"] < at(rows, "1963-04")[1]["salinity"]
    assert at(never, "1969-04")[2] < 1.0 and at(never, "1969-04")[2] > 0.5          # no bund: the puncha loses to the salt, never to zero
    assert at(never, "1969-04")[1]["prawn_est"] == 1.0 and at(rows, "1969-04")[1]["prawn_est"] < 1.0


def test_prawn_nursery_reaches_fisheries():
    sa, a = go(72)
    sb, b = go(72, [("env.gamma_p", 0.0, "1961-12")])
    assert sa.m["fisheries"]["X"][2] < sb.m["fisheries"]["X"][2]


def test_ensemble_keyed_and_balanced_with_capex():
    sets = [("env.bund", 1.0, "1962-01"), ("env.guard_share", 0.003, "1962-01")]
    _, r1 = go(24, sets, shocks=True, seed=3)
    _, r2 = go(24, sets, shocks=True, seed=3)
    assert [e["forest_km2"] for _, e, _ in r1] == [e["forest_km2"] for _, e, _ in r2]
    for r, _, _ in r1:
        assert abs(r["checks"]["BoP"]) < 1e-6 and abs(r["checks"]["I-3"]) < 1e-6

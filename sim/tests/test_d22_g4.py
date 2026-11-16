"""D22 G4 (T-0138): household balance sheets, informal credit, kuris, gold and land (shadow)."""
import numpy as np
import pytest

from kerala_sim.world import hh_finance as hf

PAR = hf.load_params()
SHAPE = (5, 3, 5, 6)


def cells(seed=0):
    rng = np.random.default_rng(seed)
    P = rng.uniform(1e4, 2e5, SHAPE)
    P[4] = rng.uniform(1e3, 5e3, SHAPE[1:])                 # the islands are small
    inc = np.array([40, 25, 18, 25, 30, 45.0])               # Rs a head a month, by class
    Y = P * inc[None, None, None, :] / 1e5
    dep = Y * 2.0
    return P, Y, dep


def sheet():
    P, Y, dep = cells()
    return hf.open_sheet(P, Y, PAR, dep, 100.0, 130.0), P


def test_opening_debt_shares_match_aidis_1962():
    sh, _ = sheet()
    tot = sum(v.sum() for v in sh["debt"].values())
    for k, spec in PAR["sources"].items():
        assert sh["debt"][k].sum() / tot == pytest.approx(spec["share"] / sum(s["share"] for s in PAR["sources"].values()), abs=1e-9)


def test_household_claims_sum_to_zero():
    sh, P = sheet()
    sh["debt"]["pawn"] = np.full(SHAPE, 0.01)
    lent = hf.lender_holdings(sh, PAR).sum()
    owed = sum(sh["debt"][k].sum() for k, s in PAR["sources"].items() if s["lender"] != "institution") + sh["debt"]["pawn"].sum()
    assert lent == pytest.approx(owed, rel=1e-12)


def test_distress_order():
    sh, _ = sheet()
    need = np.full(SHAPE, 1e6)                                # far beyond every step
    ds = hf.distress(need, sh, np.full(SHAPE, 0.5), {"own_draw": 0.5, "debt_line": 0.25, "ltv": 0.6})
    a = sh["assets"]
    assert np.allclose(ds["own"], np.minimum(need, 0.5 * a["deposits"]))
    assert np.allclose(ds["formal"], 0.5 * (need - ds["own"]))
    assert np.allclose(ds["pawn"], 0.6 * a["gold"])          # gold is pawned before land is sold
    assert (ds["land_sold"] <= a["land"] + 1e-12).all()
    small = hf.distress(np.full(SHAPE, 1e-4), sh, np.full(SHAPE, 0.5), {"own_draw": 0.5, "debt_line": 0.25, "ltv": 0.6})
    assert small["land_sold"].sum() == 0 and small["pawn"].sum() == 0
    tot = ds["own"] + ds["formal"] + ds["informal"] + ds["pawn"] + ds["land_sold"] + ds["unmet"]
    assert np.allclose(tot, need)


def test_branches_lower_the_moneylender_rate_and_raise_the_bank_share():
    lo, hi = hf.access(np.array([1.0]), 4.0), hf.access(np.array([3.0]), 4.0)
    r_lo = hf.informal_rate(0.04, np.array([0.06]), np.array([0.02]), 0.12 / (1 + 2 * lo))
    r_hi = hf.informal_rate(0.04, np.array([0.06]), np.array([0.02]), 0.12 / (1 + 2 * hi))
    assert r_hi[0] < r_lo[0] and 0.15 <= r_lo[0] <= 0.36
    s = hf.source_split(PAR, hi, np.array([0.4]), lo, np.array([0.4]), 1.0)
    assert s["bank"][0] == pytest.approx(3 * PAR["sources"]["bank"]["share"] / sum(x["share"] for x in PAR["sources"].values()))
    assert s["agri_ml"][0] < PAR["sources"]["agri_ml"]["share"]
    assert sum(v[0] for v in s.values()) == pytest.approx(1.0)


def test_wealth_concentration_in_the_airdis_band():
    sh, _ = sheet()
    a = sh["assets"]
    net = sum(a[k] for k in hf.REAL + hf.FIN) - sum(sh["debt"].values())
    ws = hf.wealth_stats(np.maximum(net, 0), sh["H"], PAR["sigma_w"])
    assert 0.45 <= ws["top10"] <= 0.65 and ws["bottom30"] < 0.06


def test_portfolio_targets_sum_to_one_and_tilt_to_returns():
    rr = {k: 0.0 for k in hf.PORT}
    T0 = hf.portfolio_targets(PAR, rr, 8.0, {})
    T1 = hf.portfolio_targets(PAR, dict(rr, gold=0.10), 8.0, {})
    assert np.allclose(T0.sum(axis=1), 1.0)
    assert (T1[:, hf.PORT.index("gold")] >= T0[:, hf.PORT.index("gold")]).all()


def test_world_publishes_households():
    from kerala_sim import paths
    from kerala_sim.world.modes import Modes
    from kerala_sim.world.registry import load_engines
    from kerala_sim.world.runner import run as wrun
    from kerala_sim.world.state import World
    src = paths.RUNS / "world-1958-01_1958-12-steer-s1958/world_approved"
    if not src.is_dir():
        pytest.skip("approved 1958 world not present")
    eng = [e for e in load_engines(paths.SIM / "params" / "engines.yaml") if e.key != "worldtrade"]
    w = World.load(src, engines=eng, modes=Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml"))
    wrun(w, "1959-01", "1959-12")
    h = w.state["finance"]["households"]
    assert h["informal_claims"]["lent"] == pytest.approx(h["informal_claims"]["owed"], rel=1e-9)
    assert 150 <= h["debt_per_household_rs"] <= 450

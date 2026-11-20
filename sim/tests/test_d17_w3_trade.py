"""D17 W3: trade partners by exact hat algebra: the solver, the 1956 base with India split, the checks (identity, base year, V5) and the shadow engine (V2)."""
from __future__ import annotations

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world import runner as R, steer as S, tradebase as TB, tradepartners as TP
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines import worldtrade as WT

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
HAVE = (paths.RUNS / W1955).is_dir() and STEER.is_file()
HAVE_WORLD = (paths.WORLD_DATA / "world" / "trade_year.csv").is_file()


def toy() -> TP.Base:
    X = np.array([[50.0, 20.0, 10.0], [15.0, 60.0, 15.0], [8.0, 12.0, 40.0]])
    return TP.Base(["A", "B", "C"], X)


def test_identity_no_change_in_gives_no_change_out():
    for deficit in ("fixed", "prop_own"):
        s = TP.solve(toy(), deficit=deficit)
        assert np.allclose(s.w_hat, 1.0) and np.allclose(s.lam_hat, 1.0) and np.allclose(s.X_new, toy().X)


def test_a_productivity_gain_raises_the_country_and_adds_up():
    b = toy()
    A = np.array([1.1, 1.0, 1.0])
    s = TP.solve(b, A_hat=A)
    assert s.residual < 1e-9 and s.w_hat[0] > 1.0 and s.lam_new[0, 1] > b.lam[0, 1]      # A sells more to B and its wage (income) rises
    c = TP.adding_up(b, s)
    assert max(c.values()) < 1e-9
    assert s.w_hat[0] < 1.1 and s.real_hat[0] > 1.0                                      # income rises by less than productivity (terms of trade); real income still rises
    # the trade elasticity governs the size: the bigger it is, the more trade moves for the same cost change
    T = np.ones((3, 3)); T[0, 1] = 1.2
    lo, hi = TP.solve(b, tau_hat=T, theta=4.0), TP.solve(b, tau_hat=T, theta=8.0)
    assert hi.lam_new[0, 1] < lo.lam_new[0, 1] < b.lam[0, 1]


def test_a_known_two_country_case():
    """Two symmetric countries, the first's cost falls 10%: the closed form of the balanced system (chapter eq. 10, 11) for equal sizes and shares is checked
    against the solver by substitution, not by a second solver."""
    b = TP.Base(["A", "B"], np.array([[60.0, 20.0], [20.0, 60.0]]))
    A = np.array([1.1, 1.0])
    s = TP.solve(b, A_hat=A, theta=4.0)
    w = s.w_hat
    c = w / A
    lam = b.lam
    lh = (c[:, None] ** -4.0) / (lam * c[:, None] ** -4.0).sum(axis=0)[None, :]
    lhs = w * b.Y
    rhs = (lam * lh * (w * b.Y)[None, :]).sum(axis=1)
    assert np.allclose(lhs, rhs, atol=1e-9)


@pytest.mark.skipif(not HAVE_WORLD, reason="needs the world record's large tables (KSIM_WORLD_DATA)")
def test_base_year_1956_is_reproduced_and_the_split_gives_back_india():
    b, s, inp, chk = TB.split_base(1956)
    assert b.flags["usd_per_gbp"] == pytest.approx(2.80, abs=0.01)                    # trade_year is in pounds: converted
    assert 8e10 < b.flags["world_exports_usd"] < 1.3e11                               # about $100bn of world exports in 1956 (a sanity band, not a target)
    assert chk["income"] < 1e-9 and chk["spending"] < 1e-9 and chk["sales_abroad"] < 1 and chk["purchases_abroad"] < 1
    # the base-year partner shares: the solver with no change returns the 1956 shares, and the pair KL + INrest sells to each partner what India sold
    sol = TP.solve(s)
    assert np.allclose(sol.lam_new, s.lam, atol=1e-12) and np.allclose(sol.X_new, s.X, rtol=1e-9)
    k = b.names.index("IND")
    ia, ib = s.names.index("KL"), s.names.index("INrest")
    for p in ("GBR", "USA", "JPN"):
        j, js = b.names.index(p), s.names.index(p)
        assert (sol.X_new[ia, js] + sol.X_new[ib, js]) / b.X[k, j] == pytest.approx(1.0, abs=1e-9)
        assert (sol.X_new[js, ia] + sol.X_new[js, ib]) / b.X[j, k] == pytest.approx(1.0, abs=1e-9)
    assert s.flags["split_IND"]["domestic_gap"] == pytest.approx(0.0, abs=1.0) and 0.0 < inp["y_share"] < 0.1


@pytest.mark.skipif(not HAVE_WORLD, reason="needs the world record's large tables (KSIM_WORLD_DATA)")
def test_v5_adding_up_on_the_split_world_with_a_kerala_shock():
    _, s, _, _ = TB.split_base(1956)
    cfg = WT.load_cfg()
    out = WT.run_year(s, 1.05, {**cfg, "border_cost": 0.0})
    assert out["residual"] < 1e-9 and max(out["adding_up"].values()) < 1e-8
    assert out["w_hat_KL"] > 1.0 and out["kerala_exports_change"] > 0                  # more productive: more income, more exported
    identity = WT.run_year(s, 1.0, {**cfg, "border_cost": 0.0})
    assert abs(identity["w_hat_KL"] - 1.0) < 1e-9 and abs(identity["kerala_exports_change"]) < 1e-9
    dear = WT.run_year(s, 1.0, {**cfg, "border_cost": 0.10})
    assert dear["real_KL"] < 1.0 and dear["real_INrest"] < 1.0 and dear["kerala_imports_change"] < 0   # a dearer border with India: both lose real income, Kerala trades less
    hi = WT.run_year(s, 1.05, {**cfg, "theta": 8.0})
    assert hi["w_hat_KL"] != out["w_hat_KL"]                                          # theta matters (A-WD9 range 4 to 8)


def test_kerala_change_reads_the_world_delta_month():
    rec = {"alt": {"gsdp_lakh": 110.0}, "twin": {"gsdp_lakh": 200.0, "deflator_1956": 2.0}}
    assert WT.kerala_change(rec) == pytest.approx(1.10)
    assert WT.kerala_change({"alt": {}, "twin": {}}) is None and WT.kerala_change(None) is None


@pytest.mark.skipif(not (HAVE and HAVE_WORLD), reason="needs the approved 1955 World, the scratch 1956 steering file and the world record")
@pytest.mark.xdist_group("worldtrade")
def test_v2_the_shadow_changes_no_indicator_and_1956_is_untouched():
    from conftest import d17_on
    def arm(off: bool):
        st = S.load_file(STEER)
        st["start_from"] = str(paths.RUNS / W1955)
        w = S.load_world(st, 1956, runs_root=paths.RUNS)
        if off:
            w.modes = w.modes.with_override(["worldtrade"], "1947-", "off")
        recs = {}
        orig = R.step_month

        def step(world, tick, *a, **k):
            rec = orig(world, tick, *a, **k)
            recs[tick.label] = (dict(rec["indicators"]), len(rec["posts"]), rec["by_engine"]["worldtrade"]["mode"], world.shadow.get("worldtrade", {}).get("year"))
            return rec

        R.step_month = step
        try:
            R.run(w, S.first_label(w), "1957-12", canon_source=CanonSource(runs_root=paths.RUNS))
        finally:
            R.step_month = orig
        return recs

    on, off = d17_on("worldtrade", "year", last="1957-12"), arm(True)
    assert on.keys() == off.keys()
    for lab in on:
        assert on[lab][0] == off[lab][0] and on[lab][1] == off[lab][1], lab
        assert off[lab][2] == "off"
    assert all(on[l][2] == "off" and on[l][3] is None for l in on if l < "1957-01")
    assert all(on[l][2] == "shadow" for l in on if l >= "1957-01")
    y = on["1957-12"][3]
    assert y is not None and ("A_KL" in y or "gap" in y)
    if "A_KL" in y:
        assert max(y["adding_up"].values()) < 1e-8 and y["residual"] < 1e-9

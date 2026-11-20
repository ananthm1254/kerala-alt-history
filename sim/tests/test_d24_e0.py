"""D24 E0 (T-0143 P4): the attainment stock's opening and monthly tie to demography."""
import json

import numpy as np
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.education import stock
from kerala_sim.world import crosswalk

W = paths.SIM / "runs" / "world-1958-01_1958-12-steer-s1958" / "world_approved"
CFG = yaml.safe_load((paths.SIM / "params" / "education.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def opened():
    if not (W / "demography" / "demography_N.npz").exists():
        pytest.skip("approved 1958 World not present")
    N = np.load(W / "demography" / "demography_N.npz")["N"]
    rows = json.loads((W / "society" / "society.json").read_text(encoding="utf-8"))["last_rows"]
    sd = crosswalk.slot_division(1959)
    C, _ = stock.opening(N, sd, rows, CFG["opening"], 1959, len(CFG["levels"]))
    return N, rows, sd, C


def test_opening_ties_and_matches_society(opened):
    N, rows, sd, C = opened
    assert np.abs(C.sum(axis=-1) - N).max() < 1e-6
    S = stock.summary(C, sd, CFG["levels"], CFG["years_of_schooling"])
    for r in rows:
        got = S["lit_5plus_div_sex"][r["division"]]
        assert got["male"] == pytest.approx(r["lit_male"], abs=1e-4)
        assert got["female"] == pytest.approx(r["lit_female"], abs=1e-4)


def test_levels_respect_age(opened):
    N, rows, sd, C = opened
    min_age = CFG["opening"]["min_age_level"]
    for lv, a in enumerate(min_age):
        if a > 0:
            assert C[:, :, :a, ..., lv].sum() == 0.0
    tot = C.sum(axis=(0, 1, 3, 4))
    lit = 1 - tot[:, 0] / np.maximum(tot.sum(axis=1), 1e-9)
    assert lit[20] > lit[40] > lit[70]                      # the cohort gradient (A-ED-3)


def test_month_ages_and_rescales(opened):
    N, rows, sd, C = opened
    A = stock.age_month(C)
    assert A.sum() == pytest.approx(C.sum())
    N2 = N * 0.99
    N2[:, :, 0] += 10.0                                     # births
    C2 = stock.rescale(A, N2, sd)
    assert np.abs(C2.sum(axis=-1) - N2).max() < 1e-6
    assert C2[:, :, 0, ..., 1:].sum() == 0.0                # babies hold no schooling


def test_modes_and_levers():
    modes = (paths.SIM / "params" / "world_modes.yaml").read_text(encoding="utf-8")
    assert "engines: [education], mode: shadow" in modes
    lev = yaml.safe_load((paths.SIM / "policy" / "params" / "education.yaml").read_text(encoding="utf-8"))
    assert lev["education.opening.cohort_logit_slope"]["default"] == CFG["opening"]["cohort_logit_slope"]
    assert all(not v["changes"] or (k.endswith(".live_from") and all(str(c.get("by", "")).startswith(("claude (D42", "user 2026-11-20 (1959 pilot")) for c in v["changes"]))
               for k, v in lev.items())          # only the D42 section 8 live dates (user 2026-11-20)


# ---- E1-E2 (T-0143 P5)
from kerala_sim.education import schools


def _setup(opened):
    N, rows, sd, C = opened
    _, ks = stock.opening(N, sd, rows, CFG["opening"], 1959, len(CFG["levels"]))
    K = schools.k_array(ks, sd)
    one = {n: np.ones((len(sd), 2, 5)) for n in CFG["stages"]}
    return C, sd, K, one


def test_june_is_idempotent_and_conserves(opened):
    C, sd, K, one = _setup(opened)
    C1, out1 = schools.june(C, 1960, K, CFG["opening"], 1959, CFG["stages"], one)
    assert C1.sum(axis=-1) == pytest.approx(C.sum(axis=-1))
    assert out1[..., 4].sum() > 0                                  # SSLC passes
    C2, out2 = schools.june(C1, 1960, K, CFG["opening"], 1959, CFG["stages"], one)
    assert out2.sum() < 1e-6 * out1.sum()                          # the top-up does not repeat


def test_rationing_cuts_outturn(opened):
    C, sd, K, one = _setup(opened)
    half = {n: v * 0.5 for n, v in one.items()}
    _, full = schools.june(C, 1962, K, CFG["opening"], 1959, CFG["stages"], one)
    _, cut = schools.june(C, 1962, K, CFG["opening"], 1959, CFG["stages"], half)
    assert cut[..., 4].sum() < full[..., 4].sum()
    E = schools.enrolment(C, 1962, K, CFG["opening"], 1959, CFG["stages"])
    assert E["literate"] > E["upper_primary"] > E["secondary"] > E["degree"] > 0


def test_split_q_chain():
    q = schools.split_q(1945, CFG["opening"])
    assert all(0 < q[s] < 1 for s in range(2, 9))
    assert schools.split_q(1960, CFG["opening"])[4] > q[4]        # A-ED-6: later cohorts go further


# ---- E3 links (T-0143 P6)
from kerala_sim.world.engines import education as edeng


class _FakeWorld:
    def __init__(self, lag):
        self.lag = lag
        self.by_key = {}


def test_edu6_layout(opened):
    N, rows, sd, C = opened
    e = edeng.edu6(C)
    assert e.shape == (80, 21, 2, 5, 6)
    assert np.allclose(e.sum(axis=-1), 1.0)
    assert np.allclose(e[:, 0, ..., 0], 1.0)                     # under-5s hold no schooling


def test_links_off_by_default():
    w = _FakeWorld({"education.stock": {"x": 1}, "education.year": {"enrol_k": {"literate": 1.0}}})
    for name in ("demography_edu", "payroll_driver", "society_literacy"):
        assert not edeng.live(w, name, "1965-01")
        assert edeng.read(w, "~education.stock", "1965-01", name) is None


def test_payroll_driver_is_chained(monkeypatch):
    from kerala_sim.world.engines.payroll import Payroll
    from kerala_sim.world.contract import Tick
    real_par = edeng.par

    def par_live(world, label):
        p = real_par(None, label)
        p = {**p, "links": {**p["links"], "payroll_driver": {**p["links"]["payroll_driver"], "live_from": 1961}}}
        return p
    monkeypatch.setattr(edeng, "par", par_live)
    pr = Payroll.__new__(Payroll)
    pr._edu_cadres = set()
    w = _FakeWorld({"education.year": {"enrol_k": {"literate": 2000.0, "upper_primary": 600.0, "secondary": 300.0, "degree": 15.0}}})
    d1 = pr._enrol_driver(w, Tick(1961, 4), {"school_age": 5.0e6})
    assert d1["school_age"] == pytest.approx(5.0e6)              # no jump at the switch
    w.lag["education.year"]["enrol_k"]["literate"] = 2290.0      # pupils +10% (2900 -> 3190)
    d2 = pr._enrol_driver(w, Tick(1962, 4), {"school_age": 5.0e6})
    assert d2["school_age"] == pytest.approx(5.5e6)
    assert pr._edu_cadres == {"teachers_govt", "teachers_aided"}


# ---- E4 (T-0143 P7)
def _live(monkeypatch, name, year=1961, **kw):
    real_par = edeng.par

    def par_live(world, label):
        p = real_par(None, label)
        return {**p, "links": {**p["links"], name: {**p["links"][name], "live_from": year, **kw}}}
    monkeypatch.setattr(edeng, "par", par_live)


def _wl(lit):
    return {"lit_women_15_49_div_comm": {d: {c: lit for c in stock.COMMUNITIES} | {"_weights": [1, 1, 1, 1, 1]}
                                         for d in ("travancore", "cochin", "malabar", "canara")}}


def test_e4_links_off_by_default():
    w = _FakeWorld({"education.stock": _wl(0.5), "education.year": {"year": 1960}})
    for name in ("fertility", "child_mortality", "graduates_middle"):
        assert not edeng.live(w, name, "1965-01")


def test_fertility_factor_anchored_and_falls(monkeypatch):
    from kerala_sim.world.engines.demography import Demography
    from kerala_sim.world.contract import Tick
    _live(monkeypatch, "fertility")
    dm = Demography.__new__(Demography)
    dm.edu_anchor = {"fertility": {"L": [[50.0] * 3] * 4, "label": "1961-01", "tfr0": [[5.0] * 3] * 4}}
    w = _FakeWorld({"education.stock": _wl(0.5)})
    assert np.allclose(dm._edu_fertility(w, Tick(1961, 1), None), 1.0)       # no jump at the switch
    w.lag["education.stock"] = _wl(0.6)                                       # +10 points
    f = dm._edu_fertility(w, Tick(1962, 1), None)
    assert np.allclose(f, 1.0 + CFG["links"]["fertility"]["tfr_per_point"] * 10 / 5.0)
    assert (f < 1.0).all()


def test_child_mortality_zero_slope_is_inert(monkeypatch):
    from kerala_sim.world.engines.demography import Demography
    from kerala_sim.world.contract import Tick
    _live(monkeypatch, "child_mortality")
    dm = Demography.__new__(Demography)
    dm.edu_anchor = {"child_mortality": {"L": [[50.0] * 3] * 4, "label": "1961-01"}}
    w = _FakeWorld({"education.stock": _wl(0.6)})
    w.get = lambda *a, **k: (_ for _ in ()).throw(KeyError(a[0]))
    assert dm.mort_extra(w, Tick(1962, 1)) is None                            # slope 0 until sourced
    _live(monkeypatch, "child_mortality", slope_per_point=-0.02)
    m = dm.mort_extra(w, Tick(1962, 1))
    assert m[0, 0] == pytest.approx(np.exp(-0.2)) and m[0, 10] == 1.0


def test_graduates_move_into_middle_class(monkeypatch):
    from kerala_sim.world.engines.households import Households
    from kerala_sim.world.contract import Tick
    hh = Households()
    g = np.zeros((5, 3, 5))
    g[0, 1, 0] = 2.0                                                          # 2,000 graduates, Travancore towns, savarna
    w = _FakeWorld({"education.year": {"year": 1961, "graduates_k_div_set_comm": g.tolist()}})
    assert hh._graduates(w, Tick(1962, 1)) is None                            # off by default
    _live(monkeypatch, "graduates_middle")
    assert hh._graduates(w, Tick(1963, 1)) is None                            # stale year
    grads, repl = hh._graduates(w, Tick(1962, 1))
    assert grads[0, 1, 0] == pytest.approx(2000.0) and not repl
    ko = {k: i for i, k in enumerate(hh.cfg["class_order"])}
    hh.cs = np.full((hh.D, hh.U, hh.C, hh.K), 1.0 / hh.K)
    N3 = np.full((hh.D, hh.U, hh.C), 100000.0)
    before = hh.cs[0, 1, 0, ko["middle"]]
    moved = hh._graduates_to_middle(grads, N3, ko, hh.cfg["transitions"])
    assert moved == pytest.approx(2000.0)
    assert hh.cs[0, 1, 0, ko["middle"]] * 1e5 == pytest.approx(before * 1e5 + 2000.0)
    assert np.allclose(hh.cs.sum(axis=-1), 1.0)
    assert hh.cs[1, 1, 0, ko["middle"]] == before                             # other cells untouched

"""D24 E0 (T-0142 P4): the attainment stock's opening and monthly tie to demography."""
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
    assert all(not v["changes"] for v in lev.values())

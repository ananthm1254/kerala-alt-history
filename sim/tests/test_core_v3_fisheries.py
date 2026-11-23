"""V3-259 fisheries: off is the old sector path; neutral at the cutover; Schaefer invariants; the ban, the subsidy and the cold chain act with the right sign; Neon's red flags."""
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
        rows.append((r, sim.m.get("fisheries")))
    return sim, rows


@pytest.fixture(scope="module")
def base():
    return go(96)


def test_off_publishes_nothing():
    sim, rows = go(3, [("fish.on", 0, "1961-12")])
    assert all(f is None for _, f in rows) and "fish_vol" not in sim.m


def test_cutover_neutral(base):
    _, rows = base
    r0, f0 = rows[0]
    assert f0["vol"] == pytest.approx(1.0, abs=1e-9) and f0["export_mult"] == pytest.approx(1.0, abs=1e-9)
    _, off = go(1, [("fish.on", 0, "1961-12")])
    assert abs(r0["gdp"] / off[0][0]["gdp"] - 1.0) < 1e-6 and abs(r0["cpi"] / off[0][0]["cpi"] - 1.0) < 1e-6


def test_red_flags_stocks_exports_and_neutral_reference(base):
    _, rows = base
    for _, f in rows:
        assert (f["X"] >= 0.05 - 1e-12).all() and (f["X"] <= 1.2 + 1e-12).all()
        assert f["prawn_export"] <= f["prawn_catch"] + 1e-9 and f["prawn_export"] <= f["cold"] * 12.0 + 1e-6      # exports within catch and the cold chain
    assert (rows[-1][1]["Xref"] > 0.7).all()                                  # the reference path (cutover fleets x capacity) is not overfished
    tr = [f["V"][2] for _, f in rows]
    assert tr[12] > tr[0] and 300 < tr[84] < 3000                             # Hydrogen: about 680 trawlers in 1968 (the model's 430 is low); Neon 2,000-3,000 by 1975


def test_overfishing_without_a_ban_and_the_ban_helps():
    _, a = go(84)
    _, b = go(84, [("fisheries.ban_days", 92, "1962-01")])
    assert a[-1][1]["X"][2] < 0.6                                              # prawns are fished down as the trawler fleet grows (CPUE falls: Neon)
    assert b[-1][1]["X"][2] > a[-1][1]["X"][2]
    jul = [f for r, f in b if r["label"][5:7] == "07"]
    assert all(f["trawl_catch"] == 0.0 for f in jul)                           # no trawler catch in a full-month ban


def test_subsidy_and_clashes():
    _, a = go(60)
    _, b = go(60, [("fisheries.subsidy_rate", [0.0, 0.0, 0.0], "1961-12")])
    assert b[-1][1]["V"][2] < a[-1][1]["V"][2]
    assert a[-1][1]["clashes"] >= b[-1][1]["clashes"]
    _, c = go(24, [("fish.v0", [21000.0, 170.0, 0.0], "1961-12")])
    assert all(f["clashes"] == 0.0 for _, f in c)                              # no trawlers, no clashes


def test_ensemble_keyed_and_balanced():
    _, r1 = go(36, shocks=True, seed=3)
    _, r2 = go(36, shocks=True, seed=3)
    assert [f["clashes"] for _, f in r1] == [f["clashes"] for _, f in r2]
    for r, _ in r1:
        assert abs(r["checks"]["BoP"]) < 1e-6 and abs(r["checks"]["I-3"]) < 1e-6

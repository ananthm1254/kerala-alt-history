"""V3-247: yearly class mobility in the cells (hh.mobility.on). Off is bit-identical to the commit before (checked by hand in a throwaway worktree, ASSUMPTIONS.md V3-247);
in the tree on and off are compared here."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.state import CLASSES
from kerala_sim.core_v3.tick import build


def run(months, sets=(), **kw):
    lv = Levers.load()
    for name, val in sets:
        lv.set(name, val, "1961-12")
    sim = build(levers=lv, **kw)
    rows = []
    for _ in range(months):
        r = sim.step()
        c = sim.state.cells
        rows.append({"label": sim.state.label, "gdp": r["gdp"], "cpi": r["cpi"], "cover": r["cover"], "checks": r["checks"], "mob": dict(sim.m.get("mobility") or {}),
                     "cls": (c.persons.sum(axis=(0, 1, 2))).copy(), "pop": float(c.persons.sum()), "bands": float(sim.state.pop.n.sum()), "dep": float(c.deposits.sum())})
    return sim, rows


@pytest.fixture(scope="module")
def on():
    return run(50)


@pytest.fixture(scope="module")
def off():
    return run(50, (("hh.mobility.on", 0.0),))


def test_off_freezes_the_class_shares_and_on_moves_them_from_the_second_january(on, off):
    assert all(r["mob"] == {} for r in off[1])
    c0 = off[1][0]["cls"] / off[1][0]["pop"]
    assert np.allclose(off[1][-1]["cls"] / off[1][-1]["pop"], c0, atol=2e-3)                # only births and deaths by cell move the mix a little
    j62 = [r for r in on[1] if r["label"] == "1962-01"][0]
    assert all(v == 0.0 for k, v in j62["mob"].items())                                       # the cutover January has no year of data: neutral
    assert on[1][0]["gdp"] == off[1][0]["gdp"]
    jan = [r for r in on[1] if r["label"][5:7] == "01" and r["label"] > "1962-01"]                  # V3-254: with the payroll core the 1963 January has no climb to the middle class; a later January has
    assert max(r["mob"]["graduates_to_middle"] for r in jan) > 0 and max(r["mob"]["to_middle"] for r in jan) > 0
    mi, la = CLASSES.index("middle"), CLASSES.index("labourer")
    assert on[1][-1]["cls"][mi] / on[1][-1]["pop"] > off[1][-1]["cls"][mi] / off[1][-1]["pop"]


def test_persons_money_and_ledger_conserved(on):
    for r in on[1]:
        assert abs(r["pop"] - r["bands"]) / r["bands"] < 1e-9
        assert all(abs(v) < 1e-6 for v in r["checks"].values() if isinstance(v, float)), r["label"]
    sim = on[0]
    cs = sim.state.cells.cs
    assert np.allclose(cs.sum(axis=-1), 1.0) and cs.min() >= 0.0


def test_graduate_channel_scales_with_persons_per_graduate_and_replace_removes_job_rule():
    _, a = run(14)
    _, b = run(14, (("hh.mobility.persons_per_graduate", 0.0),))
    _, c = run(14, (("hh.mobility.replace_hh9", 1.0),))
    ja, jb, jc = ([r for r in x if r["label"] == "1963-01"][0]["mob"] for x in (a, b, c))
    assert jb["graduates_to_middle"] == 0.0 and ja["graduates_to_middle"] > 0
    assert jc["to_middle"] == 0.0 and jc["graduates_to_middle"] > 0


def test_displaced_workers_fall_to_labourer_and_share_zero_switches_it_off():
    _, a = run(26)
    _, b = run(26, (("hh.mobility.displaced_share", 0.0),))
    ja = [r for r in a if r["label"] == "1963-01"][0]["mob"]
    jb = [r for r in b if r["label"] == "1963-01"][0]["mob"]
    assert ja["displaced_to_labourer"] > 0 and jb["displaced_to_labourer"] == 0.0


def test_shocks_run_keyed():
    _, a = run(14, shocks=True, seed=7)
    _, b = run(14, shocks=True, seed=7)
    assert [r["cls"].tolist() for r in a] == [r["cls"].tolist() for r in b]

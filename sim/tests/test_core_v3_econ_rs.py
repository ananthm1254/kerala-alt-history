"""V3-285: the switch for the Rust engine kerala_econ (econ_rs.on). Off is the default and the legacy engine alone; on adds a shadow tick."""
import pickle

import numpy as np
import sys

import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

pytestmark = pytest.mark.xdist_group("econ_rs")
KEYS = ("gdp", "cpi", "poverty", "cover", "C", "I", "X", "M", "reserves", "deposits", "loans", "revenue", "hh_money", "pop")
MONTHS = 14


def _run(lv, months=MONTHS):
    sim = build(seed=1962, levers=lv)
    return sim, [sim.step() for _ in range(months)]


def test_off_by_default_and_never_imports(monkeypatch):
    monkeypatch.setitem(sys.modules, "kerala_econ", None)       # any import now raises
    lv = Levers.load()
    assert lv.at("econ_rs.on", "1962-01") == 0
    _, rows = _run(lv)
    assert all("econ_rs" not in r for r in rows)


def test_lever_table_without_the_switch_runs_legacy(monkeypatch):
    """Approved pickles made before V3-285 carry a lever table with no econ_rs.on."""
    monkeypatch.setitem(sys.modules, "kerala_econ", None)
    lv = Levers.load()
    del lv.t["econ_rs.on"], lv.t["econ_rs.flows"]
    _, rows = _run(lv, 2)
    assert all("econ_rs" not in r for r in rows)


def test_on_without_the_module_says_how_to_switch_off(monkeypatch):
    monkeypatch.setitem(sys.modules, "kerala_econ", None)
    lv = Levers.load()
    lv.set("econ_rs.on", 1, "1962-01")
    with pytest.raises(RuntimeError, match="econ_rs.on to 0"):
        _run(lv, 1)


def test_on_is_a_shadow_and_can_be_switched_off_again():
    pytest.importorskip("kerala_econ")
    _, off = _run(Levers.load())
    lv = Levers.load()
    lv.set("econ_rs.on", 1, "1962-01")
    lv.set("econ_rs.on", 0, "1963-01")                          # back to the legacy engine alone
    _, on = _run(lv)
    for a, b in zip(off, on):
        for k in KEYS:
            assert a[k] == b[k], (a["label"], k)
    assert [("econ_rs" in r) for r in on] == [True] * 12 + [False] * (MONTHS - 12)
    assert (on[11]["econ_rs"]["year"], on[11]["econ_rs"]["month"]) == (1962, 12)


def test_shadow_survives_a_pickled_run():
    pytest.importorskip("kerala_econ")
    lv = Levers.load()
    lv.set("econ_rs.on", 1, "1962-01")
    sim, _ = _run(lv, 3)
    copy = pickle.loads(pickle.dumps(sim))
    assert sim.step()["econ_rs"] == copy.step()["econ_rs"]


# ---- Milestone 6 (V3-287): econ_rs.mode 0 / 1 / 2 on the full catalogue at the real 1961-12 cutover
import json
import time
from pathlib import Path

import numpy as np

_PYMODULE = Path(__file__).resolve().parents[2] / "rust" / "kerala_econ" / "target" / "pymodule"
if _PYMODULE.is_dir() and str(_PYMODULE) not in sys.path:
    sys.path.append(str(_PYMODULE))                              # the unzipped abi3 wheel (rust/kerala_econ/README.md)
REF = Path(__file__).resolve().parent / "data" / "econ_rs_mode0_ref.json"
REF_KEYS = ("gdp", "cpi", "poverty", "unemployment", "cover", "C", "I", "X", "M", "reserves", "deposits", "loans", "revenue", "hh_money", "pop", "gov_nl", "bank_capital")
FULL = Path(__file__).resolve().parents[2] / "rust" / "kerala_econ" / "config" / "kerala_full"


@pytest.mark.parametrize("name,kw", [("plain", dict(seed=1962)), ("shocks7", dict(seed=7, shocks=True))])
def test_mode0_is_bit_identical_to_the_pre_change_engine(monkeypatch, name, kw):
    """60 months against the records written by the code before V3-287 (tests/data/econ_rs_mode0_ref.json)."""
    monkeypatch.setitem(sys.modules, "kerala_econ", None)
    ref = json.loads(REF.read_text())[name]
    lv = Levers.load()
    assert lv.at("econ_rs.mode", "1962-01") == 0
    sim = build(levers=lv, **kw)
    for i in range(60):
        r = sim.step()
        assert "econ_rs" not in r
        for k in REF_KEYS:
            assert float(r[k]) == ref[i][k], (name, r["label"], k)


def test_mode1_shadow_reads_only_and_reports_parity():
    pytest.importorskip("kerala_econ")
    _, off = _run(Levers.load(), 6)
    lv = Levers.load()
    lv.set("econ_rs.mode", 1, "1962-01")
    _, on = _run(lv, 6)
    for a, b in zip(off, on):
        for k in KEYS:
            assert a[k] == b[k], (a["label"], k)
    p = on[-1]["econ_rs"]["parity"]
    assert set(p["v3"]) == set(p["rs"]) and all(np.isfinite(v) for v in p["rs"].values())
    assert (on[0]["econ_rs"]["year"], on[0]["econ_rs"]["month"]) == (1962, 1)


def test_mode2_live_handshake_24_months_and_resume():
    """Rust of record for the economy; demography, politics, the legislature and the halts run on it; a pickled run resumes bit for bit."""
    pytest.importorskip("kerala_econ")
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
    cpi0 = float(sim.state.sc["cpi0"])
    pop0 = float(sim.state.cells.persons.sum())
    rows = []
    for i in range(24):
        r = sim.step()
        rows.append(r)
        e = r["econ_rs"]
        assert r["cpi"] == pytest.approx(cpi0 * e["cpi"], rel=1e-12)
        assert r["unemployment"] == e["unemp_total"] and r["cover"] == e["reserve_cover_months"] and r["gdp"] == e["nominal_gdp"]
        assert r["halt"] == ("devaluation" if e["halt_flags"]["fx_cover_crisis"] else None)
        assert float(sim.state.sec.output.sum()) == pytest.approx(e["nominal_gdp"], rel=1e-9)
        assert len(sim.state.sc["econ_rs_ledger"]) == 7 and r["approval"] is not None
        assert all(abs(v) < 1e-6 for k, v in r["checks"].items() if k in ("HH-3", "BoP")), r["checks"]
    assert float(sim.state.cells.persons.sum()) > pop0                      # demography ran on
    copy = pickle.loads(pickle.dumps(sim))
    a, b = [sim.step() for _ in range(3)], [copy.step() for _ in range(3)]
    for x, y in zip(a, b):
        assert x["econ_rs"] == y["econ_rs"] and x["approval"] == y["approval"] and x["gdp"] == y["gdp"]


def test_mode2_switches_back_to_the_legacy_engine():
    pytest.importorskip("kerala_econ")
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    lv.set("econ_rs.mode", 0, "1962-04")
    sim = build(seed=1962, levers=lv)
    rows = [sim.step() for _ in range(5)]
    assert ["econ_rs" in r for r in rows] == [True, True, True, False, False]
    assert "v3_scaffold" not in sim.state.sc


def test_run_ensemble_30_seeds_60_months():
    kerala_econ = pytest.importorskip("kerala_econ")
    eng = kerala_econ.Engine.from_config_dir(str(FULL))
    inputs = [eng.opening_input()] * 60
    shocks = "[engine]\nshocks_on = true"
    t0 = time.perf_counter()
    a = kerala_econ.run_ensemble(str(FULL), shocks, inputs, list(range(30)))
    secs = time.perf_counter() - t0
    assert secs < 3.0, secs
    b = kerala_econ.run_ensemble(str(FULL), shocks, inputs, list(range(30)))
    assert a == b                                                            # deterministic
    g = a["real_gdp"]
    assert a["months"] == 60 and len(g["p50"]) == 60
    assert all(lo <= mid <= hi for lo, mid, hi in zip(g["p10"], g["p50"], g["p90"])) and g["p90"][-1] > g["p10"][-1]
    assert set(a) >= {"cpi_yoy", "cover_months", "unemp_total", "unemp_ed", "poverty_headcount", "mean_sol", "fiscal_balance", "public_debt_gdp"}


# ---- Milestone 7: mode 2 feeds the Rust cells' living standard to politics_core and the Rust Treasury to government_core
def _ration_run(hike: bool, months: int = 18):
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    if hike:
        lv.set("ration.price", 1.5 * float(lv.at("ration.price", "1962-06")), "1962-06")
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
    return sim, [sim.step() for _ in range(months)]


def test_mode2_ration_hike_moves_labourers_more_than_business():
    """A 50% rise in the ration issue price reaches the Rust households (lever mirror), lowers the poor cells' living standard
    (cell_dsol) and with it the approval of labourers and workers more than that of business."""
    pytest.importorskip("kerala_econ")
    from kerala_sim.core_v3.state import CLASSES
    sa, a = _ration_run(False)
    sb, b = _ration_run(True)
    assert sb.m.get("econ_rs_cells") is not None and sb.m.get("econ_rs_fiscal") is not None
    assert len(sb.state.hist["fy_rs"]) == 12
    # The hike reaches the Rust month: its CPI moves.
    assert b[-1]["econ_rs"]["cpi"] != a[-1]["econ_rs"]["cpi"]
    k = {c: CLASSES.index(c) for c in ("labourer", "worker", "business")}
    d = {c: float(np.mean([y["approval_class"][i] - x["approval_class"][i] for x, y in zip(a[6:], b[6:])])) for c, i in k.items()}
    poor = 0.5 * (d["labourer"] + d["worker"])
    print("approval change", d)
    assert poor < 0.0, d
    assert poor < d["business"] - 1e-4, d


def test_mode2_licence_squeeze_maps_to_a_halt():
    """Milestone 7.5: the Rust fx_licence_squeeze flag reaches the month record and year.detect_halts as a "licence" halt."""
    pytest.importorskip("kerala_econ")
    from kerala_sim.core_v3 import year
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
    r = sim.step()
    assert sim.m["licence_squeeze"] == r["econ_rs"]["halt_flags"]["fx_licence_squeeze"]
    sim.m["licence_squeeze"], sim.m["licence"] = True, [1.0, 0.4, 0.3, 0.2, 0.0]
    assert "licence" in [k for k, _ in year.detect_halts(sim, {})]
    sim.m["licence_squeeze"] = False
    assert "licence" not in [k for k, _ in year.detect_halts(sim, {})]

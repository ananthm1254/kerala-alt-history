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
    for k in BUILDS_1964_SWITCHES:                                    # V3-433 (food.on reads v3's rice index in mode 0): the 1964 builds are dated from 1964-01, off here
        lv.set(k, 0, "1964-01")
    for k, v in BUILDS_1965_OFF.items():
        lv.set(k, v, "1965-01")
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


# ---- Milestone 9B: econ_rs.mode 2 as the single economic owner (tick.ECON_STEPS retired; econ_rs_bridge lever mirror and domain feeds)
REF9B = Path(__file__).resolve().parent / "data" / "econ_rs_mode0_ref_9b.json"
REF9B_KEYS = REF_KEYS + ("approval", "unrest")
RS_TOL = {"RS-ledger": 1e-9, "RS-HH-3": 1e-9, "RS-rounding": 1e-6, "RS-class": 1e-6}


BUILDS_1962_SWITCHES = ("politics.byelection.on", "politics.rolls.on", "leg.vacancy.on", "leg.senate.renew.on", "leg.const.two_thirds",
                        "politics.reserved.lapse.on", "land.feed.on")

BUILDS_1965_OFF = {"land.hutment.on": 0, "leg.senate.census_split": {}, "localpolls.on": 0,
                   # the 1965 builds (waves 1-4, V3-457 to V3-477), dated from 1965-01: B3 hold, E1 mortality, B2/F1-F6 politics, A1/A2/A3/A5
                   # growth and credit, A9 local bodies, A10 education
                   "levers.hold_unconfirmed_user_decisions": 0, "health.recal_m": 0.74, "health.recal_f": 0.64,
                   "strain.reshuffle_calm": 0, "strain.split_halt_on": 0, "politics.food_distress_w": 0, "localpolls.signal_weight": 0,
                   "politics.unrest_plain_on": 0, "politics.found_party.on": 0, "politics.alliance.on": 0,
                   "credit.cap_strict": 0, "credit.cap_dfi_in": 0, "export.book_d47": 0, "prod.keff_primary": 0.0, "construction.util_ceiling": 0.0,
                   "construction.trade_icor": 0.0, "construction.trade_build_months": 0.0, "construction.overtime_markup": 0.0,
                   "education.unaided.rs_on": 0, "education.u_from_rs": 0, "lb.v2_on": 0}
BUILDS_1964_SWITCHES = ("gov.flag_only", "leg.tax.relative", "leg.act_titles.on", "society.lit.edu_owner", "strain.on", "food.on", "education.heads.on", "education.div_seats.on", "health.recal_on", "bank.fisim_on", "bank.fisim_cost_share", "hh.save_ext_on", "rbk.overheat_rule_on", "fx.absorb_on", "finance.pf_formal")


def _mode2(months=0, at="1962-01", **kw):
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, at)
    sim = build(seed=kw.pop("seed", 1962), levers=lv, politics=True, legislature=True, government=True, **kw)
    return sim, [sim.step() for _ in range(months)]


def _clean(r):
    c = r["checks"]
    assert all(abs(c[k]) <= tol for k, tol in RS_TOL.items()), (r["label"], c)
    assert not c["negative"], r["label"]
    for k in ("gdp", "cpi", "poverty", "unemployment", "cover", "approval", "reserves", "revenue"):
        assert np.isfinite(float(r[k])), (r["label"], k)


@pytest.mark.parametrize("name,kw", [("plain", dict(seed=1962)), ("shocks7", dict(seed=7, shocks=True))])
def test_mode0_bit_identical_60m(monkeypatch, name, kw):
    """Mode 0 with politics, the legislature and government on: 60 months == the pre-9B commit (tests/data/econ_rs_mode0_ref_9b.json,
    written by that commit in a throwaway worktree); the module is never imported."""
    monkeypatch.setitem(sys.modules, "kerala_econ", None)
    ref = json.loads(REF9B.read_text())[name]
    lv = Levers.load()
    for k in BUILDS_1962_SWITCHES:                                    # the 1962 builds (V3-320 to V3-325) change mode 0 by design; each has its own off test
        lv.set(k, 0, "1962-01")
    for k in BUILDS_1964_SWITCHES:                                    # the 1964 builds (V3-395, 397, 410, 411) are dated from 1964-01: off there
        lv.set(k, 0, "1964-01")
    for k, v in BUILDS_1965_OFF.items():                              # the 1965 changes of the 1964 builds (A22 and later), dated 1965-01
        lv.set(k, v, "1965-01")
    sim = build(levers=lv, politics=True, legislature=True, government=True, **kw)
    for i in range(60):
        r = sim.step()
        assert "econ_rs" not in r
        for k in REF9B_KEYS:
            assert (None if r.get(k) is None else float(r[k])) == ref[i][k], (name, r["label"], k)
        assert [float(x) for x in r["approval_class"]] == ref[i]["approval_class"]


def test_mode2_retires_the_legacy_economic_cores(monkeypatch):
    """Not one of tick.ECON_STEPS runs in mode 2: each raises if called; the month still runs and its checks are the Rust invariants."""
    pytest.importorskip("kerala_econ")
    from kerala_sim.core_v3 import tick
    probe, _ = _mode2()
    for name in tick.ECON_STEPS + ("fiscal.plan",):                          # patched on the class, before the Sim binds its order
        obj, meth = name.split(".")
        o = getattr(probe, obj, None)
        if o is not None:
            def boom(self, sim, _n=name):
                raise AssertionError(f"{_n} ran in mode 2")
            monkeypatch.setattr(type(o), meth, boom)
    sim, _ = _mode2()
    rows = [sim.step() for _ in range(3)]
    for r in rows:
        _clean(r)
        assert "HH-3" not in r["checks"] and "BoP" not in r["checks"]


def test_mode2_120_month_live_stability(tmp_path):
    """Ten years in mode 2 with demography, education, health, payroll, politics, elections, the legislature and government on:
    no invariant error, the Rust ledger and HH-3 inside 1e-9 every month, no NaN or Inf, and year.cmd_check clean on the run."""
    pytest.importorskip("kerala_econ")
    from kerala_sim.core_v3 import year
    sim, rows = _mode2(120)
    for r in rows:
        _clean(r)
    assert rows[-1]["label"] == "1971-12"
    assert float(sim.state.cells.persons.sum()) > rows[0]["pop"]                   # demography ran on
    assert sim.m.get("payroll") is not None and sim.m.get("education") is not None and sim.m.get("health") is not None
    assert len(sim.state.hist["mob_emp"]) >= 120                                   # the January mobility's ring, on the Rust month
    months = {r["label"]: {"checks": {k: (float(v) if not isinstance(v, bool) else v) for k, v in r["checks"].items()}, "indicators": {"period": r["label"]}} for r in rows}
    run = tmp_path / "run"
    year.write_run(run, sim, months, {"year": 1971, "last_month": "1971-12"})
    year.save_snapshot(sim, run)
    out, _ = year.cmd_check(run)
    errs = [x for x in out if x[0] == "error"]
    assert not errs, errs
    assert {"ledger-RS-ledger", "ledger-RS-HH-3", "ledger-RS-rounding"} <= {x[1] for x in out}


def test_mode2_parliament_act_and_steer_mirror():
    """An Act raising the sales tax (legislature_core set_param) and a steer opening mfg.path.malaysia (a Rust-only lever, registered on
    first use) reach the Rust engine within a month: its revenue, prices and approval move, and the path's UnlockPath directive is sent."""
    pytest.importorskip("kerala_econ")
    from kerala_sim.core_v3 import steer_v3
    bill = {"id": "sales_1962", "title": "Kerala General Sales Tax (Amendment) Act", "introduce": "1962-01", "controversy": 0.2,
            "effects": [{"type": "set_param", "param": "tax.sales.rate", "value": 0.12}]}
    base, a = _mode2(18)
    sim, _ = _mode2()
    sim.legislature.introduce(bill)
    rows = steer_v3.apply(sim, {"year": 1962, "directives": [{"id": "malaysia", "set_param": "mfg.path.malaysia", "value": 1, "from": "1962-04"}]},
                          path="approved", budget=False)
    assert rows[0]["status"] == "applied", rows
    b = []
    sent = None
    for i in range(18):
        b.append(sim.step())
        if sent is None and any(d.get("kind") == "UnlockPath" for d in sim.m["econ_rs_input"]["directives"]):
            sent = sim.state.label
    assert sent == "1962-04"
    assert "mfg.path.malaysia" in sim.state.sc["rs_unlocked"]
    eff = next(f for r in sim.legislature.register if r["id"] == "sales_1962" for f in r["effects"])
    assert eff["state"] == "applied", eff
    first = next(i for i, r in enumerate(b) if sim.levers.at("tax.sales.rate", r["label"]) == 0.12)
    # Within the first month of the Act: the Rust Treasury collects more, prices rise and approval moves.
    ra, rb = a[first], b[first]
    assert rb["econ_rs"]["fiscal_balance"] > ra["econ_rs"]["fiscal_balance"] + 5.0, (ra["econ_rs"]["fiscal_balance"], rb["econ_rs"]["fiscal_balance"])
    assert rb["econ_rs"]["cpi"] > ra["econ_rs"]["cpi"]
    later = min(first + 2, len(b) - 1)
    assert b[later]["approval"] != a[later]["approval"]
    for r in b:
        _clean(r)


def test_mode2_abkari_prohibition_cuts_rust_revenue():
    """Prohibition everywhere (abkari.dry 1) lowers abkari's excise and with it the Rust Treasury's revenue."""
    pytest.importorskip("kerala_econ")
    _, wet = _mode2(8)
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    lv.set("abkari.dry", {k: 1.0 for k in ("travancore", "cochin", "malabar", "canara", "islands")}, "1962-03")
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
    dry = [sim.step() for _ in range(8)]
    assert sim.m["econ_rs_input"]["abkari_excise_lakh"] < 0.8 * 46.0
    assert dry[-1]["revenue"] < wet[-1]["revenue"] - 5.0, (dry[-1]["revenue"], wet[-1]["revenue"])


def test_mode2_salinity_cuts_rust_paddy(monkeypatch):
    """Kuttanad salinity (environment's puncha multiplier) cuts the Rust paddy recipes' output in the month."""
    pytest.importorskip("kerala_econ")
    from kerala_sim.core_v3.environment_core import EnvironmentCore
    sim_a, _ = _mode2(3)
    orig = EnvironmentCore.step

    def salty(self, sim):
        orig(self, sim)
        sim.m["env_puncha"] = 0.5
    monkeypatch.setattr(EnvironmentCore, "step", salty)
    sim_b, _ = _mode2(3)
    cat = sim_b._econ_rs_cache.cat
    i = cat["recipes"].index("paddy_trad_1961")
    assert ("paddy_trad_1961", 0.5) in [tuple(x) for x in sim_b.m["econ_rs_input"]["recipe_cap_mult"]]
    assert sim_b.m["econ_rs_recipe_output"][i] < 0.6 * sim_a.m["econ_rs_recipe_output"][i]


def test_mode2_multiyear_resume_bit_identical():
    """Pickled at months 24 and 60 (as year.save_snapshot does), each copy continues bit for bit to month 84, across January mobility."""
    pytest.importorskip("kerala_econ")
    sim, rows = _mode2(24)
    snap24 = pickle.dumps(sim, protocol=4)
    rows += [sim.step() for _ in range(36)]
    snap60 = pickle.dumps(sim, protocol=4)
    rows += [sim.step() for _ in range(24)]
    assert rows[-1]["label"] == "1968-12"
    for snap, start in ((snap24, 24), (snap60, 60)):
        copy = pickle.loads(snap)
        assert copy._econ_rs_cache.eng is None                                     # the engine object is not pickled; its bytes are
        for i in range(start, 84):
            r = copy.step()
            assert r["econ_rs"] == rows[i]["econ_rs"], rows[i]["label"]
            assert r["approval"] == rows[i]["approval"] and r["gdp"] == rows[i]["gdp"] and r["checks"] == rows[i]["checks"]


def test_lever_map_names_exist_in_the_engine():
    """Every Rust lever named in econ_rs_bridge.LEVER_MAP exists in kerala_full (families: at least one member), and a moved economic
    lever with no row is reported, not dropped."""
    pytest.importorskip("kerala_econ")
    from kerala_sim.core_v3 import econ_rs_bridge as b
    sim, _ = _mode2(1)
    cat = sim._econ_rs_cache.cat
    rd = cat["lever_defaults"]
    for v3, rs, rule in b.LEVER_MAP:
        if rs.endswith(".*") or rule == "sector":
            pre = rs[:-1] if rs.endswith(".*") else rs + "."
            assert any(k.startswith(pre) for k in rd), rs
        else:
            assert rs in rd, (v3, rs)
    sim.levers.set("budget.real_growth", 0.5, "1962-02")                 # an economic lever with no Rust counterpart
    sim.levers.set("aid.scale", 2.0, "1962-02")
    sim.step()
    assert "budget.real_growth" in sim.state.hist["econ_rs_unmapped"]
    patches = {p["key"]: p["value"] for p in sim.m["econ_rs_input"]["lever_patches"]}
    assert patches["ext_aid.loan_lakh_pa"] == pytest.approx(2.0 * rd["ext_aid.loan_lakh_pa"] / float(sim.levers.at("aid.scale", "1961-12")))


# ---- Milestone 9C: the Treasury alignment (D-171), the four remaining dated levers (D-172) and the militancy and hartal feeds (D-173)
def _mirror_at(sim, label):
    """The lever mirror's patches as they would be at `label` (the month's state otherwise as it stands)."""
    from kerala_sim.core_v3 import econ_rs_bridge as b
    keep = sim.state.label
    sim.state.label = label
    try:
        patches, _, unmapped = b.lever_mirror(sim, sim._econ_rs_cache.cat)
    finally:
        sim.state.label = keep
    return {p["key"]: p["value"] for p in patches}, unmapped


def test_mode2_ration_coverage_oz_and_wheat_mirror():
    """ration.quantity x ration.coverage x ration.oz_day / 6 reach ration.qty_per_ae; the central wheat allotment reaches
    ration.inkind_share (with its aid share); credit.rate_ceiling reaches bank.rate_cap; none of them is reported unmapped."""
    pytest.importorskip("kerala_econ")
    sim, _ = _mode2(1)
    rd = sim._econ_rs_cache.cat["lever_defaults"]
    p62, u62 = _mirror_at(sim, "1962-06")
    assert "ration.qty_per_ae" not in p62 and "ration.inkind_share" not in p62 and "bank.rate_cap" not in p62
    p65, u65 = _mirror_at(sim, "1965-03")                     # universal ration (coverage 1.5), wheat allotment 2.1, ceiling 10%
    assert p65["ration.qty_per_ae"] == pytest.approx(rd["ration.qty_per_ae"] * 1.5)
    assert p65["bank.rate_cap"] == pytest.approx(0.10)
    assert p65["ration.inkind_aid_share"] == pytest.approx(1.0)
    assert 0.0 <= p65["ration.inkind_share"] < 1.0
    p66, _ = _mirror_at(sim, "1966-02")                       # the 4.25 oz cut
    assert p66["ration.qty_per_ae"] == pytest.approx(rd["ration.qty_per_ae"] * 1.5 * 4.25 / 6.0)
    for u in (u62, u65):
        assert not {n for n, _ in u} & {"ration.coverage", "ration.oz_day", "ration.wheat_allot", "credit.rate_ceiling", "credit.proj.share",
                                         "bank.branch_growth", "fdi.lakh_pa"}, u
    # The wheat share follows v3's rule: with the requirement raised and the rice allotment capped, wheat fills part of the gap.
    sim.levers.set("rice.allotment", 0.5, "1965-01")
    p65b, _ = _mirror_at(sim, "1965-03")
    assert p65b["ration.inkind_share"] > 0.0


def test_mode2_strict_zero_unmapped_and_alignment_ten_years():
    """econ_rs.strict 1 on a ten-year neutral mode-2 run: no economic lever goes unmapped (the run would stop), the Rust invariants
    hold every month, and the D-171 alignment keeps the reserve cover from piling up (9B: 25-29 months by year ten)."""
    pytest.importorskip("kerala_econ")
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    lv.set("econ_rs.strict", 1, "1962-01")
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
    rows = [sim.step() for _ in range(120)]
    for r in rows:
        _clean(r)
    assert not sim.state.hist.get("econ_rs_unmapped")
    assert float(np.mean([r["cover"] for r in rows[-12:]])) < 15.0
    lab = sim.m["econ_rs_input"].get("labour") or {}
    assert "union_militancy" in lab and lab["union_militancy"] >= 0.0


def test_mode2_1962_gov_nl_parity_and_mode0_untouched(monkeypatch):
    """The 1962 Treasury: mode 2's mean net lending within 50 lakh a month of v3's (D-171; 9B: +134 against -246), with v3's
    baseline transfers paid through the Rust Treasury. Mode 0 never imports the module."""
    pytest.importorskip("kerala_econ")
    sim2, rows2 = _mode2(12)
    for r in rows2:
        _clean(r)
    assert float(np.mean([float(sim2.m["econ_rs_input"]["gov_transfers"])])) > 50.0
    with monkeypatch.context() as mp:
        mp.setitem(sys.modules, "kerala_econ", None)
        sim0 = build(seed=1962, levers=Levers.load(), politics=True, legislature=True, government=True)
        rows0 = [sim0.step() for _ in range(12)]
    nl0 = float(np.mean([r["gov_nl"] for r in rows0]))
    nl2 = float(np.mean([r["gov_nl"] for r in rows2]))
    assert abs(nl2 - nl0) <= 50.0, (nl0, nl2)


def test_mode2_hartal_losses_reach_the_engine():
    """D-173: hartals_core runs after the Rust month, so mode 2 feeds last month's lost days (9B fed zeros)."""
    pytest.importorskip("kerala_econ")
    sim, _ = _mode2(2)
    z = sim.state.hist.get("hartals")
    assert z is not None
    z["lost"] = np.full(13, 0.05)
    sim.step()
    assert sim.m["econ_rs_input"]["sector_lost_days"] == [0.05] * 13


def test_run_ensemble_multichannel_30_seeds_60_months():
    """Milestone 9D: world prices, monsoon bootstrap, project execution and financial stress together stay inside the time budget and spread."""
    kerala_econ = pytest.importorskip("kerala_econ")
    if not hasattr(kerala_econ, "run_ensemble"):
        pytest.skip("module predates run_ensemble")
    eng = kerala_econ.Engine.from_config_dir(str(FULL))
    inputs = [eng.opening_input()] * 60
    chans = ["world", "monsoon", "project", "finance"]
    kerala_econ.run_ensemble(str(FULL), None, inputs[:2], [1], chans)          # warm the calibration cache
    t0 = time.perf_counter()
    a = kerala_econ.run_ensemble(str(FULL), None, inputs, list(range(30)), chans)
    secs = time.perf_counter() - t0
    assert secs < 3.0, secs
    assert a == kerala_econ.run_ensemble(str(FULL), None, inputs, list(range(30)), chans)
    for k in ("real_gdp", "cpi_yoy", "cover_months", "poverty_headcount"):
        b = a[k]
        assert b["p90"][-1] > b["p10"][-1], k
        assert all(lo <= mid <= hi for lo, mid, hi in zip(b["p10"], b["p50"], b["p90"])), k
    only_world = kerala_econ.run_ensemble(str(FULL), None, inputs, list(range(30)), ["world"])
    spread = lambda r: r["real_gdp"]["p90"][-1] - r["real_gdp"]["p10"][-1]
    assert spread(a) > spread(only_world)                                          # the extra channels add spread
    with pytest.raises(ValueError):
        kerala_econ.run_ensemble(str(FULL), None, inputs[:2], [1], ["tides"])

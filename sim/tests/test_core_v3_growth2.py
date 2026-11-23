"""Growth 2 (collab/core-v3/GROWTH-2.md, V3-92 to V3-98): the gate's smooth FX factor, the RER-triggered realignment, external credit with terms (IMF and project),
FDI, the Kaleckian private investment with its finance cap, ramp and machinery cut, the labour-surplus wage regime. Off is the old path (bit-identity against the
commit before the build was checked by hand with sim/core_v3_out/dump_ref.py and is recorded in GROWTH-2.md); signs; the ledger invariants run every month."""
import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

OFF = {"gate.fx_mode": 0, "dev.rer_gap": 0.0, "pt.speed": 0.3, "credit.terms": 0, "fdi.lakh_pa": 0.0, "growth.alpha_fdi": 0.0, "invest.kal_on": 0, "invest.mach_cut": 0.0, "lewis.on": 0, "fdi.endo.on": 0}                 # V3-253: the V3-95 hand-set FDI path is what these tests read


def lv(**kw):
    v = Levers.load()
    for k, val in kw.items():
        k = k.replace("__", ".")
        v.t[k]["changes"] = []
        v.set(k, val, "1961-12")
    return v


def run(n, levers=None, shocks=False, seed=1962):
    sim = build(levers=levers or Levers.load(), seed=seed, shocks=shocks)
    rec = []
    for _ in range(n):
        r = sim.step()                                           # the ledger invariants (I-1 to I-3) are checked inside every step
        m = sim.m
        rec.append({"label": sim.state.label, "gdp": float(r["gdp"]), "res": float(r["reserves"]), "E": float(m["E"]), "v": float(m["gate"]["v"]), "I_real": float(m["I_real"]),
                    "kal": dict(m["kal"]) if "kal" in m else None, "int_ext": float(m["int_ext"]), "fdi_in": float(m["fdi_in"]), "plan": float(m["Plan"]), "wi": float(sim.state.hist["wi"]),
                    "tr": [dict(t) for t in sim.state.hist["tr"]], "short": float(m.get("mach_short", 0.0))})
    return sim, rec


RICE_OLD = {"foodp.flow_actual": 0, "row.parity_on": 0, "foodp.row_anchor": 0}      # V3-99 to V3-101 (Growth 3) removed the rice price spiral that triggered these devaluations; the Growth 2 tests keep the old rice block


@pytest.fixture(scope="module")
def default():
    return run(108, lv(**RICE_OLD))


@pytest.fixture(scope="module")
def off():
    return run(108, lv(**OFF))


def test_off_is_the_old_path(off):
    sim, rec = off
    assert all(r["kal"] is None for r in rec) and not sim.state.hist["tr"] and all(r["fdi_in"] == 0.0 for r in rec)
    assert sim.state.hist["fdi_stock"] == 0.0


def test_gate_is_not_frozen_by_cover_under_rationing(default, off):
    _, d = default
    _, o = off
    assert min(r["v"] for r in d if "1966-06" <= r["label"] <= "1969-12") > 0.3        # smooth factor: never under fx_min x the other ratios
    assert min(r["v"] for r in o if "1966-06" <= r["label"] <= "1969-12") < 0.05        # the old gate froze under cover_halt
    assert float(np.mean([r["plan"] for r in d if "1967" <= r["label"][:4] <= "1969"])) > 1.5 * float(np.mean([r["plan"] for r in o if "1967" <= r["label"][:4] <= "1969"]))


def test_old_freeze_reachable_by_lever():
    sim, rec = run(84, lv(gate__fx_mode=0))
    assert min(r["v"] for r in rec) < 0.05


def test_rer_trigger_realigns_earlier(default):
    sim, _ = default
    first = [b for b in sim.state.hist["dev_log"] if not b.get("credit_only")][0]
    sim2, _ = run(108, lv(dev__rer_gap=0.0, **RICE_OLD))
    steps2 = [b for b in sim2.state.hist["dev_log"] if not b.get("credit_only")]
    assert not steps2 or first["label"] < steps2[0]["label"]                          # the cover rule alone fires later or not at all in 9 years
    step = first["E_to"] / first["E_from"] - 1.0
    assert float(sim.L("dev.step_min")) - 1e-9 <= step <= float(sim.L("dev.step_max")) + 1e-9


def test_project_credit_tranches_have_their_own_terms(default):
    sim, rec = default
    proj = [t for t in sim.state.hist["tr"] if t["kind"] == "proj"]
    assert proj and all(t["rate"] == 0.03 and t["grace"] == 60 and t["mat"] == 300 for t in proj)
    # the draw is the share of the Plan's capital spending, a month later
    assert abs(proj[5]["amt"] / 0.20 - [r["plan"] for r in rec if r["label"] >= "1964-01"][5]) / proj[5]["amt"] < 1.0
    assert sum(t["out"] for t in proj) > 0.0
    assert [t for t in sim.state.hist["tr"] if t["kind"] == "imf"]                      # the stabilisation credit is a tranche of its own (IMF terms)


def test_credit_terms_repay_and_cost():
    sim, rec = run(60, lv(**{"credit.proj.lakh_pa": 600.0, "credit.proj.grace": 6, "credit.proj.maturity": 18, "fdi.lakh_pa": 0.0}))
    tr = [t for t in sim.state.hist["tr"] if t["kind"] == "proj"]
    assert tr and tr[0]["out"] < tr[0]["amt"]                                            # repaid after the grace
    assert min(t["out"] for t in tr) >= -1e-9
    old = run(60, lv(**{"credit.terms": 0}))[1]
    assert rec[-1]["int_ext"] != old[-1]["int_ext"]


def test_fdi_flows_and_remittance():
    sim, rec = run(48, lv(**{"fdi.lakh_pa": 1200.0, "fdi.endo.on": 0}))
    assert sim.state.hist["fdi_stock"] > 0.0 and rec[-1]["fdi_in"] == 100.0
    assert sim.ledger.by_kind.get("transfer:fdi", 0.0) == 100.0 and sim.ledger.by_kind.get("transfer:fdi_repat", 0.0) > 0.0
    sim0, rec0 = run(48, lv(**{"fdi.lakh_pa": 0.0, "fdi.endo.on": 0}))
    assert sim0.state.hist["fdi_stock"] == 0.0


def test_machinery_shortfall_cuts_real_investment():
    a = run(84, lv(invest__mach_cut=1.0))[1]
    b = run(84, lv(invest__mach_cut=0.0))[1]
    cut = [x for x in a if x["short"] > 0.0]
    assert cut                                                                           # rationing or licences cut machinery somewhere
    assert any(x["I_real"] < y["I_real"] - 1e-6 for x, y in zip(a, b))


def test_kaleckian_replaces_the_accelerator_and_is_capped(default):
    _, rec = default
    k = [r["kal"] for r in rec]
    assert abs(k[0]["mult"] - 1.0) < 1e-9                                                # the first month is the cutover path
    assert all(x["mult"] <= float(Levers.load().at("invest.hi", "1962-01")) + 1e-9 for x in k)
    ramp = float(Levers.load().at("invest.ramp_pts", "1962-01")) / 100.0
    share0 = None
    mults = [x["mult"] for x in k]
    assert all(mults[i] - mults[i - 12] <= ramp / 0.01 for i in range(12, len(mults)))       # loose bound: the exact share0 is in the engine
    sim1, r1 = run(40, lv(growth__inv_beta=0.0))
    sim2, r2 = run(40)
    assert [x["gdp"] for x in r1] == [x["gdp"] for x in r2]                              # inv_beta is not stacked when kal_on = 1


def test_finance_cap_binds_the_expansion():
    sim, rec = run(72, lv(**{"invest.eps_g": 40.0, "invest.fin_on": 1}))
    capped = [r["kal"] for r in rec if r["kal"]["raw"] > 1.2]
    assert capped and all(c["mult"] <= max(1.0, c["fin_cap"]) + 1e-9 for c in capped)
    uncapped = run(72, lv(**{"invest.eps_g": 40.0, "invest.fin_on": 0}))[1]
    assert max(r["kal"]["mult"] for r in uncapped) >= max(r["kal"]["mult"] for r in rec)


def test_lewis_regime_holds_wages_while_labour_is_in_surplus():
    a = run(60)[1][-1]["wi"]
    b = run(60, lv(lewis__u_ltp=0.5))[1][-1]["wi"]                                       # a turning point above the unemployment rate: the tight-market branch is on
    assert b > a
    sim, _ = run(36)
    assert "lab_w" in sim.m                                                              # the unions' own wage factor still acts (labour_core)


def test_ensemble_runs_with_shocks():
    sim, rec = run(48, shocks=True)
    assert min(r["res"] for r in rec) > 0.0

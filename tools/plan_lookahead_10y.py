"""Ten-year look-ahead of the Third Plan's size from the approved 1962 state (Core v3 with the Rust engine, mode 2).

Usage (from sim/, PYTHONPATH=.):  python ../tools/plan_lookahead_10y.py VARIANT OUT.json [YEARS]
Variants: size1, size2, size3, size4 (plan.next.size from 1963-08), struct2 (size 2 plus the structural levers the bridge can
reach today: the free-trade zone, the tax holiday, a development bank and the Malaysia-type export path from 1964-01).
Each variant is one possible future with shocks off and normal rain; it writes nothing into the runs folder.
"""
import json
import pickle
import sys
import time
from pathlib import Path

import kerala_sim.core_v3.year as Y                     # puts the Rust module on the path
import kerala_sim.core_v3.econ_rs_core as E
from kerala_sim.core_v3 import econ_rs_bridge as B

CAP_SHARE = {"rs:construction.plan_capital_share": [("1963-08", 0.7)], "rs:soe.auto_infra_on": [("1963-08", 1.0)]}
FACTORIES = {"soe.capex_inject.kseb_power": [("1963-08", 40.0), ("1968-08", 0.0)],
             "soe.capex_inject.alupuram_smelter": [("1963-08", 15.0), ("1968-08", 0.0)],
             "soe.capex_inject.modern_mfg_pool": [("1963-08", 40.0), ("1968-08", 0.0)],
             "soe.capex_inject.cochin_port_trust": [("1963-08", 10.0), ("1968-08", 0.0)],
             **{f"mfg.avail.{r}": [("1964-01", 1.0)] for r in ("fact_fertiliser_chem", "rubber_tyre_plant", "travancore_tio2_plant",
                "walayar_cement_kiln", "coir_defibering_power", "cashew_steam_drum", "telk_transformers", "metal_fab_workshop")}}
TFP = {"rs:prod.tfp.mfg": [("1965-01", 1.05), ("1967-01", 1.10), ("1969-01", 1.15), ("1971-01", 1.20)],
       "rs:prod.tfp.utilities": [("1965-01", 1.05), ("1967-01", 1.10), ("1969-01", 1.15), ("1971-01", 1.20)],
       "rs:prod.tfp.agri": [("1965-01", 1.025), ("1967-01", 1.05), ("1969-01", 1.075), ("1971-01", 1.10)],
       "rs:prod.tfp.services": [("1965-01", 1.025), ("1967-01", 1.05), ("1969-01", 1.075), ("1971-01", 1.10)]}
RS_BASE = {"construction.plan_capital_share": -1.0, "soe.auto_infra_on": 0.0}

VARIANTS = {
    "size1": {"plan.next.size": 1.0},
    "size1.5": {"plan.next.size": 1.5},
    "size2": {"plan.next.size": 2.0},
    "size3": {"plan.next.size": 3.0},
    "size4": {"plan.next.size": 4.0},
    "size2_aid2": {"plan.next.size": 2.0, "aid_mult": 2.0},
    "size2_aid3": {"plan.next.size": 2.0, "aid_mult": 3.0},
    "size3_aid4": {"plan.next.size": 3.0, "aid_mult": 4.0},
    # Capacity probes (2026-12-06, placeholders, not designs): "rs:<Rust lever>" is a dated schedule [(from, value), ...] sent straight to
    # the Rust engine through a temporary LEVER_MAP row; "soe.capex_inject.<company>" puts Rs lakh a month of public capital into a company.
    "cap_share": {"plan.next.size": 1.0, **CAP_SHARE},
    "factories": {"plan.next.size": 1.0, **FACTORIES},
    "tfp": {"plan.next.size": 1.0, **TFP},
    "all_1.0": {"plan.next.size": 1.0, **CAP_SHARE, **FACTORIES, **TFP},
    "all_1.5_aid2": {"plan.next.size": 1.5, "aid_mult": 2.0, **CAP_SHARE, **FACTORIES, **TFP},
    # 1963 builds W2 tests (design 6.2): T2 a financed Plan, T3 a monetised one. Dated from 1963-08.
    "t2": {"plan.target_gdp_share": 0.09, "tax.sales.rate": "+0.02", "aid_mult": 2.0, "finance.pf_rate": 0.14},
    "t3": {"plan.target_gdp_share": 0.09, "plan.monetise_cap_gdp": 0.04},
    "size4_imf": {"plan.next.size": 4.0, "bop.imf_standby.on": 1.0},
    "size4_cons": {"plan.next.size": 4.0, "bop.consortium.on": 1.0},
    "struct2": {"plan.next.size": 2.0, "fdi.ftz": 1.0, "fdi.tax_holiday": 1.0, "credit.dfi.lakh_pa": "+300", "mfg.path.malaysia": 1.0},
}

KEYS = ("nominal_gdp", "real_gdp", "export_value", "import_value", "fiscal_revenue", "fiscal_expenditure", "fiscal_balance",
        "plan_purchases", "public_debt", "ext_debt", "fdi_disbursed", "investment", "plan_project_grants", "plan_effective", "plan_rho_fin",
        "plan_mw_added", "plan_irrigated_ha_added", "plan_road_km_added", "plan_port_kt_added", "plan_school_seats_added",
        "plan_hospital_beds_added", "plan_commissioned_real", "pf_fund", "monetised_this_month", "bop_imf_drawn")


def main(variant, out, years=10):
    pkl = Path("runs/v3-approved/1962-12/sim.pkl")
    sim = pickle.loads(pkl.read_bytes())
    Y.sync_levers(sim)                                    # levers added to the yaml after the approved state was pickled (1963 builds)
    for name, v in VARIANTS[variant].items():
        if name == "aid_mult":                    # Western project credit: aid.scale times v from 1963-08, its later dated steps kept
            a = sim.levers.t["aid.scale"]
            a["changes"] = [{"from": "1963-08", "value": float(sim.L("aid.scale", "1963-07")) * v}] +                 [{**c, "value": float(c["value"]) * v} for c in a["changes"] if c["from"] > "1963-08"]
            continue
        if name.startswith("rs:"):
            rs = name[3:]
            B.LEVER_MAP.append((f"rs.{rs}", rs, "set"))
            sim.levers.t[f"rs.{rs}"] = {"value": RS_BASE.get(rs, 1.0), "changes": [{"from": f, "value": x} for f, x in v],
                                        "note": "probe only"}
            continue
        if name not in sim.levers.t:
            B.ensure_lever(sim.levers, name)
        if isinstance(v, list):
            for f, x in v:
                sim.levers.set(name, x, f)
            continue
        frm = "1964-01" if name.startswith("mfg.") else ("1963-08" if name.startswith(("plan.", "finance.pf", "tax.")) else "1963-01")
        if isinstance(v, str):
            v = float(sim.L(name, "1962-12") or 0.0) + float(v)
        sim.levers.set(name, v, frm)
    cap = []
    orig = E._write

    def w(s, eng, o):
        cap.append({k: (float(o[k]) if k in o and o[k] is not None and not hasattr(o[k], "__len__") else None) for k in KEYS}
                   | {"sector_real": [float(x) for x in o.get("sector_output_real", [])]})
        return orig(s, eng, o)
    E._write = w
    rows, t0 = [], time.time()
    for i in range(12 * years):
        r = sim.step()
        m = sim.m
        ex = (m.get("annual_rs") or {})
        rows.append({"label": sim.state.label, "gdp": r.get("gdp"), "cpi": r.get("cpi"), "unemp": r.get("unemployment"),
                     "poverty": r.get("poverty"), "cover": r.get("cover"), "loans": r.get("loans"),
                     "pop": r.get("pop"), "approval": r.get("approval"), "real_gdp_idx": ex.get("real_gdp_index"),
                     "gini": ex.get("gini_between_cells"), "ca": ex.get("current_account_lakh"), **cap[-1]})
        if i % 12 == 11:
            print(variant, sim.state.label, f"{time.time() - t0:.0f}s", flush=True)
            Path(out).write_text(json.dumps(rows))
    Path(out).write_text(json.dumps(rows))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10)

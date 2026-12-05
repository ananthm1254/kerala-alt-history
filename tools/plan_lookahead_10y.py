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

VARIANTS = {
    "size1": {"plan.next.size": 1.0},
    "size1.5": {"plan.next.size": 1.5},
    "size2": {"plan.next.size": 2.0},
    "size3": {"plan.next.size": 3.0},
    "size4": {"plan.next.size": 4.0},
    "size2_aid2": {"plan.next.size": 2.0, "aid_mult": 2.0},
    "size2_aid3": {"plan.next.size": 2.0, "aid_mult": 3.0},
    "size3_aid4": {"plan.next.size": 3.0, "aid_mult": 4.0},
    "struct2": {"plan.next.size": 2.0, "fdi.ftz": 1.0, "fdi.tax_holiday": 1.0, "credit.dfi.lakh_pa": "+300", "mfg.path.malaysia": 1.0},
}

KEYS = ("nominal_gdp", "real_gdp", "export_value", "import_value", "fiscal_revenue", "fiscal_expenditure", "fiscal_balance",
        "plan_purchases", "public_debt", "ext_debt", "fdi_disbursed", "investment")


def main(variant, out, years=10):
    pkl = Path("runs/v3-approved/1962-12/sim.pkl")
    sim = pickle.loads(pkl.read_bytes())
    for name, v in VARIANTS[variant].items():
        if name == "aid_mult":                    # Western project credit: aid.scale times v from 1963-08, its later dated steps kept
            a = sim.levers.t["aid.scale"]
            a["changes"] = [{"from": "1963-08", "value": float(sim.L("aid.scale", "1963-07")) * v}] +                 [{**c, "value": float(c["value"]) * v} for c in a["changes"] if c["from"] > "1963-08"]
            continue
        if name not in sim.levers.t:
            B.ensure_lever(sim.levers, name)
        frm = "1964-01" if name.startswith("mfg.") else ("1963-08" if name.startswith("plan.next") else "1963-01")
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

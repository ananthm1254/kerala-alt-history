"""Backtest: fiscal engine against real Travancore gross revenue (Nagam Aiya 1906, vol III).

Inputs: Travancore population from the demography engine (back-projected from the 1875 census with
the calibrated parameters, so it is consistent with the engine; the 1816-54 counts are undercounts),
Allen-Studer Southern India CPI.
Steps:
  1. Calibrate rho (real revenue per head) on 1809-1855 (6 points).
  2. Without any reform, predict 1875 and 1903  -> shows the real reform gap.
  3. Measure the Madhava Rao reform step (1858-72, a real event) from the 1875 point only.
  4. Test on 1903 (held out). Acceptance: |error| <= 15% (revenue figures are rounded, CPI is
     regional).
1875 and 1903 'six heads' figures are converted to totals with the 1903 ratio (6 heads / total =
0.749), an assumption stated in the output.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import bt_demography as btd  # noqa: E402

from kerala_sim import data  # noqa: E402
from kerala_sim.engines import demography as dm  # noqa: E402
from kerala_sim.engines import economy as ec  # noqa: E402


def travancore_pop(params: dm.DemogParams, v: dict) -> pd.Series:
    """Population 1800-1941 consistent with the engine: back-project from 1875 census, then use
    real censuses from 1875 on (log-interpolated)."""
    c = data.census("travancore", "medium")
    p1875 = float(c[c.year == 1875].total.iloc[0])
    shocks = btd.real_shocks(v["e_famine"], v["e_flu"], v["k_flu"])
    years = range(1800, 1942)
    out = {}
    for y in years:
        if y < 1875:
            out[y] = dm.back_project(p1875, 1875, y, 1.0, params, shocks, "travancore")
        else:
            out[y] = float(data.interpolate_census("travancore", [y])[0])
    return pd.Series(out)


def run():
    d = btd.run()
    pop = travancore_pop(d["p"], d["v"])
    rev = data.manual("travancore_revenue")
    ratio = 7641450 / 10201853
    rows = []
    for _, r in rev.iterrows():
        total = r.gross_revenue_rs / ratio if r.kind == "six_heads" else r.gross_revenue_rs
        if r.kind == "six_heads" and r.year == 1903:
            continue                                   # the 1903 gross figure is used directly
        if r.year > 1941:
            continue
        rows.append({"year": int(r.year), "real_rs": total, "kind": r.kind, "quality": r.quality,
                     "pop": pop[int(r.year)], "cpi_rel": ec.cpi_rel(int(r.year))})
    t = pd.DataFrame(rows)
    t["real_per_head_1810rs"] = t.real_rs / t["pop"] / t.cpi_rel
    fit = t[t.year <= 1855]
    rho = float(np.exp(np.log(fit.real_per_head_1810rs).mean()))
    p = ec.FiscalParams(rho=rho)
    t["model_no_reform"] = [ec.revenue(r["pop"], r.year, p) for _, r in t.iterrows()]
    step = float(t[t.year == 1875].real_rs.iloc[0] / t[t.year == 1875].model_no_reform.iloc[0])
    reform = [{"id": "madhava-rao-reforms", "years": {"from": 1865, "to": 2000}, "engine": "fiscal",
               "target": "rho_mult", "value": step, "kind": "real",
               "reason": "T. Madhava Rao's revenue reforms 1858-72; step measured from 1875 figure"}]
    t["model"] = [ec.revenue(r["pop"], r.year, p, shocks=reform) for _, r in t.iterrows()]
    t["error_pct"] = 100 * (t.model / t.real_rs - 1)
    t["set"] = np.where(t.year <= 1855, "fit", np.where(t.year == 1875, "reform step", "HOLDOUT"))
    hold = t[t.set == "HOLDOUT"]
    h1903 = hold[hold.year == 1903]
    verdict = "PASS" if (h1903.error_pct.abs() <= 15).all() else "FAIL"
    show = t[["year", "kind", "quality", "pop", "cpi_rel", "real_rs", "model_no_reform", "model", "error_pct", "set"]]
    show = show.assign(pop=show["pop"].round(-3), real_rs=show.real_rs.round(-3),
                       model_no_reform=show.model_no_reform.round(-3), model=show.model.round(-3)).round(3)
    return {"rho_1810rs_per_head": round(rho, 3), "reform_step": round(step, 3), "table": show,
            "verdict": verdict, "six_heads_ratio": round(ratio, 3),
            "fit_cv_pct": round(100 * fit.real_per_head_1810rs.std() / fit.real_per_head_1810rs.mean(), 1)}


if __name__ == "__main__":
    o = run()
    print("rho", o["rho_1810rs_per_head"], "reform step", o["reform_step"], "fit CV%", o["fit_cv_pct"])
    print(o["table"].to_string()); print(o["verdict"])

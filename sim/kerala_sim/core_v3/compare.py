"""Stage 4: yearly comparison of the v3 run with the legacy baseline (core_v3_out/v3trial-legacy.json) and the timing of both (cProfile, one process).
Run from sim/: python -m kerala_sim.core_v3.compare  -> prints the tables and writes core_v3_out/compare.json."""
from __future__ import annotations

import cProfile
import io
import json
import pstats
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "core_v3_out"
YEARS = (1962, 1963, 1964, 1965, 1966)


def v3_run(politics: bool = True, profile: bool = True, **kw):
    from .tick import build
    sim = build(politics=politics, **kw)
    pr = cProfile.Profile() if profile else None
    t = time.time()
    if pr:
        pr.enable()
    h = sim.run(60)
    if pr:
        pr.disable()
    dt = time.time() - t
    prof = ""
    if pr:
        s = io.StringIO()
        pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(12)
        prof = s.getvalue()
    return sim, h, dt, prof


def v3_table(h: list) -> dict:
    t = {}
    q_prev = None
    for y in YEARS:
        seg = [r for r in h if r["label"].startswith(str(y))]
        gdp = sum(r["gdp"] for r in seg) / 100.0
        t[y] = {"gdp_crore": gdp, "cpi": float(np.mean([r["cpi"] for r in seg])), "cpi_dec": seg[-1]["cpi"],
                "unemployment": 100 * float(np.mean([r["unemployment"] for r in seg])), "poverty": 100 * float(np.mean([r["poverty"] for r in seg])),
                "cover_dec": seg[-1]["cover"], "cover12_dec": seg[-1]["cover12"], "reserves_dec": seg[-1]["reserves"], "revenue_lakh": sum(r["revenue"] - r["ration_sales"] for r in seg), "ration_subsidy": sum(r["ration_subsidy"] for r in seg) / 12.0,
                "loans_dec": seg[-1]["loans"], "deposits_dec": seg[-1]["deposits"], "notes_dec": seg[-1]["notes"],
                "approval": 100 * float(np.mean([r["approval"] for r in seg])) if seg[0].get("approval") is not None else None,
                "gov_nl": float(np.mean([r["gov_nl"] for r in seg])), "hh_money": seg[-1]["hh_money"]}
    return t


def legacy_table(path: Path = OUT / "v3trial-legacy.json") -> dict:
    d = json.load(open(path))
    m = d["months"]
    t = {}
    for y in YEARS:
        ks = sorted(k for k in m if k.startswith(str(y)))
        f = lambda key: [m[k][key] for k in ks if m[k].get(key) not in (None, "")]
        ey = d["years"][str(y)]["econ.year"]
        t[y] = {"gdp_crore": ey["gdp_crore"], "real_growth_pct": ey["real_growth_pct"], "cpi": float(np.mean(f("cpi_1939_100"))), "cpi_dec": m[ks[-1]]["cpi_1939_100"],
                "unemployment": float(np.mean(f("labour_unemployment_pct"))), "poverty": float(np.mean(f("hh_poverty_pct"))), "cover_dec": m[ks[-1]]["rbk_cover_months"],
                "reserves_dec": m[ks[-1]]["ledger_rbk_reserves_lakh"], "revenue_gdp_pct": ey["revenue_gdp_pct"], "revenue_lakh": ey["revenue_gdp_pct"] / 100.0 * ey["gdp_crore"] * 100.0,
                "loans_dec": m[ks[-1]]["bank_loans_lakh"], "approval": float(np.mean(f("govt_approval_pct"))), "gov_nl": float(np.mean(f("ledger_gov_net_lending_lakh"))),
                "notes_dec": m[ks[-1]]["rbk_notes_crore"] * 100.0, "hh_money": m[ks[-1]]["hh_money_lakh"], "debt_gdp_pct": ey["debt_gdp_pct"], "overall_gdp_pct": ey["overall_gdp_pct"],
                "cpi_yoy_dec": m[ks[-1]].get("cpi_yoy")}
    q = {k: {x: m[k].get(x) for x in ("cpi_1939_100", "hh_poverty_pct", "labour_unemployment_pct", "rbk_cover_months", "ledger_rbk_reserves_lakh", "econ_m_output_value_lakh", "govt_approval_pct")}
         for k in sorted(m)[:6]}
    return {"years": t, "first_months": q, "timing": d["timing"], "total_seconds": d.get("total_seconds")}


def main() -> None:
    sim, h, dt, prof = v3_run()
    lg = legacy_table()
    res = {"v3": v3_table(h), "legacy": lg, "v3_seconds_60_months": dt, "v3_profile": prof,
           "v3_first_months": [{k: r[k] for k in ("label", "gdp", "cpi", "poverty", "unemployment", "cover", "cover12", "reserves", "approval")} for r in h[:6]]}
    (OUT / "compare.json").write_text(json.dumps(res, default=float, indent=1), encoding="utf-8")
    sim2, h2, dt2, _ = v3_run(politics=False, profile=False)
    res["v3_seconds_60_months_no_politics"] = dt2
    (OUT / "compare.json").write_text(json.dumps(res, default=float, indent=1), encoding="utf-8")
    print("v3 60 months with politics, cProfile:", round(dt, 2), "s; without politics, no profile:", round(dt2, 3), "s; legacy total", lg["total_seconds"], "s", lg["timing"])
    for y in YEARS:
        print(y, "v3", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in res["v3"][y].items()})
        print(y, "LG", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in lg["years"][y].items()})


if __name__ == "__main__":
    main()

"""The rerun of 1961 on core v3 (BRIEF section 13; V3-76): cut 1960-12, the approved 1961 steer on the recommended path (steer_v3), all v3 cores on.
Variants: round-3 cores on (labour, diffusion, statecap, culture; crop on) and off; an ensemble (shocks on) for the election's seat spread.
Run from sim/: python -m kerala_sim.core_v3.rerun_1961 [n_seeds]  -> core_v3_out/rerun_1961.json (and prints the annual tables)."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

from .cuts import OUT, RUNS
from .export import MAIN_RUNS, _flows_1961
from . import steer_v3
from .tick import Sim, load_state
from .levers import Levers

CUT, SEED = "1960-12", 1961
ROUND3 = ("labour.on", "diffusion.on", "statecap.on", "culture.on")
REV = ("tax:indirect|", "tax:state_enterprises|", "tax:direct|", "tax:export_duty|")
SPEND = ("wage:public|", "transfer:other|", "transfer:fund_release|", "gov_purchase", "investment:treasury|", "services:foreign|")
RATION_COST = ("trade:ration_procurement|", "import|gov|")


def make(round3: bool = True, seed: int = SEED, shocks: bool = False, path: str = "recommended", budget: bool = True):
    st = load_state(CUT).copy()
    lv = Levers.load()
    from .cuts import apply_overlay
    apply_overlay(lv, st)
    for k in ROUND3:
        lv.set(k, 1 if round3 else 0, CUT)
    lv.set("crop.on", 1, CUT)
    sim = Sim(st, lv, seed=seed, shocks=shocks, politics=True, legislature=True, government=True, land=True, society=True)
    rows = steer_v3.apply(sim, steer_v3.load(1961), path=path, budget=budget)
    return sim, rows


def month_rec(sim, r: dict) -> dict:
    m, s = sim.m, sim.state
    fy = s.hist["fy"][-1]
    post = {}
    for k, a, b, v in m["posts"]:
        post[k] = post.get(k, 0.0) + float(v)
    pw = sim.politics.pw
    inten = {k: round(float(v), 4) for k, v in pw.intention().items()}
    lab = m.get("labour") or {}
    return {"label": r["label"], "gdp": r["gdp"], "q": float(np.sum(m["q"])), "cpi": r["cpi"], "cover": float(r["cover"]), "unemployment": r["unemployment"],
            "poverty": r["poverty"], "rice_p": float(m["p"][0]), "ration_price": float(m["P_r"]), "revenue_ex_ration": float(r["revenue"] - m["ration_sales"]),
            "ration_sales": float(m["ration_sales"]), "ration_cost": float(m["proc"] + m["M_gov"]), "spend_ex_ration": float(fy[1] - m["proc"] - m["M_gov"]),
            "gov_deficit": float(m.get("gov_deficit", 0.0)), "X": r["X"], "M": r["M"], "pop": r["pop"], "reserves": float(r["reserves"]),
            "mandays_m": float(lab.get("mandays_m", 0.0)) if lab else None, "approval": r["approval"], "intention": inten,
            "gov": list(pw.gov.get("parties", [])), "literacy": m.get("literacy"), "checks": {k: float(v) for k, v in r["checks"].items() if k in ("HH-3", "I-4", "BoP")}}


TWEAKS = {                                                                         # decomposition variants (logged levers, V3-76)
    "no_cost_recovery": [("ration.cost_recovery", 0, "1961-01")],                  # the 1960 subsidised issue price held (the ration directives undone)
    "neutral_crop": [("rice.crop_real", 1.0632, "1961-07")],                       # the 1961-62 rice crop as large as 1960-61's (no real fall)
    "no_budget_map": None,                                                         # the July budget left to v3's own rule
}


def run(round3: bool = True, seed: int = SEED, shocks: bool = False, path: str = "recommended", budget: bool = True, tweak: str | None = None) -> dict:
    sim, rows = make(round3, seed, shocks, path, budget and tweak != "no_budget_map")
    for name, val, frm in (TWEAKS.get(tweak) or []):
        sim.levers.set(name, val, frm)
    recs = []
    for _ in range(12):
        r = sim.step()
        recs.append(month_rec(sim, r))
    leg = sim.legislature
    house = leg.leg.house
    acts = [{"title": a.get("title"), "bill": a.get("bill"), "label": a.get("label") or a.get("date")} for a in leg.leg.acts if str(a.get("bill", "")).startswith("v3-")]
    status = {k: v for k, v in (sim.state.hist.get("leg_status") or {}).items()}
    return {"round3": round3, "seed": seed, "shocks": shocks, "path": path, "steer_rows": rows, "months": recs, "elections": sim.state.hist.get("elections", []),
            "pm": house.pm, "house_gov": list(house.gov), "ministers": [(mb.name, mb.party, mb.minister) for mb in house.members if mb.minister],
            "cabinet_skipped": leg.cabinet_skipped, "leg_log": leg.log, "v3_bills": status, "v3_acts": acts,
            "agent": getattr(sim.government, "proposed", [])}


def legacy(run_name: str = RUNS["1961-12"]) -> dict:
    d = MAIN_RUNS / run_name
    ind = {r["period"]: r for r in csv.DictReader(open(d / "indicators.csv", encoding="utf-8"))}
    fl = _flows_1961(d)["flows"]
    out = {}
    for lab in sorted(fl):
        f, r = fl[lab], ind.get(lab, {})
        g = lambda pre: sum(v for k, v in f.items() if k.startswith(pre))
        fv = lambda k: float(r[k]) if r.get(k) not in (None, "") else None
        out[lab] = {"output": fv("econ_m_output_value_lakh"), "cpi": fv("cpi_1939_100"), "cover": fv("rbk_cover_months"), "unemployment": fv("labour_unemployment_pct"),
                    "poverty": fv("hh_poverty_pct"), "pop_m": fv("population_m"), "approval": fv("govt_approval_pct"), "intention_ksc": fv("intention_ksc"),
                    "intention_cpk": fv("intention_cpk"), "exports": g("export"), "imports": g("import"), "exports_ind": fv("export_total_lakh"), "rice_premium": fv("rice_open_market_premium"),
                    "rice_stock_months": fv("rice_stock_months"), "reserves": fv("ledger_rbk_reserves_lakh"), "gdp_crore": fv("econ_gdp_crore"), "strikes": fv("dev_plant_strikes"),
                    "revenue_ex_ration": sum(g(p) for p in REV), "spend_ex_ration": sum(g(p) for p in SPEND), "ration_sales": g("sales:ration|"),
                    "ration_cost": sum(g(p) for p in RATION_COST), "seats": {k[6:]: r[k] for k in r if k.startswith("seats_") and r[k] not in ("", None)}}
    return out


def main(n_seeds: int = 20) -> dict:
    res = {"r3on": run(True), "r3off": run(False), "legacy": legacy(), "legacy_1960": legacy(RUNS["1960-12"])}
    for t in TWEAKS:
        res[t] = run(True, tweak=t)
    ens = []
    for k in range(n_seeds):
        sim, _ = make(True, seed=5000 + k, shocks=True)
        for _ in range(2):
            sim.step()
        e = sim.state.hist["elections"][0]
        ens.append({"seed": 5000 + k, "seats": e["seats"], "gov": e["government"], "shares": e["shares"]})
    res["ensemble"] = ens
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "rerun_1961.json").write_text(json.dumps(res, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o), indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 20)

"""Kickoff of 1951 (the year proposal, part 2): evidence for the user before the 1951 month run.

Each seed starts from the saved World of the 1950 month run (world-1947-08_1951-02-month-1950-s1950/world, seed 1950:
the 1950 outcomes and the February 1951 election, accepted by the user 2026-10-22), so every seed shares the accepted
history and only 1951 onwards varies. It continues the World from 1951-03 to END with the part 1 settings
(timeline/1951/_year.md, approved 2026-10-22), the 1951 menus (sim/params/negotiations/1951.yaml: approved menus plus
part 2's proposed finance menus) and the filled project parameters (sim/params/projects.yaml, development.yaml).

Kickoff-only adjustments to the loaded World (A-51q, logged here, not canon):
- the seed and its random streams are replaced by the ensemble seed (so 1951 on varies);
- the halt left by the February 1951 election is cleared, and politics runs autonomous (no further halts);
- the negotiations engine had marked 1951 as drawn while no 1951 file existed: the mark is removed so the 1951 menus
  are drawn in the first month run (1951-03);
- the development engine did not exist in the 1950 run: it starts fresh, and is given the 1950 ordinary revenue
  (Rs 2,657 lakh, E1 with the ledger, the same in every seed) as the base of the running-cost cap (approved B4, 1950).

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1951.py --preview [--mc 30] [--end 1954-12]
Output: runs/kickoff-1951-preview-s1951/. Nothing here is canon.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import yaml

from kerala_sim import paths
from kerala_sim.paths import RUNS
from kerala_sim.runlog import Run
from kerala_sim.world import labels, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines import politics as P
from kerala_sim.world.rng import Streams
from kerala_sim.world.state import World

SEED = 1951
BASE = RUNS / "world-1947-08_1951-02-month-1950-s1950" / "world"
REVENUE_1950 = 2657.0        # E1 ordinary revenue 1950 (Rs lakh), as in every World run with the ledger


def load_world(seed: int) -> World:
    w0 = runner.make_world(seed=seed)
    w = World.load(BASE, w0.engines, w0.modes)
    w.engines = w0.engines
    w.owner = w0.owner
    w.seed = seed
    w.streams = Streams(seed)
    w.halt = None
    w.run_id = f"kickoff-1951-s{seed}"
    by = {e.key: e for e in w.engines}
    by["negotiations"].drawn_years.discard("1951")
    dev = by.get("development")
    if dev is not None:
        dev.revenue[1950] = REVENUE_1950
    return w


def run_seed(seed: int, end: str) -> dict:
    canon = CanonSource()
    w = load_world(seed)
    runner.run(w, "1951-03", end, canon_source=canon)
    h = w.history
    ind = lambda l, k, d=None: h.get(l, {}).get("indicators", {}).get(k, d)
    y51 = labels("1951-03", "1951-12")
    allm = list(h)
    by = {e.key: e for e in w.engines}
    dev = by["development"]
    con = w.state.get("legislature", {}).get("constitution", {})
    k7 = {d["id"]: (d["outcome"], l) for l in allm for d in h[l]["draws"] if d.get("kind") == "negotiation" and not d.get("void")}
    proj = {pid: {"status": s["status"], "start": s["start_label"], "open": s["opened_label"],
                  "months_total": s["months_total"], "cost": s["cost_actual"], "fund_paid": round(s["fund_paid"], 1),
                  "finance": s.get("finance"), "stalled": s["stalled_months"], "wait_budget": s["wait_budget_months"]}
            for pid, s in dev.state["projects"].items()}
    last = allm[-1]
    return {
        "seed": seed, "last": last,
        "approval_1951_12": ind("1951-12", "govt_approval_pct"),
        "approval_min_1951": min(ind(l, "govt_approval_pct", 99) for l in y51),
        "approval_end": ind(last, "govt_approval_pct"),
        "cpi_yoy_1951_12": ind("1951-12", "cpi_yoy"),
        "rice_imports_1951_t": sum(ind(l, "rice_imports_t", 0) for l in y51),
        "stock_months_min_1951": min(ind(l, "rice_stock_months", 99) for l in y51),
        "hazards_1951": [e["hazard"] for l in y51 for e in h[l]["events"] if e.get("engine") == "hazards"],
        "hazards_all": [e["hazard"] for l in allm for e in h[l]["events"] if e.get("engine") == "hazards"],
        "k7": k7,
        "politics_proposals": [(l, p.get("kind")) for l in allm for p in h[l]["proposals"] if p.get("engine") == "politics"],
        "legislature_proposals": [(l, p.get("kind")) for l in allm for p in h[l]["proposals"] if p.get("engine") == "legislature"],
        "electoral": {k: con.get(k) for k in ("electoral_system", "electoral_source", "electoral_label")},
        "constitution_stage": con.get("stage"),
        "ksc_majority_risk": {l: ind(l, "ksc_majority_risk") for l in allm if ind(l, "ksc_majority_risk") is not None},
        "fund_reserve_end": ind(last, "stabilisation_fund_lakh"),
        "fund_transfer_total": sum(ind(l, "fund_transfer_lakh", 0) for l in allm),
        "dev_accounts_end": {a: ind(last, f"dev_account_{a}_lakh") for a in ("edu_health", "industry_jv", "private_credit")},
        "dev_spent_total": sum(ind(l, "dev_spent_lakh", 0) for l in allm),
        "dev_running_end": ind(last, "dev_running_cost_lakh"),
        "dev_open_end": ind(last, "dev_projects_open"),
        "power_supply_end": ind(last, "power_supply_mw"),
        "power_factor_end": ind(last, "power_factor"),
        "power_factor_min": min((ind(l, "power_factor") for l in allm if ind(l, "power_factor") is not None), default=None),
        "dev_jobs_end": ind(last, "dev_jobs"),
        "external_secured_total": sum(ind(l, "dev_external_secured_lakh", 0) for l in allm),
        "debt_outstanding_end": ind(last, "dev_debt_outstanding_lakh"),
        "private_capital_end": ind(last, "private_credit_capital_lakh"),
        "ledger": list(dev.ledger),
        "projects": proj,
        "cdr": {l[:4]: ind(l, "cdr") for l in allm if l.endswith("-01") and ind(l, "cdr") is not None},
        "literacy": {l[:4]: ind(l, "adult_literacy") for l in allm if l.endswith("-01") and ind(l, "adult_literacy") is not None},
        "population_m": {l[:4]: ind(l, "population_m") for l in allm if l.endswith("-01")},
        "econ_gdp": {l[:4]: ind(l, "econ_gdp_crore") for l in allm if l.endswith("-01") and ind(l, "econ_gdp_crore") is not None},
        "dev_events": [(l, e["text"]) for l in allm for e in h[l]["events"] if e.get("engine") == "development"],
    }


def q(v):
    v = [x for x in v if x is not None]
    return {"p10": float(np.percentile(v, 10)), "median": float(np.median(v)), "p90": float(np.percentile(v, 90))} if v else None


def summarise(rows: list[dict]) -> dict:
    n = len(rows)
    pids = list(rows[0]["projects"])
    return {
        "n": n,
        "approval_1951_12": q([r["approval_1951_12"] for r in rows]),
        "approval_min_1951": q([r["approval_min_1951"] for r in rows]),
        "approval_end": q([r["approval_end"] for r in rows]),
        "cpi_yoy_1951_12": q([r["cpi_yoy_1951_12"] for r in rows]),
        "rice_imports_1951_t": q([r["rice_imports_1951_t"] for r in rows]),
        "stock_months_min_1951": q([r["stock_months_min_1951"] for r in rows]),
        "hazard_years_with_1951": {k: v / n for k, v in Counter(k for r in rows for k in set(r["hazards_1951"])).most_common()},
        "hazard_events_1951": q([len(r["hazards_1951"]) for r in rows]),
        "k7_outcomes": {k: dict(Counter(r["k7"][k][0] for r in rows if k in r["k7"])) for k in sorted({k for r in rows for k in r["k7"]})},
        "politics_proposals": dict(Counter(k for r in rows for k in {x[1] for x in r["politics_proposals"]})),
        "legislature_proposals": dict(Counter(k for r in rows for k in {x[1] for x in r["legislature_proposals"]})),
        "electoral_options": dict(Counter(str(r["electoral"].get("electoral_system")) for r in rows)),
        "electoral_label": q([int(r["electoral"]["electoral_label"].replace("-", "")) for r in rows if r["electoral"].get("electoral_label")]),
        "fund_transfer_total": q([r["fund_transfer_total"] for r in rows]),
        "fund_reserve_end": q([r["fund_reserve_end"] for r in rows]),
        "dev_accounts_end": {a: q([r["dev_accounts_end"][a] for r in rows]) for a in ("edu_health", "industry_jv", "private_credit")},
        "dev_spent_total": q([r["dev_spent_total"] for r in rows]),
        "dev_running_end": q([r["dev_running_end"] for r in rows]),
        "dev_open_end": q([r["dev_open_end"] for r in rows]),
        "power_supply_end": q([r["power_supply_end"] for r in rows]),
        "power_factor_min": q([r["power_factor_min"] for r in rows]),
        "power_factor_end": q([r["power_factor_end"] for r in rows]),
        "dev_jobs_end": q([r["dev_jobs_end"] for r in rows]),
        "external_secured_total": q([r["external_secured_total"] for r in rows]),
        "debt_outstanding_end": q([r["debt_outstanding_end"] for r in rows]),
        "private_capital_end": q([r["private_capital_end"] for r in rows]),
        "projects": {pid: {"status_end": dict(Counter(r["projects"][pid]["status"] for r in rows)),
                           "open_month": q([int(r["projects"][pid]["open"].replace("-", "")) for r in rows if r["projects"][pid]["open"]]),
                           "start_month": q([int(r["projects"][pid]["start"].replace("-", "")) for r in rows if r["projects"][pid]["start"]])}
                     for pid in pids},
        "cdr": {y: q([r["cdr"].get(y) for r in rows]) for y in sorted({y for r in rows for y in r["cdr"]})},
        "literacy": {y: q([r["literacy"].get(y) for r in rows]) for y in sorted({y for r in rows for y in r["literacy"]})},
        "population_m": {y: q([r["population_m"].get(y) for r in rows]) for y in sorted({y for r in rows for y in r["population_m"]})},
        "ksc_majority_risk": {l: q([r["ksc_majority_risk"].get(l) for r in rows]) for l in sorted({l for r in rows for l in r["ksc_majority_risk"]})},
    }


def preview(n: int, end: str, tag: str = "preview"):
    a = yaml.safe_load((paths.SIM / "params" / "world_adapters.yaml").read_text(encoding="utf-8"))
    a["politics"]["autonomous"] = True
    rows = []
    with Run(engine="kickoff", period="1951", seed=SEED, tag=tag, overwrite=True,
             inputs={"base": str(BASE.relative_to(paths.SIM)), "part1": "timeline/1951/_year.md (approved 2026-10-22)",
                     "menus": "params/negotiations/1951.yaml", "projects": "params/projects.yaml", "mc": n, "end": end,
                     "assumptions": ["A-51c", "A-51d", "A-51g", "A-51h", "A-51i", "A-51j", "A-51k", "A-51l", "A-51m",
                                     "A-51n", "A-51o", "A-51p", "A-51q"]},
             summary=f"1951 kickoff: {n} seeds from the accepted 1950 World, 1951-03 to {end}") as r:
        pa = r.dir / "adapters_autonomous.yaml"
        pa.write_text(yaml.safe_dump(a), encoding="utf-8")
        P.Politics.ADAPTERS_PATH = pa
        try:
            for s in range(SEED, SEED + n):
                t0 = time.time()
                rows.append(run_seed(s, end))
                rw = rows[-1]
                print(s, f"{time.time() - t0:.0f}s", rw["last"], "appr", rw["approval_1951_12"], "open", rw["dev_open_end"],
                      "run", rw["dev_running_end"], "pf", rw["power_factor_end"], flush=True)
        finally:
            P.Politics.ADAPTERS_PATH = None
        out = {"summary": summarise(rows), "rows": rows}
        r.save_json("kickoff", json.loads(json.dumps(out, default=str)))
    print("written", r.dir)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        n = int(sys.argv[sys.argv.index("--mc") + 1]) if "--mc" in sys.argv else 30
        end = sys.argv[sys.argv.index("--end") + 1] if "--end" in sys.argv else "1954-12"
        preview(n, end, sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else "preview")
    else:
        print("use --preview [--mc N] [--end YYYY-MM]")

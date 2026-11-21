"""`kickoff <year>`: the year's ensemble (D6 §2). Each seed starts from the steering file's start_from World
(steer.load_world, with the seed replacing the canon seed) and runs the year's months to --end; the seeds run in
parallel processes. Writes runs/kickoff-<year>-s<canon seed>/: ensemble.csv (seed x month x indicator), decisions.json
(the draws that are decisions: kind negotiation, proposal, or importance major or critical), seeds.json (per seed: the
last month, any halt, the non-convergence count) and alarms.json (empty until the plausibility envelopes exist).
Nothing here is canon: the kickoff is evidence for the user's proposal (propose)."""
from __future__ import annotations

import json
import math
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from .. import paths, runlog
from . import steer as S
from .canon import CanonSource
from .runner import run

IMPORTANT = ("major", "critical")


def run_seed(task: tuple) -> dict:
    """One ensemble member: (year, seed, end, runs root). Top level so that worker processes can import it."""
    year, seed, end, root = task
    steer = S.load(year)
    w = S.load_world(steer, seed, runs_root=Path(root))
    start = S.first_label(w)
    run(w, start, end, canon_source=CanonSource(runs_root=Path(root)))
    rows = []
    decisions = []
    choices: list[str] = []
    forks: list[dict] = []
    nonconv = 0
    for lbl, rec in w.history.items():
        for k, v in rec["indicators"].items():
            if k == "period" or isinstance(v, bool):
                continue
            if isinstance(v, (int, float, np.integer, np.floating)) and not (isinstance(v, float) and math.isnan(v)):
                rows.append((seed, lbl, k, float(v)))
        for d in rec["draws"]:
            if d.get("kind") == "nonconvergence":
                nonconv += 1
            if d.get("kind") == "negotiation" or d.get("proposal") or d.get("importance") in IMPORTANT:
                decisions.append({"seed": seed, "month": lbl, **d})
    g = w.by_key.get("government")                       # T-0075a item 7: what the government agent chose, and its fork flags, per seed
    if g is not None:
        choices = sorted(getattr(g, "adopted_at", {}))                 # ids adopted or enacted by the agent (canon is never in adopted_at)
        forks = [dict(p, month=lbl) for lbl, rec in w.history.items() for p in (rec.get("proposals") or []) if p.get("engine") == "government" and p.get("kind") == "fork"]
    return {"seed": seed, "last": w.tick.label if w.tick else None, "halt": w.halt, "nonconvergence": nonconv,
            "rows": rows, "decisions": decisions, "choices": choices, "forks": forks, "fiscal": fiscal_of(w, g)}


def fiscal_of(w, g) -> dict:
    """B7: the year's July budget, Annual Plan and financing mix as the seed left them (read by propose.section_fiscal)."""
    def _get(c):
        try:
            return w.get(c, "kickoff")
        except Exception:
            return None
    b = _get("government.budget") or {}
    keep = ("label", "revenue_lakh", "revenue_before_measures_lakh", "tax_measures_lakh", "spending_lakh", "deficit_lakh", "heads", "recap")
    plan = _get("government.plan")
    fin = getattr(g, "financing", None) if g is not None else None
    return json.loads(json.dumps({"budget": {k: b.get(k) for k in keep if k in b}, "plan": plan, "financing": fin,
                                  "plan_credit_draw": getattr(g, "plan_credit_draw", None) if g is not None else None},
                                 default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))


def kickoff(year: int, mc: int | None = None, end: str | None = None, procs: int | None = None,
            log: bool = True) -> Path:
    steer = S.load(year)
    canon = steer["seeds"]["canon"]
    mc = int(mc) if mc else steer["seeds"]["ensemble"]
    end = end or S.default_end(steer)
    procs = procs if procs is not None else max(1, (os.cpu_count() or 2) - 1)
    run_id = f"kickoff-{year}-s{canon}"
    if (paths.RUNS / run_id).exists():
        raise FileExistsError(f"{run_id} exists; a kickoff is never overwritten")
    seeds = [canon + i for i in range(mc)]
    tasks = [(int(year), s, end, str(paths.RUNS)) for s in seeds]
    if procs <= 1 or mc <= 1:
        results = [run_seed(t) for t in tasks]
    else:
        with ProcessPoolExecutor(max_workers=min(procs, mc)) as ex:
            results = list(ex.map(run_seed, tasks))

    rows = [r for res in results for r in res["rows"]]
    decisions = [d for res in results for d in res["decisions"]]
    per_seed = [{k: res[k] for k in ("seed", "last", "halt", "nonconvergence")} for res in results]
    summary = (f"{year} kickoff: {mc} seeds ({seeds[0]}..{seeds[-1]}) from {steer.get('start_from')}, "
               f"{end} (steer/{year}.yaml); {sum(1 for s in per_seed if s['halt'])} halted, "
               f"{sum(s['nonconvergence'] for s in per_seed)} non-converged months")
    with runlog.Run(engine="kickoff", period=str(year), seed=canon, tag="", log=log, overwrite=False,
                    inputs={"mc": mc, "end": end, "procs": procs, "start_from": steer.get("start_from"),
                            "seeds": seeds}, summary=summary) as r:
        df = pd.DataFrame(rows, columns=["seed", "month", "indicator", "value"])
        r.save_table("ensemble", df)
        r.save_json("decisions", decisions)
        r.save_json("seeds", per_seed)
        r.save_json("forks", [{"seed": res["seed"], "choices": res["choices"], "forks": res["forks"]} for res in results])      # read by propose.section_forks
        r.save_json("fiscal", [{"seed": res["seed"], **(res.get("fiscal") or {})} for res in results])      # B7: read by propose.section_fiscal
        r.save_json("alarms", [])
    print(summary)
    return r.dir

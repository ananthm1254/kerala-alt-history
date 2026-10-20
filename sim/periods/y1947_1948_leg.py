"""Canon legislature run for 15 August 1947 - December 1948 (leg-1947-1948-s1948), on kerala_sim.legislature.

Differences from the engine's demo (demo_1947_48.py): the house's approval and unrest come each month from the canon
month run (month-1947-1948-s1948); the CPK's line is parliamentary until March 1948 and mass agitation after it
(approved P3 draw); Panampilly Govinda Menon leaves Industries and Labour in September 1948 (K7 draw, pending batch
approval); the budget is the ME 1124 budget of the month run; the Defence Force and Atomic Minerals Acts are due in
the spring 1948 session (recruiting from April 1948, the Alwaye agreement in the autumn) and minimum wages by the
budget session (in force August 1948). The constitutional call is opened before the November 1947 session, as in the
demo, and its recommended branch is debated (pending approval, direction 7).

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1947_1948_leg.py
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np

from kerala_sim.legislature import demo_1947_48 as demo
from kerala_sim.legislature.constitution import ConstitutionProcess
from kerala_sim.legislature.engine import Legislature
from kerala_sim.paths import RUNS, STATE
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.runlog import Run

SEED = 1948
MRUN = RUNS / "month-1947-1948-s1948"

AGENDA = copy.deepcopy(demo.AGENDA)
for b in AGENDA:
    if b["title"].startswith(("Kerala Defence Force", "Atomic Minerals")):
        b["canon_session"] = "1948-02"
        b["urgency"] = max(b["urgency"], 0.7)
    if b["title"].startswith("Minimum Wages"):
        b["canon_session"] = "1948-07"
    if b["title"].startswith("Resolution approving the Treaty"):
        b["canon_session"] = "1948-02"

CABINET_SEP48 = [dict(c) for c in demo.CABINET]
for c in CABINET_SEP48:
    if c["name"] == "Panampilly Govinda Menon":
        c["name"] = "M. P. John Varkey"


def main():
    B = json.load(open(MRUN / "budget_1124.json", encoding="utf-8"))
    M = json.load(open(MRUN / "months.json", encoding="utf-8"))
    fiscal = {"label": "ME 1124", "unit": "lakh", "revenue": round(B["revenue_total"]), "expenditure": round(B["expenditure_total"]),
              "heads": {k: round(v) for k, v in B["expenditure"].items()}, "source": "month-1947-1948-s1948/budget_1124.json"}
    rng = np.random.default_rng(SEED)
    pw = PoliticalWorld.load(RUNS / "pol-1946-backfill-s1946", STATE / "politicians.csv")
    with Run("leg", "1947-1948", SEED, overwrite=True,
             inputs={"engine": "kerala_sim.legislature", "agenda": AGENDA, "cabinet": demo.CABINET, "fiscal": fiscal,
                     "line": {"communist_party": {"to 1948-02": "parliamentary", "from 1948-03": "agitation"}}}) as run:
        leg = Legislature.from_politics(pw, run_id=run.run_id, cabinet=demo.CABINET, lines={"communist_party": "parliamentary"},
                                        rng=rng, start_iso="1947-08-16", first_budget_year=1948)
        leg.add_agenda(AGENDA)
        leg.set_fiscal(1948, fiscal)
        events, proposals, ind = [], [], []
        ca = None
        for y, m in demo.months():
            key = f"{y}-{m:02d}"
            mi = M[key]["indicators"]
            leg.house.approval = mi["govt_approval_pct"] / 100
            leg.house.unrest = mi["unrest"]
            shocks = []
            if key == "1948-03":
                shocks.append({"engine": "legislature", "type": "line", "party": "communist_party", "line": "agitation", "approved": True})
            if key == "1948-09":
                shocks.append({"engine": "legislature", "type": "cabinet", "cabinet": CABINET_SEP48, "approved": True})
            if (y, m) == (1947, 11):
                ca = ConstitutionProcess(leg).propose_call((y, m), np.random.default_rng(SEED + 1), pw)
                leg.add_agenda([ConstitutionProcess(leg).call_bill()])
            r = leg.step((y, m), rng, shocks)
            for e in r["events"]:
                e["period"] = e["iso"][:7]
            events += r["events"]
            proposals += r["proposals"]
            ind.append({"month": key, **r["indicators"]})
        demo._write(run.dir, leg, events, proposals, ind, ca)
        summary = demo._summary(leg, events, proposals, ca)
        (run.dir / "report.md").write_text(summary, encoding="utf-8")
        leg.save(run.dir / "legislature_state.json")
        st = leg.stats
        run.summary = (f"1947: {st.get('1947', {}).get('acts', 0)} Acts, 1948: {st.get('1948', {}).get('acts', 0)} Acts; "
                       f"{len(proposals)} proposals; constitution: recommended {ca['recommended'] if ca else None}")
    print(summary)


if __name__ == "__main__":
    main()

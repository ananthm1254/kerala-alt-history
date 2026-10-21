"""Canon legislature run for 1949 (leg-1949-s1949), continuing leg-1947-1948-s1948's state.

Approved inputs (timeline/1949/_year.md, 2026-10-22): the sitting Assembly becomes the Constituent Assembly
(decision of 2026-10-20, first sitting February 1949); the electoral chapter is taken last (C2); the Speaker is drawn
from the Congress benches (C3); the CPK moves to the parliamentary line in the month the month run drew; the ME 1125
budget is the month run's (E1 plus the approved inputs); the year's bills follow the approved policies (a passports and
foreigners bill for the visa clause with India, a Haj committee bill, and a resolution endorsing the Commonwealth
application). The house's approval and unrest come from month-1949-s1949 each month.

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1949_leg.py
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from kerala_sim.legislature import demo_1947_48 as demo
from kerala_sim.legislature.constitution import apply_decision
from kerala_sim.legislature.engine import Legislature
from kerala_sim.paths import RUNS, STATE
from kerala_sim.runlog import Run

SEED = 1949
PREV = RUNS / "leg-1947-1948-s1948"
MRUN = RUNS / "month-1949-s1949"

AGENDA = [
    {"title": "Kerala Passports and Foreigners Bill, 1949", "sponsor": "C. Kesavan", "portfolio": "Home", "priority": 1,
     "urgency": 0.6, "controversy": 0.3, "clauses": 26, "tags": ["citizenship", "india"],
     "shift": {"india": 0.04, "identity": 0.04}, "earliest": "1949-02", "canon_session": "1949-02",
     "notes": "passports and visas; the Kerala-India Travel Permit only for Kerala and Indian citizens; the visa list shared with India (approved F3)"},
    {"title": "Kerala Haj Committee Bill, 1949", "sponsor": "M. Mammu Haji", "portfolio": "Health", "priority": 2,
     "urgency": 0.45, "controversy": 0.15, "clauses": 14, "tags": ["religion"], "shift": {"identity": 0.02},
     "earliest": "1949-02", "canon_session": "1949-07", "notes": "a statutory Hajj committee and a seasonal officer at Jeddah (approved F11)"},
    {"title": "Resolution endorsing Kerala's application to join the Commonwealth", "kind": "resolution",
     "sponsor": "Pattom A. Thanu Pillai", "portfolio": "Foreign Affairs", "priority": 1, "urgency": 0.5, "controversy": 0.35,
     "clauses": 1, "tags": ["crown", "india"], "shift": {"crown": 0.05, "india": 0.03, "bloc": 0.03},
     "earliest": "1949-06", "canon_session": "1949-07", "link": "Kerala and the Commonwealth",
     "notes": "the King as Head of the Commonwealth; Kerala keeps its own Maharaja (approved F5)"},
]


def speaker_draw(leg, rng) -> str:
    """C3: the House elects a Speaker from the Congress benches (not a minister); real people weigh three times."""
    pol = pd.read_csv(STATE / "politicians.csv")
    real = set(pol[pol.real.astype(str) == "True"].name)
    ms = [m for m in leg.house.members if m.party == "kerala_state_congress" and not m.minister]
    w = np.array([3.0 if m.name in real else 1.0 for m in ms])
    return ms[int(rng.choice(len(ms), p=w / w.sum()))].name


def main():
    B = json.load(open(MRUN / "budget_1125.json", encoding="utf-8"))
    M = json.load(open(MRUN / "months.json", encoding="utf-8"))
    K7 = json.load(open(MRUN / "k7.json", encoding="utf-8"))
    fiscal = {"label": "ME 1125", "unit": "lakh", "revenue": round(B["revenue_total"]), "expenditure": round(B["expenditure_total"]),
              "heads": {k: round(v) for k, v in B["expenditure"].items()}, "source": "month-1949-s1949/budget_1125.json"}
    rng = np.random.default_rng(SEED)
    leg = Legislature.load(PREV / "legislature_state.json")
    with Run("leg", "1949", SEED, overwrite=True,
             inputs={"engine": "kerala_sim.legislature", "from": str(PREV / "legislature_state.json"), "agenda": AGENDA,
                     "fiscal": fiscal, "cpk_line_from": K7["cpk_switch"]["outcome"]}) as run:
        leg.run_id = run.run_id
        leg.add_agenda(AGENDA)
        leg.set_fiscal(1949, fiscal)
        # the approved constitution decisions (sim/shocks/legislature.yaml): the call (Nov 1948) and the form (Jan 1949)
        apply_decision(leg, {"decision": "call", "value": {"mover": "government_resolution", "adopted": "1948-11-12"}}, (1948, 11))
        apply_decision(leg, {"decision": "form", "value": "assembly_as_ca"}, (1949, 1))
        q = leg.constitution["questions_due"]
        leg.constitution["questions_due"] = [x for x in q if x != "electoral_system"] + ["electoral_system"]   # C2
        spk = speaker_draw(leg, np.random.default_rng(SEED + 5))
        events, proposals, ind = [], [], []
        for m in range(1, 13):
            key = f"1949-{m:02d}"
            mi = M[key]["indicators"]
            leg.house.approval = mi["govt_approval_pct"] / 100
            leg.house.unrest = mi["unrest"]
            shocks = []
            if m == 2:
                shocks.append({"engine": "legislature", "type": "speaker", "name": spk, "approved": True})
            if key == K7["cpk_switch"]["outcome"]:
                shocks.append({"engine": "legislature", "type": "line", "party": "communist_party", "line": "parliamentary", "approved": True})
            r = leg.step((1949, m), rng, shocks)
            for e in r["events"]:
                e["period"] = e["iso"][:7]
            if m == 2:
                events.append({"iso": "1949-02-01", "period": key, "date": "February", "section": "politics", "importance": "medium",
                               "marker": f"(S: {run.run_id})", "text": f"The Assembly elects **{spk}** (Kerala State Congress) as Speaker "
                               "(an engine draw from the Congress benches, approved C3)."})
            events += r["events"]
            proposals += r["proposals"]
            ind.append({"month": key, **r["indicators"]})
        demo._write(run.dir, leg, events, proposals, ind, None)
        leg.save(run.dir / "legislature_state.json")
        st = leg.stats.get("1949", {})
        c = leg.constitution
        run.summary = (f"1949: {st.get('sittings', 0)} sittings, {st.get('acts', 0)} Acts; Speaker {spk}; Constituent Assembly "
                       f"{c.get('stage')} ({c.get('sittings', 0)} sittings, {c.get('articles_done', 0)} of {c.get('articles')} articles, "
                       f"questions done {c.get('questions_done')}); {len(proposals)} proposals")
        (run.dir / "report.md").write_text(run.summary + "\n", encoding="utf-8")
    print(run.summary)


if __name__ == "__main__":
    main()

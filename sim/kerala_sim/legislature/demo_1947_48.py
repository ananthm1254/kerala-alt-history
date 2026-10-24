"""Demo: the legislature from 15 August 1947 to December 1948 with the approved government agenda.

Run from ``sim/``:  ``../.venv/Scripts/python -m kerala_sim.legislature.demo_1947_48 [--seed 1947]``

Loads the politics state ``runs/pol-1946-backfill-s1946`` (members from ``state/politicians.csv``: A. K. Gopalan and
E. M. S. Namboodiripad sit for Payyanur and Mankada, D11), the canon cabinet (D10) and the CPK's 1948 line of
"mass agitation" (P3). Sessions: August 1947 (the first after independence), November-December 1947,
February-March 1948, the July-August 1948 budget session (ME 1124) and November-December 1948. The constitutional
question opens before the November 1947 session as proposals (D7: the call is canon; its mover, form and timetable
are proposed).

Writes ``runs/scratch/legislature/<run_id>/`` (git-ignored): events.md and events.json, proposals.json, acts.csv,
divisions.csv, sittings.json, indicators.csv, state_YYYY-MM.json, summary.md. Nothing here is canon until approved.

Inputs that are previews, not final: the budget figures (revenue Rs 2,167 lakh, defence Rs 293 lakh, surplus before
defence Rs 440 lakh) are the kickoff preview in ``timeline/1948/_year.md`` and are replaced by ``fiscal-1948-s1948``
when it runs. The politics signals (approval, unrest, grievances) are the January 1947 back-fill's, held constant.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from ..paths import RUNS, STATE
from ..politics.world import PoliticalWorld
from .constitution import ConstitutionProcess
from .engine import Legislature

POL_STATE = RUNS / "pol-1946-backfill-s1946"
OUT = RUNS / "scratch" / "legislature"

CABINET = [   # D10 (approved 2026-10-20)
    {"name": "Pattom A. Thanu Pillai", "portfolio": "Prime Minister, Foreign Affairs and Defence"},
    {"name": "T. M. Varghese", "portfolio": "Finance"},
    {"name": "C. Kesavan", "portfolio": "Home"},
    {"name": "K. Kelappan", "portfolio": "Revenue and Land"},
    {"name": "Panampilly Govinda Menon", "portfolio": "Industries and Labour"},
    {"name": "A. J. John", "portfolio": "Education"},
    {"name": "K. P. Kesava Menon", "portfolio": "Food and Supply"},
    {"name": "M. Mammu Haji", "portfolio": "Health"},
    {"name": "N. P. Raman", "portfolio": "Public Works"},
]
LINES = {"communist_party": "agitation"}       # P3 (approved): strikes and land campaigns, no arms

# The approved 1947-48 agenda. shift = policy move on (econ, social, identity, crown, india, bloc): judgements of what
# each Act does, logged here as the demo's assumptions. canon_session = the session by which canon has it passed
# (the year in the Act's approved title, or P1's session for the Tenancy Act).
AGENDA = [
    {"title": "Kerala Citizenship Bill, 1947", "sponsor": "C. Kesavan", "portfolio": "Home", "priority": 1,
     "urgency": 0.9, "controversy": 0.35, "clauses": 22, "tags": ["citizenship", "language"],
     "shift": {"identity": 0.12, "india": -0.08, "social": 0.03}, "earliest": "1947-08", "canon_session": "1947-11",
     "notes": "birth or descent; 5-year registration for Malayalis abroad; 7-year residence"},
    {"title": "Reserve Bank of Kerala Bill, 1947", "sponsor": "T. M. Varghese", "portfolio": "Finance", "priority": 1,
     "urgency": 0.8, "controversy": 0.2, "clauses": 58, "tags": ["finance", "india"],
     "shift": {"econ": 0.03, "india": -0.08, "identity": 0.05}, "earliest": "1947-08", "canon_session": "1947-11",
     "link": "Reserve Bank of Kerala Act 1947", "notes": "the Kerala rupee pegged 1:1 to the Indian rupee"},
    {"title": "Kerala Defence Force Bill, 1948", "sponsor": "Pattom A. Thanu Pillai", "portfolio": "Defence",
     "priority": 1, "urgency": 0.5, "controversy": 0.45, "clauses": 48, "tags": ["defence"],
     "shift": {"identity": 0.08, "crown": 0.04, "india": -0.04, "econ": -0.03}, "earliest": "1948-02",
     "canon_session": "1948-11", "notes": "armed neutrality; option B, 1% of output"},
    {"title": "Malabar and Canara Tenancy Bill, 1948", "sponsor": "K. Kelappan", "portfolio": "Revenue and Land",
     "priority": 1, "urgency": 0.7, "controversy": 0.8, "clauses": 42, "tags": ["land"],
     "shift": {"econ": 0.22, "social": 0.04}, "earliest": "1948-02", "canon_session": "1948-02",
     "notes": "fixity of tenure, fair rent, no eviction, no ceiling; revised from the 1946 bill"},
    {"title": "Atomic Minerals Bill, 1948", "sponsor": "Panampilly Govinda Menon", "portfolio": "Industries",
     "priority": 2, "urgency": 0.55, "controversy": 0.35, "clauses": 30, "tags": ["minerals"],
     "shift": {"econ": 0.10, "bloc": -0.05, "india": -0.05, "identity": 0.03}, "earliest": "1948-02",
     "canon_session": "1948-11", "notes": "state monopoly of monazite; export ban kept; licensed civil sales"},
    {"title": "Minimum Wages Bill, 1948", "sponsor": "Panampilly Govinda Menon", "portfolio": "Labour",
     "priority": 2, "urgency": 0.5, "controversy": 0.5, "clauses": 32, "tags": ["wages"],
     "shift": {"econ": 0.12}, "earliest": "1948-02", "canon_session": "1948-11",
     "notes": "coir, cashew and plantations"},
    {"title": "Resolution approving the Treaty of Friendship with India", "kind": "resolution",
     "sponsor": "Pattom A. Thanu Pillai", "portfolio": "Foreign Affairs", "priority": 1, "urgency": 0.6,
     "controversy": 0.3, "clauses": 1, "tags": ["india"], "shift": {"india": 0.08, "econ": -0.02, "identity": -0.02},
     "earliest": "1948-02", "canon_session": "1948-11", "link": "Treaty of Friendship (Kerala–India)",
     "notes": "the working terms: own tariff with a free-trade clause (D1 as changed by the user)"},
]
FISCAL_1948 = {"label": "ME 1124", "unit": "lakh", "revenue": 2167, "expenditure": 2167 - 440 + 293,
               "heads": {"schools": 409, "defence (option B)": 293},
               "source": "kickoff preview, timeline/1948/_year.md; replaced by fiscal-1948-s1948"}


def months():
    for y, m0, m1 in ((1947, 8, 12), (1948, 1, 12)):
        for m in range(m0, m1 + 1):
            yield y, m


def run(seed: int = 1947, out: Path | None = None, verbose: bool = True) -> dict:
    run_id = f"leg-1947-1948-demo-s{seed}"
    out = Path(out or OUT / run_id)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    pw = PoliticalWorld.load(POL_STATE, STATE / "politicians.csv")
    leg = Legislature.from_politics(pw, run_id=run_id, cabinet=CABINET, lines=LINES, rng=rng,
                                    start_iso="1947-08-16", first_budget_year=1948)
    leg.add_agenda(AGENDA)
    leg.set_fiscal(1948, FISCAL_1948)
    events, proposals, ind_rows = [], [], []
    ca = None
    for y, m in months():
        if (y, m) == (1947, 11):
            ca = ConstitutionProcess(leg).propose_call((y, m), np.random.default_rng(seed + 1), pw)
            leg.add_agenda([ConstitutionProcess(leg).call_bill()])
        r = leg.step((y, m), rng, [])
        events += r["events"]
        proposals += r["proposals"]
        ind_rows.append({"month": f"{y:04d}-{m:02d}", **r["indicators"]})
        (out / f"state_{y:04d}-{m:02d}.json").write_text(json.dumps(r["state"], ensure_ascii=False), encoding="utf-8")
    _write(out, leg, events, proposals, ind_rows, ca)
    summary = _summary(leg, events, proposals, ca)
    (out / "summary.md").write_text(summary, encoding="utf-8")
    if verbose:
        print(summary)
        print(f"\nwritten to {out}")
    return {"leg": leg, "events": events, "proposals": proposals, "indicators": ind_rows, "constitution": ca,
            "out": out}


def _write(out, leg, events, proposals, ind_rows, ca):
    (out / "events.json").write_text(json.dumps(events, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "proposals.json").write_text(json.dumps(proposals, indent=1, ensure_ascii=False), encoding="utf-8")
    if ca:
        (out / "constitution_options.json").write_text(json.dumps(ca, indent=1, ensure_ascii=False, default=str),
                                                       encoding="utf-8")
    (out / "sittings.json").write_text(json.dumps(leg.sittings_log, ensure_ascii=False), encoding="utf-8")
    with open(out / "acts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["year", "no", "title", "iso", "kind", "routine", "bill"])
        w.writeheader()
        for a in leg.acts:
            w.writerow({k: a[k] for k in w.fieldnames})
    with open(out / "divisions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["iso", "bill", "question", "ayes", "noes", "abstentions", "absent", "walkout", "carried", "rebels"])
        for b in leg.bills.values():
            for d in b.divisions:
                w.writerow([d["iso"], b.title, d["question"], d["ayes"], d["noes"], d["abstentions"], d["absent"],
                            d["walkout"], d["carried"], "; ".join(f"{r['name']} ({r['party']}, {r['vote']})"
                                                                   for r in d["rebels"])])
    keys = sorted({k for r in ind_rows for k in r if k != "month"})
    with open(out / "indicators.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["month"] + keys)
        w.writeheader()
        for r in ind_rows:
            w.writerow({k: r.get(k, 0) for k in ["month"] + keys})
    lines = [f"# Legislature events, {leg.run_id}", ""]
    cur = None
    for e in events:
        ym = e["iso"][:7]
        if ym != cur:
            lines += ["", f"## {ym}", ""]
            cur = ym
        lines.append(f"- **{e['date']}** [{e['section']}, {e['importance']}] {e['text']} {e['marker']}")
    (out / "events.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _summary(leg, events, proposals, ca) -> str:
    L = [f"# {leg.run_id}: the legislature, August 1947 – December 1948", "",
         "Simulation output (S), not canon. Proposals need the user's approval.", ""]
    for y in ("1947", "1948"):
        st = leg.stats.get(y, {})
        L.append(f"**{y}**: {st.get('sittings', 0)} sittings; {st.get('bills_introduced', 0)} bills introduced; "
                 f"{st.get('acts', 0)} Acts ({st.get('acts_major', 0)} major); {st.get('ordinances', 0)} ordinances; "
                 f"{st.get('divisions', 0)} divisions; {st.get('walkouts', 0)} walkouts; "
                 f"{st.get('adjournment_notices', 0)} adjournment notices ({st.get('adjournment_admitted', 0)} admitted); "
                 f"{st.get('questions_notices', 0)} question notices; {st.get('no_confidence', 0)} no-confidence motions; "
                 f"{st.get('disorder', 0)} disorderly scenes; {st.get('cut_motions', 0)} cut motions.")
    L += ["", "## Sessions", ""]
    for s in leg.sessions:
        if s["dates"]:
            L.append(f"- {s['name']}: {len(s['dates'])} sittings, {s['dates'][0]} to {s['dates'][-1]}")
    L += ["", "## The agenda", ""]
    for b in leg.bills.values():
        if b.routine or b.kind == "private" or b.key in ("ca_call",) and False:
            continue
        if b.kind == "private":
            continue
        st = b.status if b.status != "open" else f"open ({b.stage})"
        bits = [st]
        if b.act_no:
            bits.append(f"{b.act_title}, {b.act_no}, assent {b.history[-1]['iso']}")
        if b.select_committee:
            bits.append("select committee")
        if b.amendments["moved"]:
            bits.append(f"{b.amendments['moved']} amendments moved ({b.amendments['adopted']} adopted)")
        if b.guillotined:
            bits.append("guillotined")
        if b.ordinance:
            bits.append(f"ordinance first: {b.ordinance}")
        dv = [d for d in b.divisions if d["question"] in ("motion that the bill be passed", "the resolution",
                                                           "motion to take into consideration")]
        if dv:
            d = dv[-1]
            bits.append(f"{d['question']}: {d['ayes']}-{d['noes']}" + (f", {len(d['rebels'])} rebels" if d["rebels"] else ""))
        L.append(f"- **{b.title}**: " + "; ".join(bits))
    routine = [a for a in leg.acts if a["routine"]]
    L += ["", f"Routine Acts: {len(routine)}; ordinances: " +
          ", ".join(f"{o['title']} ({o['status']})" for o in leg.ordinances)]
    L += ["", "## Proposals (pending approval)", ""]
    for p in proposals:
        L.append(f"- **{p['kind']}** ({p['date']} {p['iso'][:4]}, p = {p['p']}): {p['text']}")
    hi = [e for e in events if e["importance"] == "high" and e["section"] != "draws"]
    L += ["", "## Headline events", ""] + [f"- {e['date']} {e['iso'][:4]}: {e['text']}" for e in hi]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1947)
    a = ap.parse_args()
    run(a.seed)

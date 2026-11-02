"""Redraw two divisions of the Constituent Assembly on clauses the user revised on 2026-11-03:

* C32 (Art. 51, January 1951): a Senate of 35 elected and 15 nominated members (nominated by the Maharaja on the Prime Minister's advice,
  as Ireland 1937, Art. 18) in place of the State Council, revising "an elected Senate".
* C34 (Art. 77, March 1951): first past the post written into the Constitution, so a change of system needs an Art. 200 amendment,
  revising the approved 1951 G3 (a), "the system left to law".

The other 39 divisions of con-1950-1951-s1951 stand as run. Each redrawn division has its own stream (seed 1951000 + its number), so a
redraw moves nothing else. The results replace the rows of that run's divisions.json and divisions.md; the old rows are kept in
divisions_superseded.json.

A-CON6 (weak, Claude's judgement): C34's shift is the status quo entrenched: identity +0.35 as before (the Kerala tradition since 1905),
social -0.10 (a step further from proportional voting than "left to law", -0.05).
A-CON7 (weak, Claude's judgement): C32's shift is two-thirds of the elected Senate's (crown -0.28 -> -0.19, social 0.15 -> 0.10): fifteen
nominees on the government's advice keep part of the old Council's character.

Usage (from sim/):  PYTHONPATH='.;periods' ../.venv/Scripts/python periods/constitution_redraw_2026_11_03.py
"""
from __future__ import annotations

import json

import numpy as np

from kerala_sim.legislature import params as LP
from kerala_sim.legislature.bills import Bill
from kerala_sim.legislature.votes import describe, division

from constitution_divisions import ROOT, RUN, load_house

REDRAW = [
    ("C32", "old", 1951032, "Arts. 51-56, a Senate of 35 elected and 15 nominated members in place of the State Council", ["crown"],
     {"crown": -0.19, "social": 0.10}, "A-CON7: two-thirds of the elected Senate's shift (user 2026-11-03)"),
    ("C34", "new", 1951034, "Art. 77, first past the post written into the Constitution: one member for each constituency, by a simple majority",
     ["general"], {"identity": 0.35, "social": -0.10}, "A-CON6: the status quo entrenched (user 2026-11-03)"),
]


def main():
    P = LP.load()
    rdir = ROOT / "runs" / RUN
    rows = json.loads((rdir / "divisions.json").read_text(encoding="utf-8"))
    sup_p = rdir / "divisions_superseded.json"
    superseded = json.loads(sup_p.read_text(encoding="utf-8")) if sup_p.is_file() else {}
    md = (rdir / "divisions.md").read_text(encoding="utf-8").splitlines()
    for cid, hk, seed, q, tags, shift, why in REDRAW:
        rng = np.random.default_rng(seed)
        house, sq = load_house(hk)
        bill = Bill(key=cid.lower(), title=q, kind="constitutional", tags=tags, shift=shift)
        div = division(house, bill, sq, P, rng, q, major=True, government_motion=True)
        i = next(k for k, r in enumerate(rows) if r["id"] == cid)
        superseded.setdefault(cid, rows[i])          # keep the original row, not an earlier redraw
        rows[i] = {**rows[i], "question": q, "shift": shift, "reason": why, "result": describe(div, house), "carried": div["carried"],
                   "ayes": div["ayes"], "noes": div["noes"], "abstentions": div["abstentions"], "absent": div["absent"],
                   "by_party": {house.parties[k]["short"]: v for k, v in div["by_party"].items()},
                   "rebels": [{"name": r["name"], "party": house.parties[r["party"]]["short"], "seat": r["seat"], "vote": r["vote"]}
                              for r in div["rebels"]],
                   "consistent_with_canon": div["carried"], "redrawn": f"2026-11-03, seed {seed}"}
        rb = "; ".join(f"{r['name']} ({r['party']}, {r['vote']})" for r in rows[i]["rebels"]) or "—"
        line = (f"| {cid} | {rows[i]['month']} | {rows[i]['article']} | {q} | government | {hk} | {rows[i]['result']} | {rb} | "
                f"{'ok' if div['carried'] else '**CONFLICT**'} (redrawn 2026-11-03) |")
        md = [line if ln.startswith(f"| {cid} |") else ln for ln in md]
        print(cid, rows[i]["result"], {k: (v["aye"], v["no"], v["abstain"]) for k, v in rows[i]["by_party"].items()})
    (rdir / "divisions.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    sup_p.write_text(json.dumps(superseded, indent=1, ensure_ascii=False), encoding="utf-8")
    (rdir / "divisions.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

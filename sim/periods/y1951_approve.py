"""The user's approval of the 1951 batch (2026-10-23: "Approve the 1951 batch as drawn, including the Constitution's
adoption without a plebiscite and the three new ministers"), applied to the World that 1952 starts from.

The month run continued on the recommended branch, so the K7 outcomes, the cabinet and the Development Fund are already
in its saved World. What the run left pending is the Constitution: its chapter decisions were proposals and its final
vote stopped at "adoption_proposed". This script copies the run's world/ to world_approved/ (the run itself stays as
written) and applies, through the legislature's own apply_decision:
- the eight chapter decisions as drawn (seven from the 1950 run, accepted 2026-10-22 and 2026-10-23; the electoral
  chapter from the 1951 run);
- the adoption on 25 July 1951 (projected 120-29), without a plebiscite (user), commencing on 25 September 1951: the
  engine's lag of two months; the day is Claude's choice, matching the vote's day.

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1951_approve.py
"""
from __future__ import annotations

import json
import shutil

from kerala_sim.legislature.constitution import apply_decision
from kerala_sim.legislature.engine import Legislature
from kerala_sim.paths import RUNS

R50 = RUNS / "world-1947-08_1951-02-month-1950-s1950"
R51 = RUNS / "world-1951-03_1951-12-month-1951-s1951"
COMMENCEMENT = "1951-09-25"

if __name__ == "__main__":
    dst = R51 / "world_approved"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(R51 / "world", dst)
    p = dst / "legislature" / "legislature_state.json"
    leg = Legislature.load(p)
    props = [x for r in (R50, R51) for x in json.load(open(r / "proposals.json", encoding="utf-8"))
             if x.get("kind") in ("constitution_question", "constitution_adopt")]
    for x in sorted(props, key=lambda x: x["iso"]):
        sh = dict(x["shock"], approved=True)
        y, m = int(x["iso"][:4]), int(x["iso"][5:7])
        if sh["decision"] == "adopt":
            sh["value"] = {**sh["value"], "adopted": x["iso"], "plebiscite": False, "commencement": COMMENCEMENT}
        apply_decision(leg, sh, (y, m))
        print(x["iso"], sh["decision"], json.dumps(sh["value"], ensure_ascii=False)[:100])
    leg.save(p)
    c = json.load(open(p, encoding="utf-8"))["constitution"]
    print("stage", c["stage"], "commencement", c.get("commencement"), "decisions", len(c["decisions"]))

"""The 1955 by-election (run elec-1955-byelections-s1955), as the 1953 one was run (elec-1953-byelections-s1953).

Kochi: the sitting member, S. Mani Joseph (◆, KSC, b. 1891), dies in February 1955 (a draw of the 1955 steering run, an alternate
for the user). The by-election is held in June, four months later. Kalpetta (November) and Kollam North (December) are not filled: the term ends with the
February 1956 general election, inside six months (Constitution Art. 50). PoliticalWorld.byelection (FPTP,
200 Monte Carlo) on the politics state of the steering run's May snapshot, with its own seed; the World is not changed (the seat
stays with the sitting party in the run, as in 1952).

Usage (from sim/):  PYTHONPATH=. ../.venv/Scripts/python periods/byelections_1955.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from kerala_sim.politics.world import PoliticalWorld

ROOT = Path(__file__).resolve().parents[1]
STEER_RUN = "world-1955-01_1955-12-steer-s1955"
RUN = "elec-1955-byelections-s1955"
SEATS = [("Kochi", "1955-06", "1955-05", 19550601, "death of the sitting member (February 1955; alternate, for the user)")]


def main():
    out = []
    for seat, held, snap, seed, cause in SEATS:
        pw = PoliticalWorld.load(ROOT / "runs" / STEER_RUN / "snapshots" / snap / "politics")
        prev = pw.members.get(seat, {})
        r = pw.byelection(seat, int(held[:4]), np.random.default_rng(seed))
        out.append({"seat": seat, "held": held, "snapshot": snap, "seed": seed, "cause": cause,
                    "previous": f"{prev.get('pid')} ({pw.party(prev['party']).name if prev.get('party') else '?'})",
                    "winner": r["winner"], "party": r["party"], "share": round(float(r["share"]), 3),
                    "margin": round(float(r["margin"]), 3), "p_win": round(float(r["p_win"]), 2), "turnout": round(float(r["turnout"]), 3)})
    rdir = ROOT / "runs" / RUN
    rdir.mkdir(parents=True, exist_ok=True)
    doc = {"run_id": RUN, "method": "PoliticalWorld.byelection (FPTP, 200 Monte Carlo) on the politics state of the 1955 steering run's "
           "snapshot, rng seeded per seat; the World is not changed (the seat stays with the sitting party)", "byelections": out}
    (rdir / "result.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

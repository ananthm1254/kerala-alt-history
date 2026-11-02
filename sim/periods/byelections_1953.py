"""The 1953 by-election (run elec-1953-byelections-s1953), as the 1952 ones were run (elec-1952-byelections-s1952).

Thrithala: the sitting member, T. R. Kandan (◆, CPK, b. 1897), dies in April 1953 (a draw of the 1953 steering run, an alternate
for the user). The by-election is held in August, four months later, as Nilambur's was in 1952. PoliticalWorld.byelection (FPTP,
200 Monte Carlo) on the politics state of the steering run's July snapshot, with its own seed; the World is not changed (the seat
stays with the sitting party in the run, as in 1952).

Usage (from sim/):  PYTHONPATH=. ../.venv/Scripts/python periods/byelections_1953.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from kerala_sim.politics.world import PoliticalWorld

ROOT = Path(__file__).resolve().parents[1]
STEER_RUN = "world-1953-01_1953-12-steer-s1953"
RUN = "elec-1953-byelections-s1953"
SEATS = [("Thrithala", "1953-08", "1953-07", 19530801, "death of the sitting member (April 1953; alternate, for the user)")]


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
    doc = {"run_id": RUN, "method": "PoliticalWorld.byelection (FPTP, 200 Monte Carlo) on the politics state of the 1953 steering run's "
           "snapshot, rng seeded per seat; the World is not changed (the seat stays with the sitting party)", "byelections": out}
    (rdir / "result.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""Coarse history matching for the government agent (D5 section 10, T-0068b item 4). Not an optimiser: a grid over the few settings that matter,
each scored against the targets, and the ruled-out region kept.

Settings (all multipliers on the logged priors of params/government.yaml; the family differences of A-GV2 stay as priors):
  cost_scale (A-GV23)   scales the cost term of U
  base_scale (A-GV16)   scales the base appeal by importance
  signal_scale (A-GV2)  scales w_ideo, w_vote, w_press, w_crisis, w_for, w_lead of every family together
  temperature (A-GV11)  the softmax temperature
Targets, measured in the G-BT1 run over the real Kerala governments 1957-75 (gbt_real.py):
  (a) the G-BT1 score (report; the bar is 50%, the baseline the random run),
  (b) executive measures 4-15 a year and major bills 1-3 a session, i.e. 3-9 acts a year with three agenda months (legislature RESEARCH.md),
  (c) deficits not pinned at the rule's ceiling every year, and (d) head shares inside the research ranges: checked in the live runs
      (item 5 and the gate runs), not here.
A setting is `plausible` when (b) holds. Run from sim/: `python -m backtests.calibrate_gov OUT.json [n_seeds]`.
"""
from __future__ import annotations

import copy
import itertools
import json
import sys

from backtests.gbt_real import Harness
from kerala_sim.world.kits import agent as ag

GRID = {"cost_scale": [0.05, 0.15, 0.4, 1.0], "base_scale": [1.0, 3.0, 8.0], "signal_scale": [1.0, 2.0, 4.0], "temperature": [0.1, 0.25, 0.5]}
EXEC_BAND, BILL_BAND = (4.0, 15.0), (3.0, 9.0)        # a year


def apply(cfg: dict, s: dict) -> dict:
    c = copy.deepcopy(cfg)
    c["cost_scale"], c["base_scale"] = s["cost_scale"], s["base_scale"]
    c["choice"]["temperature"] = s["temperature"]
    for fam in c["weights"].values():
        for k in ("w_ideo", "w_vote", "w_press", "w_crisis", "w_for", "w_lead"):
            fam[k] = fam[k] * s["signal_scale"]
    return c


def search(n_seeds: int = 10, out_path: str | None = None, grid: dict | None = None) -> list:
    grid = grid or GRID
    base_cfg = ag.load_config()
    h = Harness("kerala", ("transplant", "mirror"), cfg=base_cfg)
    random_score = h.score(n_seeds, "random", base_cfg)["score"]
    rows = []
    for vals in itertools.product(*grid.values()):
        s = dict(zip(grid, vals))
        cfg = apply(base_cfg, s)
        r = h.score(n_seeds, "agent", cfg)
        ok_b = EXEC_BAND[0] <= r["executive_per_year"] <= EXEC_BAND[1] and BILL_BAND[0] <= r["bills_per_year"] <= BILL_BAND[1]
        rows.append({**s, "score": round(r["score"], 4), "executive_per_year": round(r["executive_per_year"], 2), "bills_per_year": round(r["bills_per_year"], 2),
                     "decoys_per_run": round(r["decoys_chosen_per_run"], 2), "plausible_b": bool(ok_b), "random_score": round(random_score, 4)})
        if out_path:
            json.dump(rows, open(out_path, "w"), indent=1)
    return rows


if __name__ == "__main__":
    rows = search(int(sys.argv[2]) if len(sys.argv) > 2 else 10, sys.argv[1] if len(sys.argv) > 1 else None)
    ok = [r for r in rows if r["plausible_b"]]
    print(f"{len(rows)} settings, {len(ok)} inside the choice-count bands (b); random baseline {rows[0]['random_score']}")
    for r in sorted(ok, key=lambda r: -r["score"])[:15]:
        print(r)

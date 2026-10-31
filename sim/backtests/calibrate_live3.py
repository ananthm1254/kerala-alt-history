"""Live coarse history matching of the government agent with the agenda dynamics (T-0076 item 5): each setting is run in the native World
1952-01..1956-12 (one seed, the gate steer) and scored on the choice counts of every year:
  executive measures 4-15 a year with no year above 15; major bills 1-3 a session, i.e. at least 3 and at most 9 a year (three agenda months);
and, reported only, the deficit over the rule's ceiling and the G-BT1 score of the same base, cost and temperature settings.
Settings: the salience threshold (A-GV25), base_scale (A-GV16), the softmax temperature (A-GV11) and cost_scale (A-GV23).
Run from sim/: `python -m backtests.calibrate_live3 OUT.json [procs]`.
"""
from __future__ import annotations

import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from backtests.calibrate_gov import apply
from backtests.gbt_real import Harness
from kerala_sim.world import gate_c
from kerala_sim.world.kits import agent as ag

GRID = {"threshold": [0.10, 0.15, 0.20, 0.30], "base_scale": [1.0, 2.0, 4.0], "temperature": [0.25, 0.5], "cost_scale": [1.0, 2.0]}
END = "1956-12"


def live(s: dict) -> dict:
    ov = {"cost_scale": s["cost_scale"], "base_scale": s["base_scale"], "choice": {"temperature": s["temperature"]}, "salience": {"threshold": s["threshold"]}}
    r = gate_c.run_seed((1952, END, ov))
    yrs = r["per_year"]
    ex = {y: v["exec"] for y, v in yrs.items()}
    bi = {y: v["bills"] for y, v in yrs.items()}
    ratio = []
    for v in yrs.values():
        b = v.get("budget")
        if b:
            ratio.append(round(b["deficit_lakh"] / (0.015 * b["revenue_lakh"] / 0.07), 2))
    return {**s, "exec_by_year": ex, "bills_by_year": bi, "deficit_over_ceiling": ratio, "chosen": len(r["chosen"]),
            "exec_ok": bool(all(4 <= v <= 15 for v in ex.values())), "bills_ok": bool(all(3 <= v <= 9 for v in bi.values())),
            "exec_misses": int(sum(not 4 <= v <= 15 for v in ex.values())), "bills_misses": int(sum(not 3 <= v <= 9 for v in bi.values()))}


def main(out: str, procs: int = 12) -> list:
    settings = [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        rows = list(ex.map(live, settings))
    base_cfg = ag.load_config()
    h = Harness("kerala", ("transplant", "mirror"), cfg=base_cfg)
    for r in rows:
        r["g_bt1"] = round(h.score(10, "agent", apply(base_cfg, {**r, "signal_scale": 1.0}))["score"], 4)
    json.dump(rows, open(out, "w"), indent=1)
    return rows


if __name__ == "__main__":
    rows = main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12)
    for r in sorted(rows, key=lambda r: (r["exec_misses"] + r["bills_misses"])):
        print({k: v for k, v in r.items() if k not in ("deficit_over_ceiling",)})

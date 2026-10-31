"""Live coarse history matching of the government agent (T-0075a item 4): each setting is run in the native World 1952-01..1955-12 (one seed) and
scored on (b) choice counts (executive 4-15 a year, bills 3-9 a year i.e. 1-3 a session), (c) deficits against the rule's ceiling, (d) the health head's
share of the budget; and its G-BT1 score on the same setting. A setting is ruled out when (b) fails; (c) and (d) are reported. Settings are multipliers
on the logged priors (see calibrate_gov.py). Run from sim/: `python -m backtests.calibrate_live OUT.json [procs]`.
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

GRID = {"cost_scale": [0.25, 1.0], "base_scale": [1.0, 4.0], "signal_scale": [1.0, 3.0], "temperature": [0.25, 0.6]}
HEALTH = "institutions (health, research, KIRI)"


def live(s: dict) -> dict:
    ov = {"cost_scale": s["cost_scale"], "base_scale": s["base_scale"], "weights_scale": s["signal_scale"], "choice": {"temperature": s["temperature"]}}
    r = gate_c.run_seed((1952, "1955-12", ov))
    yrs = r["per_year"]
    ex = float(np.mean([v["exec"] for v in yrs.values()]))
    bi = float(np.mean([v["bills"] for v in yrs.values()]))
    ratio, health = [], []
    for v in yrs.values():
        b = v.get("budget")
        if b:
            rev = b["revenue_lakh"]
            ceiling = 0.015 * rev / 0.07
            ratio.append(b["deficit_lakh"] / ceiling)
            h = (b.get("heads") or {}).get(HEALTH)
            if h:
                health.append(h / b["spending_lakh"])
    return {**s, "executive_per_year": round(ex, 2), "bills_per_year": round(bi, 2), "deficit_over_ceiling": [round(x, 2) for x in ratio],
            "pinned_years": int(sum(x >= 0.95 for x in ratio)), "health_head_share": round(float(np.mean(health)), 4) if health else None,
            "chosen": len(r["chosen"]), "forks": len(r["forks"])}


def main(out: str, procs: int = 8) -> list:
    settings = [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        rows = list(ex.map(live, settings))
    base_cfg = ag.load_config()
    h = Harness("kerala", ("transplant", "mirror"), cfg=base_cfg)
    for r in rows:
        r["g_bt1"] = round(h.score(10, "agent", apply(base_cfg, r))["score"], 4)
        r["plausible_b"] = bool(4.0 <= r["executive_per_year"] <= 15.0 and 3.0 <= r["bills_per_year"] <= 9.0)
        r["pinned_all_years"] = r["pinned_years"] >= len(r["deficit_over_ceiling"]) > 0
    json.dump(rows, open(out, "w"), indent=1)
    return rows


if __name__ == "__main__":
    rows = main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
    for r in rows:
        print(r)

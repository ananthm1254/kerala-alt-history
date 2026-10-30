"""Gate B retro-fill bundle data (T-0064 item 4, D7 sections 3.4 and 6): the conditioned shadow engines over 1947-08..1951-12.

A fresh run from 1947-08 (seed 1950, canon imports) as P' runs it (backtests/bt_phaseA_1949_51.step_range), carried past the February
1951 politics halt to 1951-12 (the halt is cleared and recorded). Canon-facing engines import canon in every month; the deep engines
run shadow and conditioned, so their offsets, clashes and detail are what the amendment bundle shows. Nothing is written under sim/runs.

Output: backtests/gate_b/retrofill.json (per engine: offsets, clashes, and the month or year detail) and retrofill_months.csv.
Usage (from sim/, PYTHONPATH=.): python backtests/gate_b_retrofill.py"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from kerala_sim import paths
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels

OUT = Path(__file__).parent / "gate_b"
SEED = 1950


def plain(x):
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, np.ndarray):
        return x.round(6).tolist()
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x


def state_of(w, key: str):
    """The shadow store first (a shadow engine writes there in 1949-51), then the public state."""
    owner, sub = key.split(".", 1)
    for store in (w.shadow, w.state):
        v = (store.get(owner) or {}).get(sub)
        if v is not None:
            return plain(v)
    return None


MONTH_KEYS = ("health.month", "labour.month", "econ_m.month", "agriculture_v2.food", "money_v2.month", "rbk.sheet", "disasters.month", "climate.month")


def main():
    """A fresh run loads the drivers' real India WPI (Money.init), so its 1951-03..12 prices are the money/prices proposal's
    legacy-rule path: the approved 1951 replay started from a saved World, never ran Money.init and kept WPI flat at 376."""
    OUT.mkdir(exist_ok=True)
    t0, sfx = time.time(), ""
    w = runner.make_world(seed=SEED)
    months, halts = {}, []
    for lb in labels("1947-08", "1951-12"):
        runner.step_month(w, Tick(int(lb[:4]), int(lb[5:7])), canon_source=CanonSource())
        rec = {"indicators": plain(w.history[lb]["indicators"]),
               "shadow_indicators": {k: plain(v.get("indicators", {})) for k, v in (w.history[lb].get("shadow") or {}).items()}}
        for k in MONTH_KEYS:
            rec[k] = state_of(w, k)
        months[lb] = rec
        if w.halt:
            halts.append({"label": lb, "halt": str(w.halt)})
            w.halt = None
    eng = w.by_key
    out = {"seconds": round(time.time() - t0, 1), "halts_cleared": halts, "engines": {}}
    for key in ("demography", "agriculture_v2", "health", "labour", "money_v2", "econ_m", "ledger"):
        e = eng.get(key)
        if e is None:
            out["engines"][key] = "<absent>"
            continue
        d = {}
        for attr in ("offsets", "clashes", "year_log", "month_log", "last", "wedges", "mult"):
            if hasattr(e, attr):
                d[attr] = plain(getattr(e, attr))
        out["engines"][key] = d
    out["ledger_1951_12"] = plain(w.state.get("ledger", {}))
    (OUT / f"retrofill{sfx}.json").write_text(json.dumps(out, indent=1, default=str))
    pd.DataFrame([{"period": k, **v["indicators"]} for k, v in months.items()]).to_csv(OUT / f"retrofill_months{sfx}.csv", index=False)
    (OUT / f"retrofill_months{sfx}.json").write_text(json.dumps(months, default=str))
    print("done", out["seconds"], "s; halts cleared:", halts)


if __name__ == "__main__":
    main()

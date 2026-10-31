"""Phase C smoke run (collab/PHASE-C-BATCH.md section 3): native months from the approved end-1951 World, with a summary of
the government agent's choices, budgets, bills, forks and any halt. `python -m kerala_sim.world.phasec_smoke 1952-01 1956-12 [seed]`.
Writes nothing to sim/runs; prints a JSON summary. Critical forks are recorded but do not stop the run (stop_on_fork off)."""
from __future__ import annotations

import json
import sys

from .canon import CanonSource
from .contract import Tick, labels
from .rng import Streams
from .runner import APPROVED_END_1951, make_world, step_month
from .state import World


def load_start(seed: int) -> World:
    w0 = make_world(seed=seed)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, seed
    w.streams = Streams(seed)
    w.halt = None
    w.run_id = "world-run"
    return w


def run_smoke(start: str = "1952-01", end: str = "1952-12", seed: int = 1952, stop_on_fork: bool = False) -> dict:
    w = load_start(seed)
    gov = w.by_key.get("government")
    if gov is not None:
        gov.stop_on_fork = stop_on_fork
    src = CanonSource()
    summary = {"seed": seed, "choices_per_year": {}, "budgets": {}, "bills_introduced": {}, "acts_passed": {}, "forks": [], "halt": None}
    for lbl in labels(start, end):
        y, m = int(lbl[:4]), int(lbl[5:])
        step_month(w, Tick(y, m), canon_source=src)
        if gov is not None:
            for c in w.state.get("government", {}).get("choices", []) or []:
                yr = summary["choices_per_year"].setdefault(str(y), {"executive": 0, "legislative": 0, "vote": 0})
                yr[c["pass"]] = yr.get(c["pass"], 0) + 1
                if c["pass"] == "legislative":
                    summary["bills_introduced"][str(y)] = summary["bills_introduced"].get(str(y), 0) + 1
                if c["pass"] == "vote" and c.get("passed"):
                    summary["acts_passed"][str(y)] = summary["acts_passed"].get(str(y), 0) + 1
            for f in w.state.get("government", {}).get("forks", []) or []:
                summary["forks"].append({"label": lbl, **f})
            b = w.state.get("government", {}).get("budget") or {}
            if b.get("label") == lbl:
                summary["budgets"][lbl] = {k: b[k] for k in ("envelope_lakh", "spending_lakh", "revenue_lakh", "deficit_lakh", "family")}
        if w.halt:
            summary["halt"] = w.halt
            break
    return summary


if __name__ == "__main__":
    a = sys.argv[1:]
    print(json.dumps(run_smoke(a[0] if a else "1952-01", a[1] if len(a) > 1 else "1952-12", int(a[2]) if len(a) > 2 else 1952), indent=1))

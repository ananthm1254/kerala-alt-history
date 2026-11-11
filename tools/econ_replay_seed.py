"""Seed the econ replay store for 1952-55 (T-0104 step 1, A-EC-G8).

Reads `econ.check.labour` of the four approved Worlds (the demography inputs each year was planned with) and the ledger
entries each held (effects, development, disasters, builds, government rows; the plain and the one-month-lagged channel),
and writes sim/params/econ_replay_1952_1955.json: {year: {"ext_labour": {pop, wpr, literacy}}, "ledger": [entries]}. The econ
engine merges it into its replay store for what the World's own store lacks. A World's ledger holds the entries of its own
years on (a year's government rows are gone from the next year's World), so the union over the four Worlds is the history;
entries with a year before the World's own are not taken (a rebuild's "too late" artefacts do not enter).

Usage (from sim/, PYTHONPATH=.):  python ../tools/econ_replay_seed.py [runs_root]
"""
from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

from kerala_sim import paths
from kerala_sim.econ import ledger as econ_ledger
from kerala_sim.world.runner import make_world
from kerala_sim.world.state import World

YEARS = (1952, 1953, 1954, 1955)


def approved_world(root: Path, y: int) -> World:
    w0 = make_world(seed=y)
    w = World.load(root / f"world-{y}-01_{y}-12-steer-s{y}" / "world_approved", w0.engines, w0.modes)
    w.engines, w.owner = w0.engines, w0.owner
    return w


# The government's budget rows (GB-<y>-*) and the disaster relief (DS-*) are made during year y, after that year's January plan: a ledger
# entry acts at the plan of its own year, so they were inert in the model the World lived and must not be replayed into a plan.
INERT = ("GB-", "DS-")
CHANNELS = ("effects.ledger", "development.ledger", "disasters.ledger", "builds.ledger", "government.ledger_rows")


def entries_of(w: World) -> list:
    e = w.by_key["econ"]
    w.snapshot_lag()
    fields = {f.name for f in dataclasses.fields(econ_ledger.Entry)}
    out = []
    for ch in CHANNELS:
        for pre in ("", "~"):
            out += [{k: x[k] for k in fields if k in x} for x in e._ledger_read(w, pre, ch)]
    return out


def main(root: Path) -> None:
    out, ledger = {}, {}
    for y in YEARS:
        w = approved_world(root, y)
        for ent in entries_of(w):
            if ent["year"] >= y and not ent["id"].startswith(INERT):
                ledger.setdefault(ent["id"], ent)
        lab = w.state["econ"]["check"]["labour"]
        assert lab["year"] == y, (y, lab["year"])
        out[str(y)] = {"ext_labour": {"pop": lab["pop_thousand"], "wpr": lab["wpr_pct"], "literacy": lab["literacy"]}}
    out["ledger"] = sorted(ledger.values(), key=lambda e: (e["year"], e["id"]))
    dst = paths.SIM / "params" / "econ_replay_1952_1955.json"
    dst.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {dst}: {len(ledger)} ledger entries")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else paths.RUNS)

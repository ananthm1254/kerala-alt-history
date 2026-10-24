from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

from kerala_sim import paths, runlog
from kerala_sim.paths import RUNS
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource

PERIODS_DIR = str(paths.SIM / "periods")
if PERIODS_DIR not in sys.path:
    sys.path.insert(0, PERIODS_DIR)
import y1951 as K

APPROVED = RUNS / "world-1951-03_1951-12-month-1951-s1951"

_REPLAY_CACHE = None


def replay_1951():
    """Load the World exactly as sim/periods/y1951_run.py does (import y1951 from sim/periods via sys.path; call
    K.load_world(1951); set w.run_id = "world-run"; runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())).
    Return w.history. Never call write_run (it writes into sim/runs)."""
    global _REPLAY_CACHE
    if _REPLAY_CACHE is None:
        w = K.load_world(1951)
        w.run_id = "world-run"
        runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())
        _REPLAY_CACHE = copy.deepcopy(w.history)
    return copy.deepcopy(_REPLAY_CACHE)


def normalise(history, run_id):
    """Apply write_run's two in-memory rewrites (events with run_id "world-run" get run_id and marker
    f"(S: {run_id})"; proposals' run_id likewise), drop each record's "shadow" key, then return
    json.loads(json.dumps(runlog._plain(...)))."""
    h = copy.deepcopy(history)
    for rec in h.values():
        for e in rec.get("events", []):
            if e.get("run_id") == "world-run":
                e["run_id"] = run_id
                e["marker"] = f"(S: {run_id})"
        for p in rec.get("proposals", []):
            if p.get("run_id") == "world-run":
                p["run_id"] = run_id
    clean_months = {
        lbl: {k: v for k, v in rec.items() if k != "shadow"}
        for lbl, rec in h.items()
    }
    return json.loads(json.dumps(runlog._plain(clean_months)))


def comparable(months: dict, approved: dict) -> dict:
    """Engines added after the approved run (here `params`) add rows to each record's "by_engine". Drop every
    by_engine key that is not in the approved record of the same month; everything else is compared whole."""
    out = copy.deepcopy(months)
    for lbl, rec in out.items():
        if lbl in approved and "by_engine" in rec and "by_engine" in approved[lbl]:
            rec["by_engine"] = {
                k: v for k, v in rec["by_engine"].items()
                if k in approved[lbl]["by_engine"]
            }
    return out


def test_parity_1951_months():
    history = replay_1951()
    norm = normalise(history, APPROVED.name)
    approved = json.loads((APPROVED / "months.json").read_text(encoding="utf-8"))
    comp = comparable(norm, approved)
    if comp != approved:
        diff_info = []
        for m in sorted(set(comp) | set(approved)):
            if comp.get(m) != approved.get(m):
                for k in sorted(set(comp.get(m, {})) | set(approved.get(m, {}))):
                    if comp.get(m, {}).get(k) != approved.get(m, {}).get(k):
                        diff_info.append(f"Month {m}, key {k}: {comp.get(m, {}).get(k)} != {approved.get(m, {}).get(k)}")
        assert False, "Parity mismatch in months:\n" + "\n".join(diff_info[:10])
    assert comp == approved


def test_parity_1951_indicators():
    history = replay_1951()
    indicators_list = [rec["indicators"] for rec in history.values()]
    df_new = pd.DataFrame(indicators_list)
    df_approved = pd.read_csv(APPROVED / "indicators.csv")
    pd.testing.assert_frame_equal(df_new, df_approved, check_exact=True)

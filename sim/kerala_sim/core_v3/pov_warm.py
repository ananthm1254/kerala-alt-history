"""A11 warm start (V3-440): the poverty measure's twelve-month rings, filled from a replay of the previous twelve months.

The approved 1963-12 snapshot predates the measure and carries no rings. When a run first ticks the Rust engine with lever `pov.warm_start` on, the measure live
at or before the month being run and no attempt yet (`sim.pov_warm` unset), this module replays the twelve months that end at the sim's last completed month, in memory, from the
monthly snapshots of the approved run (the approved December pickle for the month before January): for each month it loads the snapshot of the month
before, steps once and keeps the month's ring entries (`poverty_month_means`, `poverty_month_cost`, `poverty_month_urate`, filled by the observer in
econ-households). The twelve are handed to the engine as one `SeedPoverty` directive, which fills the rings when they are empty. Nothing is written to the
approved files. Each replayed month's GDP is checked against its snapshot's own; on any mismatch or a missing snapshot the warm start is abandoned
(`sim.pov_warm = "unavailable: reason"`) and the legacy figure is published until the window holds twelve real months (`econ_rs_core._write`)."""
from __future__ import annotations

import json
import pickle
from pathlib import Path

import numpy as np

from . import cuts


def _prev(label: str) -> str:
    y, m = int(label[:4]), int(label[5:7])
    return f"{y - 1}-12" if m == 1 else f"{y}-{m - 1:02d}"


def snapshot_path(label: str) -> Path:
    """The approved run's snapshot of the month `label` (the approved December pickle for a December)."""
    if label.endswith("-12"):
        p = cuts.v3_cut_path(f"v3:{label}")
        if p.is_file():
            return p
    meta = cuts.APPROVED / f"{label[:4]}-12" / "approved.json"
    run = json.loads(meta.read_text())["run"]
    return cuts.APPROVED.parent / run / "snapshots" / label / "sim.pkl"


def labels_back(last: str, n: int = 12) -> list[str]:
    out = [last]
    while len(out) < n:
        out.append(_prev(out[-1]))
    return out[::-1]


def replay_rings(last: str, n: int = 12) -> dict:
    """The ring entries of the `n` months ending at `last` (oldest first), replayed from the approved snapshots. Raises on a missing snapshot or
    a replayed month that differs from the snapshot's own."""
    from . import econ_rs_core as E
    from . import year as Y
    means, cost, urate = [], [], []
    orig = E._write
    got: dict = {}

    def w(s, eng, o):
        got.update({k: o[k] for k in ("poverty_month_means", "poverty_month_cost", "poverty_month_urate")})
        return orig(s, eng, o)
    E._write = w
    try:
        for lab in labels_back(last, n):
            before = pickle.loads(snapshot_path(_prev(lab)).read_bytes())
            Y.sync_levers(before)
            if lab.endswith("-01"):                                                # the year's first month starts as the run did: the steer applied once
                Y.apply_steer(before, Y.load_steer(int(lab[:4])), "approved", int(lab[:4]))
                Y.prime_seen(before)
                before.state.hist.setdefault("year_first_month", lab)
            got.clear()
            before.step()
            if before.state.label != lab or "poverty_month_means" not in got:
                raise RuntimeError(f"replay of {lab} gave {before.state.label}")
            after = pickle.loads(snapshot_path(lab).read_bytes())
            g0, g1 = float(before.m["gdp"]), float(after.m["gdp"])
            if abs(g0 - g1) > 1e-7 * abs(g1):
                raise RuntimeError(f"replayed {lab} gdp {g0} differs from the snapshot's {g1}")
            means.append(np.asarray(got["poverty_month_means"], float))
            cost.append(np.asarray(got["poverty_month_cost"], float))
            urate.append(float(got["poverty_month_urate"]))
    finally:
        E._write = orig
    return {"means": np.concatenate(means).tolist(), "cost": np.concatenate(cost).tolist(), "urate": urate}


def seed_directive(sim) -> dict | None:
    """The `SeedPoverty` directive for this tick, or None (lever off, rings already running, or already tried)."""
    try:
        if float(sim.L("pov.warm_start")) <= 0.0 or float(sim.L("pov.v2_live_from")) >= 999912.0:
            return None
    except (KeyError, ValueError):
        return None
    lab = sim.state.label                                                         # the month being run (the label advances before the tick)
    if getattr(sim, "pov_warm", None) is not None or int(lab[:4]) * 100 + int(lab[5:7]) > int(float(sim.L("pov.v2_live_from"))):
        return None                                                               # tried already, or the measure goes live later than this month
    from . import econ_rs_core as E
    try:
        rings = replay_rings(_prev(sim.state.label))
    except Exception as e:                                                        # noqa: BLE001 - any failure falls back to the legacy figure
        sim.pov_warm = f"unavailable: {type(e).__name__}: {e}"
        return None
    sim.pov_warm = "seeded"
    return E.directive("SeedPoverty", **rings)

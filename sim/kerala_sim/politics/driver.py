"""Driver for the politics step of a post-1947 period script (template; copy the loop into the period script or call
``run_period`` from it).

Inside the period's year loop, after demography / society / macro / economy / fiscal for year y::

    inp = periodkit.politics_inputs(y, growth, inflation, food, unemployment, union, soc_state, tenancy, ...)
    sig = pw.step_year(y, inp, rng_pol, politics_shocks)
    if pw.due(y) or sig["early_election"]:
        res = pw.run_election(y, rng_el)
    LEGIT[y] *= sig["legitimacy"]                      # steering: legitimacy into the fiscal / unrest blocks
    unrest_hazard[y] += sig["unrest"]                  # movements' support x radicalism into the unrest engine

and at the end ``pw.save(run.dir)`` inside a ``Run("pol", period, seed)`` (canon) or to scratch. Everything in
``pw.proposals`` goes into the period proposal for the user (splits, foundings, falls, hung Assemblies, unrest,
movements); none of it is applied until approved and written as a politics shock.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .. import shocks as shk
from ..paths import RUNS
from . import report
from .world import PoliticalWorld


def run_period(state: Path, years: range, inputs_fn, seed: int, canon: bool = False, out: Path | None = None,
               include_proposed: bool = False, system: str | None = None) -> dict:
    """Run the politics engine alone over ``years``. ``inputs_fn(y) -> dict`` gives the yearly inputs (from the other
    engines in a real period script). Returns signals, elections and proposals; saves the end state to ``out``."""
    pw = PoliticalWorld.load(state)
    sh = [s for s in shk.load() if s.get("engine") == "politics"]
    if include_proposed and not canon:
        for s in sh:
            s["approved"] = True
    rng_pol, rng_el = np.random.default_rng(seed), np.random.default_rng(seed + 1)
    sigs, els = [], []
    for y in years:
        sig = pw.step_year(y, inputs_fn(y), rng_pol, sh)
        sigs.append(sig)
        if pw.due(y) or sig["early_election"]:
            res = pw.run_election(y, rng_el, system=system)
            els.append({"year": y, "table": report.results(res), "seats": {k: v["seats"] for k, v in res["parties"].items()},
                        "shares": {k: v["share"] for k, v in res["parties"].items()}, "government": res.get("government"),
                        "result": res})
    if out is not None:
        pw.save(out)
    return {"world": pw, "signals": sigs, "elections": els, "proposals": pw.proposals}


def proposals_md(props: list, since: int = 0) -> str:
    rows = [p for p in props if p["year"] >= since]
    if not rows:
        return "(no proposals)"
    return "\n".join(f"- **{p['year']}** ({p['kind']}, p={p['p']:.2f}): {p['text']}  `{p['id']}`" for p in rows)

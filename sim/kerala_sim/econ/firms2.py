"""Firms block v2 (DESIGN section 4, packet E1-5): wraps ``engines/firms.py`` and seeds it from the approved end-1947 state.

The canon firms run (``runs/firms-1938-1947-s1938``) saved capital by sector and owner, the top groups, and yearly totals
(469 groups, 548,000 modern workers, state share 53.5% in 1947) but not the full group list. ``seed_1948`` rebuilds the
groups outside the saved top as a tail that matches every saved total exactly (A-EC39), then ``step`` advances the unchanged
firms engine one year at a time. firms.py keeps its units (lakh Rs at 1913 prices); the econ pipeline passes real GDP in
those units and takes back summary rows. The state's enterprise return stays in fiscal.py (calibrated to the ME 1124
budget); firms2 only supplies the state's capital stock so the return grows with it.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import yaml

from ..engines import firms
from ..paths import SIM
from . import benchmark
from kerala_sim import yamlcache

PARAMS = SIM / "params" / "econ_firms_migration.yaml"


def load_params() -> dict:
    return yamlcache.load(PARAMS)


def _run_dir():
    return benchmark.FIRMS.parent


def canon_row_1947() -> pd.Series:
    df = pd.read_csv(_run_dir() / "firms.csv")
    return df[df.year == 1947].iloc[0]


def seed_1948(seed: int = 1948, par: dict | None = None) -> dict:
    """The firms state at the start of 1948: K by sector and owner exactly as saved, groups = saved top + tail."""
    par = par or load_params()
    fp = firms.load_params()
    run = _run_dir()
    sec = json.loads((run / "sectors.json").read_text(encoding="utf-8"))
    top = json.loads((run / "groups_top.json").read_text(encoding="utf-8"))
    row = canon_row_1947()
    st = {"year": 1948, "K": {s: {o: float(sec[s].get(o, 0.0)) for o in firms.OWNERS} for s in fp["sectors"]},
          "groups": [], "d": float(row.deposits_gdp), "panics": [], "next_id": 1}
    held = dict.fromkeys(fp["sectors"], 0.0)
    for g in top:
        K = {s: float(v) for s, v in g["sectors"].items()}
        st["groups"].append({"id": g["id"], "founded": g["founded"], "community": g["community"], "home": g["home"],
                             "K": K, "bank": bool(g["bank"]), "alive": True})
        for s, v in K.items():
            held[s] += v
    st["next_id"] = max(g["id"] for g in top) + 1
    rng = np.random.default_rng(seed)
    n_tail = int(row.n_groups) - len(top)
    rest = {s: max(0.0, st["K"][s]["kerala"] - held[s]) for s in fp["sectors"]}
    tot = sum(rest.values())
    homes = [s for s in rest if rest[s] > 0]
    wts = np.array([rest[s] for s in homes]) / tot
    n_by = {s: 0 for s in homes}
    for s in rng.choice(homes, size=n_tail, p=wts):
        n_by[str(s)] += 1
    for s in homes:
        n = n_by[s]
        if n == 0:                       # a sector with capital but no group gets one
            n = n_by[s] = 1
        sizes = rng.lognormal(0.0, par["firms"]["tail_sigma"], n)
        sizes = sizes / sizes.sum() * rest[s]
        for size in sizes:
            firms._new_group(st, rng, fp, s, float(size), 1947)
    return st


def totals(st: dict) -> dict:
    fp = firms.load_params()
    tot = {o: sum(st["K"][s][o] for s in st["K"]) for o in firms.OWNERS}
    modern = sum(tot.values())
    return {"modern_K": modern, "K_state": tot["state"], "state_share": tot["state"] / modern,
            "employment": sum(sum(st["K"][s].values()) * fp["sectors"][s]["labour"] for s in st["K"]),
            "n_groups": sum(1 for g in st["groups"] if g["alive"])}


def step(st: dict, year: int, gdp_real_lakh: float, lit: float, tot: float, rng: np.random.Generator,
         policy: dict | None = None, par: dict | None = None) -> dict:
    """One year of the unchanged firms engine; returns its summary row."""
    par = par or load_params()
    pol = dict(par["firms"]["policy"])
    pol.update(policy or {})
    return firms.step(st, firms.load_params(), rng, year, pol, lit, gdp_real_lakh, tot)

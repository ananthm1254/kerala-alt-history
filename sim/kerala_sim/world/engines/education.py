"""D24 education engine in the World (sim/design/D24-education-research.md). Phase `social`, every month, after demography and
society. Off to 1958, shadow from 1959-01 (params/world_modes.yaml): nothing reads it.

E0 (T-0142 P4):
  * the first month it runs, it builds the attainment stock on demography's grid (kerala_sim/education/stock.py) from society's
    rows for the year (A-ED-1..6, A-ED-10): literacy by division x sex exactly as society's, by cohort with the real 1901-61
    gradient, split over nine levels;
  * every month it ages the stock like the cohort kit and rescales it to demography.N (A-ED-8, A-ED-9), so sums tie exactly;
  * it publishes education.stock (literacy, levels, mean years) every month and education.register (institutions) in January.
Parameters: params/education.yaml, overridden by dated levers `education.*` (policy/params/education.yaml).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ... import paths, yamlcache
from ...education import stock
from .. import crosswalk
from ..contract import BaseEngine, Result, Tick
from ..errors import ShadowLeak
from ..levers import overlay

FILE = paths.SIM / "params" / "education.yaml"


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "education", label)
    return p


def register(p: dict) -> list[dict]:
    f = (p.get("register") or {}).get("file")
    if not f:
        return []
    path = paths.SIM / f if not str(f).startswith("params/") else paths.SIM / f
    return list(yamlcache.load(path) or []) if path.exists() else []


class Education(BaseEngine):
    key = "education"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("demography", "society")
    reads = ("demography.N", "society.rows")
    writes = ("education.stock", "education.register")

    def __init__(self) -> None:
        self.C: np.ndarray | None = None
        self.opened: str | None = None
        self.ks: dict = {}

    def _get(self, world, path):
        try:
            return world.get(path, self.key)
        except (KeyError, ShadowLeak):
            return None

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        N = self._get(world, "demography.N")
        if N is None:
            return Result()
        N = np.asarray(N, float)
        sd = crosswalk.slot_division(tick.year)
        assumptions = []
        if self.C is None:
            rows = self._get(world, "society.rows") or []
            rows = [r for r in rows if int(r.get("year", tick.year)) == max(int(x.get("year", 0)) for x in rows)] if rows else []
            if not rows:
                return Result()
            self.C, self.ks = stock.opening(N, sd, rows, p["opening"], tick.year, len(p["levels"]))
            self.opened = tick.label
            assumptions += ["A-ED-1", "A-ED-2", "A-ED-3", "A-ED-5", "A-ED-6", "A-ED-10"]
        else:
            self.C = stock.rescale(stock.age_month(self.C), N, sd)
            assumptions += ["A-ED-8", "A-ED-9"]
        S = stock.summary(self.C, sd, p["levels"], p["years_of_schooling"])
        S.update({"year": tick.year, "month": tick.month, "opened": self.opened})
        world.put("education.stock", S, self.key)
        if tick.month == 1 or tick.label == self.opened:
            world.put("education.register", register(p), self.key)
        ind = {"edu_lit_5plus_pct": round(100 * S["lit_5plus"], 2), "edu_lit_15plus_pct": round(100 * S["lit_15plus"], 2),
               "edu_mean_years_15plus": round(S["mean_years_15plus"], 3),
               "edu_secondary_plus_15plus_pct": round(100 * sum(S["level_share_15plus"][lv] for lv in p["levels"][4:]), 2)}
        return Result(indicators=ind, assumptions=assumptions)

    def save(self, folder: Path) -> None:
        if self.C is None:
            return
        folder.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(folder / "education_stock.npz", C=self.C.astype(np.float32))
        (folder / "education.json").write_text(json.dumps({"opened": self.opened, "ks": self.ks}, indent=1), encoding="utf-8")

    def load(self, folder: Path) -> None:
        z = folder / "education_stock.npz"
        if z.exists():
            with np.load(z) as npz:
                self.C = np.array(npz["C"], dtype=float)
            meta = json.loads((folder / "education.json").read_text(encoding="utf-8"))
            self.opened, self.ks = meta.get("opened"), meta.get("ks", {})

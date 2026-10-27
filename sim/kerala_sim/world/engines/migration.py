"""Migration between settlement classes (T-0063; D9 4.2; U01 U02). Native from 1952-01 (phase `physical`, after demography; off before: canon moves nobody between classes).

Each month a share of the rural people moves to the towns of their taluk and a share of the town people to the cities (kits/migration.py; params/migration.yaml): the annual rates (A-MG-1) times
the job-chance factor (A-MG-3: labour's unemployment now over its rate at the handover), with young adults weighted up (A-MG-2). People are moved, not created: the demography array's total is
unchanged. Writes migration.month {moved_rural_town, moved_town_city, urban_share, town_share, city_share, factor}.
Not built (NEEDS-DATA, see the yaml): amenities, the network of earlier movers, travel time, the census-town reclassification, U08 (politics' urban shares) and U09 (urban and rural CPI).
"""
from __future__ import annotations

import functools

import numpy as np
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..kits import migration as mk


@functools.lru_cache(maxsize=None)
def config() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "migration.yaml").read_text(encoding="utf-8"))


def urban_shares(N: np.ndarray) -> dict:
    tot = float(N.sum())
    if tot <= 0.0:
        return {"urban": 0.0, "town": 0.0, "city": 0.0}
    return {"urban": float(N[:, 1:].sum()) / tot, "town": float(N[:, 1].sum()) / tot, "city": float(N[:, 2].sum()) / tot}


class Migration(BaseEngine):
    key = "migration"
    cadence = frozenset({"M"})
    phase = "physical"
    after = ("demography",)
    reads = ("~labour.month",)
    writes = ("migration.month",)
    posts = ()

    def __init__(self) -> None:
        self.u0: float | None = None

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        dem = world.by_key.get("demography")
        core = getattr(dem, "core", None)
        if core is None or core.N is None:
            return Result()
        cfg = config()
        try:
            u = float((world.get("~labour.month", self.key) or {}).get("unemployment_rate") or 0.0)
        except KeyError:
            u = 0.0
        if self.u0 is None and u > 0.0:
            self.u0 = u
        factor = mk.job_chance_factor(u, self.u0 if self.u0 is not None else u, cfg["job_chance_elasticity"])
        aw = cfg["age_weights"]
        N = core.N
        w = mk.age_weights(N.shape[2], aw["lo"], aw["hi"], aw["off_peak"])
        moved = {}
        for name, (frm, to) in (("rural_to_town", (0, 1)), ("town_to_city", (1, 2))):
            rate = mk.monthly_rate(cfg["rates"][name], factor)
            frac = mk.mover_fractions(N[:, frm].sum(axis=0), rate, w)               # (A,)
            take = N[:, frm] * frac[None, :, None, None]
            N[:, frm] -= take
            N[:, to] += take
            moved[name] = float(take.sum())
        sh = urban_shares(N)
        world.put("migration.month", {"label": tick.label, "moved": moved, "factor": factor, **{f"{k}_share": v for k, v in sh.items()}}, self.key)
        return Result(indicators={"urban_share_pct": round(100 * sh["urban"], 3), "migrants_rural_town": round(moved["rural_to_town"], 0),
                                  "migrants_town_city": round(moved["town_to_city"], 0)},
                      assumptions=["A-MG-1", "A-MG-2", "A-MG-3"])

    def save(self, folder) -> None:
        import json
        from pathlib import Path
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "migration.json").write_text(json.dumps({"u0": self.u0}), encoding="utf-8")

    def load(self, folder) -> None:
        import json
        from pathlib import Path
        p = Path(folder) / "migration.json"
        if p.is_file():
            self.u0 = json.loads(p.read_text(encoding="utf-8"))["u0"]

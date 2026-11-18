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
from kerala_sim import yamlcache


@functools.lru_cache(maxsize=None)
def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "migration.yaml"))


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
        fac_slot = self._division_factors(world, tick, cfg, N.shape[0])                # D23 L1b (A-LK-8): None unless live
        for name, (frm, to) in (("rural_to_town", (0, 1)), ("town_to_city", (1, 2))):
            if fac_slot is None:
                rate = mk.monthly_rate(cfg["rates"][name], factor)
                frac = mk.mover_fractions(N[:, frm].sum(axis=0), rate, w)               # (A,)
                take = N[:, frm] * frac[None, :, None, None]
            else:
                take = np.zeros_like(N[:, frm])
                for f in np.unique(fac_slot):
                    k = fac_slot == f
                    frac = mk.mover_fractions(N[k, frm].sum(axis=0), mk.monthly_rate(cfg["rates"][name], float(f)), w)
                    take[k] = N[k, frm] * frac[None, :, None, None]
            N[:, frm] -= take
            N[:, to] += take
            moved[name] = float(take.sum())
        sh = urban_shares(N)
        world.put("migration.month", {"label": tick.label, "moved": moved, "factor": factor, **{f"{k}_share": v for k, v in sh.items()}}, self.key)
        return Result(indicators={"urban_share_pct": round(100 * sh["urban"], 3), "migrants_rural_town": round(moved["rural_to_town"], 0),
                                  "migrants_town_city": round(moved["town_to_city"], 0)},
                      assumptions=["A-MG-1", "A-MG-2", "A-MG-3"])

    def _division_factors(self, world, tick: Tick, cfg: dict, n_slots: int):
        """D23 L1b (A-LK-8): the job-chance factor of each taluk slot from its division's unemployment (labour.month by_division) against
        the division's rate in the first month the link acted; None while links.migration_pull is off or the rates are missing."""
        from .. import links
        if not links.live(world, "migration_pull", tick.label):
            return None
        try:
            bd = (world.get("~labour.month", self.key) or {}).get("by_division")
        except KeyError:
            bd = None
        if not bd:
            return None
        from ..crosswalk import DIVISIONS, slot_division
        if getattr(self, "u0_div", None) is None:
            self.u0_div = {d: float(v["unemployment_rate"]) for d, v in bd.items()}
        sd = np.asarray(slot_division(tick.year))[:n_slots]
        out = np.ones(n_slots)
        for i, d in enumerate(DIVISIONS):
            if d in bd:
                u, u0 = float(bd[d]["unemployment_rate"]), self.u0_div.get(d, float(bd[d]["unemployment_rate"]))
                out[sd == i] = mk.job_chance_factor(u, u0, cfg["job_chance_elasticity"])
        return out

    def save(self, folder) -> None:
        import json
        from pathlib import Path
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        d = {"u0": self.u0}
        if getattr(self, "u0_div", None) is not None:          # D23 L1b, only once the link has acted
            d["u0_div"] = self.u0_div
        (folder / "migration.json").write_text(json.dumps(d), encoding="utf-8")

    def load(self, folder) -> None:
        import json
        from pathlib import Path
        p = Path(folder) / "migration.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.u0 = d["u0"]
            self.u0_div = d.get("u0_div")

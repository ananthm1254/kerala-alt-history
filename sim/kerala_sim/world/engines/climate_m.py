from __future__ import annotations

from ..contract import BaseEngine, Result, Tick
from ...monthly import economy_m as eco


class ClimateMonthly(BaseEngine):
    key = "climate"
    cadence = frozenset({"M"})
    writes = ("climate.month",)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        cl = eco.climate_month(tick.year, tick.month)
        if world.v2("agriculture", tick.label):
            cl["by_div"] = eco.climate_by_division(tick.year, tick.month)   # T-0053 item 1: published from the v2 switch only
        world.put("climate.month", cl, self.key)
        return Result(indicators={"rain_mm": cl["rain_mm"], "rain_pct_normal": round(100 * cl["ratio"])})

    def load_canon(self, world, tick: Tick, canon) -> Result:
        world.put("climate.month", canon.month(tick.label).record["climate"], self.key)
        return Result()

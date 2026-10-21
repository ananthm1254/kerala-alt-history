from __future__ import annotations

from ..contract import BaseEngine, Result, Tick
from ...monthly import festivals


class Festivals(BaseEngine):
    key = "festivals"
    cadence = frozenset({"M"})
    writes = ("festivals.month",)

    def _get_month_festivals(self, year: int, month: int) -> list[dict]:
        d = festivals.year_dates(year)
        entries = []
        for name, val in d.items():
            dates = val if isinstance(val, list) else ([val] if val is not None else [])
            for dt_val in dates:
                if dt_val.year == year and dt_val.month == month:
                    entries.append({"name": name, "date": dt_val.isoformat()})
        entries.sort(key=lambda x: x["date"])
        return entries

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        entries = self._get_month_festivals(tick.year, tick.month)
        world.put("festivals.month", entries, self.key)
        return Result()

    def load_canon(self, world, tick: Tick, canon) -> Result:
        entries = self._get_month_festivals(tick.year, tick.month)
        world.put("festivals.month", entries, self.key)
        return Result()

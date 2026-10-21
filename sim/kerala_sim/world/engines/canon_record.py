from __future__ import annotations

from ..contract import BaseEngine, Result


class CanonRecord(BaseEngine):
    """Re-emits the approved month record in import mode, so an imported span's months.json equals the canon file.
    It is the only engine that re-emits canon events; other engines' load_canon only set their own state."""
    key = "canon"
    cadence = frozenset({"M"})
    writes = ("canon.month", "canon.label")

    def load_canon(self, world, tick, canon):
        cm = canon.month(tick.label)
        world.put("canon.month", cm.record, self.key)
        world.put("canon.label", tick.label, self.key)
        rec = cm.record
        ind = {k: v for k, v in rec["indicators"].items() if k != "period"}
        return Result(events=list(rec["events"]), draws=list(rec["draws"]), indicators=ind)

    def step(self, world, tick, due, rng):
        return Result()          # native months have no canon to pass on

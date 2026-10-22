"""The month's exogenous drivers as World state (P2-3). Runs in every mode (real-world facts are the same in canon and
alternate months); emits no events, draws or indicators, so approved months stay identical. A-DR1..3."""
from __future__ import annotations

from .. import drivers
from ..contract import BaseEngine, Result, Tick


class Drivers(BaseEngine):
    key = "drivers"
    cadence = frozenset({"M"})
    writes = ("drivers.month",)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        d = drivers.month(tick.label)
        world.put("drivers.month", d, self.key)
        return Result(assumptions=["A-DR1", "A-DR2", "A-DR3"] + d["overrides"])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return self.step(world, tick, [], None)

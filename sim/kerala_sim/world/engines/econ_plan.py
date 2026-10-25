"""econ_plan (T-0051 item 2, D2-ledger.md section 6.1): the January plan of the year, made in the decide phase so that econ_m
(market phase) posts January too. From the engine's v2 month (params/engine_versions.yaml, 1952-01) it replaces the plan call
that the annual `econ` engine made in its own January step (public phase, after econ_m). It reads only last month's values
(`~effects.ledger`, `~development.ledger`). The plan is published as `econ.plan`, which stays econ's path: the work is econ's
(EconAnnual.make_plan), this engine only moves it earlier in the month."""
from __future__ import annotations

from ..contract import BaseEngine, Result, Tick


class EconPlan(BaseEngine):
    key = "econ_plan"
    cadence = frozenset({"A"})
    phase = "decide"
    reads = ()         # last month's ledgers are read by EconAnnual.make_plan, which declares them as econ's reads
    writes = ()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if not world.v2("econ", tick.label):
            return Result()
        econ = world.by_key["econ"]
        proposals = econ.make_plan(world, tick.year, lag=True)
        return Result(proposals=proposals, assumptions=["A-WO2", "A-LG1", "A-LG2"])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

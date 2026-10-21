"""Interim monthly population: linear between approved annual anchors; after 1 Jan 1950 the 1949 growth rate continues. Replaced by demography v2.

Assumption registered:
- A-WO1: Interim monthly population
"""
from __future__ import annotations

import json

from ... import paths
from ..contract import BaseEngine, Result, Tick

POP0: float = 16.31e6 * (1 - 0.0244 * 4.5 / 12)
POP1: float = float(
    sum(
        json.loads(
            (paths.RUNS / "kickoff-1948-preview-s1948/kickoff.json").read_text(encoding="utf-8")
        )["demography"]["jan1949"].values()
    )
)
POP50: float = float(
    sum(
        json.loads(
            (paths.RUNS / "kickoff-1949-preview-s1949/kickoff.json").read_text(encoding="utf-8")
        )["demography"]["jan1950"].values()
    )
)


def population(y: int, m: int) -> float:
    if y < 1949:
        return POP0 + (POP1 - POP0) * ((y * 12 + m) - (1947 * 12 + 8)) / 17
    elif y == 1949:
        return POP1 + (POP50 - POP1) * (m - 1) / 12
    else:
        return POP50 * (POP50 / POP1) ** (((y - 1950) * 12 + (m - 1)) / 12)


class PopulationInterim(BaseEngine):
    key = "population"
    cadence = frozenset({"M"})
    writes = ("population.total",)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        pop = population(tick.year, tick.month)
        world.put("population.total", pop, self.key)
        return Result(indicators={"population_m": round(pop / 1e6, 3)}, assumptions=["A-WO1"])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        pop = population(tick.year, tick.month)
        world.put("population.total", pop, self.key)
        return Result()

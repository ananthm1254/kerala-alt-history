from __future__ import annotations

from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from ..errors import ModeError
from ...legislature.engine import Legislature
from .agriculture import prev_label


class LegislatureMonthly(BaseEngine):
    """Monthly legislature engine adapter wrapping kerala_sim.legislature.engine.Legislature."""

    key = "legislature"
    cadence = frozenset({"M"})
    calendar_keys = ("legislature", "legislation")
    reads = ("politics.approval", "politics.unrest", "econ.budget")
    writes = ("legislature.stats",)

    def __init__(self) -> None:
        self.leg: Legislature | None = None

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        prev = prev_label(tick.label)
        if canon.last_label(prev) != prev:
            raise ModeError("legislature handover only at the end of an approved span")

        state_path = canon.run_for(prev).legislature_state()
        if state_path is None or not Path(state_path).is_file():
            raise FileNotFoundError(f"Legislature state not found for canon span ending {prev}")
        self.leg = Legislature.load(state_path)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = tick.year
        m = tick.month

        self.leg.house.approval = world.get("politics.approval", self.key) / 100
        self.leg.house.unrest = world.get("politics.unrest", self.key)

        if m == 1:
            budget = world.get("econ.budget", self.key)
            if budget is not None and str(y) not in self.leg.fiscal:
                fiscal_data = {k: v for k, v in budget.items() if k != "year"}
                self.leg.set_fiscal(y, fiscal_data)

        r = self.leg.step((y, m), rng, [])
        for e in r["events"]:
            e["period"] = e["iso"][:7]

        world.put("legislature.stats", self.leg.stats.get(str(y), {}), self.key)

        return Result(
            events=r["events"],
            proposals=[{"engine": "legislature", **p} for p in r["proposals"]],
            indicators=r["indicators"],
        )

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        if self.leg is not None:
            self.leg.save(folder / "legislature_state.json")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "legislature_state.json"
        if p.is_file():
            self.leg = Legislature.load(p)

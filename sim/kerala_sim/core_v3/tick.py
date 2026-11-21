"""The monthly loop of core v3: a fixed order of cores, a keyed RNG per (seed, year, channel) and the ledger invariants every month.
Order inside a month (each core reads what the earlier ones wrote this month and the lagged values of the later ones):
world_boundary, demography_core, production_core, market_trade_core, households_core, state_fiscal_core, finance_ledger_core."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from kerala_sim.world.rng import stream

from .ledger import InvariantError, LedgerV3
from .levers import Levers
from .state import V3State


def next_label(label: str) -> str:
    y, m = int(label[:4]), int(label[5:7])
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return f"{y:04d}-{m:02d}"


@dataclass(slots=True)
class Sim:
    state: V3State
    levers: Levers
    seed: int = 1962
    shocks: bool = False              # canon mode (False): recorded weather and prices, no shocks (Gemini part 5, mode 0)
    ledger: LedgerV3 = None
    cores: list = field(default_factory=list)
    rec: dict = field(default_factory=dict)         # this month's record (written by the cores)
    history: list = field(default_factory=list)     # one record per month
    checks: list = field(default_factory=list)

    def rng(self, channel: str, label: str | None = None):
        """Keyed generator: one stream per (seed, year, channel); the month is part of the channel when given."""
        label = label or self.state.label
        key = channel if label is None else f"{channel}:{label[5:7]}"
        return stream(self.seed, int(label[:4]), key)

    def step(self) -> dict:
        s = self.state
        s.label = next_label(s.label)
        self.rec = {"label": s.label}
        self.ledger.begin_month()
        for core in self.cores:
            core.step(self)
        chk = self.ledger.check(s.label)
        self.rec["checks"] = chk
        s.ledger_pos = self.ledger.pos.copy()
        self.history.append(self.rec)
        return self.rec

    def run(self, months: int) -> list:
        for _ in range(months):
            self.step()
        return self.history

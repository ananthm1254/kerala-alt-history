"""Legacy monthly economy for Aug 1947 - Dec 1948: a wrapper around ``monthly/economy_m.py`` (not modified).

The approved run ``month-1947-1948-s1948`` drew its rice, price and note-issue months from ``economy_m`` with one input
that comes from outside it: the monthly population, interpolated linearly (A-DM1) between 15 Aug 1947 and 1 Jan 1949.
This module repeats that loop (climate -> food -> money) so the economic engine can seed 1948 from the same months and
so a test can show the reproduction is exact:

    pop_t   = pop0 + (pop1 - pop0) * (month_index_t - month_index_Aug1947) / 17          (A-DM1)
    food_t  = economy_m.food_month(...)      rice stock, imports, open-market premium (A-AG1 to A-AG8)
    money_t = economy_m.money_month(...)     Kerala CPI, bank rate, Reserve Bank notes (A-MO1 to A-MO5)
    the Reserve Bank of Kerala opens in January 1948 (approved canon)

Nothing here is a new assumption; the aggregates ``rice_imports_1948_t`` etc. feed the E0-5 benchmark SAM.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..monthly import economy_m as eco
from ..paths import RUNS

MONTHS = [(1947, m) for m in range(8, 13)] + [(1948, m) for m in range(1, 13)]
PREVIEW = "kickoff-1948-preview-s1948"
CANON_RUN = "month-1947-1948-s1948"
POP0_JAN1948 = 16.31e6          # persons, as in periods/y1947_1948_canon.py (A-DM1 back-cast to Aug 1947 at 2.44% a year)


def preview_population() -> tuple[float, float]:
    """(pop at 15 Aug 1947, pop at 1 Jan 1949) as the approved run used them."""
    pre = json.loads((RUNS / PREVIEW / "kickoff.json").read_text(encoding="utf-8"))
    return POP0_JAN1948 * (1 - 0.0244 * 4.5 / 12), float(sum(pre["demography"]["jan1949"].values()))


@dataclass
class LegacyResult:
    months: dict = field(default_factory=dict)           # "1947-08" -> {"climate","food","money","pop"}
    harvests: dict = field(default_factory=dict)

    def table(self) -> pd.DataFrame:
        rows = [{"period": k, "population": v["pop"], "cpi": v["money"]["cpi_kerala"], "wpi_india": v["money"]["wpi_india"],
                 "rice_stock_months": v["food"]["stock_months"], "rice_imports_t": v["food"]["imports_t"],
                 "rice_premium": v["food"]["open_market_premium"], "rbk_notes_crore": v["money"]["rbk_notes_crore"],
                 "bank_rate": v["money"]["bank_rate"]} for k, v in self.months.items()]
        return pd.DataFrame(rows)

    def year_total(self, year: int, key: str) -> float:
        return float(sum(v["food"][key] for k, v in self.months.items() if k.startswith(str(year))))

    def summary(self) -> str:
        t = self.table()
        return (f"Aug 1947 - Dec 1948: CPI {t.cpi.iloc[0]:.1f} -> {t.cpi.iloc[-1]:.1f} (peak {t.cpi.max():.1f}); "
                f"rice imports 1948 {self.year_total(1948, 'imports_t') / 1e6:.3f} Mt; "
                f"Reserve Bank notes Dec 1948 Rs {t.rbk_notes_crore.iloc[-1]:.1f} crore")

    def compare_with_run(self, run_id: str = CANON_RUN) -> list:
        """Differences against the saved months.json of an approved run (empty list = exact reproduction)."""
        saved = json.loads((RUNS / run_id / "months.json").read_text(encoding="utf-8"))
        bad = []
        for k, v in self.months.items():
            for block in ("climate", "food", "money"):
                for name, val in v[block].items():
                    if saved[k][block][name] != val:
                        bad.append((k, block, name, saved[k][block][name], val))
        return bad


def run_1947_48(pop0: float | None = None, pop1: float | None = None, seed: int | None = None) -> LegacyResult:
    """Replay the monthly climate/food/money loop. ``seed`` is accepted for CLI symmetry; the loop is deterministic."""
    p0, p1 = preview_population()
    pop0, pop1 = p0 if pop0 is None else pop0, p1 if pop1 is None else pop1
    fs, ms = eco.FoodState(), eco.MoneyState()
    harvests = {(c, s): eco.crop_outcome(c, s) for c, s in
                (("virippu", 1947), ("mundakan", 1947), ("puncha", 1948), ("virippu", 1948), ("mundakan", 1948),
                 ("puncha", 1949))}
    res = LegacyResult(harvests=harvests)
    for y, m in MONTHS:
        cl = eco.climate_month(y, m)
        pop = pop0 + (pop1 - pop0) * ((y * 12 + m) - (1947 * 12 + 8)) / 17
        food = eco.food_month(fs, y, m, pop, harvests)
        if (y, m) == (1948, 1):
            ms.rbk_open = True
        mo = eco.money_month(ms, y, m, food["open_market_premium"])
        res.months[f"{y}-{m:02d}"] = {"climate": cl, "food": food, "money": mo, "pop": pop}
    return res

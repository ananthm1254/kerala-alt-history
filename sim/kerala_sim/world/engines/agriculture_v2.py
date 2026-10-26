"""Agriculture v2 (T-0053, D11 R2): the shadow twin of the agriculture engine, and the month logic both engines share.

The twin runs in 1949-51 in shadow and conditioned (D7 section 3): each rice season's yield is solved (`A-CC-agriculture-<year>`, a
multiplier on the division-level season) so that its tonnes equal the canon harvest in the legacy `agriculture.harvests`. Bounds are
conditioning.yaml's default; an offset outside them is a clash record, used and never clipped. From 1952-01 the main engine takes
the twin's food stock at the handover (T-0050) and runs the same month logic with no offset.

Writes (twin): agriculture_v2.food, agriculture_v2.stock_t, agriculture_v2.offsets, agriculture_v2.clashes.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import yaml

from ... import paths
from ...monthly import economy_m as eco
from ..contract import BaseEngine, Result, Tick
from ..kits import crops as ck

HORIZON = 4                    # A-AG6: the import projection looks four months ahead (economy_m.food_month)
IMPORT_CAP_T = 60000.0         # A-AG6: the ports' and shipping limit a month


def load_conditioning_bounds() -> tuple[float, float]:
    cond = yaml.safe_load((paths.SIM / "params" / "conditioning.yaml").read_text(encoding="utf-8"))
    lo, hi = cond.get("default_bounds", [0.75, 1.25])
    return float(lo), float(hi)


@dataclass
class FoodV2:
    stock_t: float = 0.25e6
    imports_ytd_t: float = 0.0
    ration_share: float = 0.45
    rationing: bool = True
    log: list = field(default_factory=list)


def harvest_months(season: str) -> tuple[int, ...]:
    return eco.CROPS[season]["harvest"]


def season_of_harvest(season: str, y: int, m: int) -> int:
    """The year of the harvest of `season` in month m of year y (Mundakan's January harvest is of the year before)."""
    return y - 1 if (season == "mundakan" and m == 1) else y


def arrivals_month(y: int, m: int, tonnes_of) -> float:
    """Expected rice arrivals in month m (legacy rule: each season's tonnes spread over its harvest months)."""
    out = 0.0
    for season in eco.CROPS:
        if m in harvest_months(season):
            out += tonnes_of(season, season_of_harvest(season, y, m)) / len(harvest_months(season))
    return out


def premium(short: float, imports_t: float, need_t: float, rationing: bool) -> float:
    """A-AG7: the open-market premium (as economy_m.food_month)."""
    return (1.2 * short + 0.15 * imports_t / need_t) * (0.5 if rationing else 1.0)


def month_balance(fs: FoodV2, y: int, m: int, need_t: float, tonnes_of, tapioca_t: float = 0.0,
                  import_cap_t: float = IMPORT_CAP_T, arrival_loss: float = 0.0) -> dict:
    """One month of the rice account on `fs` (mutated): arrivals, the food balance of the kit with A-AG6's horizon, A-AG7's premium.
    `arrival_loss` (T-0053 item 6): a share of this month's arrivals lost to a bus event (flood, drought); the horizon is not changed."""
    arr = arrivals_month(y, m, tonnes_of) * (1.0 - float(arrival_loss))
    ahead = []
    yy, mm = y, m
    for _ in range(HORIZON):
        mm += 1
        if mm == 13:
            yy, mm = yy + 1, 1
        ahead.append(arrivals_month(yy, mm, tonnes_of) - need_t)
    rec = ck.food_balance(fs.stock_t, arr, need_t, tapioca_t=tapioca_t, import_cap_t=import_cap_t, ahead_net_t=ahead)
    fs.stock_t = rec["stock_t"]
    fs.imports_ytd_t += rec["imports_t"]
    rec["open_market_premium"] = premium(rec["shortfall"], rec["imports_t"], need_t, fs.rationing)
    rec["arrival_loss"] = float(arrival_loss)
    rec["period"] = f"{y}-{m:02d}"
    return rec


class AgricultureV2(BaseEngine):
    """The shadow twin: 1949-51, conditioned to the canon harvest; off outside."""
    key = "agriculture_v2"
    cadence = frozenset({"M"})
    phase = "physical"
    after = ("agriculture",)
    reads = ("population.total", "agriculture.harvests")
    writes = ("agriculture_v2.food", "agriculture_v2.stock_t", "agriculture_v2.offsets", "agriculture_v2.clashes")

    def __init__(self) -> None:
        self.fs = FoodV2()
        self.mult: dict[str, dict[str, float]] = {}       # year -> {season: yield multiplier}
        self.clashes: list[dict] = []
        self._tonnes: dict[tuple[str, int], float] = {}
        self.stepped = False                             # a twin that never ran (the approved end-1951 World) hands over nothing

    def _solve_year(self, world, y: int) -> None:
        """A-CC-agriculture-<year>: the yield multiplier per season so that the division-level season equals the canon harvest."""
        lo, hi = load_conditioning_bounds()
        try:
            canon = world.get("agriculture.harvests", self.key)
        except KeyError:
            canon = {}
        self.mult[str(y)] = {}
        for season in eco.CROPS:
            own = ck.rice_season_by_division(season, y)["total"]
            want = canon.get(f"{season}-{y}", {}).get("tonnes") if isinstance(canon.get(f"{season}-{y}"), dict) else None
            if want is None or own <= 0.0:
                mult = 1.0
            else:
                mult = float(want) / own
            if not (lo <= mult <= hi):
                self.clashes.append({"year": y, "season": season, "mult": mult, "bounds": [lo, hi], "used": True})
            self.mult[str(y)][season] = mult
            self._tonnes[(season, y)] = ck.rice_season_by_division(season, y, mult)["total"]

    def tonnes_of(self, season: str, y: int) -> float:
        if (season, y) not in self._tonnes:
            mult = self.mult.get(str(y), {}).get(season, 1.0)
            self._tonnes[(season, y)] = ck.rice_season_by_division(season, y, mult)["total"]
        return self._tonnes[(season, y)]

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y, m = tick.year, tick.month
        self.stepped = True
        if m == 1 or str(y) not in self.mult:
            self._solve_year(world, y)
        pop = float(world.get("population.total", self.key))
        need = pop * eco.RICE_NEED_PER_HEAD_T / 12
        tap = ck.tapioca_month_rice_eq()
        rec = month_balance(self.fs, y, m, need, self.tonnes_of, tapioca_t=tap)
        world.put("agriculture_v2.food", rec, self.key)
        world.put("agriculture_v2.stock_t", self.fs.stock_t, self.key)
        world.put("agriculture_v2.offsets", {"mult": self.mult, "tonnes": {f"{s}-{yy}": t for (s, yy), t in self._tonnes.items()}}, self.key)
        world.put("agriculture_v2.clashes", list(self.clashes), self.key)
        return Result(assumptions=["A-AG-v2-1", "A-AG-v2-2", "A-AG-v2-6", "A-AG-v2-7"] if m == 1 else [])

    def export_state(self) -> dict:
        if not self.stepped:
            return {}
        return {"stock_t": self.fs.stock_t, "imports_ytd_t": self.fs.imports_ytd_t,
                "ration_share": self.fs.ration_share, "rationing": self.fs.rationing}

    def import_v2_state(self, state: dict) -> None:
        if not state:
            return
        self.fs = FoodV2(stock_t=state["stock_t"], imports_ytd_t=state["imports_ytd_t"],
                         ration_share=state["ration_share"], rationing=state["rationing"])

from __future__ import annotations

import functools
import json
from pathlib import Path

import yaml

from ... import paths
from .. import drivers
from ..contract import BaseEngine, Result, Tick, parse_label
from ...monthly import economy_m as eco

RICE_SERIES = "rice_export"       # the drivers' rice price (Bangkok, Baht per 60 kg): the border price of imported rice
RICE_BASE_LABEL = "1948-07"       # the 1948 annual average (A-DR2 places a "year" row at July): the benchmark year of A-FB4


@functools.lru_cache(maxsize=None)
def import_cost_lakh_per_tonne() -> float:
    """A-FB4: the landed cost of imported rice in the 1948 benchmark year, from params/econ_benchmark_1948.yaml (Rs per
    tonne), in Rs lakh."""
    bench = yaml.safe_load((paths.SIM / "params" / "econ_benchmark_1948.yaml").read_text(encoding="utf-8"))
    return float(bench["accounts"]["rice_import_cost_rs_t"]) / 1e5


@functools.lru_cache(maxsize=None)
def _rice_price_1948() -> float:
    """The 1948 annual-average rice price, without overrides: the base of the index."""
    return float(drivers.price(RICE_SERIES, RICE_BASE_LABEL, ovr=[])[0])


def rice_price_index(label: str) -> float:
    """The drivers' rice price at `label` (with any driver overrides) over its 1948 annual average (1.0 in 1948)."""
    return float(drivers.price(RICE_SERIES, label)[0]) / _rice_price_1948()


def landed_cost_lakh_per_tonne(label: str) -> float:
    """A-FB4 indexed (T-0052 item 4): the 1948 landed cost moved with the drivers' rice price index. It changes the
    import post's amount only; the tonnage and agriculture's indicators do not depend on it."""
    return import_cost_lakh_per_tonne() * rice_price_index(label)


def prev_label(label: str) -> str:
    y, m = parse_label(label)
    if m == 1:
        return f"{y - 1}-12"
    return f"{y}-{m - 1:02d}"


class Agriculture(BaseEngine):
    key = "agriculture"
    cadence = frozenset({"M"})
    reads = ("population.total", "effects.import_cap_mult")
    writes = ("agriculture.food", "agriculture.harvests", "agriculture.stock_t")
    posts = ("import",)

    def __init__(self) -> None:
        self.fs = eco.FoodState()
        self.hv: dict[tuple[str, int], dict] = {}

    def _fill_harvests(self, year: int) -> None:
        for c in eco.CROPS:
            for s in range(1947, year + 2):
                if (c, s) not in self.hv:
                    self.hv[(c, s)] = eco.crop_outcome(c, s)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        self._fill_harvests(tick.year)
        pop = world.get("population.total", self.key)
        try:
            mult = world.get("effects.import_cap_mult", self.key)
        except KeyError:
            mult = 1.0
        food = eco.food_month(self.fs, tick.year, tick.month, pop, self.hv, import_cap_t=60000.0 * mult)
        world.put("agriculture.food", food, self.key)
        world.put("agriculture.stock_t", self.fs.stock_t, self.key)
        world.put("agriculture.harvests", {f"{c}-{s}": v for (c, s), v in self.hv.items()}, self.key)
        imports_t = float(food.get("imports_t", 0.0))
        cost_lakh = imports_t * landed_cost_lakh_per_tonne(tick.label)  # A-FB4, indexed to the rice price (T-0052)
        posts: list[dict] = []
        if cost_lakh > 0:
            posts.append({
                "kind": "import",
                "frm": "gov",
                "to": "row",
                "amount_lakh": cost_lakh,
            })
        return Result(
            indicators={
                "rice_stock_months": round(food["stock_months"], 2),
                "rice_imports_t": round(food["imports_t"]),
                "rice_open_market_premium": round(food["open_market_premium"], 3),
            },
            posts=posts,
        )

    def load_canon(self, world, tick: Tick, canon) -> Result:
        self._fill_harvests(tick.year)
        rec = canon.month(tick.label).record
        world.put("agriculture.food", rec["food"], self.key)
        world.put("agriculture.stock_t", rec["food"]["stock_t"], self.key)
        world.put("agriculture.harvests", {f"{c}-{s}": v for (c, s), v in self.hv.items()}, self.key)
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        prev = prev_label(tick.label)
        rec = canon.month(prev).record
        self.fs = eco.FoodState()
        self.fs.stock_t = rec["food"]["stock_t"]

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "stock_t": self.fs.stock_t,
            "ration_share": self.fs.ration_share,
            "rationing": self.fs.rationing,
            "imports_ytd_t": self.fs.imports_ytd_t,
        }
        (folder / "fs.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "fs.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.fs = eco.FoodState(
                stock_t=data["stock_t"],
                ration_share=data["ration_share"],
                rationing=data["rationing"],
                imports_ytd_t=data["imports_ytd_t"],
            )

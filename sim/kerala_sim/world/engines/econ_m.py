"""The monthly economy block (T-0045, D2-ledger.md section 6) in the World. Phase `market`. It spreads the annual
econ engine's planned year over twelve months (utilisation x Y*/12, incomes and taxes as shares of the annual flows)
and posts the sector incomes and spending to the ledger. It stays in shadow in every year until phase B (its posts then
sit in the shadow record and never reach the ledger).

Order: the annual `econ` engine (phase public) plans the year in its January step, after this engine's January step, so
the plan of year y is first visible in February: January is inactive here. Phase B must move the plan before the market
phase. Multipliers are all 1.0 (econ_monthly.yaml); no event feeds them yet. When native, December also closes the
year through EconAnnual.close_year()."""
from __future__ import annotations

from ...econ import monthly
from ..contract import BaseEngine, Result, Tick


class EconMonthly(BaseEngine):
    key = "econ_m"
    cadence = frozenset({"M"})
    phase = "market"
    reads = ("~econ.year", "~econ.plan")
    writes = ("econ_m.month",)
    posts = ("wage:", "tax:", "gov_purchase:", "transfer:")

    def __init__(self) -> None:
        self._year: int | None = None
        self._months: list[dict] = []
        self._cfg: dict | None = None

    def _plan(self, world, y: int):
        """The year's plan as econ publishes it (econ.plan, T-0048 item 9): the Plan and the model parameters it needs."""
        try:
            view = world.get("~econ.plan", self.key)   # lagged: the plan of January is read from February
        except KeyError:
            return None, None
        if view is None or view.year != y:
            return None, None
        return view, view.plan

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        model, plan = self._plan(world, tick.year)
        if plan is None:
            world.put("econ_m.month", {"label": tick.label, "active": False}, self.key)
            return Result()
        if self._year != tick.year:
            if self._cfg is None:
                self._cfg = monthly.load()
            mult = self._cfg.get("multipliers") or {}
            self._months = monthly.run_year(plan, model, profiles=monthly.profiles_from(self._cfg), mult=mult)
            self._year = tick.year
        mo = self._months[tick.month - 1]
        posts = monthly.posts_for(mo)
        world.put("econ_m.month", {
            "label": tick.label,
            "active": True,
            "output_value_crore": float(mo["output_value"][0]),
            "utilisation": [round(float(u), 6) for u in mo["utilisation"]],
        }, self.key)
        indicators = {
            "econ_m_output_value_lakh": round(float(mo["output_value"][0]) * monthly.LAKH_PER_CRORE, 1),
            "econ_m_wage_lakh": round(float(mo["wage"][0]) * monthly.LAKH_PER_CRORE, 1),
        }
        if tick.month == 12 and world.mode_of(self.key, tick.year) == "native":
            realised = monthly.year_totals(self._months)
            indicators.update(world.by_key["econ"].close_year(world, tick.year, realised))
        return Result(indicators=indicators, posts=posts, assumptions=["A-EM2"])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        world.put("econ_m.month", {"label": tick.label, "active": False}, self.key)
        return Result()

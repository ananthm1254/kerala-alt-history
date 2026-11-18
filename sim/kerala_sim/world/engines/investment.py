"""D16 phase 5 (T-0113): the investment register engine. Section "Phase 5 as built" of sim/design/D16-econ-phases-5-7.md.

Each month it collects every investment decision into one table (`world/investment.py`): the treasury's capital heads, the Development Fund's works, the state
enterprises' capex, the large firms' January decisions, new light-manufacturing units, planting, reinvested surplus of farms, small enterprise and trade, and housing.
It publishes `investment.month` and, in December, `investment.year` (from `phase5.shadow_from`). From `phase5.live_from` it also posts `investment:<investor>` as current
flows and the accounts count the register as spending (`expenditure.investment`). The engine draws no random number. Off before 1957 (params/world_modes.yaml).
Runs in the `public` phase after `development` so that the month's gov_purchase posts exist; households (social) read its posts frm hh in a live month.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ...econ.ledger import ANNUAL_PLAN_HEAD
from .. import investment as inv, phase567
from ..contract import BaseEngine, Result, Tick
from kerala_sim import yamlcache


class Investment(BaseEngine):
    key = "investment"
    cadence = frozenset({"M"})
    phase = "public"
    after = ("development", "firms_agent", "builds", "econ_m", "money", "demography")
    reads = ("econ_m.sector_month", "firms_agent.spend", "firms_agent.light", "builds.plantings", "~money.credit", "~demography.N", "econ.plan", "~rbk.sheet")
    writes = ("investment.month", "investment.year", "investment.trailing")
    posts = ("investment:", "share_issue")

    def __init__(self) -> None:
        self.months: list[dict] = []          # this year's month summaries (cleared each December)
        self.roll: list[dict] = []            # the last 12 month summaries (the annual model closes the year in December before this engine has run: it reads these to November)
        self.prev_pop: float | None = None
        self.prev_units: float | None = None
        self.credit_ref: float | None = None

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _get(self, world, path: str, default=None):
        try:
            v = world.get(path, self.key)
        except KeyError:
            return default
        return default if v is None else v

    def inputs(self, world, tick: Tick) -> dict:
        posts = (getattr(world, "month_record", None) or {}).get("posts", [])
        dev = sum(float(p.get("amount_lakh", 0.0)) for p in posts if p.get("kind") == "gov_purchase:development")
        state = sum(float(p.get("amount_lakh", 0.0)) for p in posts if p.get("kind") == "gov_purchase:firms_agent")
        view = world.by_key["econ"].plan_view(world, tick.year)
        treasury, treasury_plan = 0.0, 0.0
        if view is not None:
            treasury = float(np.asarray(view.plan.fs.capital, float).sum()) * 100.0 / 12.0
            ap = (getattr(view.plan.fs, "capital_items", None) or {}).get(ANNUAL_PLAN_HEAD)
            if ap is not None and getattr(view.plan.fs, "notes", {}).get("annual_plan"):
                treasury_plan = float(np.asarray(ap, float).sum()) * 100.0 / 12.0      # D21 F3: the Annual Plan line is already net of the Development Fund
                treasury -= treasury_plan
        spend = (self._get(world, "firms_agent.spend") or {}).get("lakh") or {}
        large = {s: float(v) for s, v in spend.items() if s != "state_enterprises"}
        light = self._get(world, "firms_agent.light") or {}
        units = float(light.get("units", 0.0)) if light else None
        new_units = 0.0
        if units is not None and self.prev_units is not None:
            new_units = max(units - self.prev_units, 0.0)
        if units is not None:
            self.prev_units = units
        sectors = (self._get(world, "econ_m.sector_month") or {}).get("sectors") or {}
        surplus = {s: float(v.get("surplus_lakh", 0.0)) for s, v in sectors.items() if s != "public_admin_edu_health"}
        credit = self._get(world, "~money.credit") or {}
        ci = credit.get("credit_index")
        if ci is not None and self.credit_ref is None:
            self.credit_ref = float(ci)
        N = self._get(world, "~demography.N")
        pop = float(np.asarray(N, float).sum()) if N is not None else None
        new_persons = 0.0
        if pop is not None and self.prev_pop is not None:
            new_persons = pop - self.prev_pop
        elif pop is not None:                                   # the first month has no previous reading: the growth rate of A-IN-5 stands in
            new_persons = pop * float(phase567.block("phase5")["housing"]["fallback_growth_per_year"]) / 12.0
        if pop is not None:
            self.prev_pop = pop
        cut = 0.0
        try:                                                        # D16 4.5: the over-target lever (off by default)
            import yaml
            from ... import paths
            ot = yamlcache.load((paths.SIM / "params" / "reserve_policy.yaml")).get("over_target")
            if ot and ot.get("mode", "none") != "none":
                sheet = self._get(world, "~rbk.sheet") or {}
                cut = inv.window_cut(ot, sheet.get("cover_nonindia_months"))
        except (OSError, ValueError):
            cut = 0.0
        return {"window_cut": cut, "development_lakh": dev, "state_lakh": state, "treasury_capital_lakh": treasury, "treasury_plan_lakh": treasury_plan, "large_spend": large, "light_new_units": new_units,
                "light_jobs_per_unit": 30.0, "planting_lakh": float((self._get(world, "builds.plantings") or {}).get("invest_lakh", 0.0)), "surplus": surplus,
                "credit_rel": self._credit_rel(credit, ci),
                "lend_rel": (float(phase567.block("phase5")["finance"]["rate_ref_lending"]) / float(credit["lending_rate"])) if credit.get("lending_rate") else 1.0, "new_persons": new_persons}

    def _credit_rel(self, credit: dict, ci) -> float:
        """The credit index over its opening value; from the month banks answer demand (D16 4.2, `credit_fill` published) the index IS the fill ratio, 1 = no rationing."""
        if credit.get("credit_fill") is not None:
            return float(credit["credit_fill"])
        return (float(ci) / self.credit_ref) if (ci is not None and self.credit_ref) else 1.0

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = tick.year
        if not phase567.shadow("phase5", y):
            return Result()
        cfg = phase567.block("phase5")
        inp = self.inputs(world, tick)
        rows = inv.month_rows(inp, cfg)
        live = phase567.live("phase5", y)
        summ = inv.summarise(rows)
        summ["label"], summ["live"] = tick.label, live
        world.put("investment.month", {**summ, "rows": rows}, self.key)
        self.months.append({k: v for k, v in summ.items()})
        self.roll = (self.roll + [{k: v for k, v in summ.items() if k != "finance"}])[-12:]
        world.put("investment.trailing", {"months_list": list(self.roll), "label": tick.label}, self.key)
        res = Result(indicators={"inv_total_lakh": round(summ["total_lakh"], 3), "inv_public_lakh": round(summ["by_class"]["public"], 3), "inv_posted_new_lakh": round(summ["posted_new_lakh"], 3)},
                     assumptions=["A-IN-1", "A-IN-2", "A-IN-3", "A-IN-4", "A-IN-4c", "A-IN-5", "A-IN-6", "A-IN-9", "A-IN-10"])
        if live:
            res.posts += inv.post_rows(rows)
            res.posts += inv.share_posts(rows)                      # D16 4.2: share issues, bought by households
        if tick.month == 12:
            world.put("investment.year", inv.merge_months(self.months), self.key)
            self.months = []
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "investment.json").write_text(json.dumps({"months": self.months, "roll": self.roll, "prev_pop": self.prev_pop, "prev_units": self.prev_units, "credit_ref": self.credit_ref}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "investment.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.months = list(d.get("months", []))
            self.roll = list(d.get("roll", []))
            self.prev_pop, self.prev_units, self.credit_ref = d.get("prev_pop"), d.get("prev_units"), d.get("credit_ref")

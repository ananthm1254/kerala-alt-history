from __future__ import annotations

from pathlib import Path
import dataclasses
import pandas as pd
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ...econ import feeds, ledger, pipeline
from ...econ.pipeline import Model
from .agriculture import prev_label


def _load_adapters() -> dict:
    p = paths.SIM / "params" / "world_adapters.yaml"
    if p.is_file():
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return {}


class PlanView:
    """econ.plan (T-0048 item 9): the planned year as the monthly block reads it. `plan` is the Plan made in January
    (its fiscal state is a copy taken at planning, so close() cannot change it). The other attributes are the model's
    static parameters that econ.monthly reads, under the names it uses on a model."""

    def __init__(self, plan, model) -> None:
        self.plan = plan
        self.year = plan.year
        self.cal = model.cal
        self.fcal = model.fcal
        self.lpar = model.lpar
        self.par = model.par


class EconAnnual(BaseEngine):
    """Annual economic engine adapter wrapping kerala_sim.econ.pipeline.Model.

    A-WO2: After handover the econ engine's own fiscal state is used; canon budget
    files are compared (econ.check), not imposed.
    """

    key = "econ"
    cadence = frozenset({"A"})
    calendar_keys = ("econ", "macro", "fiscal", "trade", "firms", "labour", "migration")
    reads = ("effects.ledger", "development.ledger")
    writes = ("econ.year", "econ.politics_inputs", "econ.budget", "econ.check", "econ.plan")

    def __init__(self) -> None:
        self.model: Model | None = None
        self.states: dict = {}
        self.pending: int | None = None          # a year planned in January and not yet closed (econ_m native)

    def _ensure_model(self, year: int, split: bool = False) -> None:
        if self.model is None:
            cfg = _load_adapters().get("econ", {})
            mode = cfg.get("mode", "sovereign")
            seed = int(cfg.get("seed", 0))
            led = ledger.load() if cfg.get("ledger", False) else None
            self.model = Model.new(mode=mode, seed=seed, ledger=led)
            if self.model.core.year in self.model.states:
                self.states[self.model.core.year] = self.model.states[self.model.core.year]

        while self.model.core.year < year:
            if split and self.model.core.year == year - 1:
                self.model.plan()          # econ_m is native: the year is closed at December (close_year)
                self.pending = year
                return
            s = self.model.advance()
            self.states[self.model.core.year] = s

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        """After handover the econ engine's own fiscal state is used; canon budget files
        are compared (econ.check), not imposed. (A-WO2)
        """
        prev_year = tick.year - 1
        self._ensure_model(prev_year)

        prev = prev_label(tick.label)
        b = feeds.budget_document(self.model, prev_year)
        c_run = canon.run_for(prev)
        c_budgets = c_run.budgets()

        check = {
            "year": prev_year,
            "econ": {
                "revenue_total": b.revenue_total,
                "expenditure_total": b.expenditure_total,
            },
            "econ_revenue_total": b.revenue_total,
            "econ_expenditure_total": b.expenditure_total,
            "canon": {},
        }
        for name, c_b in c_budgets.items():
            lbl = c_b.get("label", name)
            entry = {
                "label": lbl,
                "revenue_total": c_b.get("revenue_total"),
                "expenditure_total": c_b.get("expenditure_total"),
                "econ_revenue_total": b.revenue_total,
                "econ_expenditure_total": b.expenditure_total,
            }
            check["canon"][name] = entry
            check[name] = entry
            if lbl:
                check[lbl] = entry

        world.put("econ.check", check, self.key)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = tick.year
        try:
            effects_ledger = world.get("effects.ledger", self.key) or []
        except KeyError:
            effects_ledger = []
        try:
            dev_ledger = world.get("development.ledger", self.key) or []
        except KeyError:
            dev_ledger = []

        if self.model is None:
            self._ensure_model(y - 1)

        proposals = []
        existing_ids = {e.id for e in self.model.ledger}
        entry_fields = {f.name for f in dataclasses.fields(ledger.Entry)}
        for entry in effects_ledger + dev_ledger:
            if entry["id"] not in existing_ids:
                if entry["year"] > self.model.core.year:
                    kwargs = {k: entry[k] for k in entry_fields if k in entry}
                    self.model.ledger.append(ledger.Entry(**kwargs))
                    existing_ids.add(entry["id"])
                else:
                    proposals.append({
                        "engine": "econ",
                        "kind": "ledger_effect_too_late",
                        "id": f"late-{entry['id']}",
                        "p": 1.0,
                        "text": f"Ledger entry {entry['id']} for year {entry['year']} arrived too late (model at {self.model.core.year})",
                    })

        split = world.mode_of("econ_m", y) == "native"
        self._ensure_model(y, split=split)
        plan = getattr(self.model, "last_plan", None)
        if plan is not None and plan.year == y:
            # the year's plan, published for econ_m (T-0048 item 9); the planned year is the one just made
            world.put("econ.plan", PlanView(plan, self.model), self.key)
        if self.pending == y:
            return Result(proposals=proposals, assumptions=["A-WO2", "A-LG1", "A-LG2"])
        indicators = self._publish(world, y)
        return Result(indicators=indicators, proposals=proposals, assumptions=["A-WO2", "A-LG1", "A-LG2"])

    def close_year(self, world, y: int, realised: dict | None = None) -> dict:
        """December of a year planned in January (econ_m native): close the model's year and publish it. Returns the
        indicators of the year."""
        s = self.model.close(self.model.last_plan, realised)
        self.states[y] = s
        self.pending = None
        return self._publish(world, y)

    def _publish(self, world, y: int) -> dict:
        sub_states = {y - 1: self.states[y - 1], y: self.states[y]} if (y - 1) in self.states else {y: self.states[y]}
        df = pipeline.annual(sub_states)
        row = df[df["year"] == y].iloc[0].to_dict()
        econ_year = {k: (float(v) if not pd.isna(v) else None) for k, v in row.items()}
        world.put("econ.year", econ_year, self.key)

        pol_inputs = feeds.politics_inputs(self.states, y)
        world.put("econ.politics_inputs", pol_inputs, self.key)

        if self.model.core.year == y:
            b = feeds.budget_document(self.model, y)
            budget_doc = {
                "year": y,
                "label": b.label,
                "unit": "lakh",
                "revenue": round(b.revenue_total),
                "expenditure": round(b.expenditure_total),
                "heads": {k: round(v) for k, v in b.expenditure.items()},
                "source": "econ engine",
            }
        else:
            budget_doc = None
        world.put("econ.budget", budget_doc, self.key)

        return {
            "econ_gdp_crore": econ_year["gdp_crore"],
            "econ_growth_per_head": pol_inputs["growth"],
        }

    def save(self, folder: Path) -> None:
        """Pickle is not allowed; save only econ.year etc. (already in World state)."""
        pass

    def load(self, folder: Path) -> None:
        """A loaded World rebuilds the econ model by re-running from 1948 (deterministic) at the next January."""
        self.model = None
        self.states = {}
        self.pending = None

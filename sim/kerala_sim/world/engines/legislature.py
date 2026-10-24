from __future__ import annotations

from pathlib import Path

import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..errors import ModeError
from ...legislature.constitution import apply_decision as apply_constitution_decision
from ...legislature.engine import Legislature
from .agriculture import prev_label

CABINET_PATH = paths.SIM / "params" / "cabinet.yaml"
MN = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
      "November", "December"]


class LegislatureMonthly(BaseEngine):
    """Monthly legislature engine adapter wrapping kerala_sim.legislature.engine.Legislature."""

    key = "legislature"
    cadence = frozenset({"M"})
    calendar_keys = ("legislature", "legislation")
    reads = ("politics.approval", "politics.unrest", "econ.budget")
    writes = ("legislature.stats", "legislature.constitution")

    def __init__(self) -> None:
        self.leg: Legislature | None = None

    def load_canon(self, world, tick: Tick, canon) -> Result:
        world.put(
            "legislature.constitution",
            {
                "stage": None,
                "electoral_system": None,
                "electoral_source": None,
                "electoral_label": None,
            },
            self.key,
        )
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        prev = prev_label(tick.label)
        if canon.last_label(prev) != prev:
            raise ModeError("legislature handover only at the end of an approved span")

        state_path = canon.run_for(prev).legislature_state()
        if state_path is None or not Path(state_path).is_file():
            raise FileNotFoundError(f"Legislature state not found for canon span ending {prev}")
        self.leg = Legislature.load(state_path)
        # native events cite this World run, not the canon run whose state was loaded; runner.record fills it in
        self.leg.run_id = getattr(world, "run_id", "") or "world-run"

    def _sync_house(self, world, tick: Tick, rng) -> list[dict]:
        """A-LG-H1 (Claude, 2026-10-22): the House follows the politics engine's members. After a general election or a
        by-election the politics engine's seat -> member map changes; the House is rebuilt from it (House.refresh keeps
        the cabinet and the Speaker where they still sit), and portfolios left vacant are filled from
        params/cabinet.yaml (approved appointments, dated). Before this the House kept its 1947 members for good.
        The politics engine runs first (this engine reads politics.approval)."""
        pol = world.by_key.get("politics")
        pw = getattr(pol, "pw", None)
        house = self.leg.house
        out = []
        iso = f"{tick.year}-{tick.month:02d}-01"
        def ev(text):
            out.append({"date": f"1 {MN[tick.month]}", "iso": iso, "section": "politics", "marker": f"(S: {self.leg.run_id})",
                        "text": text, "run_id": self.leg.run_id, "importance": "high", "links": []})
        if pw is not None and {s: v["pid"] for s, v in pw.members.items()} != {mb.seat: mb.pid for mb in house.members}:
            before = {mb.name: mb.minister for mb in house.members if mb.minister}
            pm = house.pm
            house.refresh(pw, self.leg.P, rng)
            house.pm = house.pm or pm                 # the politics engine's result carries no leader name
            after = {mb.name for mb in house.members if mb.minister}
            gone = [f"{n} ({p})" for n, p in before.items() if n not in after]
            ev(f"The new House takes its seats: {len(house.members)} members"
               + (f"; ministers who lost their seats leave the cabinet: {', '.join(gone)}" if gone else "") + ".")
        cfg = yaml.safe_load(CABINET_PATH.read_text(encoding="utf-8")) if CABINET_PATH.is_file() else {}
        for a in (cfg or {}).get("appointments", []):
            if a["from"] > tick.label or any(mb.minister == a["portfolio"] for mb in house.members):
                continue
            mb = next((x for x in house.members if x.name == a["name"] and not x.minister), None)
            if mb is not None:
                mb.minister = a["portfolio"]
                ev(f"{mb.name} ({house.parties.get(mb.party, {}).get('short', mb.party)}, {mb.seat}) is sworn in as "
                   f"minister for {a['portfolio']}.")
        return out

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = tick.year
        m = tick.month

        house_events = self._sync_house(world, tick, rng)
        self.leg.house.approval = world.get("politics.approval", self.key) / 100
        self.leg.house.unrest = world.get("politics.unrest", self.key)

        if m == 1:
            budget = world.get("econ.budget", self.key)
            if budget is not None and str(y) not in self.leg.fiscal:
                fiscal_data = {k: v for k, v in budget.items() if k != "year"}
                self.leg.set_fiscal(y, fiscal_data)

        r = self.leg.step((y, m), rng, [])
        r["events"] = house_events + r["events"]
        for e in r["events"]:
            e["period"] = e["iso"][:7]

        world.put("legislature.stats", self.leg.stats.get(str(y), {}), self.key)

        con = getattr(self.leg, "constitution", {}) or {}
        stage = con.get("stage")
        decisions = con.get("decisions") or {}
        electoral_system = None
        electoral_source = None
        electoral_label = None

        dec = decisions.get("question:electoral_system")
        if dec and isinstance(dec, dict) and "option" in dec:
            electoral_system = dec["option"]
            electoral_source = "approved"
            electoral_label = None
        else:
            for prop in getattr(self.leg, "proposals", []):
                if prop.get("kind") == "constitution_question":
                    sh_val = prop.get("shock", {}).get("value", {})
                    if isinstance(sh_val, dict) and sh_val.get("question") == "electoral_system":
                        electoral_system = sh_val.get("option")
                        electoral_source = "run"
                        electoral_label = prop.get("iso", "")[:7] if prop.get("iso") else None
                        break

        world.put(
            "legislature.constitution",
            {
                "stage": stage,
                "electoral_system": electoral_system,
                "electoral_source": electoral_source,
                "electoral_label": electoral_label,
            },
            self.key,
        )

        return Result(
            events=r["events"],
            proposals=[{"engine": "legislature", **p} for p in r["proposals"]],
            indicators=r["indicators"],
        )

    def apply_decision(self, world, decision: dict) -> None:
        """An approved decision (T-0042, `approve`): decision = {"shock": the proposal's shock with approved True and
        the value as applied, "when": (year, month) of the proposal}. Calls kerala_sim.legislature.constitution's
        apply_decision on this engine's Legislature and changes nothing else (not world.state)."""
        if self.leg is None:
            raise ModeError("legislature has no state to apply a decision to")
        apply_constitution_decision(self.leg, decision["shock"], tuple(decision["when"]))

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

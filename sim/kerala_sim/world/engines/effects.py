"""Applies K7 effects (P1-8, A-NG5). Import months: empty state. Native: from each resolved outcome's effects."""
from __future__ import annotations

import json
from pathlib import Path

from ..contract import BaseEngine, Result, Tick


class Effects(BaseEngine):
    """Applies K7 effects (P1-8, A-NG5). Import months: empty state. Native: from each resolved outcome's effects."""
    key = "effects"
    cadence = frozenset({"M"})
    reads = ("negotiations.resolved",)
    writes = ("effects.facts", "effects.news", "effects.import_cap_mult", "effects.ledger")

    def __init__(self) -> None:
        self.facts: dict = {}
        self.caps: list[dict] = []
        self.ledger: list[dict] = []

    def load_canon(self, world, tick: Tick, canon) -> Result:
        world.put("effects.facts", dict(self.facts), self.key)
        world.put("effects.news", [], self.key)
        world.put("effects.import_cap_mult", 1.0, self.key)
        world.put("effects.ledger", list(self.ledger), self.key)
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        world.put("effects.facts", dict(self.facts), self.key)
        world.put("effects.news", [], self.key)
        world.put("effects.import_cap_mult", 1.0, self.key)
        world.put("effects.ledger", list(self.ledger), self.key)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        news_now = []
        registry = []
        resolved = world.get("negotiations.resolved", self.key)
        for item in resolved:
            src = f"k7:{item['key']}:{item['label']}"
            for e in item.get("effects", []):
                kind = e.get("kind")
                if kind == "fact":
                    self.facts[e["name"]] = e["value"]
                elif kind == "news":
                    ev = {k: e[k] for k in ("approval", "grievance", "target") if k in e}
                    news_now.append({
                        "source": src,
                        "event": ev,
                        "left": e["months"],
                    })
                elif kind == "import_cap":
                    self.caps.append({
                        "mult": e["mult"],
                        "to": e["to"],
                        "source": src,
                    })
                elif kind == "ledger":
                    self.ledger.append(dict(e["entry"], source=src))
                elif kind == "registry":
                    registry.append({
                        "registry": e["registry"],
                        "item": e["item"],
                        "field": e["field"],
                        "value": e["value"],
                        "source": src,
                        "label": tick.label,
                    })
        self.caps = [c for c in self.caps if c["to"] >= tick.label]
        mult = 1.0
        for c in self.caps:
            mult *= c["mult"]

        world.put("effects.facts", dict(self.facts), self.key)
        world.put("effects.news", news_now, self.key)
        world.put("effects.import_cap_mult", mult, self.key)
        world.put("effects.ledger", list(self.ledger), self.key)

        indicators = {}
        if round(mult, 3) != 1.0:
            indicators["import_cap_mult"] = round(mult, 3)

        return Result(
            registry=registry,
            indicators=indicators,
            assumptions=["A-NG5"],
        )

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "facts": self.facts,
            "caps": self.caps,
            "ledger": self.ledger,
        }
        (folder / "effects.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "effects.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.facts = dict(data.get("facts", {}))
            self.caps = list(data.get("caps", []))
            self.ledger = list(data.get("ledger", []))

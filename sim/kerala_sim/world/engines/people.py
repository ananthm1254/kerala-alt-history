"""Named real people in the World (rule P-2; D9 of 1948).

Monthly life-table draws and real natural death dates.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import numpy as np
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from kerala_sim import yamlcache

MN = {
    1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"
}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


class People(BaseEngine):
    key = "people"
    cadence = frozenset({"M"})
    writes = ("people.alive",)
    FOLDER: Path | None = None

    def __init__(self) -> None:
        self.dead: set[str] = set()
        self.alive: set[str] = set()
        self.loaded_years: set[int] = set()
        self.people_by_year: dict[int, list[dict]] = {}

    def _load_year(self, year: int) -> None:
        if year in self.loaded_years:
            return
        folder = self.FOLDER or (paths.SIM / "params" / "people")
        p = folder / f"{year}.yaml"
        if p.is_file():
            data = yamlcache.load(p) or {}
            specs = data.get("people", [])
            self.people_by_year[year] = specs
            for person in specs:
                name = person.get("name")
                if name and name not in self.dead:
                    self.alive.add(name)
        else:
            self.people_by_year[year] = []
        self.loaded_years.add(year)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        self._load_year(tick.year)
        draws = []
        proposals = []
        events = []

        people = self.people_by_year.get(tick.year, [])
        for person in people:
            name = person.get("name")
            if not name or name in self.dead:
                continue

            kind = person.get("kind")
            if kind == "life_table":
                q = float(person.get("q", 0.0))
                p = float(1.0 - np.exp(-q / 12.0))
                r = float(rng.random())
                fired = bool(r < p)
                draws.append({
                    "kind": "people",
                    "title": f"{name}: natural death (life table)",
                    "p": p,
                    "draw": r,
                    "fired": fired,
                })
                if fired:
                    self.dead.add(name)
                    self.alive.discard(name)
                    slug = person.get("slug") or slugify(name)
                    event_text = person.get("event", "")
                    if person.get("proposal", False):
                        proposals.append({
                            "engine": "people",
                            "kind": "death",
                            "id": f"death-{slug}-{tick.label}",
                            "p": p,
                            "text": event_text,
                        })
                    else:
                        events.append({
                            "date": f"{MN[tick.month]} {tick.year}",
                            "y": tick.year,
                            "m": tick.month,
                            "day": 0,
                            "section": person.get("section", "people"),
                            "marker": "◆",
                            "text": event_text,
                            "importance": person.get("importance", "high"),
                            "run_id": getattr(world, "run_id", ""),
                            "engine": "people",
                        })
            elif kind == "real_date":
                m = person.get("month")
                day = person.get("day", 0)
                if m == tick.month:
                    self.dead.add(name)
                    self.alive.discard(name)
                    events.append({
                        "date": f"{day} {MN[tick.month]}" if day else f"{MN[tick.month]} {tick.year}",
                        "y": tick.year,
                        "m": tick.month,
                        "day": day,
                        "section": person.get("section", "people"),
                        "marker": "R",
                        "text": person.get("event", ""),
                        "importance": person.get("importance", "medium"),
                        "run_id": getattr(world, "run_id", ""),
                        "engine": "people",
                    })

        world.put("people.alive", sorted(list(self.alive)), self.key)
        return Result(events=events, draws=draws, proposals=proposals, assumptions=["A-PP1"])

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {"dead": sorted(list(self.dead))}
        (folder / "people.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "people.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.dead = set(data.get("dead", []))
            for d in self.dead:
                self.alive.discard(d)

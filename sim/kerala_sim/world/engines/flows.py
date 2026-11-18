"""Yearly people flows in the World (A-PF1).

Hajj pilgrims and returning Malayalis from Malaya, Burma, Ceylon, Pakistan.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from kerala_sim import yamlcache

MN = {
    1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"
}


def _logn(rng, med: float, p90: float) -> float:
    """Lognormal draw from median and 90th percentile (as periods/y1947_1948_canon.py)."""
    return float(med * np.exp(np.log(p90 / med) / 1.2816 * rng.standard_normal()))


class Flows(BaseEngine):
    key = "flows"
    cadence = frozenset({"M"})
    writes = ("flows.year",)
    FOLDER: Path | None = None

    def __init__(self) -> None:
        self.amounts: dict[int, dict[str, int]] = {}
        self.drawn_years: set[int] = set()
        self.flow_specs: dict[int, list[dict]] = {}

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = tick.year
        if y not in self.drawn_years:
            folder = self.FOLDER or (paths.SIM / "params" / "flows")
            p = folder / f"{y}.yaml"
            if p.is_file():
                data = yamlcache.load(p) or {}
                specs = data.get("flows", [])
                self.flow_specs[y] = specs
                year_amounts = {}
                for f in specs:
                    med = float(f["median"])
                    p90 = float(f["p90"])
                    val = _logn(rng, med, p90)
                    n = int(round(val / 10.0) * 10)
                    year_amounts[f["key"]] = n
                self.amounts[y] = year_amounts
            else:
                self.flow_specs[y] = []
                self.amounts[y] = {}
            self.drawn_years.add(y)

        world.put("flows.year", dict(self.amounts.get(y, {})), self.key)

        events = []
        draws = []
        for f in self.flow_specs.get(y, []):
            if f.get("month") == tick.month:
                k = f["key"]
                n = self.amounts[y][k]
                day = f.get("day", 0)
                text = f["text"].format(n=n)
                events.append({
                    "date": f"{day} {MN[tick.month]}" if day else f"{MN[tick.month]} {tick.year}",
                    "y": tick.year,
                    "m": tick.month,
                    "day": day,
                    "section": f.get("section", "society"),
                    "marker": "S",
                    "text": text,
                    "importance": f.get("importance", "low"),
                    "run_id": getattr(world, "run_id", ""),
                    "engine": "flows",
                })
                draws.append({
                    "kind": "flow",
                    "id": k,
                    "median": f["median"],
                    "p90": f["p90"],
                    "value": n,
                })

        return Result(events=events, draws=draws, indicators={}, assumptions=["A-PF1"])

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "amounts": {str(k): v for k, v in self.amounts.items()},
            "drawn_years": list(self.drawn_years),
            "flow_specs": {str(k): v for k, v in self.flow_specs.items()},
        }
        (folder / "flows.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "flows.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.amounts = {int(k): v for k, v in data.get("amounts", {}).items()}
            self.drawn_years = set(data.get("drawn_years", []))
            self.flow_specs = {int(k): v for k, v in data.get("flow_specs", {}).items()}

"""Dated levers of core v3: sim/policy/params/core_v3.yaml. Each lever has value, unit, tier (policy|calibration), note and an
optional list of dated changes ({from: 'YYYY-MM', value}). `Levers.at(name, label)` gives the value in force in a month."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

PATH = Path(__file__).resolve().parents[2] / "policy" / "params" / "core_v3.yaml"
TIERS = ("policy", "calibration")


class Levers:
    def __init__(self, table: dict):
        self.t = {k: dict(v) for k, v in table.items()}
        for k, v in self.t.items():
            if v.get("tier") not in TIERS:
                raise ValueError(f"lever {k}: tier must be policy or calibration")
            v["changes"] = sorted(v.get("changes") or [], key=lambda c: c["from"])
        self._cache: dict = {}

    @classmethod
    def load(cls, path: Path | None = None) -> "Levers":
        d = yaml.safe_load(Path(path or PATH).read_text(encoding="utf-8"))
        return cls(d["levers"])

    def at(self, name: str, label: str):
        v = self.t[name]
        val = v["value"]
        for c in v["changes"]:
            if c["from"] <= label:
                val = c["value"]
        return val

    def vec(self, name: str, label: str) -> np.ndarray:
        return np.asarray(self.at(name, label), float)

    def set(self, name: str, value, from_label: str) -> None:
        """A steering change (like a set_param directive): the value holds from `from_label`."""
        v = self.t[name]
        v["changes"] = [c for c in v["changes"] if c["from"] != from_label] + [{"from": from_label, "value": value}]
        v["changes"].sort(key=lambda c: c["from"])

    def snapshot(self, label: str) -> dict:
        return {k: self.at(k, label) for k in self.t}

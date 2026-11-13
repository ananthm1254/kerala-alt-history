"""The world fate engine (D17 W5, design D17-world-deviation.md 4.5 and 4.7): the real events due this month, checked against record + delta.

Phase `exo`, first in the month (it reads only last month's `~worlddelta.month`).
Shadow from 1957-01 (params/world_modes.yaml, its own switch; off before): nothing reads it and it changes no Kerala indicator, and it stops nothing.
It uses no random draw. Each month it publishes `worldfate.month`: the events due, which hold, the would-be forks with the evidence (the real margin or
level, the delta, the chain of causes back to Kerala), the terms it cannot evaluate (named gaps), and the re-checks of events that depended on a forked
event ("reopening", G6). In December it publishes `worldfate.year`, the year's counts.

A real event with no condition replays (A-WD8). A variable with no published delta is no delta (A-WD-FT1), so until the world engines that publish those
deltas exist (D18's India model and politics block, W6) no event can fork in a real run; the unit tests inject deltas.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from .. import fate as F


class WorldFate(BaseEngine):
    key = "worldfate"
    cadence = frozenset({"M"})
    phase = "exo"
    reads = ("~worlddelta.month",)
    writes = ("worldfate.month", "worldfate.year")
    posts = ()

    def __init__(self) -> None:
        self.events: dict[str, dict] | None = None
        self.by_month: dict[str, list[str]] = {}
        self.forked: dict[str, str] = {}              # event id -> the month its would-be fork was found (kept for reopening)
        self.ytd = {"due": 0, "conditioned": 0, "holds": 0, "forks": 0, "gaps": 0, "reopened": 0}

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _load(self) -> None:
        self.events = F.load_events()
        for eid, ev in self.events.items():
            self.by_month.setdefault(F.month_of(ev), []).append(eid)

    def _delta_view(self, world) -> dict:
        try:
            return world.get("~worlddelta.month", self.key) or {}
        except KeyError:
            return {}

    @staticmethod
    def deltas_and_records(wd: dict) -> tuple[dict, dict]:
        """The world variables' deltas and record values, from what the world engines publish. Only `wd["world_vars"]` (a future engine's block of
        `{"deltas": {var: x}, "records": {var: x}}`) is read; today nobody writes it, so every variable has no delta and no record."""
        wv = wd.get("world_vars") or {}
        return dict(wv.get("deltas") or {}), dict(wv.get("records") or {})

    def check_month(self, label: str, wd: dict, deltas: dict | None = None, records: dict | None = None) -> dict:
        """The fate check of one month (also used by the tests with injected deltas)."""
        if self.events is None:
            self._load()
        d0, r0 = self.deltas_and_records(wd)
        deltas = d0 if deltas is None else deltas
        records = {**F.records_for(int(label[:4])), **r0} if records is None else records
        absent = {p["name"] for p in ((wd.get("persons") or {}).get("absent") or [])}
        out = {"label": label, "delta_month": wd.get("label"), "due": [], "replay": [], "holds": [], "forks": [], "gaps": [], "inconsistent": [], "reopened": [], "already_forked": []}
        for eid in self.by_month.get(label, []):
            ev = self.events[eid]
            out["due"].append(eid)
            if eid in self.forked:
                out["already_forked"].append(eid)
                continue
            v = F.evaluate_event(ev, deltas, records, absent, set(self.forked))
            st = v["status"]
            if st == "replay":
                out["replay"].append(eid)
            elif st == "holds":
                out["holds"].append(eid)
            elif st == "gap":
                out["gaps"].append({"id": eid, "terms": [t for t in v["terms"] if t["status"] == "gap"]})
            elif st == "inconsistent":
                out["inconsistent"].append({"id": eid, "terms": [t for t in v["terms"] if t["status"] == "inconsistent"]})
            else:
                self._fork(out, ev, v, label, wd)
        return out

    def _fork(self, out: dict, ev: dict, verdict: dict, label: str, wd: dict) -> None:
        eid = ev["id"]
        self.forked[eid] = label
        out["forks"].append({"id": eid, "title": ev.get("title", ""), "date": ev.get("date", ""), "place": ev.get("place", ""),
                             "failing": [t for t in verdict["terms"] if t["status"] == "fails"],
                             "kerala_delta": {k: v for k, v in ((wd.get("channels") or {}).get("money") or {}).items() if v is not None}})
        for did in F.dependents(self.events, eid):                         # reopening (G6): re-check what rested on this event
            dv = F.evaluate_event(self.events[did], {}, {}, set(), set(self.forked))
            when = "past" if F.month_of(self.events[did]) <= label else "pending"
            if dv["status"] == "fork":
                self.forked[did] = label
            out["reopened"].append({"id": did, "because": eid, "date": self.events[did].get("date", ""), "when": when, "status": dv["status"]})

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        out = self.check_month(tick.label, self._delta_view(world))
        world.put("worldfate.month", out, self.key)
        y = self.ytd
        y["due"] += len(out["due"])
        y["conditioned"] += len(out["holds"]) + len(out["forks"]) + len(out["gaps"]) + len(out["inconsistent"]) + len(out["already_forked"])
        y["holds"] += len(out["holds"])
        y["forks"] += len(out["forks"])
        y["gaps"] += len(out["gaps"])
        y["reopened"] += len(out["reopened"])
        if tick.month == 12:
            world.put("worldfate.year", {"year": tick.year, **y, "forked": dict(self.forked)}, self.key)
            self.ytd = {k: 0 for k in y}
        return Result()

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "worldfate.json").write_text(json.dumps({"forked": self.forked, "ytd": self.ytd}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "worldfate.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.forked = dict(d.get("forked", {}))
            self.ytd = dict(d.get("ytd", self.ytd))

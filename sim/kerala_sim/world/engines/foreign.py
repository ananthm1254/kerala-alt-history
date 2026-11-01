"""Foreign relations (T-0072, D5 section 6.6). Off before 1952-01.

Relations with a structural target and event impacts (params/impacts/foreign.yaml), leverage, and computed K7 weights
(kits/foreign.py) for the menu templates in params/negotiations/templates/. Handles the government's enactments: a catalogue
entry's `stances.foreign.<country>` moves that relation when adopted (A-FO2). Treaties set trade params through the params
engine like any instrument (N04: an entry's `instrument` lists them). Channels: foreign.relations (read by the government's
foreign term), foreign.leverage, foreign.menus (the month's computed menus, for the negotiations engine to draw).
BLOCKED: the negotiations engine still reads the yearly files; making it draw `foreign.menus` from 1952 is not wired.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..catalogue import Catalogue
from ..contract import BaseEngine, Result, Tick
from ..kits import foreign as fk


class Foreign(BaseEngine):
    key = "foreign"
    cadence = frozenset({"M"})
    phase = "decide"
    reads = ()
    writes = ("foreign.relations", "foreign.leverage", "foreign.menus")
    handles = ("policy_adopted", "act_passed", "treaty_signed", "treaty_denounced", "border_incident", "aid_granted", "aid_refused", "covert_exposed")

    def __init__(self) -> None:
        self.cfg = fk.load_config()
        self.impacts = fk.load_impacts()["by_kind"]
        self.rel = {c: float(v["level"]) for c, v in self.cfg["countries"].items()}
        self.target = {c: float(v["target"]) for c, v in self.cfg["countries"].items()}
        self.pending: dict[str, float] = {}
        self.requests: list[dict] = []          # menus asked for: {key, template, label, counterparty, subject, features}
        self.cat: Catalogue | None = None

    def ask(self, key: str, template: str, label: str, counterparty: str, subject: str, features: dict | None = None) -> None:
        """Register a request; its menu is computed at the request month and published with its answer month."""
        self.requests.append({"key": key, "template": template, "label": label, "counterparty": counterparty, "subject": subject, "features": features or {}})

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        k = event.get("kind")
        if k in ("policy_adopted", "act_passed"):
            self.cat = self.cat or Catalogue.load()
            e = self.cat.by_id.get(event.get("policy"), {})
            for c, v in ((e.get("stances") or {}).get("foreign") or {}).items():
                if c in self.rel:
                    self.pending[c] = self.pending.get(c, 0.0) + float(v) * float(self.cfg["policy_impact_scale"])
        else:
            spec = self.impacts.get(k) or {}
            c = event.get(spec.get("country_field", ""), None)
            if c in self.rel:
                self.pending[c] = self.pending.get(c, 0.0) + float(spec.get("delta", 0.0))
        return Result()

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()      # off in the approved years: nothing to import

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        if tick.label < self.cfg["active_from"]:
            return res
        for c in self.rel:
            self.rel[c] = fk.step_relation(self.rel[c], self.target[c], float(self.cfg["rate"]), self.pending.get(c, 0.0))
        self.pending = {}
        lev = {c: round(fk.leverage(float(self.cfg["countries"][c]["dependence"]), self.rel[c]), 5) for c in self.rel}
        menus = []
        keep = []
        for r in self.requests:
            if r["label"] > tick.label:
                keep.append(r)
                continue
            f = {"relation": self.rel.get(r["counterparty"], 0.0), "leverage": lev.get(r["counterparty"], 0.0)}
            f.update(r["features"])
            menus.append(fk.instantiate(fk.load_template(r["template"]), r["key"], r["label"], r["counterparty"], r["subject"], f, self.cfg["betas"]))
        self.requests = keep
        world.put("foreign.relations", {c: round(v, 5) for c, v in self.rel.items()}, self.key)
        world.put("foreign.leverage", lev, self.key)
        world.put("foreign.menus", menus, self.key)
        res.indicators = {"foreign_rel_mean": round(sum(self.rel.values()) / len(self.rel), 5), "foreign_leverage_india": lev.get("india", 0.0)}
        res.assumptions = ["A-FO1", "A-FO2", "A-FO3", "A-NG10", "A-NG11", "A-NG12", "A-NG13", "A-NG14"]
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "foreign.json").write_text(json.dumps({"rel": self.rel, "target": self.target, "pending": self.pending, "requests": self.requests}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "foreign.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.rel, self.target, self.pending, self.requests = d["rel"], d["target"], d["pending"], d["requests"]

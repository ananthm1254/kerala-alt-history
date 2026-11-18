"""Identity (T-0074, D10 G-12): Kerala-national against Travancore, Cochin, Malabar and Canara loyalties, by division. Off before 1952-01.

Fed by siting competition (U13: the government's siting choices give the other divisions grievance), language and border disputes
(A-ID4) and the politics identity axis (A-ID5). Feeds separatist and border-agitation hazards (protest events, A-ID6) and the agent's
utility through `identity.pressure` (read as ctx["identity"]). Catalogue entries may name a beneficiary `division`; none do yet, so
siting grievance stays 0 until entries carry it (NEEDS-DATA: R-C-CAP part 2).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from ..catalogue import Catalogue
from ..contract import BaseEngine, Result, Tick
from ..events import make_event
from kerala_sim import yamlcache

AXIS_IDENTITY = 2         # politics.params.AXES = (econ, social, identity, crown, india, bloc)


def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "identity.yaml"))


class Identity(BaseEngine):
    key = "identity"
    cadence = frozenset({"M"})
    phase = "opinion"
    reads = ()
    writes = ("identity.state", "identity.pressure")

    def __init__(self) -> None:
        self.cfg = config()
        self.n = {d: float(v["national"]) for d, v in self.cfg["divisions"].items()}
        self.grief = {d: 0.0 for d in self.cfg["divisions"]}
        self.seen: set[str] = set()
        self.cat: Catalogue | None = None

    def _siting(self, world) -> None:
        gov = world.by_key.get("government")
        if gov is None:
            return
        self.cat = self.cat or Catalogue.load()
        c = self.cfg
        for i in getattr(gov, "adopted_at", {}):
            if i in self.seen:
                continue
            self.seen.add(i)
            e = self.cat.by_id.get(i, {})
            home = e.get("division") or e.get("siting")
            if home in self.n and e.get("domain") in c["siting_domains"] and e.get("kind") in ("programme", "institution"):
                for d in self.n:
                    if d != home:
                        self.grief[d] += float(c["siting_hurt"])

    def _axis(self, world) -> dict:
        pol = world.by_key.get("politics")
        pw = getattr(pol, "pw", None)
        if pw is None or getattr(pw, "X", None) is None:
            return {}
        try:
            div = np.asarray(pw.E.div)
            X = np.asarray(pw.X, float)
            names = list(self.n)
            out = {}
            for k, d in enumerate(names):
                m = div == k
                if m.any():
                    out[d] = float(np.nanmean(np.abs(X[m][..., AXIS_IDENTITY])))
            return out
        except Exception:
            return {}

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()      # off in the approved years: nothing to import

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        c = self.cfg
        if tick.label < c["active_from"]:
            return res
        self._siting(world)
        axis = self._axis(world)
        for d in self.n:
            g = self.grief[d] * float(c["grievance_decay"]) + float(c["border_dispute"].get(d, 0.0)) + float(c["axis_weight"]) * axis.get(d, 0.0)
            self.grief[d] = g
            self.n[d] = min(1.0, max(0.0, self.n[d] + float(c["pull"]) * (1.0 - self.n[d]) - float(c["push"]) * self.n[d] * g))
        events = []
        for hname, h in c["hazards"].items():
            for d in h["divisions"]:
                lam = float(h["base"]) * (1.0 - self.n[d]) ** 2 * (1.0 + self.grief[d])
                p = 1.0 - math.exp(-lam)
                fired = bool(rng.random() < p)
                res.draws.append({"engine": self.key, "label": tick.label, "what": f"{hname} {d}", "p": round(p, 6), "value": fired})
                if fired:
                    res.bus.append(make_event("protest", self.key, tick, size={"attendees": 3000}, division=d, hazard=hname))
                    events.append({"division": d, "hazard": hname})
        pressure = {d: round((1.0 - self.n[d]) * (1.0 + self.grief[d]), 5) for d in self.n}
        world.put("identity.state", {"label": tick.label, "national": {d: round(v, 5) for d, v in self.n.items()}, "grievance": {d: round(v, 5) for d, v in self.grief.items()}, "fired": events}, self.key)
        world.put("identity.pressure", pressure, self.key)
        res.indicators = {"identity_national_min": round(min(self.n.values()), 5), "identity_fired": len(events)}
        res.assumptions = ["A-ID1", "A-ID2", "A-ID3", "A-ID4", "A-ID5", "A-ID6"]
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "identity.json").write_text(json.dumps({"n": self.n, "grief": self.grief, "seen": sorted(self.seen)}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "identity.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.n, self.grief, self.seen = d["n"], d["grief"], set(d["seen"])

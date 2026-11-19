"""Community organisations (T-0070, D5 section 6.3). Off before 1952-01.

Each organisation has strength = membership x cohesion and a mobilisation stock that grows with the hurt of the policies in force
(adopted in the last `recent_months`) and on the agenda (queued bills): hurt = sum of max(0, -stance) for the org id in the
entry's `stances.orgs`. Hazard h = h0 x strength x stock x (1 + allied party in opposition); a launch emits protest, hartal or riot
(A-CO3) and halves the stock. Channels: community.pressure (G05, read by the government as movements and allied-org pressure),
community.endorse (S02, org -> allied party family), community.tension (S03, by community, for the riot hazards),
community.campaigns. The catalogue's canon entries carry no org stances (A-CT4), so the engine is quiet until entries do.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

from ... import paths
from ..catalogue import Catalogue
from .. import entities
from ..contract import BaseEngine, Result, Tick
from ..events import make_event
from kerala_sim import yamlcache


def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "community.yaml"))


class Community(BaseEngine):
    key = "community"
    cadence = frozenset({"M"})
    phase = "social"
    reads = ("~politics.approval",)
    writes = ("community.pressure", "community.endorse", "community.tension", "community.campaigns")

    def __init__(self) -> None:
        self.cfg = config()
        self.stock: dict[str, float] = {o: 0.0 for o in self.cfg["orgs"]}
        self.cat: Catalogue | None = None
        self.opposition: set[str] = set()      # families of parties out of office (set by the engine from politics when readable)

    def _cat(self) -> Catalogue:
        if self.cat is None:
            self.cat = Catalogue.load()
        return self.cat

    def _agenda(self, world, tick) -> tuple[list[str], list[str]]:
        gov = world.by_key.get("government")
        if gov is None:
            return [], []
        recent = [i for i, lbl in getattr(gov, "adopted_at", {}).items() if _months_between(lbl, tick.label) <= self.cfg["recent_months"]]
        return recent, [b["id"] for b in getattr(gov, "bills", [])]

    def _opposition(self, world) -> set[str]:
        pol = world.by_key.get("politics")
        pw = getattr(pol, "pw", None)
        if pw is None:
            return set(self.opposition)
        return {p.name for p in pw.parties if p.active and not p.in_gov}

    def hurt(self, ids: list[str]) -> dict[str, float]:
        out: dict[str, float] = {}
        for i in ids:
            e = self._cat().by_id.get(i)
            for org, v in ((e or {}).get("stances") or {}).get("orgs", {}).items():
                if org in self.cfg["orgs"] and float(v) < 0:
                    out[org] = out.get(org, 0.0) - float(v)
        return out

    def _orgs(self, world, tick: Tick) -> dict:
        """The orgs acting this month: an org with `link: <engine>.<name>` acts only while that engine's link is live (K1: the Karshaka
        Sangham behind land.links.organisation), so a run with every link off replays exactly."""
        out = {}
        for org, o in self.cfg["orgs"].items():
            lk = o.get("link")
            if lk:
                eng, name = lk.split(".", 1)
                if eng != "land":
                    continue
                from . import land as _ld
                if not _ld.live(world, name, tick.label):
                    continue
            out[org] = o
        return out

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()      # off in the approved years: nothing to import

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        c = self.cfg
        if tick.label < c["active_from"]:
            return res
        recent, queued = self._agenda(world, tick)
        hurt = self.hurt(recent + queued)
        opp = self._opposition(world)
        camps = []
        orgs = self._orgs(world, tick)
        for org, o in orgs.items():
            s = self.stock.get(org, 0.0) * c["mobilisation_decay"] + hurt.get(org, 0.0)
            self.stock[org] = s
            strength = float(o["membership"]) * float(o["cohesion"])
            allied_out = any(o["ally"].lower() in n.lower() for n in opp)
            h = c["h0"] * strength * s * (1.0 + (c["allied_opposition_bonus"] if allied_out else 0.0))
            h *= entities.mod(world, "campaign_hazard_mult", 1.0)        # A-NE3 (T-0110, default off): the named leader's charisma
            p = 1.0 - math.exp(-h)
            launched = bool(rng.random() < p) if s > 0 else False
            if s > 0:
                res.draws.append({"engine": self.key, "label": tick.label, "what": f"campaign {org}", "p": round(p, 6), "value": launched})
            if launched:
                kind = next(k for k in c["campaign_kinds"] if s < k["below"])
                res.bus.append(make_event(kind["kind"], self.key, tick, size=dict(kind["size"]), org=org, community=o["community"], issue=o["issue"]))
                camps.append({"org": org, "kind": kind["kind"], "stock": round(s, 4)})
                self.stock[org] = s * c["mobilisation_after_campaign"]
        tension: dict[str, float] = {}
        for org, o in orgs.items():
            tension[o["community"]] = tension.get(o["community"], 0.0) + c["tension_scale"] * self.stock[org]
        world.put("community.pressure", {o: round(v, 6) for o, v in self.stock.items()}, self.key)
        world.put("community.endorse", {o: v["ally"] for o, v in orgs.items()}, self.key)
        world.put("community.tension", {k: round(v, 6) for k, v in tension.items()}, self.key)
        world.put("community.campaigns", camps, self.key)
        res.indicators = {"org_campaigns": len(camps), "org_mobilisation_max": round(max(self.stock.values()), 4)}
        res.assumptions = ["A-CO1", "A-CO2", "A-CO3"]
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "community.json").write_text(json.dumps({"stock": self.stock}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "community.json"
        if p.is_file():
            self.stock = json.loads(p.read_text(encoding="utf-8"))["stock"]


def _months_between(a: str, b: str) -> int:
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:]) - int(a[5:])

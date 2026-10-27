"""K1 hazards in the World (P1-1). Import mode (1947-49): exposes the canon month's fired hazards and outcomes as state
and emits nothing (the canon engine re-emits the canon draws and events). Native: draws the catalogue each month with
rules from sim/params/hazards.yaml and emits events (marker "S"); a fired `proposal: true` hazard (the crown) becomes
a proposal instead. Assumptions A-HZ*, A-CM1, A-L13; A-HZ13: in native months one World rng stream serves both the
draws and the outcomes (draws first)."""
from __future__ import annotations

import json
import math
from pathlib import Path

from ..bridge import hazard_bus
from ..contract import BaseEngine, Result, Tick, labels
from .agriculture import prev_label
from ..kits.hazard import load_catalogue, facts_at, draw_month, multipliers, Catalogue
from ..kits.hazard_outcomes import event_text, MN


class Hazards(BaseEngine):
    key = "hazards"
    cadence = frozenset({"M"})
    reads = ("money.month", "agriculture.food", "climate.month", "effects.facts", "~labour.month")
    writes = ("hazards.fired", "hazards.outcomes", "hazards.strike_mult")

    def __init__(self) -> None:
        self.cat: Catalogue | None = None
        self.cpi_hist: list[float] = []
        self.ctx: dict = {}

    def init(self, world, tick: Tick) -> None:
        if self.cat is None:
            self.cat = load_catalogue()

    def load_canon(self, world, tick: Tick, canon) -> Result:
        rec = canon.month(tick.label).record
        self.cpi_hist.append(rec["money"]["cpi_kerala"])
        world.put("hazards.fired", dict(rec.get("fired") or {}), self.key)
        world.put("hazards.outcomes", dict(rec.get("outcomes") or {}), self.key)
        world.put("hazards.strike_mult", 1.0, self.key)
        # the canon event feed (D7 3.2, D11 R6): the canon's own fired hazards reach the bus in import months
        return Result(bus=hazard_bus(dict(rec.get("outcomes") or {}), tick))

    def handover(self, world, tick: Tick, canon) -> None:
        if self.cat is None:
            self.cat = load_catalogue()
        prev = prev_label(tick.label)
        if not self.cpi_hist:
            for lbl in labels(canon.first_label(), prev):
                if canon.covers(lbl):
                    self.cpi_hist.append(canon.month(lbl).record["money"]["cpi_kerala"])

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if self.cat is None:
            self.cat = load_catalogue()
        cpi = world.get("money.month", self.key)["cpi_kerala"]
        self.cpi_hist.append(cpi)
        infl_yoy = cpi / self.cpi_hist[-13] - 1 if len(self.cpi_hist) >= 13 else 0.0
        try:
            effects_facts = world.get("effects.facts", self.key) or {}
        except KeyError:
            effects_facts = {}
        self.ctx = {
            **facts_at(self.cat.facts, tick.label),
            **{k: v for k, v in effects_facts.items()},
            "infl_yoy": infl_yoy,
            "food_short": world.get("agriculture.food", self.key)["shortfall"],
            "flood": bool(world.get("climate.month", self.key)["flood"]),
            "strike_now": False,
        }
        if tick.year >= 1952:                        # T-0057 (L04): from 1952 a strike is the labour engine's (shadow before); its flag raises the firing hazard as the draw's did
            try:
                self.ctx["strike_now"] = bool((world.get("~labour.month", self.key) or {}).get("striking"))
            except KeyError:
                pass
        mult = float(math.prod(multipliers(self.cat.hazards["strike"], self.ctx, tick.year, tick.month).values()))
        world.put("hazards.strike_mult", mult, self.key)
        when = f"{MN[tick.month]} {tick.year}"
        out = draw_month(self.cat, self.ctx, tick.year, tick.month, rng, rng, when)
        world.put("hazards.fired", out["fired"], self.key)
        world.put("hazards.outcomes", out["outcomes"], self.key)

        draw_by_key = {d["hazard"]: d for d in out["draws"]}
        events = []
        proposals = []
        for key, o in out["outcomes"].items():
            spec = self.cat.hazards[key]
            if spec.proposal:
                proposals.append({
                    "engine": "hazards",
                    "kind": f"hazard_{key}",
                    "p": draw_by_key[key]["p"],
                    "text": f"Hazard fired: {spec.title}. A real person is involved; the outcome is the user's to decide.",
                    "id": f"hazard-{key}-{tick.label}",
                })
            else:
                events.append({
                    "date": f"{o['day']} {MN[tick.month]}",
                    "y": tick.year,
                    "m": tick.month,
                    "day": o["day"],
                    "section": spec.section,
                    "marker": "S",
                    "text": event_text(key, o),
                    "importance": spec.importance,
                    "run_id": world.run_id,
                    "engine": "hazards",
                    "hazard": key,
                    "outcome": o,
                })

        indicators = {"hazards_fired": len(out["fired"])}
        return Result(
            events=events,
            draws=out["draws"],
            indicators=indicators,
            proposals=proposals,
            assumptions=["A-HZ13", "A-L13"],
            bus=hazard_bus(out["outcomes"], tick),
        )

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "hazards.json").write_text(
            json.dumps({"cpi_hist": self.cpi_hist}, indent=2), encoding="utf-8"
        )

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "hazards.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.cpi_hist = data.get("cpi_hist", [])
        self.cat = load_catalogue()

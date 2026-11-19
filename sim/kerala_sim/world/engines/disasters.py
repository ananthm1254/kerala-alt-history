"""Disasters (T-0055, X01-X03, U11): floods from rain extremes and landslides, by taluk. Phase `decide`, so its bus items reach every handler of
the later phases (agriculture, demography, econ_m) the same month. Rules and numbers: kits/damage.py and params/disasters.yaml (A-DS-1..11).

Native from 1952-01 (world_modes.yaml). 1949-51 is a shadow year: the engine runs and records its month (`disasters.month`) but emits nothing, posts
nothing and never writes econ's capital: canon states no flood or landslide in those years, so there is nothing to condition (0 offsets); the canon
landslides of the hazards catalogue are noted (`canon_seen`) so the report can compare them with the engine's own.

Outputs of a flood month (native): the bus `flood` item (size damage_lakh and deaths; the fields the handlers read), a narrative event, the relief
post `transfer:relief` gov to hh (X02), the next year's `disasters.ledger` entry (add_to_head "public works", repair), and `disasters.capital`
(the capital destroyed, replayed by econ when it rebuilds its model). A landslide is a bus `landslide` item with its deaths and place.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ...monthly import economy_m as eco
from ..contract import BaseEngine, Result, Tick
from ..errors import ShadowLeak
from ..events import make_event
from ..kits import crops
from ..kits import damage as dk

MN = ("", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
HILL_DIVS = ("travancore", "malabar")
HEAD = "public works"


class Disasters(BaseEngine):
    key = "disasters"
    cadence = frozenset({"M"})
    phase = "decide"
    reads = ("climate.month", "~demography.N")
    writes = ("disasters.month", "disasters.ledger", "disasters.capital")
    handles = ("landslide",)
    posts = ("transfer:relief",)

    def __init__(self) -> None:
        self.cfg = dk.load()
        self.ex: dk.Exposure | None = None
        self.ledger: list[dict] = []
        self.capital: list[dict] = []
        self.canon_seen: list[dict] = []
        self.x_prev: dict[str, float] = {}               # each division's flood severity of the last month (A-DS-1c)
        self.geo = None
        self.rice_value_per_ha = 0.0

    # ---- helpers
    def _setup(self) -> None:
        if self.ex is not None:
            return
        from .demography import Geo
        from .agriculture import UNIT_VALUE_LAKH
        self.geo = Geo()
        rice = crops.crop_table()["rice"]
        self.ex = dk.build_exposure(self.geo.base, float(rice["area_ha"]), self.cfg)
        self.rice_value_per_ha = float(rice["output_1955_56"]) / float(rice["area_ha"]) * UNIT_VALUE_LAKH["rice"]

    def _people(self, world) -> tuple[np.ndarray, np.ndarray | None]:
        """Persons by taluk and the shares of the three place classes, from demography's cohort array (read lagged); the 2011 shares of a fallback
        total when it is not readable."""
        try:
            N = world.get("~demography.N", self.key)
        except (KeyError, ShadowLeak):
            N = None
        if N is None:
            return self.ex.pop_share * float(self.cfg["fallback_people"]), None
        by_class = np.asarray(N).sum(axis=(2, 3, 4))[self.geo.slot]          # (76, 3)
        tot = by_class.sum(axis=1)
        return tot, by_class / np.maximum(tot[:, None], 1e-9)

    def _ratios(self, world, y: int, m: int) -> dict:
        """Each division's rain ratio of the month (C03): climate.month's `by_div` when published (from 1952-01), else the IMD table (the shadow years)."""
        try:
            bd = (world.get("climate.month", self.key) or {}).get("by_div")
        except (KeyError, ShadowLeak):
            bd = None
        if m in self.cfg["flood"]["months"]:
            return dk.monsoon_ratios(y, m, bd or None, self.cfg)             # A-DS-1b: wet ground as well as heavy rain
        if bd:
            return {d: float(v["ratio"]) for d, v in bd.items()}
        return {d: v["ratio"] for d, v in eco.climate_by_division(y, m).items()}

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """A canon landslide (the hazards catalogue, 1949-51): noted for the report, never used."""
        if event.get("source") == self.key or world.mode_of(self.key, tick.year) != "shadow":
            return Result()
        self.canon_seen.append({"id": event.get("id"), "label": tick.label, "deaths": (event.get("size") or {}).get("deaths"),
                                "place": event.get("place")})
        return Result()

    # ---- the month
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        self._setup()
        y, m = tick.year, tick.month
        native = world.mode_of(self.key, y) == "native"
        ratios_all = self._ratios(world, y, m)
        flood_ratios = ratios_all if m in self.cfg["flood"]["months"] else {}
        from . import environment as _ev                    # D40 (EV01, EV02): forest-loss multipliers while environment.links.landslide/flood are live
        _hf = _ev.read(world, tick.label, "flood", "environment.hazard")
        if _hf and flood_ratios:
            flood_ratios = {d: r * float((_hf.get(d) or {}).get("flood_mult", 1.0)) for d, r in flood_ratios.items()}
        _hl = _ev.read(world, tick.label, "landslide", "environment.hazard")
        _lmult = {d: float(v.get("landslide_mult", 1.0)) for d, v in _hl.items()} if _hl else None
        draws = {d: (float(rng.random()), float(rng.random()), float(rng.standard_normal())) for d in HILL_DIVS}
        pop, classes = self._people(world)
        fl = dk.flood_month(self.ex, flood_ratios, pop, classes, cfg=self.cfg, rice_value_per_ha_lakh=self.rice_value_per_ha, x_prev=self.x_prev)
        self.x_prev = {d: dk.severity(float(flood_ratios.get(d, 0.0)), self.cfg) for d in dk.DIVS}
        slides = dk.landslide_month(self.ex, ratios_all, m, draws, self.cfg, mult=_lmult)
        month = {"label": tick.label, "active": True, "native": native, "ratios": {d: round(r, 3) for d, r in ratios_all.items()},
                 "flood": None if fl is None else {k: v for k, v in fl.items() if k not in ("deaths_by_taluk", "taluks")},
                 "flood_taluks": [] if fl is None else fl["taluks"], "landslides": slides}
        ind = {"disasters_flood": 0 if fl is None else 1, "disasters_landslides": len(slides)}
        if not native:
            world.put("disasters.month", month, self.key)
            world.put("disasters.ledger", list(self.ledger), self.key)
            world.put("disasters.capital", list(self.capital), self.key)
            return Result(indicators=ind, assumptions=["A-DS-1"])
        events, bus, posts = [], [], []
        if fl is not None:
            events, bus, posts = self._flood_outputs(tick, fl)
        for s in slides:
            ev = make_event("landslide", self.key, tick, day=10, size={"deaths": s["deaths"]}, place=s["place"], division=s["division"],
                            taluks=[s["place"]], deaths_by_taluk={s["place"]: float(s["deaths"])}, severity=round(s["x"], 3))
            bus.append(ev)
            events.append(self._narrative(tick, 10, f"A landslide in {s['place']} ({s['division'].title()}) kills {s['deaths']}.", "landslide", ev))
        world.put("disasters.month", month, self.key)
        world.put("disasters.ledger", list(self.ledger), self.key)
        world.put("disasters.capital", list(self.capital), self.key)
        return Result(events=events, bus=bus, posts=posts, indicators=ind,
                      assumptions=["A-DS-1", "A-DS-2", "A-DS-3", "A-DS-4", "A-DS-7", "A-DS-9"])

    def _narrative(self, tick: Tick, day: int, text: str, hazard: str, bus_item: dict) -> dict:
        return {"date": f"{day} {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": day, "section": "disasters", "marker": "S",
                "text": text, "importance": bus_item.get("importance") or "major", "run_id": "", "engine": self.key, "hazard": hazard}

    def _flood_outputs(self, tick: Tick, fl: dict):
        div_w = {}
        for d in fl["divisions"]:
            i = dk.DIVS.index(d)
            div_w[d] = float((self.ex.pop_share * (self.ex.div == i)).sum() * fl["x_div"][d])
        tot_w = sum(div_w.values()) or 1.0
        split = {k: float(v) for k, v in self.cfg["capital_split"].items() if k != "assumption"}
        cap_by_div = {d: fl["capital_lakh"] * w / tot_w for d, w in div_w.items()}
        primary = max(fl["divisions"], key=lambda d: fl["x_div"][d])
        ev = make_event("flood", self.key, tick, day=15, size={"damage_lakh": round(fl["damage_lakh"], 2), "deaths": round(fl["deaths"], 1)},
                        division=primary, divisions=fl["divisions"], taluks=fl["taluks"], month=tick.month, severity=round(fl["x"], 3),
                        affected_persons=round(fl["affected_persons"]), houses=round(fl["houses"]), rice_loss_ha=round(fl["rice_loss_ha"], 1),
                        output_share=round(fl["output_share"], 5), by_class={k: round(v) for k, v in fl["by_class"].items()},
                        relief_lakh=round(fl["relief_lakh"], 4), capital_lakh=round(fl["capital_lakh"], 2),
                        capital_by_div={d: round(v, 3) for d, v in cap_by_div.items()}, deaths_by_taluk=fl["deaths_by_taluk"])
        text = (f"Floods in {len(fl['taluks'])} taluks ({', '.join(fl['taluks'][:4])}{' and others' if len(fl['taluks']) > 4 else ''}): about "
                f"{fl['deaths']:.0f} dead, {fl['affected_persons']:,.0f} people affected, {fl['rice_loss_ha']:,.0f} ha of paddy lost, "
                f"damage Rs {fl['damage_lakh']:.0f} lakh.")
        narrative = self._narrative(tick, 15, text, "flood", ev)
        posts = []
        if fl["relief_lakh"] > 0:
            posts.append({"kind": "transfer:relief", "frm": "gov", "to": "hh", "amount_lakh": fl["relief_lakh"],
                          "why": "flood relief: camps and cash (A-DS-7)"})
        self.ledger.append({"id": f"DS-{tick.label}", "year": tick.year + 1, "kind": "add_to_head", "head": HEAD,
                            "lakh": round(fl["repair_lakh"], 3), "source": "disasters engine (A-DS-7)",
                            "title": f"Flood relief and repair after the floods of {MN[tick.month]} {tick.year}"})
        self.capital.append({"id": f"DS-{tick.label}", "year": tick.year, "by_div": {d: round(v, 4) for d, v in cap_by_div.items()}, "split": split})
        return [narrative], [ev], posts

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "disasters.json").write_text(json.dumps({"ledger": self.ledger, "capital": self.capital, "canon_seen": self.canon_seen, "x_prev": self.x_prev}),
                                               encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "disasters.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.ledger, self.capital, self.canon_seen = list(d.get("ledger", [])), list(d.get("capital", [])), list(d.get("canon_seen", []))
            self.x_prev = dict(d.get("x_prev", {}))

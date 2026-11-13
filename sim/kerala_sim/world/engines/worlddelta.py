"""The world delta engine (D17 W1, design D17-world-deviation.md 4.2 and 4.7): alternate minus twin, published each month.

Phase `close`, after `accounts`. It reads only what the Kerala engines already publish (`econ_m.exports`, `accounts.month`, `econ.year`,
`demography.N`) and the twin tables (world/twin.py), and writes `worlddelta.month` every month and `worlddelta.year` in December.
Shadow from 1957-01 (params/world_modes.yaml, its own switch; off before): nothing reads it and it changes no Kerala indicator.
It uses no random draw. Channels the twin or the published keys do not allow are named gaps (delta.CHANNEL_GAPS), never zeros.

Units: Rs lakh a month; the twin's annual figures are spread evenly over their twelve months (A-WD-S1) and the Kingdom's rupee is taken at par
with the twin's rupee (A-WD-U2, weak). The alternate gross product is the annual figure of `econ.year` spread over twelve months.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ..contract import BaseEngine, Result, Tick
from ..delta import CHANNEL_GAPS, compute_delta, persons_channel
from ..twin import Twin, EXPORT_GOODS


class WorldDelta(BaseEngine):
    key = "worlddelta"
    cadence = frozenset({"M"})
    phase = "close"
    after = ("accounts",)
    reads = ("econ_m.exports", "accounts.month", "~econ.year", "~demography.N")
    writes = ("worlddelta.month", "worlddelta.year")
    posts = ()

    def __init__(self) -> None:
        self.twin: Twin | None = None
        self.ytd: dict = {}                       # this year's sums of the flows, alternate and twin (cleared each December)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _get(self, world, path):
        try:
            return world.get(path, self.key)
        except KeyError:
            return None

    def alt_view(self, world) -> dict:
        """What the Kerala engines published this month, in the twin's units."""
        alt: dict = {}
        ex = self._get(world, "econ_m.exports")
        if ex and ex.get("lines"):
            alt["exports_lakh"] = {g: float(ex["lines"][g]["lakh"]) for g in EXPORT_GOODS if g in ex["lines"]}
        acc = self._get(world, "accounts.month")
        if acc:
            alt["remittances_lakh"] = float(acc["external"]["remittances"])
        n = self._get(world, "~demography.N")
        if n is not None:
            alt["population"] = float(np.asarray(n, float).sum())
        ey = self._get(world, "~econ.year")
        if ey and ey.get("gdp_crore") is not None:
            alt["gsdp_lakh"] = float(ey["gdp_crore"]) * 100.0 / 12.0
        return alt

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if self.twin is None:
            self.twin = Twin()
        tw = self.twin.month_view(tick.year, tick.month)
        grades = tw.pop("grades")
        alt = self.alt_view(world)
        res = compute_delta(alt, tw, alt_at_1956_prices=True)      # both readings are published; V3 shows which one the sim's rupees follow (A-WD-U2)
        persons = persons_channel(self.twin.persons_in_office(tick.year, tick.month), lambda p: True)
        out = {"label": tick.label, "channels": res["channels"], "real_1956": res["real_1956"], "persons": persons, "missing": res["missing"],
               "twin": {k: v for k, v in tw.items()}, "alt": alt, "twin_grades": {k: list(v) for k, v in grades.items()},
               "gaps": sorted(CHANNEL_GAPS)}
        world.put("worlddelta.month", out, self.key)
        for name in ("remittances_lakh",):
            if name in alt and name in tw:
                self.ytd.setdefault(name, [0.0, 0.0])
                self.ytd[name][0] += alt[name]
                self.ytd[name][1] += tw[name]
        for g, v in (alt.get("exports_lakh") or {}).items():
            if g in (tw.get("exports_lakh") or {}):
                s = self.ytd.setdefault(f"exports.{g}", [0.0, 0.0])
                s[0] += v
                s[1] += tw["exports_lakh"][g]
        if tick.month == 12:
            world.put("worlddelta.year", {"year": tick.year, "alt": {k: v[0] for k, v in self.ytd.items()}, "twin": {k: v[1] for k, v in self.ytd.items()},
                                          "delta": {k: v[0] - v[1] for k, v in self.ytd.items()}}, self.key)
            self.ytd = {}
        ind = {}
        if res["channels"]["money"]["remittances_lakh"] is not None:
            ind["wd_remittances_delta_lakh"] = round(res["channels"]["money"]["remittances_lakh"], 2)
        if res["channels"]["people"]["population"] is not None:
            ind["wd_population_delta"] = round(res["channels"]["people"]["population"], 0)
        ind["wd_persons_absent"] = persons["count"]
        return Result(indicators=ind)

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "worlddelta.json").write_text(json.dumps({"ytd": self.ytd}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "worlddelta.json"
        if p.is_file():
            self.ytd = {k: list(v) for k, v in json.loads(p.read_text(encoding="utf-8")).get("ytd", {}).items()}

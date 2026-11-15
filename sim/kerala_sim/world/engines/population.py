"""Interim monthly population: linear between approved annual anchors; after 1 Jan 1950 the 1949 growth rate continues. Replaced by demography v2.

Assumption registered:
- A-WO1: Interim monthly population
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
import yaml
import numpy as np

from ... import params, paths, shocks as shk
from ... import periodkit as pk
from ...engines import climate, demography
from . import demography as demography_v2
from .. import amendments
from ..contract import BaseEngine, Result, Tick

POP0: float = 16.31e6 * (1 - 0.0244 * 4.5 / 12)
POP1: float = float(
    sum(
        json.loads(
            (paths.RUNS / "kickoff-1948-preview-s1948/kickoff.json").read_text(encoding="utf-8")
        )["demography"]["jan1949"].values()
    )
)
POP50: float = float(
    sum(
        json.loads(
            (paths.RUNS / "kickoff-1949-preview-s1949/kickoff.json").read_text(encoding="utf-8")
        )["demography"]["jan1950"].values()
    )
)


def population(y: int, m: int) -> float:
    if y < 1949:
        return POP0 + (POP1 - POP0) * ((y * 12 + m) - (1947 * 12 + 8)) / 17
    elif y == 1949:
        return POP1 + (POP50 - POP1) * (m - 1) / 12
    else:
        return POP50 * (POP50 / POP1) ** (((y - 1950) * 12 + (m - 1)) / 12)


class PopulationInterim(BaseEngine):
    key = "population"
    cadence = frozenset({"M"})
    writes = ("population.total",)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        pop = population(tick.year, tick.month)
        world.put("population.total", pop, self.key)
        return Result(indicators={"population_m": round(pop / 1e6, 3)}, assumptions=["A-WO1"])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        pop = population(tick.year, tick.month)
        world.put("population.total", pop, self.key)
        return Result()


class PopulationDemography(BaseEngine):
    """Population from the legacy demography engine in native years (B6-1, replaces A-WO1 from 1950). Import months:
    the interim anchors, as PopulationInterim. Native: each January project the year with demography.project from the
    groups at 1 January (real shocks, food shocks from the year's real climate, the policy shocks in
    demography_shocks.yaml); the monthly total is linear from 1 January to the next 1 January, as the 1949 canon did."""

    key = "population"
    cadence = frozenset({"M"})
    reads = ("~development.health", "~demography.vitals")
    writes = ("population.total", "population.groups", "population.vitals")

    def __init__(self) -> None:
        self.divs: dict[str, demography.Division] | None = None
        self.jan: dict[int, float] = {}
        self.vitals: dict[int, dict] = {}
        self.cdr_prev: float | None = None
        self.groups_by_year: dict[int, dict] = {}
        self.dev_cut: float = 0.0

    def _load_handover(self) -> None:
        kickoff_path = paths.RUNS / "kickoff-1949-preview-s1949" / "kickoff.json"
        with open(kickoff_path, encoding="utf-8") as f:
            pre = json.load(f)
        self.divs = {
            k: demography.Division(k, dict(v))
            for k, v in pre["demography"]["jan1950_groups"].items()
        }
        self.cdr_prev = float(pre["demography"]["cdr"])

    def handover(self, world, tick: Tick, canon) -> None:
        self._load_handover()

    def load_canon(self, world, tick: Tick, canon) -> Result:
        pop = population(tick.year, tick.month)
        world.put("population.total", pop, self.key)
        world.put("population.groups", {}, self.key)
        world.put("population.vitals", {}, self.key)
        return Result()

    def _malaria_shocks(self, y: int) -> list[dict]:
        shocks_path = paths.SIM / "params" / "demography_shocks.yaml"
        if not shocks_path.is_file():
            return []
        with open(shocks_path, encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        out = []
        for s in cfg.get("malaria", []):
            y_exact = s.get("year")
            y_from = s.get("year_from", s.get("from"))
            y_to = s.get("year_to", s.get("to"))
            if y_exact == y or (y_from is not None and y_from <= y and (y_to is None or y <= y_to)):
                cut = float(s["cdr_cut_per_1000"])
                m = 1.0 - (cut / 1000.0) / (self.cdr_prev / 1000.0)
                out.append({
                    "id": s.get("id", f"malaria-{y}"),
                    "years": [y],
                    "engine": "demography",
                    "target": "deaths_mult",
                    "op": "mult",
                    "value": m,
                    "kind": "sim",
                })
        return out

    def _development_shocks(self, y: int) -> list[dict]:
        """[] if self.dev_cut <= 0. Else one shock: {"id": f"development-health-{y}", "years": [y],
        "engine": "demography", "target": "deaths_mult", "op": "mult",
        "value": 1.0 - (self.dev_cut / 1000.0) / (self.cdr_prev / 1000.0), "kind": "sim"}."""
        if self.dev_cut <= 0:
            return []
        val = 1.0 - (self.dev_cut / 1000.0) / (self.cdr_prev / 1000.0)
        return [{
            "id": f"development-health-{y}",
            "years": [y],
            "engine": "demography",
            "target": "deaths_mult",
            "op": "mult",
            "value": val,
            "kind": "sim",
        }]

    def _project(self, y: int) -> None:
        if self.divs is None:
            self._load_handover()
        dp = params.demography()
        pop0 = sum(d.total for d in self.divs.values())
        jan_groups = {k: dict(d.pop) for k, d in self.divs.items()}
        self.jan[y] = pop0

        cl = climate.series([y - 1, y], np.random.default_rng(y))
        anom = dict(zip(cl.year, cl.kerala_anom))
        can = dict(zip(cl.year, cl.canara_anom))
        shocks = [x for x in shk.load(["real"]) if x["id"] != "famine-1876-78"] + pk.food_shocks(y, anom, can)
        shocks.extend(self._malaria_shocks(y))
        shocks.extend(self._development_shocks(y))

        df = demography.project(
            self.divs,
            range(y, y + 1),
            dp,
            shocks,
            phi_path={d: (lambda yy: 1.0) for d in self.divs},
        )
        flows = df.to_dict("records")
        births = float(sum(f.get("births", 0) for f in flows))
        deaths = float(sum(f.get("deaths", 0) for f in flows))
        cbr = births / pop0 * 1000.0
        cdr = deaths / pop0 * 1000.0
        pop1 = float(sum(d.total for d in self.divs.values()))
        next_groups = {k: dict(d.pop) for k, d in self.divs.items()}

        self.jan[y + 1] = pop1
        self.vitals[y] = {
            "cbr": cbr,
            "cdr": cdr,
            "births": births,
            "deaths": deaths,
            "shocks": shocks,
        }
        self.cdr_prev = cdr
        self.groups_by_year[y] = {"jan": jan_groups, "next": next_groups}

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y, m = tick.year, tick.month
        if y < 1950:
            total = population(y, m)
            world.put("population.total", total, self.key)
            world.put("population.groups", {}, self.key)
            world.put("population.vitals", {}, self.key)
            return Result(indicators={"population_m": round(total / 1e6, 3)}, assumptions=["A-WO1"])

        if m == 1:
            try:
                v = world.get("~development.health", self.key)
            except KeyError:
                v = None
            self.dev_cut = float(v.get("cdr_cut_per_1000", 0.0)) if v else 0.0

        if m == 1 or y not in self.vitals:
            self._project(y)

        total = self.jan[y] + (self.jan[y + 1] - self.jan[y]) * (m - 1) / 12.0
        delegated = y >= demography_v2.population_from_demography()
        if delegated:                                          # A-DM2-12: total and rates from the demography engine (last month's)
            try:
                dv = world.get("~demography.vitals", self.key) or {}
            except KeyError:
                dv = {}
            if dv.get("pop"):
                total = float(dv["pop"])
                n = max(int(dv.get("months") or 0), 1)
                cbr = float(dv["births_ytd"]) * 12.0 / n / total * 1000.0
                cdr = float(dv["deaths_ytd"]) * 12.0 / n / total * 1000.0
                if int(dv.get("year", y)) == y or not self.vitals.get(y, {}).get("source"):
                    self.vitals[y] = {"cbr": cbr, "cdr": cdr, "births": float(dv["births_ytd"]), "deaths": float(dv["deaths_ytd"]),
                                      "months": n, "source": "demography", "shocks": self.vitals.get(y, {}).get("shocks", [])}
        world.put("population.total", total, self.key)
        world.put("population.groups", self.groups_by_year[y], self.key)
        world.put("population.vitals", self.vitals[y], self.key)

        ind = {} if delegated else {"population_m": round(total / 1e6, 3)}
        if m == 1:
            ind["cbr"] = round(self.vitals[y]["cbr"], 2)
            ind["cdr"] = round(self.vitals[y]["cdr"], 2)

        return Result(indicators=ind, assumptions=["A-M50a"] + (["A-DM2-12"] if delegated else []))

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        div_groups = {k: dict(d.pop) for k, d in self.divs.items()} if self.divs is not None else None
        div_phi = {k: d.phi for k, d in self.divs.items()} if self.divs is not None else None
        # A-CA-2 (canon amendment, 2026-10-30): a saved World carries the amended community split, so a World loaded from it
        # (1952 on) projects from it. The split in memory is left alone, so the approved 1950-51 months replay unchanged.
        if div_groups is not None:
            div_groups = amendments.regroup(div_groups)
        groups_by_year = {str(k): {w: amendments.regroup(g) for w, g in v.items()} for k, v in self.groups_by_year.items()}
        data = {
            "div_groups": div_groups,
            "div_phi": div_phi,
            "jan": {str(k): v for k, v in self.jan.items()},
            "vitals": {str(k): v for k, v in self.vitals.items()},
            "cdr_prev": self.cdr_prev,
            "groups_by_year": groups_by_year,
            "dev_cut": self.dev_cut,
        }
        (folder / "population.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "population.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            if data.get("div_groups"):
                phi_map = data.get("div_phi") or {}
                self.divs = {
                    k: demography.Division(k, dict(v), phi=phi_map.get(k, 0.0))
                    for k, v in data["div_groups"].items()
                }
            else:
                self.divs = None
            self.jan = {int(k): v for k, v in data.get("jan", {}).items()}
            self.vitals = {int(k): v for k, v in data.get("vitals", {}).items()}
            self.cdr_prev = data.get("cdr_prev")
            self.groups_by_year = {int(k): v for k, v in data.get("groups_by_year", {}).items()}
            self.dev_cut = float(data.get("dev_cut", 0.0))

